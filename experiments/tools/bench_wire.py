"""Đọc I2S1–I2S4 và giữ nguyên từ DMA của các frame hợp lệ."""

import struct
import time
import zlib

FS = 16000
PACKET_SAMPLES = 256
MAGIC = b"I2S1"
MAGIC_V2 = b"I2S2"
MAGIC_V3 = b"I2S3"
MAGIC_V4 = b"I2S4"
POWER_MAGIC = b"PWR1"
POWER_BOOT = 1 << 8
POWER_STATES = ("NORMAL", "WARN", "STOP", "BYPASS")
HEADER = struct.Struct("<4sIIII")
HEADER_V2 = struct.Struct("<4sHHIIIBBBB8si6I")
HEADER_V3 = struct.Struct("<4sHHIIIBBBB8si7I")
HEADER_V4 = struct.Struct("<4sHHIIIBBBB8si9I")
AUDIO_HEADERS = {MAGIC_V2: (2, HEADER_V2), MAGIC_V3: (3, HEADER_V3), MAGIC_V4: (4, HEADER_V4)}
PACKET_BYTES = HEADER.size + 4 * PACKET_SAMPLES
PACKET_BYTES_V2 = HEADER_V2.size + 4 * PACKET_SAMPLES
STREAM_BAUD = 921600
U32_MASK = (1 << 32) - 1
COUNTER_NAMES = (
    "dma_overflow_events_since_boot", "dma_timeouts_since_boot",
    "source_dropped_packets_since_boot", "short_reads_since_boot",
)
BACKENDS = {
    1: ("INMP441_I2S", b"INMP441\0"),
    2: ("ICS40730_ADC_I2S", b"PCM1808\0"),
    3: ("ICS43434_I2S", b"ICS43434"),
}
LEGACY_METADATA = {
    "wire_version": 1, "backend_id": "INMP441_I2S", "adc_mpn": "INMP441",
    "fs_hz": FS, "frame_format": "philips_s24_slot32_stereo", "channel": "left",
    "representation": "dma_i32le", "gain_mdb": None, "calibration_id": None,
    "settling_discarded_samples": None, "vbat_bypass": 0,
}


def audio_metadata(magic, version, header_size, fs, backend, fmt, slot, representation, adc,
                   gain, calibration, settling, bypass):
    expected_version, header = AUDIO_HEADERS[magic]
    if (version, header_size, fs, fmt, representation) != (expected_version, header.size, FS, 1, 1):
        return None
    if backend not in BACKENDS or adc != BACKENDS[backend][1] or slot not in (0, 1):
        return None
    if (backend in (1, 3) and (slot != 0 or gain != 0)) or not -100001 <= gain <= 100000:
        return None
    if version == 4 and bypass != 1:
        return None
    if version == 4 and backend in (1, 3):
        if settling != 0:
            return None
        settling = None
    elif version >= 3 and (backend != 2 or slot != 0 or settling % PACKET_SAMPLES
                           or not 3500 * (FS // 1000) <= settling <= 60000 * (FS // 1000)):
        return None
    return {
        **LEGACY_METADATA, "wire_version": version, "backend_id": BACKENDS[backend][0],
        "adc_mpn": adc.rstrip(b"\0").decode("ascii"), "channel": ("left", "right")[slot],
        "gain_mdb": None if gain == -100001 else gain,
        "calibration_id": None if calibration == 0 else calibration,
        "settling_discarded_samples": settling,
        "vbat_bypass": bypass,
    }


def receive(source, wire, raw, packet_target, timeout, live):
    """Thu một cửa sổ sequence liên tục, kể cả khi hàng serial có khoảng trống."""
    stats = {
        "first_sequence": None,
        "last_sequence": None,
        "received_frames": 0,
        "dropped_frames": None,
        "missing_frames_at_end": None,
        "crc_errors": 0,
        "invalid_headers": 0,
        "discarded_bytes": 0,
        "discarded_bytes_after_sync": 0,
        **dict.fromkeys(COUNTER_NAMES),
        "stream_metadata": None,
        "sample_count": 0,
        "sequence_gaps": [],
        "power_events": [],
        "vbat_mv": None,
        "stream_error": None,
    }
    buffer = bytearray()
    next_offset = 0
    end_seen = False
    started = time.monotonic()
    try:
        while not end_seen and time.monotonic() - started < timeout:
            chunk = source.read(4096)
            if not chunk:
                if live:
                    continue
                break
            wire.write(chunk)
            buffer.extend(chunk)
            while not end_seen:
                markers = [offset for magic in (MAGIC, *AUDIO_HEADERS, POWER_MAGIC)
                           if (offset := buffer.find(magic)) >= 0]
                if not markers:
                    discard = max(0, len(buffer) - len(MAGIC) + 1)
                    stats["discarded_bytes"] += discard
                    if stats["first_sequence"] is not None:
                        stats["discarded_bytes_after_sync"] += discard
                    del buffer[:discard]
                    break
                marker = min(markers)
                stats["discarded_bytes"] += marker
                if stats["first_sequence"] is not None:
                    stats["discarded_bytes_after_sync"] += marker
                del buffer[:marker]
                if len(buffer) < HEADER.size:
                    break
                magic = bytes(buffer[:4])
                if magic == POWER_MAGIC:
                    _, sequence, count, overflows, crc = HEADER.unpack_from(buffer)
                    if zlib.crc32(buffer[:16]) != crc:
                        stats["crc_errors"] += 1
                        del buffer[0]
                        continue
                    status = overflows & ~POWER_BOOT
                    if (status >= len(POWER_STATES) or (count == U32_MASK and status not in (2, 3))
                            or (status == 3 and not overflows & POWER_BOOT)):
                        stats["invalid_headers"] += 1
                        del buffer[:HEADER.size]
                        continue
                    event = {
                        "state": POWER_STATES[status],
                        "vbat_mv": None if count == U32_MASK else count,
                        "next_sequence": sequence,
                        "boot": bool(overflows & POWER_BOOT),
                    }
                    stats["power_events"].append(event)
                    del buffer[:HEADER.size]
                    if event["state"] == "STOP":
                        reason = "ADC không có số đo hợp lệ" if event["vbat_mv"] is None else f'VBAT {count} mV'
                        stats["stream_error"] = f"Firmware báo STOP ({reason})."
                        end_seen = True
                    elif event["boot"] and stats["first_sequence"] is not None:
                        stats["stream_error"] = "Firmware khởi động lại trong cửa sổ thu."
                        end_seen = True
                    continue
                vbat_mv = None
                if magic in AUDIO_HEADERS:
                    _, header = AUDIO_HEADERS[magic]
                    if len(buffer) < header.size:
                        break
                    (_, version, size, sequence, count, fs, backend, fmt, slot, representation,
                     adc, gain, calibration, *values, crc) = header.unpack_from(buffer)
                    counters = values[:len(COUNTER_NAMES)]
                    settling = values[len(COUNTER_NAMES)] if magic != MAGIC_V2 else None
                    bypass, vbat_mv = values[5:] if magic == MAGIC_V4 else (0, None)
                    metadata = audio_metadata(magic, version, size, fs, backend, fmt, slot,
                                              representation, adc, gain, calibration, settling, bypass)
                    header_bytes, packet_bytes = header.size, header.size + 4 * PACKET_SAMPLES
                else:
                    _, sequence, count, overflows, crc = HEADER.unpack_from(buffer)
                    counters = (overflows,)
                    metadata = LEGACY_METADATA
                    header_bytes, packet_bytes = HEADER.size, PACKET_BYTES
                if count != PACKET_SAMPLES or metadata is None:
                    stats["invalid_headers"] += 1
                    del buffer[0]
                    continue
                if len(buffer) < packet_bytes:
                    break
                payload = buffer[header_bytes:packet_bytes]
                if zlib.crc32(payload, zlib.crc32(buffer[:header_bytes - 4])) != crc:
                    stats["crc_errors"] += 1
                    del buffer[0]
                    continue
                del buffer[:packet_bytes]
                if stats["first_sequence"] is None:
                    stats["first_sequence"] = sequence
                    stats["stream_metadata"] = metadata
                elif metadata != stats["stream_metadata"]:
                    stats["stream_error"] = "Metadata audio thay đổi trong cửa sổ thu."
                    end_seen = True
                    break
                offset = (sequence - stats["first_sequence"]) & U32_MASK
                counter_values = dict(zip(COUNTER_NAMES, counters))
                counter_decreased = any(stats[key] is not None and value < stats[key]
                                        for key, value in counter_values.items())
                if offset < next_offset or offset > U32_MASK // 2 or counter_decreased:
                    stats["stream_error"] = "Sequence hoặc bộ đếm DMA lùi, có thể firmware đã reset."
                    end_seen = True
                    break
                if offset > next_offset:
                    stats["sequence_gaps"].append({
                        "first_missing_sequence": (stats["first_sequence"] + next_offset) & U32_MASK,
                        "frames": min(offset, packet_target) - next_offset,
                    })
                next_offset = min(offset + 1, packet_target)
                if offset < packet_target:
                    raw.write(payload)
                    stats["vbat_mv"] = None if vbat_mv == U32_MASK else vbat_mv
                    stats["last_sequence"] = sequence
                    stats.update(counter_values)
                    stats["received_frames"] += 1
                    stats["sample_count"] += count
                end_seen = next_offset == packet_target
    except (OSError, KeyboardInterrupt) as error:
        stats["stream_error"] = f"{type(error).__name__}: {error}"
    if not stats["stream_error"] and next_offset < packet_target and buffer and any(
            magic.startswith(buffer) or buffer.startswith(magic)
            for magic in (MAGIC, *AUDIO_HEADERS, POWER_MAGIC)):
        stats["stream_error"] = "Header hoặc frame cuối bị cắt ngắn."
    if stats["first_sequence"] is not None:
        stats["missing_frames_at_end"] = packet_target - next_offset
        stats["dropped_frames"] = sum(gap["frames"] for gap in stats["sequence_gaps"])
    stats["host_elapsed_s"] = time.monotonic() - started
    return stats
