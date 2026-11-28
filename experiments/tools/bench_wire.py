"""Đọc wire I2S1 và giữ nguyên từ DMA của các frame hợp lệ."""

import struct
import time
import zlib

FS = 16000
PACKET_SAMPLES = 256
MAGIC = b"I2S1"
POWER_MAGIC = b"PWR1"
POWER_BOOT = 1 << 8
POWER_STATES = ("NORMAL", "WARN", "STOP")
HEADER = struct.Struct("<4sIIII")
PACKET_BYTES = HEADER.size + 4 * PACKET_SAMPLES
U32_MASK = (1 << 32) - 1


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
        "dma_overflow_events_since_boot": None,
        "sample_count": 0,
        "sequence_gaps": [],
        "power_events": [],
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
                markers = [offset for magic in (MAGIC, POWER_MAGIC)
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
                magic, sequence, count, overflows, crc = HEADER.unpack_from(buffer)
                if magic == POWER_MAGIC:
                    if zlib.crc32(buffer[:16]) != crc:
                        stats["crc_errors"] += 1
                        del buffer[0]
                        continue
                    status = overflows & ~POWER_BOOT
                    if status >= len(POWER_STATES) or (count == U32_MASK and status != 2):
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
                if count != PACKET_SAMPLES:
                    stats["invalid_headers"] += 1
                    del buffer[0]
                    continue
                if len(buffer) < PACKET_BYTES:
                    break
                payload = buffer[HEADER.size:PACKET_BYTES]
                if zlib.crc32(payload, zlib.crc32(buffer[:16])) != crc:
                    stats["crc_errors"] += 1
                    del buffer[0]
                    continue
                del buffer[:PACKET_BYTES]
                if stats["first_sequence"] is None:
                    stats["first_sequence"] = sequence
                offset = (sequence - stats["first_sequence"]) & U32_MASK
                previous_overflows = stats["dma_overflow_events_since_boot"]
                if offset < next_offset or offset > U32_MASK // 2 or (
                    previous_overflows is not None and overflows < previous_overflows
                ):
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
                    stats["last_sequence"] = sequence
                    stats["dma_overflow_events_since_boot"] = overflows
                    stats["received_frames"] += 1
                    stats["sample_count"] += count
                end_seen = next_offset == packet_target
    except (OSError, KeyboardInterrupt) as error:
        stats["stream_error"] = f"{type(error).__name__}: {error}"
    if stats["first_sequence"] is not None:
        stats["missing_frames_at_end"] = packet_target - next_offset
        stats["dropped_frames"] = sum(gap["frames"] for gap in stats["sequence_gaps"])
    stats["host_elapsed_s"] = time.monotonic() - started
    return stats
