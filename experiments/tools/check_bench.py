"""Kiểm tra pipeline bằng wire/DMA tổng hợp và lưu manifest TOOL_CHECK."""

import argparse
import csv
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from unittest.mock import patch
import wave
import zlib

import numpy as np
from serial.tools import list_ports

from bench import BASELINE, MAIN_REPO, WORKTREE, Run, baseline, sha256, write_json

FS = 16000
PACKET = 256


def tone(frequency, count, amplitude):
    return np.rint(amplitude * np.sin(2 * np.pi * frequency * np.arange(count) / FS)).astype(np.int32)


def dma(samples, pad=0xA5):
    return ((samples.astype(np.uint32) << 8) | pad).astype("<u4").tobytes()


def wire_frame(sequence, samples, overflows=0):
    head = struct.pack("<4sIII", b"I2S1", sequence % (1 << 32), len(samples), overflows)
    payload = dma(samples)
    return head + struct.pack("<I", zlib.crc32(head + payload)) + payload


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def metrics(path):
    with path.open(encoding="utf-8", newline="") as file:
        return {row["metric"]: row for row in csv.DictReader(file)}


def check(run, config):
    from bench import main

    setup = {
        "sensor_id": "synthetic", "mic_lot": "synthetic", "pcb_rev": "synthetic",
        "firmware_commit": "synthetic", "gain": 1, "mode": "raw", "adapter_id": "synthetic",
        "tube_length_mm": 30, "source_id": "synthetic", "reference_level": "synthetic",
        "environment": "synthetic", "power_source": "synthetic", "fixture_id": "synthetic",
        "contact_force_n": 1, "contact_point": "synthetic", "source_distance_mm": 20,
    }
    fixture = run.path / "fixtures"
    fixture.mkdir()
    setup_path = fixture / "setup.json"
    write_json(setup_path, setup)
    script = WORKTREE / "experiments/tools/bench.py"
    runs = []

    def cli(action, test_id, case, code=0, **options):
        argv = [str(script), "--repo-root", str(run.args.repo_root), action, "--test-id", test_id,
                "--case", case]
        for key, value in options.items():
            argv.extend(("--" + key.replace("_", "-"), str(value)))
        log = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(log):
            actual = main()
        new_run = Path(log.getvalue().splitlines()[0])
        runs.append(new_run)
        assert actual == code, log.getvalue()
        manifest = read_json(new_run / "manifest.json")
        assert manifest["evidence_level"] == "TOOL_CHECK", manifest
        for entry in manifest["outputs"]:
            assert sha256(Path(entry["path"])) == entry["sha256"], entry
        return new_run

    def capture(case, source, samples, expected=0):
        stem = f"20261128_T03_{case}_run01"
        capture_dir = cli("capture", "T03", f"tool_{case}", code=expected, setup=setup_path,
                          stem=stem, wire_file=source, samples=samples)
        return capture_dir / f"{stem}.json"

    try:
        # Chuỗi dương/âm có cả bit padding 1. Sequence quay vòng trong cửa sổ.
        clean = fixture / "clean.wire"
        signal = tone(1000, 480000, 1500000)
        with clean.open("wb") as stream:
            stream.write(b"sync")
            for offset in range(0, len(signal), PACKET):
                stream.write(wire_frame(0xFFFFFFFE + offset // PACKET, signal[offset:offset + PACKET]))
        clean_meta = capture("clean", clean, 480000)
        saved = read_json(clean_meta)
        assert saved["sample_count"] == 480000 and saved["received_frames"] == 1875
        assert saved["first_sequence"] == 0xFFFFFFFE and saved["last_sequence"] == 1872
        assert Path(saved["raw_file"]).read_bytes() == dma(signal)
        trace = fixture / "synthetic_trace.txt"
        trace.write_text("Các cặp mẫu tổng hợp, không thu qua logic analyzer.\n", encoding="utf-8")
        proof = fixture / "packing.json"
        write_json(proof, {"firmware_commit": "synthetic", "trace_file": trace.name,
                           "trace_sha256": sha256(trace),
                           "pairs": [{"dma_word_hex": "123456a5", "la_signed24": 0x123456},
                                     {"dma_word_hex": "fedcbaa5", "la_signed24": -0x12346}]})
        clean_analysis = cli("inspect", "T03", "tool_clean_wav", metadata=clean_meta,
                             packing_shift=8, packing_proof=proof)
        cli("inspect", "T03", "tool_bad_shift", code=2, metadata=clean_meta, packing_shift=7,
            packing_proof=proof)
        measured = metrics(clean_analysis / "metrics.csv")
        assert float(measured["tone_peak"]["value"]) == 1000
        assert abs(float(measured["fft_resolution"]["value"]) - 1 / 30) < 1e-12
        run.metric("clean_samples", saved["sample_count"], "samples", "= 480000", "PASS", clean_meta)
        run.metric("tone_peak", float(measured["tone_peak"]["value"]), "Hz", "= 1000",
                   "PASS", clean_analysis / "metrics.csv")
        run.metric("packing_shift", read_json(clean_analysis / clean_meta.name)["packing_shift"],
                   "bits", "= 8 và bác bỏ 7", "PASS", proof)

        damaged = fixture / "damaged.wire"
        block = tone(1000, PACKET, 10000)
        block[0:2] = [-8388608, 8388607]
        corrupt = bytearray(wire_frame(43, block))
        corrupt[-1] ^= 1
        damaged.write_bytes(wire_frame(40, block) + wire_frame(42, block) + corrupt + wire_frame(44, block, 2))
        damaged_meta = capture("damaged", damaged, 6 * PACKET, expected=1)
        bad = read_json(damaged_meta)
        assert [bad[key] for key in ("sample_count", "dropped_frames", "missing_frames_at_end",
                                      "crc_errors", "dma_overflow_events_since_boot")] == [768, 2, 1, 1, 2]
        assert bad["sequence_gaps"] == [{"first_missing_sequence": 41, "frames": 1},
                                        {"first_missing_sequence": 43, "frames": 1}]
        bad_analysis = cli("inspect", "T03", "tool_damaged_wav", code=1, metadata=damaged_meta,
                           packing_shift=8)
        wav_metrics = metrics(bad_analysis / "metrics.csv")
        assert wav_metrics["clipped_samples"]["value"] == "6"
        assert wav_metrics["tone_peak"]["status"] == "BLOCKED"
        with wave.open(str(bad_analysis / damaged_meta.with_suffix(".wav").name), "rb") as wav:
            assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (1, 3, FS, 768)
            assert wav.readframes(2) == bytes.fromhex("000080ffff7f")
        for key in ("dropped_frames", "missing_frames_at_end", "crc_errors", "dma_overflow_events_since_boot"):
            run.metric(key, bad[key], "count", "lỗi cài trước", "PASS", damaged_meta)
        run.metric("clipped_samples", int(wav_metrics["clipped_samples"]["value"]), "samples", "= 6",
                   "PASS", bad_analysis / "metrics.csv")

        silent = fixture / "empty.wire"
        silent.write_bytes(b"")
        empty = read_json(capture("empty", silent, PACKET, expected=2))
        assert empty["sample_count"] is None and empty["dropped_frames"] is None

        def simulated_raw(name, test_id, values, **fields):
            path = fixture / f"{name}.bin"
            path.write_bytes(dma(values))
            metadata = path.with_suffix(".json")
            write_json(metadata, {**setup, "run_id": name, "test_id": test_id,
                                  "evidence_level": "TOOL_CHECK", "transport_status": "PASS",
                                  "raw_file": path.name, "raw_sha256": sha256(path), "fs_hz": FS,
                                  "representation": "dma_i32le", "channel": "left", "payload_bits": 24,
                                  "packing_shift": 8, "sample_count": len(values), **fields})
            return metadata

        rows = []
        ref_source = fixture / "source_profile.csv"
        with ref_source.open("w", encoding="utf-8", newline="") as stream:
            ref_writer = csv.writer(stream)
            ref_writer.writerow(("mount", "frequency_hz", "drive_rms"))
            for mount in range(1, 4):
                for i, freq in enumerate(config["dsp"]["checkpoint_hz"]):
                    drive = (mount + i) * 10000
                    ratio = 0.125 if freq <= 60 else (1 if freq == 100 else 2)
                    path = simulated_raw(f"mount{mount}_{freq}Hz", "T04",
                                         tone(freq, FS, drive * ratio))
                    db_ref = drive / np.sqrt(2)
                    ref_writer.writerow((mount, freq, db_ref))
                    rows.append((mount, freq, path.name, db_ref, "arb", ref_source.name, "OK"))
        table = fixture / "sweep.csv"
        with table.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("mount", "frequency_hz", "metadata", "reference_amplitude_rms",
                             "reference_unit", "reference_file", "quality"))
            writer.writerows(rows)
        sweep_dir = cli("sweep", "T04", "tool_sweep", table=table)
        with (sweep_dir / "response.csv").open(encoding="utf-8", newline="") as stream:
            response = list(csv.DictReader(stream))
        assert len(response) == 30
        targets = {20: -18.06179974, 100: 0, 1000: 6.02059991}
        for frequency, expected in targets.items():
            points = [row for row in response if int(row["frequency_hz"]) == frequency]
            assert len(points) == 3
            for datum in points:
                assert abs(float(datum["relative_to_100hz_db"]) - expected) < 0.001, datum
                assert datum["g2_warning"] == str(frequency == 20)
            run.metric(f"sweep_mount1_{frequency}Hz", float(points[0]["relative_to_100hz_db"]), "dB",
                       f"{expected} ± 0.001", "PASS", sweep_dir / "response.csv")
        weak_table = fixture / "sweep_weak.csv"
        weak_table.write_text(table.read_text(encoding="utf-8").replace(",OK\n", ",WEAK\n", 1),
                              encoding="utf-8")
        weak_dir = cli("sweep", "T04", "tool_sweep_weak", code=2, table=weak_table)
        assert metrics(weak_dir / "metrics.csv")["complete_mounts"]["value"] == "2"

        for test_id, freq in (("T05", 250), ("T06", 1200)):
            noise = tone(freq + 100, FS, 20000)
            on = simulated_raw(f"{test_id}_on", test_id,
                               tone(freq, FS, 80000) + noise, source_state="ON")
            off = simulated_raw(f"{test_id}_off", test_id, noise, source_state="OFF")
            snr_dir = cli("snr", test_id, "tool_snr", on=on, off=off)
            actual = float(metrics(snr_dir / "metrics.csv")["snr_in_band"]["value"])
            assert abs(actual - 12.0411998266) < 0.001
            run.metric(f"{test_id}_snr", actual, "dB", "12.0411998266 ± 0.001", "PASS",
                       snr_dir / "metrics.csv")
        equal = simulated_raw("T06_equal", "T06", noise, source_state="ON")
        equal_dir = cli("snr", "T06", "tool_snr_equal", code=2, on=equal, off=off)
        invalid = metrics(equal_dir / "metrics.csv")["snr_in_band"]
        assert invalid["status"] == "BLOCKED" and invalid["value"] == ""
        run.metric("T06_equal_power_snr", None, "dB", "BLOCKED khi P_on = P_noise", "BLOCKED",
                   equal_dir / "metrics.csv")
    finally:
        run.archived.extend(sorted(fixture.iterdir()))
        run.archived.extend(path / "manifest.json" for path in runs)
        write_json(run.path / "child_runs.json", [str(path) for path in runs])


def probe(run):
    candidates = [Path("C:/Espressif"), Path.home() / ".espressif", Path("E:/Espressif"), Path("E:/esp")]
    idf_root = os.environ.get("IDF_PATH")
    idf = shutil.which("idf.py")
    found = [str(path) for root in candidates if root.is_dir() for path in root.rglob("idf.py")]
    if idf_root and (Path(idf_root) / "tools/idf.py").is_file():
        found.insert(0, str(Path(idf_root) / "tools/idf.py"))
    if idf:
        found.insert(0, idf)
    handle = subprocess.run(["where.exe", "idf.py"], capture_output=True, text=True, check=False)
    probes = []
    working_version = False
    for name in dict.fromkeys(found):
        command = [sys.executable, name, "--version"]
        result = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
        transcript = result.stdout + result.stderr
        probes.append({"command": command, "exit_code": result.returncode, "log": transcript})
        working_version |= result.returncode == 0 and "v5.4.2" in transcript
        sdk = Path(name).resolve().parents[1]
        tool_dir = sdk.parent / "tools"
        export = sdk / "export.ps1"
        if result.returncode != 0 and export.is_file() and tool_dir.is_dir():
            command = ["powershell.exe", "-NoProfile", "-File", str(export)]
            env = {**os.environ, "IDF_TOOLS_PATH": str(tool_dir)}
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
            probes.append({"command": command, "idf_tools_path": str(tool_dir),
                           "exit_code": result.returncode, "log": result.stdout + result.stderr})
    compiler = shutil.which("xtensa-esp-elf-gcc") or shutil.which("xtensa-esp32s3-elf-gcc")
    write_json(run.path / "environment.json", {
        "idf_candidates": found, "searched": [str(path) for path in candidates], "idf_path": idf_root,
        "where_command": ["where.exe", "idf.py"], "where_exit_code": handle.returncode,
        "where_output": handle.stdout + handle.stderr, "idf_probes": probes, "compiler_on_path": compiler,
        "serial_ports": [{"port": port.device, "description": port.description} for port in list_ports.comports()],
    })
    run.metric("firmware_build", None, "", "ESP-IDF v5.4.2",
               "NOT_RUN" if working_version and compiler else "BLOCKED", run.path / "environment.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    ns = parser.parse_args()
    ns.action, ns.test_id, ns.case = "tool_check", "TOOL_CHECK", "bench_fw"
    from bench import LIMITATIONS

    LIMITATIONS[ns.action] = ["Dữ liệu UART/LA/phantom tổng hợp, không thực thi firmware trên ESP32-S3."]
    run = Run(ns)
    run.evidence = "TOOL_CHECK"
    run.assumptions.append("Tone, nhiễu và lỗi truyền được tạo xác định bằng công thức và sequence định trước.")
    print(run.path, flush=True)
    try:
        run.input(Path(__file__))
        for path in sorted((WORKTREE / "firmware/capture_i2s").rglob("*")):
            if path.is_file() and path.name in {"capture.c", "CMakeLists.txt", "sdkconfig.defaults", "Kconfig.projbuild"}:
                run.input(path)
        probe(run)
        check(run, baseline(run))
    except Exception as error:
        run.finish("FAIL", f"{type(error).__name__}: {error}")
        raise
    run.finish("PASS", "Các assertion của pipeline Python đã đạt. Xem metrics.csv và child_runs.json.")
