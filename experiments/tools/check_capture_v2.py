"""Kiểm thử host I2S2 với header và từ DMA tạo từ mã C của hai bản build."""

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
from bench_wire import receive


def frame(template, sequence, counters=(0, 0, 0, 0)):
    packet = bytearray(template)
    struct.pack_into("<I", packet, 8, sequence)
    struct.pack_into("<4I", packet, 40, *counters)
    struct.pack_into("<I", packet, 56, zlib.crc32(packet[60:], zlib.crc32(packet[:56])))
    return bytes(packet)


def replay(data, target):
    wire, raw = io.BytesIO(), io.BytesIO()
    stats = receive(io.BytesIO(data), wire, raw, target, 5, live=False)
    return stats, raw.getvalue()


def check(root, config, backend, adc, gain):
    case = root / config
    fixture = (case / "capture_fixture.bin").read_bytes()
    assert len(fixture) == 1084 + 1024
    template, other = fixture[:1084], fixture[1084:]
    assert template[:60] == struct.pack(
        "<4sHHIIIBBBB8si6I", b"I2S2", 2, 60, 0, 256, 16000, backend, 1, 0, 1,
        adc, gain, 0, 0, 0, 0, 0, 0,
    )
    # Hai slot có mẫu khác nhau và byte đệm khác không.
    assert template[60:80] == bytes.fromhex("a5000080 5affff7f ff000000 01ffffff 78563412")
    assert other[:20] == bytes.fromhex("01ffff7f ff000080 5affffff a5000000 78aacbed")
    left = unpack24(np.frombuffer(template[60:], dtype="<u4"), 8)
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
    bad_crc = bytearray(frame(template, 0))
    bad_crc[-1] ^= 1
    bad_header = bytearray(frame(template, 1))
    struct.pack_into("<I", bad_header, 12, 257)
    last = frame(template, 2, (2, 1, 1, 1))
    # Magic đầu tiên cắt qua biên read 4096, rồi sequence quay vòng.
    stats, raw = replay(b"x" * 4094 + first + bad_crc + bad_header + last, 4)
    assert raw == first[60:] + last[60:]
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
        alternate = bytearray(template[:60] + other)
        alternate[22] = 1
        right_stats, right_raw = replay(frame(alternate, 0), 1)
        assert right_stats["stream_metadata"]["channel"] == "right" and right_raw == other

    # 16 mẫu mỗi chu kỳ ở Fs 16 kHz, dùng lại để chạy bench.py T03.
    tone = np.rint(1_000_000 * np.sin(2 * np.pi * np.arange(16) / 16)).astype(np.int32)
    tone_payload = (np.tile(tone, 16) * 256).astype("<i4").tobytes()
    packets = 1875
    data = b"".join(frame(template[:60] + tone_payload, i) for i in range(packets))
    (case / "synthetic-30s.wire").write_bytes(data)
    started = time.perf_counter()
    stats, raw = replay(data, packets)
    elapsed = time.perf_counter() - started
    assert stats["sample_count"] == 480000 and stats["dropped_frames"] == 0
    assert stats["source_dropped_packets_since_boot"] == 0 and stats["stream_error"] is None
    assert stats["stream_metadata"] == {
        "wire_version": 2, "backend_id": ("INMP441_I2S", "ICS40730_ADC_I2S")[backend - 1],
        "adc_mpn": adc.decode("ascii"), "fs_hz": 16000,
        "frame_format": "philips_s24_slot32_stereo", "channel": "left",
        "representation": "dma_i32le", "gain_mdb": None if backend == 2 else 0, "calibration_id": None,
    }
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


def check_bench_cli(root, repo, backend):
    case = root / backend
    setup = case / "synthetic-setup.json"
    setup.write_text(json.dumps(dict.fromkeys(METADATA_FIELDS, "synthetic")), encoding="utf-8")
    base = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("bench.py")),
            "--repo-root", str(repo)]
    stem = f"20261128_T03_{backend}_v2_loop_run01"
    capture = subprocess.run(
        [*base, "capture", "--test-id", "T03", "--case", f"v2_{backend}_capture",
         "--wire-file", str(case / "synthetic-30s.wire"), "--setup", str(setup), "--stem", stem],
        capture_output=True, encoding="utf-8",
    )
    assert capture.returncode == 0, capture.stdout + capture.stderr
    capture_dir = Path(capture.stdout.splitlines()[0])
    info = json.loads((capture_dir / f"{stem}.json").read_text(encoding="utf-8"))
    assert info["wire_version"] == 2 and info["sample_count"] == 480000
    inspect = subprocess.run(
        [*base, "inspect", "--test-id", "T03", "--case", f"v2_{backend}_inspect",
         "--metadata", str(capture_dir / f"{stem}.json"), "--packing-shift", "8"],
        capture_output=True, encoding="utf-8",
    )
    assert inspect.returncode == 0, inspect.stdout + inspect.stderr
    inspect_dir = Path(inspect.stdout.splitlines()[0])
    assert (inspect_dir / f"{stem}.wav").read_bytes() == (case / "synthetic-30s.wav").read_bytes()
    return {"capture_manifest": str(capture_dir / "manifest.json"),
            "inspect_manifest": str(inspect_dir / "manifest.json")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    args = parser.parse_args()
    results = {
        "inmp441": check(args.run, "inmp441", 1, b"INMP441", 0),
        "pcm1808": check(args.run, "pcm1808", 2, b"PCM1808", -100001),
    }
    for backend, result in results.items():
        result["bench_cli"] = check_bench_cli(args.run, args.repo_root, backend)
    wire_bps = results["inmp441"]["wire_bytes"] / 30
    assert 115200 / 10 < wire_bps < 921600 / 10
    assert wire_bps == 67750
    results["transport"] = {"raw_bytes_per_s": 64000, "wire_bytes_per_s": wire_bps,
                            "uart_8n1_min_baud": wire_bps * 10,
                            "uart_921600_margin_bytes_per_s": 921600 / 10 - wire_bps}
    (args.run / "capture-v2-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("PASS: I2S2 INMP441/PCM1808, PCM16 và ngân sách UART 8N1")


if __name__ == "__main__":
    main()
