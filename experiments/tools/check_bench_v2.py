"""Fixture và tiêu chí đối chứng SYNTHETIC_TEST cho bench Wave 3."""

import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import wave
import zlib

import numpy as np
from scipy.io import wavfile

from bench import (
    LIMITATIONS, MAIN_REPO, METADATA_FIELDS, Run, capture, inspect, sha256, write_json, write_raw_wav,
    write_wav,
)
from bench_v2 import POINTS
from bench_wire import HEADER_V2, HEADER_V3, HEADER_V4

FS = 16000
N = 8192
SCALE = 8388608


def tone(frequency, peak=1, n=N):
    return peak * np.sin(2 * np.pi * frequency * np.arange(n) / FS)


def packet(sequence, samples, analog, channel, fs, gain, calibration, bypass):
    adc = b"PCM1808" if analog else b"INMP441"
    # Fixture VINR dùng wire lịch sử để kiểm bench vẫn từ chối sai kênh.
    version, layout, extension = (3, HEADER_V3, (56064,)) if analog and channel == 0 else (2, HEADER_V2, ())
    if bypass:
        version, layout, extension = 4, HEADER_V4, (56064, 1, sequence % 2)
    header = layout.pack(f"I2S{version}".encode(), version, layout.size, sequence, 256, fs,
                         2 if analog else 1, 1, channel, 1, adc, gain, calibration,
                         0, 0, 0, 0, *extension, 0)
    payload = ((samples.astype(np.uint32) << 8) | 0xA5).astype("<u4").tobytes()
    checksum = zlib.crc32(payload, zlib.crc32(header[:-4]))
    return header[:-4] + checksum.to_bytes(4, "little") + payload


class Fixtures:
    def __init__(self, root):
        self.root = root
        self.index = 0
        self.results = {}
        self.refs = root.path / "reference-synthetic.json"
        write_json(self.refs, {"evidence_level": "SYNTHETIC_TEST", "source": "công thức trong script"})

    def record(self, test, samples, state, analog=True, fault=None, gain=None, calibration=0):
        self.index += 1
        case = f"w3_fixture_{self.root.args.case}_{self.index:03}"
        stem = f"20000101_{test}_synthetic_run{self.index:02}"
        wire = self.root.path / f"{stem}.wire"
        setup = self.root.path / f"{stem}_setup.json"
        backend = "analog" if analog else "digital"
        write_json(setup, {
            **dict.fromkeys(METADATA_FIELDS, "synthetic"),
            "geometry_id": "synthetic_geometry", "source_state": state,
            "sensor_id": backend, "adapter_id": backend, "fixture_id": "synthetic_fixture",
        })
        counts = np.clip(np.rint(samples * SCALE), -SCALE, SCALE - 1)
        bypass = self.root.args.ft2r
        with wire.open("wb") as file:
            for seq, block in enumerate(counts.reshape(-1, 256)):
                if fault == "drop" and seq == 1:
                    continue
                fs = 48000 if fault == "wrong_fs" and seq == 1 else FS
                gain_mdb = gain if gain is not None else (-100001 if analog else 0)
                file.write(packet(seq, block, analog, int(fault == "right_channel"), fs,
                                  gain_mdb, calibration, bypass))
        args = argparse.Namespace(repo_root=self.root.args.repo_root, test_id=test, case=case,
                                  action="capture", stem=stem, samples=len(counts), timeout_s=40,
                                  wire_file=wire, port=None, setup=setup)
        cap = Run(args)
        outcome, detail = capture(args, cap, None)
        cap.finish(outcome, detail)
        metadata = cap.path / f"{stem}.json"
        info = cap.json_input(metadata)
        assert info["evidence_level"] == "SYNTHETIC_TEST"
        assert info["vbat_bypass"] == int(bypass)
        assert info["vbat_mv"] == (1 if bypass else None)
        assert info["settling_discarded_samples"] == (56064 if analog and fault != "right_channel" else None)
        if fault in ("drop", "wrong_fs"):
            assert outcome == "FAIL" and info["dropped_frames"] == 1
            assert info["invalid_headers"] == int(fault == "wrong_fs")
            return {"metadata": str(metadata)}
        assert outcome == "PASS", detail
        args = argparse.Namespace(repo_root=self.root.args.repo_root, test_id=test, case=case,
                                  action="inspect", metadata=metadata, packing_shift=8,
                                  packing_proof=None)
        ins = Run(args)
        outcome, detail = inspect(args, ins, None)
        ins.finish(outcome, detail)
        assert outcome == ("FAIL" if fault == "clipping" else "PASS"), detail
        return {"metadata": str(ins.path / f"{stem}.json")}

    def packing(self, test, row):
        metadata = Path(row["metadata"])
        info = self.root.json_input(metadata)
        raw = Path(info["raw_file"])
        words = np.fromfile(raw, dtype="<u4")
        trace = self.root.path / f"{raw.stem}_trace_synthetic.txt"
        trace.write_text("Đối chứng proof từ dữ liệu tổng hợp.\n", encoding="utf-8")
        expected = [int(round(SCALE * sample)) for sample in tone(1000, 0.1, 256)[[4, 12]]]
        proof = trace.with_suffix(".json")
        write_json(proof, {"firmware_commit": info["firmware_commit"], "capture_run_id": info["run_id"],
                           "raw_sha256": info["raw_sha256"], "trace_file": trace.name,
                           "trace_sha256": sha256(trace), "pairs": [
                               {"raw_byte_offset": index * 4, "sequence": info["first_sequence"],
                                "dma_word_hex": f"{words[index]:08x}", "la_signed24": value}
                               for index, value in zip((4, 12), expected)
                           ]})
        for shift, status in ((8, "PASS"), (7, "BLOCKED")):
            command = [sys.executable, str(Path(__file__).with_name("bench.py")),
                       "--repo-root", str(self.root.args.repo_root), "inspect", "--test-id", test,
                       "--case", f"w3_{self.root.args.case}_{info['adc_mpn']}_shift{shift}",
                       "--metadata", str(metadata), "--packing-shift", str(shift),
                       "--packing-proof", str(proof)]
            result = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
            assert result.returncode == (0 if shift == 8 else 2), result.stdout + result.stderr
            run = Path(result.stdout.splitlines()[0])
            manifest = self.root.json_input(run / "manifest.json")
            assert manifest["outcome"] == status and manifest["evidence_level"] == "SYNTHETIC_TEST"
            self.results[f"{info['adc_mpn']}_shift{shift}"] = {
                "manifest": str(run / "manifest.json"), "outcome": status,
                "detail": manifest["detail"], "metrics": {},
            }

    def analyze(self, test, case, plan, expected, dither_seed=None):
        path = self.root.path / f"{case}.json"
        write_json(path, {"analog_channel": "left", **plan})
        command = [sys.executable, str(Path(__file__).with_name("bench_v2.py")),
                   "--repo-root", str(self.root.args.repo_root), "--test-id", test,
                   "--case", f"w3_{self.root.args.case}_{case}", "--plan", str(path)]
        if dither_seed is not None:
            command.extend(("--pcm16-dither-seed", str(dither_seed)))
        result = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
        assert result.returncode == {"PASS": 0, "CONDITIONAL": 0, "FAIL": 1, "BLOCKED": 2}[expected], (
            result.stdout + result.stderr
        )
        run_dir = Path(result.stdout.splitlines()[0])
        manifest = self.root.json_input(run_dir / "manifest.json")
        assert manifest["outcome"] == expected, manifest["detail"]
        with (run_dir / "metrics.csv").open(encoding="utf-8", newline="") as stream:
            metrics = {(row["metric"], row["case"]): row for row in csv.DictReader(stream)}
        self.results[case] = {
            "manifest": str(run_dir / "manifest.json"), "outcome": expected,
            "metrics": {f"{metric}/{label}": (row["value"], row["status"])
                        for (metric, label), row in metrics.items()},
            "detail": manifest["detail"].split(" tại ")[0],
        }
        return run_dir, metrics


def close(metrics, metric, case, expected, tolerance=0.0001):
    observed = float(metrics[metric, case]["value"])
    assert math.isclose(observed, expected, abs_tol=tolerance, rel_tol=0), (metric, observed, expected)


def adc_afe(fx):
    test = "A-B01"
    noise = [{**fx.record(test, tone(125, 0.001), state), "source_state": state}
             for state in ("SHORT", "TERMINATED")]
    rows = [{**fx.record(test, tone(f, v / 1.5) + tone(2 * f, v / 150), "TONE"),
             "frequency_hz": f, "source_vrms": v / math.sqrt(2), "reference_file": str(fx.refs)}
            for f, v in ((1000, 0.15), (1000, 0.30), (1000, 0.60), (100, 0.15))]
    _, m = fx.analyze(test, "adc", {"noise": noise, "tones": rows, "full_scale_frequency_hz": 1000,
                                    "max_linearity_error_db": 0.05}, "PASS")
    close(m, "adc_full_scale_estimate_pp", "full_scale", 3)
    close(m, "noise_floor", "SHORT", 20 * math.log10(0.001 / math.sqrt(2)), 0.001)
    close(m, "thd_plus_n", "tone_03", -40, 0.002)
    test = "A-B02"
    noise = {**fx.record(test, tone(125, 0.001), "TERMINATED"), "source_state": "TERMINATED"}
    rows = [{**fx.record(test, tone(f, 0.02 if f < 100 else 0.04), "TONE"), "frequency_hz": f,
             "source_vrms": 0.3 / math.sqrt(2), "attenuator_ratio": 0.01,
             "attenuator_calibration_file": str(fx.refs), "reference_file": str(fx.refs)}
            for f in POINTS]
    _, m = fx.analyze(test, "afe", {"noise": [noise], "tones": rows, "adc_fs_peak_v": 1.5,
                                    "adc_calibration_file": str(fx.refs)}, "PASS")
    close(m, "afe_gain", "100Hz", 20 * math.log10(20))
    close(m, "afe_relative_100hz", "20Hz", 20 * math.log10(0.5))
    close(m, "afe_input_referred_noise", "TERMINATED_100Hz", 75 / math.sqrt(2), 0.005)


def mic_faults(fx):
    test = "A-B03"
    rows = [{**fx.record(test, tone(f, 10**(-26 / 20), 480000 if f == 1000 else N) + 0.01, "TONE"),
             "frequency_hz": f} for f in (20, 30, 40, 60, 1000)]
    run, m = fx.analyze(test, "mic", {"tones": rows, "max_abs_dc_fs": 0.05}, "PASS")
    close(m, "dc_offset", "1000Hz", 0.01, 1e-7)
    close(m, "tone_peak_dbfs", "1000Hz", -26)
    close(m, "tone_rms_dbfs", "1000Hz", -26 - 10 * math.log10(2))
    assert m["tone_peak_dbfs", "1000Hz"]["unit"] == "dBFS peak (sine)"
    assert m["tone_rms_dbfs", "1000Hz"]["unit"] == "dBFS rms"
    with wave.open(str(run / "mic_1000hz_30s.wav"), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (
            1, 2, 16000, 480000,
        )
        assert int.from_bytes(wav.readframes(1), "little", signed=True) == 328
    fs, decoded = wavfile.read(run / "mic_1000hz_30s_raw.wav")
    expected = np.rint((tone(1000, 10**(-26 / 20), 480000) + 0.01) * SCALE).astype(np.int32)
    assert fs == FS
    np.testing.assert_array_equal(decoded >> 8, expected)
    dither, dm = fx.analyze(test, "mic_dither", {"tones": rows, "max_abs_dc_fs": 0.05}, "PASS",
                            dither_seed=31)
    assert dm == m
    assert sha256(dither / "mic_1000hz_30s_raw.wav") == sha256(run / "mic_1000hz_30s_raw.wav")
    sidecar = fx.root.json_input(dither / "mic_1000hz_30s_wav.json")
    assert sidecar["files"]["listening"]["dither"] == "TPDF"
    assert sidecar["files"]["listening"]["dither_seed"] == 31
    _, listening = wavfile.read(run / "mic_1000hz_30s.wav")
    _, dithered = wavfile.read(dither / "mic_1000hz_30s.wav")
    difference = np.abs(dithered.astype(np.int32) - listening)
    assert difference.max() == 1
    for fault, samples, token in (
        ("clipping", tone(20, 1.2), "Clipping"),
        ("dc_offset", tone(20, 0.1) + 0.2, "DC offset"),
        ("drop", tone(20, 0.1), "transport"),
        ("wrong_fs", tone(20, 0.1), "transport"),
        ("wrong_channel", tone(20, 0.1), "kênh"),
    ):
        wire_fault = "right_channel" if fault == "wrong_channel" else fault
        row = {**fx.record(test, samples, "TONE", fault=wire_fault), "frequency_hz": 20}
        fx.analyze(test, fault, {"tones": [row, *rows[1:]], "max_abs_dc_fs": 0.05}, "FAIL")
        assert token in fx.results[fault]["detail"]
    fx.analyze(test, "missing_lf", {"tones": rows[1:], "max_abs_dc_fs": 0.05}, "BLOCKED")


def wav_boundaries(fx):
    counts = np.array([-SCALE, -257, -129, -128, -1, 0, 1, 128, 129, 255, 257, SCALE - 1])
    raw = fx.root.path / "signed-boundaries-24.wav"
    listening = fx.root.path / "signed-boundaries-16.wav"
    raw_info = write_raw_wav(raw, counts, 8)
    audio_info = write_wav(listening, counts)
    assert raw_info["full_scale_counts"] == SCALE and raw_info["packing_shift"] == 8
    assert audio_info["dither"] == "none" and audio_info["purpose"] == "listening"
    with wave.open(str(raw), "rb") as wav:
        assert wav.getsampwidth() == 3
        assert wav.readframes(len(counts)) == b"".join(
            int(count).to_bytes(3, "little", signed=True) for count in counts
        )
    _, pcm = wavfile.read(listening)
    np.testing.assert_array_equal(pcm, [-32768, -1, -1, 0, 0, 0, 0, 0, 1, 1, 1, 32767])


def compare(fx):
    g2, g3 = [], []
    noise = tone(39.0625, 0.002) + tone(875, 0.002)
    for index in range(3):
        sweep, playback = {"id": f"r{index + 1}"}, {"id": f"r{index + 1}"}
        for label, analog in (("analog", True), ("digital", False)):
            ratio = (0.65 + index * 0.035) if analog else 0.35
            sweep[label] = [
                {**fx.record("G2", tone(f, 0.1 * ratio if f < 100 else 0.1), "TONE", analog,
                             gain=26021 if analog else 0, calibration=17 if analog else 0),
                 "frequency_hz": f, "reference_rms": 1, "reference_file": str(fx.refs)}
                for f in POINTS
            ]
            samples = noise + tone(31.25, 0.04 if analog else 0.02) + tone(1250, 0.02)
            playback[label] = {
                state: fx.record("G3", signal, state.upper(), analog)
                for state, signal in (("on", samples), ("off", noise),
                                      ("handling", tone(39.0625, 0.004)))
            }
        g2.append(sweep)
        g3.append(playback)
    uncertainty = {"uncertainty_file": str(fx.refs)}
    profile = fx.root.path / "analog-calibration-synthetic.json"
    write_json(profile, {"evidence_level": "SYNTHETIC_TEST", "gain_mdb": 26021,
                         "calibration_id": 17, "adc_fs_peak_v": 1.5})
    plan = {**uncertainty, "repeats": g2, "reference_unit": "Pa_rms", "analog_calibration_file": str(profile),
            "systematic_delta_u95_db": {"relative": 0.4, "absolute": 0.4}}
    run, m = fx.analyze("G2", "g2", plan, "CONDITIONAL")
    result = json.loads((run / "comparison.json").read_text(encoding="utf-8"))
    assert result["20_60Hz"] == "analog_higher" and result["500Hz"] == "inconclusive"
    assert result["comparison_scope"] == "absolute_and_relative"
    expected = 20 * np.log10(np.array([0.65, 0.685, 0.72]) / 0.35)
    close(m, "relative_delta", "20_60Hz", expected.mean())
    close(m, "relative_delta_u95", "20_60Hz",
          math.hypot(4.3026527297 * expected.std(ddof=1) / math.sqrt(3), 0.4))
    close(m, "absolute_delta", "100Hz", 0.0)
    for case, gain, calibration, blocker in (
        ("missing_gain", None, 17, "gain_mdb"),
        ("missing_calibration_id", 26021, 0, "calibration_id"),
        ("missing_profile", 26021, 17, "analog_calibration_file"),
        ("wrong_profile", 26021, 17, "calibration_id"),
    ):
        no_abs = {**plan, "systematic_delta_u95_db": {"relative": 0.4}}
        if case == "missing_profile":
            del no_abs["analog_calibration_file"]
        elif case == "wrong_profile":
            wrong = fx.root.path / "wrong-calibration.json"
            write_json(wrong, {**fx.root.json_input(profile), "calibration_id": 18})
            no_abs["analog_calibration_file"] = str(wrong)
        else:
            first = g2[0]
            row = {**first["analog"][0],
                   **fx.record("G2", tone(20, 0.065), "TONE", gain=gain, calibration=calibration)}
            no_abs["repeats"] = [{**first, "analog": [row, *first["analog"][1:]]}, *g2[1:]]
        relative, metrics = fx.analyze("G2", case, no_abs, "CONDITIONAL")
        result = fx.root.json_input(relative / "comparison.json")
        assert result["comparison_scope"] == "relative_only" and blocker in result["scope_reason"]
        assert not any(key.startswith("absolute_") for key in result)
        assert not any(metric.startswith("absolute_") for metric, _ in metrics)
        close(metrics, "relative_delta", "20_60Hz", expected.mean())
    fx.analyze("G2", "two_repeats", {**plan, "repeats": g2[:2]}, "BLOCKED")
    run, m = fx.analyze("G3", "g3", {**uncertainty, "repeats": g3, "include_handling": True,
                                    "systematic_delta_u95_db": {"heart_snr": 0.4, "lung_snr": 0.4}},
                        "CONDITIONAL")
    result = json.loads((run / "comparison.json").read_text(encoding="utf-8"))
    assert result["comparison_scope"] == "relative_only"
    assert result["heart"] == "analog_higher" and result["lung"] == "inconclusive"
    assert not any(metric.startswith("absolute_") for metric, _ in m)
    close(m, "heart_snr_delta", "heart", 20 * math.log10(2), 0.001)
    close(m, "lung_band_energy_off", "r1_analog", 0.002**2 / 2 * N / FS, 1e-9)
    close(m, "heart_band_energy_handling", "r1_analog", 0.004**2 / 2 * N / FS, 1e-9)
    assert len(list(run.glob("*.wav"))) == 18
    with wave.open(str(run / "r1_analog_on_raw.wav"), "rb") as wav:
        assert (wav.getsampwidth(), wav.getnframes(), wav.getframerate()) == (3, N, FS)
    with wave.open(str(run / "r1_analog_on_lung.wav"), "rb") as wav:
        assert wav.getnframes() == N and wav.getframerate() == FS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    parser.add_argument("--case", required=True)
    parser.add_argument("--ft2r", action="store_true", help="Chạy A-B01/A-B02 qua stream I2S4.")
    args = parser.parse_args()
    if not args.case.isascii() or not args.case.isalnum() or len(args.case) > 24:
        parser.error("--case phải có 1–24 ký tự ASCII chữ/số.")
    args.test_id, args.action = "W3_SYNTH", "wave3_synthetic"
    LIMITATIONS[args.action] = ["Toàn bộ wire, mức kích, clock lỗi và dữ liệu tham chiếu là tổng hợp."]
    run = Run(args)
    run.evidence = "SYNTHETIC_TEST"
    run.extra_sources = ("bench_v2.py", "check_bench_v2.py")
    fixtures = Fixtures(run)
    print(run.path, flush=True)
    try:
        adc_afe(fixtures)
        if not args.ft2r:
            mic_faults(fixtures)
            wav_boundaries(fixtures)
            compare(fixtures)
            for analog in (False, True):
                row = fixtures.record("G2", tone(1000, 0.1), "TONE", analog)
                fixtures.packing("G2", row)
    except Exception as error:
        run.finish("FAIL", str(error))
        raise
    write_json(run.path / "checks.json", fixtures.results)
    detail = ("Đối chứng ADC/AFE qua I2S4 FT-2R." if args.ft2r
              else "Đối chứng ADC/AFE/mic/G2/G3, ca lỗi và dữ liệu thiếu.")
    run.finish("PASS", detail)
    print("PASS")


if __name__ == "__main__":
    main()
