"""Kiểm thử host I2S2–I2S4 với header và từ DMA của các preset."""

import argparse
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
import time
import wave
import zlib

import numpy as np

from bench import MAIN_REPO, METADATA_FIELDS, pcm16, unpack24, write_wav
from bench_wire import U32_MASK, receive


def frame(template, sequence, counters=(0, 0, 0, 0)):
    packet = bytearray(template)
    header_bytes = struct.unpack_from("<H", packet, 6)[0]
    crc_offset = header_bytes - 4
    struct.pack_into("<I", packet, 8, sequence)
    struct.pack_into("<4I", packet, 40, *counters)
    struct.pack_into("<I", packet, crc_offset,
                     zlib.crc32(packet[header_bytes:], zlib.crc32(packet[:crc_offset])))
    return bytes(packet)


def replay(data, target):
    wire, raw = io.BytesIO(), io.BytesIO()
    stats = receive(io.BytesIO(data), wire, raw, target, 5, live=False)
    return stats, raw.getvalue()


def check_header_boundaries(template, size):
    good = frame(template, 0)
    for cut in (1, 4, size - 1, size, len(good) - 1):
        stats, raw = replay(good[:cut], 1)
        assert not raw and stats["sample_count"] == 0
        assert stats["stream_error"] == "Header hoặc frame cuối bị cắt ngắn."
    stats, raw = replay(good + good[:size - 1], 2)
    assert raw == good[size:] and stats["sample_count"] == 256
    assert stats["stream_error"] == "Header hoặc frame cuối bị cắt ngắn."
    # Cửa sổ đã đủ mẫu: byte dư sau target không phải lỗi của cửa sổ.
    stats, raw = replay(good + good[:size - 1], 1)
    assert raw == good[size:] and stats["stream_error"] is None
    for offset, bad_value in ((4, 99), (6, size + 4)):
        strange = bytearray(good)
        struct.pack_into("<H", strange, offset, bad_value)
        stats, raw = replay(strange + good, 1)
        assert stats["invalid_headers"] == 1 and stats["stream_error"] is None
        assert raw == good[size:]
    strange = b"I2S9" + good[4:]
    stats, raw = replay(strange + good, 1)
    assert stats["discarded_bytes"] >= len(strange) and raw == good[size:]


def check_legacy_header_boundaries():
    payload = bytes(1024)
    prefix = struct.pack("<4sIII", b"I2S1", 0, 256, 0)
    good = prefix + struct.pack("<I", zlib.crc32(payload, zlib.crc32(prefix))) + payload
    for cut in (1, 4, 19, 20, len(good) - 1):
        stats, raw = replay(good[:cut], 1)
        assert not raw and stats["stream_error"] == "Header hoặc frame cuối bị cắt ngắn."
    stats, raw = replay(good, 1)
    assert stats["stream_metadata"]["wire_version"] == 1
    assert raw == payload and stats["stream_error"] is None
    power = struct.pack("<4sIII", b"PWR1", 0, U32_MASK, 0x103)
    power += struct.pack("<I", zlib.crc32(power))
    for cut in (4, len(power) - 1):
        stats, raw = replay(power[:cut], 1)
        assert not raw and stats["stream_error"] == "Header hoặc frame cuối bị cắt ngắn."


def check_bypass(template, size):
    def with_vbat(mv, sequence, bypass=1):
        updated = bytearray(template)
        struct.pack_into("<II", updated, 60, bypass, mv)
        return frame(updated, sequence)

    boot = struct.pack("<4sIII", b"PWR1", 0, U32_MASK, 0x103)
    boot += struct.pack("<I", zlib.crc32(boot))
    frames = [with_vbat(mv, seq) for seq, mv in enumerate((0, 125, U32_MASK))]
    for last, expected_mv in enumerate((0, 125, None)):
        stats, raw = replay(boot + b"".join(frames[:last + 1]), last + 1)
        assert raw == template[size:] * (last + 1)
        assert stats["vbat_mv"] == expected_mv and stats["stream_error"] is None
        assert stats["stream_metadata"]["vbat_bypass"] == 1
        assert stats["power_events"] == [
            {"state": "BYPASS", "vbat_mv": None, "next_sequence": 0, "boot": True},
        ]
    rejected, raw = replay(with_vbat(0, 0, bypass=0), 1)
    assert rejected["invalid_headers"] == 1 and not raw
    damaged = bytearray(frames[0])
    damaged[64] ^= 1
    rejected, raw = replay(damaged + frames[1], 1)
    assert rejected["crc_errors"] == 1 and rejected["vbat_mv"] == 125 and raw == template[size:]
    reboot, _ = replay(frames[0] + boot + frames[1], 2)
    assert reboot["sample_count"] == 256 and "khởi động lại" in reboot["stream_error"]
    for backend_id, adc_bytes, expected_name in ((1, b"INMP441", "INMP441_I2S"), (3, b"ICS43434", "ICS43434_I2S")):
        digital = bytearray(template)
        digital[20] = backend_id
        struct.pack_into("<8si", digital, 24, adc_bytes, 0)
        struct.pack_into("<I", digital, 56, 0)
        stats, raw = replay(frame(digital, 0), 1)
        assert raw == template[size:] and stats["stream_metadata"]["backend_id"] == expected_name
        assert stats["stream_metadata"]["settling_discarded_samples"] is None


def check_pcm1808_timing(left, right):
    # Theo SLES177B Hình 4/24: LRCK đổi một BCK trước MSB; trái trước.
    # Mỗi mẫu dưới đây là (LRCK, DOUT) ở cạnh lên BCK.
    lrck = "0" * 32 + "1" * 32
    dout = ("0" "000100100011010001010110" "0000000"
            "0" "111011011100101110101010" "0000000")
    assert len(lrck) == len(dout) == 64
    assert (lrck[0], lrck[32]) == ("0", "1")
    words = [int(dout[edge + 1:edge + 25], 2) << 8 for edge in (0, 32)]
    assert struct.pack("<II", *words) == bytes.fromhex("00563412 00aacbed")
    np.testing.assert_array_equal(unpack24(np.asarray(words, dtype="<u4"), 8),
                                  [1193046, -1193046])
    assert (left & 0xffffff00, right & 0xffffff00) == tuple(words)
    assert int(dout[:24], 2) << 8 != words[0]
    assert int(dout[1:25][::-1], 2) << 8 != words[0]


def check(root, config, backend, adc, gain, settling=None, bypass=0):
    case = root / config
    fixture = (case / "capture_fixture.bin").read_bytes()
    version, size = (4, 72) if bypass else ((2, 60) if settling is None else (3, 64))
    packet_size = size + 1024
    assert len(fixture) == packet_size + 1024
    template, other = fixture[:packet_size], fixture[packet_size:]
    prefix = struct.pack("<4sHHIIIBBBB8si5I", f"I2S{version}".encode(), version, size,
                         0, 256, 16000, backend, 1, 0, 1, adc, gain, 0, 0, 0, 0, 0)
    extension = b"" if settling is None else struct.pack("<I", settling)
    if bypass:
        extension += struct.pack("<II", 1, 0)
    assert template[:size] == prefix + extension + bytes(4)
    # Hai slot có mẫu khác nhau và byte đệm khác không.
    assert template[size:size + 20] == bytes.fromhex("a5000080 5affff7f ff000000 01ffffff 78563412")
    assert other[:20] == bytes.fromhex("01ffff7f ff000080 5affffff a5000000 78aacbed")
    left = unpack24(np.frombuffer(template[size:], dtype="<u4"), 8)
    right = unpack24(np.frombuffer(other, dtype="<u4"), 8)
    np.testing.assert_array_equal(left, np.resize([-8388608, 8388607, 0, -1, 1193046], 256))
    np.testing.assert_array_equal(right, np.resize([8388607, -8388608, -1, 0, -1193046], 256))
    np.testing.assert_array_equal(pcm16(left[:5]), [-32768, 32767, 0, -1, 4660])
    np.testing.assert_array_equal(pcm16(np.array([-8388864, 8388864])), [-32768, 32767])
    wav_path = case / "synthetic-boundaries.wav"
    write_wav(wav_path, left)
    with wave.open(str(wav_path), "rb") as wav:
        assert wav.readframes(5) == bytes.fromhex("0080 ff7f 0000 0000 3412")

    first = frame(template, 0xffffffff)
    check_header_boundaries(template, size)
    bad_crc = bytearray(frame(template, 0))
    bad_crc[-1] ^= 1
    bad_header = bytearray(frame(template, 1))
    struct.pack_into("<I", bad_header, 12, 257)
    last = frame(template, 2, (2, 1, 1, 1))
    # Magic đầu tiên cắt qua biên read 4096, rồi sequence quay vòng.
    stats, raw = replay(b"x" * 4094 + first + bad_crc + bad_header + last, 4)
    assert raw == first[size:] + last[size:]
    assert stats["sample_count"] == 512 and stats["last_sequence"] == 2
    assert stats["dropped_frames"] == 2 and stats["missing_frames_at_end"] == 0
    assert stats["crc_errors"] == stats["invalid_headers"] == 1
    assert stats["sequence_gaps"] == [{"first_missing_sequence": 0, "frames": 2}]
    assert (stats["dma_overflow_events_since_boot"], stats["dma_timeouts_since_boot"],
            stats["source_dropped_packets_since_boot"], stats["short_reads_since_boot"]) == (2, 1, 1, 1)
    assert stats["stream_error"] is None
    end, _ = replay(first + last[:-1], 4)
    assert end["sample_count"] == 256 and end["missing_frames_at_end"] == 3
    reset, _ = replay(last + frame(template, 3), 2)
    assert reset["stream_error"] and reset["sample_count"] == 256
    changed = bytearray(template)
    struct.pack_into("<I", changed, 36, 1)
    mismatched, _ = replay(first + frame(changed, 0) + b"x" * 4096 + frame(template, 0), 2)
    assert mismatched["stream_error"] and mismatched["sample_count"] == 256
    if backend == 2:
        check_pcm1808_timing(struct.unpack_from("<I", template, size + 16)[0],
                             struct.unpack_from("<I", other, 16)[0])
        # Bản analog I2S2 cũ còn đọc được, kể cả fixture lấy VINR.
        alternate = bytearray(template[:56] + bytes(4) + other)
        struct.pack_into("<4sHH", alternate, 0, b"I2S2", 2, 60)
        alternate[22] = 1
        right_stats, right_raw = replay(frame(alternate, 0), 1)
        assert right_stats["stream_metadata"]["channel"] == "right" and right_raw == other
        assert right_stats["stream_metadata"]["settling_discarded_samples"] is None
        changed_settling = bytearray(template)
        struct.pack_into("<I", changed_settling, 56, settling + 256)
        mixed, _ = replay(first + frame(changed_settling, 0), 2)
        assert mixed["stream_error"] and mixed["sample_count"] == 256
        struct.pack_into("<I", changed_settling, 56, settling - 256)
        rejected, _ = replay(frame(changed_settling, 0), 1)
        assert rejected["invalid_headers"] == 1 and rejected["sample_count"] == 0
    if bypass:
        check_bypass(template, size)

    # 16 mẫu mỗi chu kỳ ở Fs 16 kHz, dùng lại để chạy bench.py T03.
    tone = np.rint(1_000_000 * np.sin(2 * np.pi * np.arange(16) / 16)).astype(np.int32)
    tone_payload = (np.tile(tone, 16) * 256).astype("<i4").tobytes()
    packets = 1875
    data = b"".join(frame(template[:size] + tone_payload, i) for i in range(packets))
    (case / "synthetic-30s.wire").write_bytes(data)
    started = time.perf_counter()
    stats, raw = replay(data, packets)
    elapsed = time.perf_counter() - started
    assert stats["sample_count"] == 480000 and stats["dropped_frames"] == 0
    assert stats["source_dropped_packets_since_boot"] == 0 and stats["stream_error"] is None
    backend_names = {1: "INMP441_I2S", 2: "ICS40730_ADC_I2S", 3: "ICS43434_I2S"}
    assert stats["stream_metadata"] == {
        "wire_version": version, "backend_id": backend_names[backend],
        "adc_mpn": adc.rstrip(b"\0").decode("ascii"), "fs_hz": 16000,
        "frame_format": "philips_s24_slot32_stereo", "channel": "left",
        "representation": "dma_i32le", "gain_mdb": gain, "calibration_id": None,
        "settling_discarded_samples": settling, "vbat_bypass": bypass,
    }
    assert stats["vbat_mv"] == (0 if bypass else None)
    assert raw == tone_payload * packets
    wav_path = case / "synthetic-30s.wav"
    write_wav(wav_path, unpack24(np.frombuffer(raw, dtype="<u4"), 8))
    with wave.open(str(wav_path), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (1, 2, 16000, 480000)
        expected = np.rint(tone / 8388608 * np.where(tone < 0, 32768, 32767))
        np.testing.assert_array_equal(np.frombuffer(wav.readframes(16), dtype="<i2"), expected)
    assert elapsed < 30
    return {"sample_count": stats["sample_count"], "metadata": stats["stream_metadata"],
            "fault_sequence_gaps": 2, "fault_source_drops": 1,
            "wire_bytes": len(data), "replay_elapsed_s": elapsed}


def check_bench_cli(root, repo, backend, expected):
    case = root / backend
    setup = case / "synthetic-setup.json"
    setup.write_text(json.dumps({**dict.fromkeys(METADATA_FIELDS, "synthetic"),
                                 "source_state": "TONE"}), encoding="utf-8")
    base = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("bench.py")),
            "--repo-root", str(repo)]
    test = "A-B03" if backend == "bench_ft2r" else "T03"
    stem = f"20261128_{test}_{backend}_v2_loop_run01"
    capture = subprocess.run(
        [*base, "capture", "--test-id", test, "--case", f"v2_{backend}_capture",
         "--wire-file", str(case / "synthetic-30s.wire"), "--setup", str(setup), "--stem", stem],
        capture_output=True, encoding="utf-8",
    )
    assert capture.returncode == 0, capture.stdout + capture.stderr
    capture_dir = Path(capture.stdout.splitlines()[0])
    info = json.loads((capture_dir / f"{stem}.json").read_text(encoding="utf-8"))
    for key in ("wire_version", "settling_discarded_samples", "vbat_bypass"):
        assert info[key] == expected[key]
    assert info["vbat_mv"] == (0 if expected["vbat_bypass"] else None)
    assert info["sample_count"] == 480000
    inspect = subprocess.run(
        [*base, "inspect", "--test-id", test, "--case", f"v2_{backend}_inspect",
         "--metadata", str(capture_dir / f"{stem}.json"), "--packing-shift", "8"],
        capture_output=True, encoding="utf-8",
    )
    assert inspect.returncode == 0, inspect.stdout + inspect.stderr
    inspect_dir = Path(inspect.stdout.splitlines()[0])
    assert (inspect_dir / f"{stem}.wav").read_bytes() == (case / "synthetic-30s.wav").read_bytes()
    inspected = json.loads((inspect_dir / f"{stem}.json").read_text(encoding="utf-8"))
    assert (inspected["vbat_bypass"], inspected["vbat_mv"]) == (info["vbat_bypass"], info["vbat_mv"])
    return {"capture_manifest": str(capture_dir / "manifest.json"),
            "inspect_manifest": str(inspect_dir / "manifest.json")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    args = parser.parse_args()
    check_legacy_header_boundaries()
    results = {
        "inmp441": check(args.run, "inmp441", 1, b"INMP441", 0),
        "pcm1808": check(args.run, "pcm1808", 2, b"PCM1808", 20000, 56064),
        "bench_ft2r": check(args.run, "bench_ft2r", 2, b"PCM1808", 20000, 56064, bypass=1),
    }
    if (args.run / "ics43434" / "capture_fixture.bin").exists():
        results["ics43434"] = check(args.run, "ics43434", 3, b"ICS43434", 0)
    for backend, result in results.items():
        result["bench_cli"] = check_bench_cli(args.run, args.repo_root, backend, result["metadata"])
    wire_bps = results["inmp441"]["wire_bytes"] / 30
    assert 115200 / 10 < wire_bps < 921600 / 10
    assert wire_bps == 67750
    analog_wire_bps = results["pcm1808"]["wire_bytes"] / 30
    assert analog_wire_bps == 68000 < 921600 / 10
    bench_wire_bps = results["bench_ft2r"]["wire_bytes"] / 30
    assert bench_wire_bps == 68500 < 921600 / 10
    results["transport"] = {"raw_bytes_per_s": 64000, "wire_bytes_per_s": wire_bps,
                            "uart_8n1_min_baud": wire_bps * 10,
                            "pcm1808_wire_bytes_per_s": analog_wire_bps,
                            "ft2r_wire_bytes_per_s": bench_wire_bps,
                            "uart_921600_margin_bytes_per_s": 921600 / 10 - analog_wire_bps,
                            "ft2r_uart_margin_bytes_per_s": 921600 / 10 - bench_wire_bps}
    (args.run / "capture-v2-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("PASS: PCM1808 Philips Hình 4/24, I2S2–I2S4, bypass VBAT, PCM16 và ngân sách UART 8N1")


if __name__ == "__main__":
    main()
