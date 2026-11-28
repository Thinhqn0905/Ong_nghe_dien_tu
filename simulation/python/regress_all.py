"""Regression một lệnh cho DSP V1/V2, chỉ dùng tín hiệu tổng hợp ngắn."""

import argparse
import csv
import hashlib
import json
import math
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[2]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp import (amplitude_fft, bandpass_sos, filter_block,
                            initial_state, stft_spectrogram, welch_psd)
from dsp.stetho_dsp.pipeline import BANDS, FS_OUT, process_native, write_wav
from simulation.python.ana_dsp.model import hpf_db, transfer


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def dsp01():
    cfg = json.loads((ROOT / "configs/phase1.json").read_text(encoding="utf-8"))
    cutoff = cfg["dsp"]["mic_nominal_cutoff_hz"]
    check(cutoff == 60 and cfg["acquisition"]["sample_rate_hz"] == FS_OUT, "baseline DSP01 đổi")
    for hz, rounded in ((20, -10.000), (40, -5.119), (60, -3.010)):
        value = 20 * math.log10(hz / math.hypot(hz, cutoff))
        check(abs(value - rounded) < .001, f"DSP01 {hz} Hz")
    return "fc60: 20/40/60 Hz đạt checkpoint dB"


def dsp04_05():
    rng = np.random.default_rng(20261129)
    x = rng.standard_normal(4097) * .1
    for mode, band in BANDS.items():
        sos = bandpass_sos(mode, FS_OUT, BANDS)
        _, h = signal.sosfreqz(sos, worN=band, fs=FS_OUT)
        check(np.max(np.abs(20 * np.log10(abs(h)) + 3.01029995664)) < .001,
              f"DSP04 cutoff {mode}")
        state = initial_state(sos)
        blocks = []
        for i in range(0, len(x), 257):
            y, state = filter_block(sos, x[i:i + 257], state)
            blocks.append(y)
        check(np.max(abs(np.concatenate(blocks) - signal.sosfilt(sos, x))) < 1e-12,
              f"DSP04 block {mode}")
    fs = FS_OUT
    t = np.arange(fs) / fs
    tone = .6 * np.sin(2 * np.pi * 100 * t)
    f, amp = amplitude_fft(tone, fs)
    check(f[np.argmax(amp)] == 100 and abs(max(amp) - .6) < 1e-10, "DSP05 FFT")
    fp, psd = welch_psd(tone, fs, nperseg=1024)
    check(fp[np.argmax(psd)] in (93.75, 109.375), "DSP05 PSD")
    ft, tt, z = stft_spectrogram(tone, fs)
    check(len(ft) > 0 and len(tt) > 0 and np.all(np.isfinite(z)), "DSP05 STFT")
    return "2 cutoff, block 257, FFT/PSD/STFT đạt"


def ana_dsp02():
    for fc, expected in ((20, -3.01029995664), (60, -10.0)):
        actual = float(hpf_db(20, fc))
        independent = 20 * math.log10(20 / math.hypot(20, fc))
        check(abs(actual - expected) < 1e-8 and abs(actual - independent) < 1e-10,
              f"ANA_DSP02 fc{fc}@20")
    return "fc20@20=-3.0103 dB; fc60@20=-10.0000 dB"


def ab_dsp04(run):
    t = np.arange(48000) / 48000
    tone = (.16 * np.sin(2 * np.pi * 100 * t)).astype(np.float64)
    rows = []
    for mode in BANDS:
        mono, output = process_native(tone, 48000, mode, full_scale=1)
        path = run / f"smoke_{mode}.wav"
        write_wav(path, output)
        fs, pcm = wavfile.read(path)
        check(fs == FS_OUT and len(pcm) == len(mono) == FS_OUT and pcm.dtype == np.int16,
              f"AB_DSP04 WAV {mode}")
        check(np.max(abs(output)) <= 1, f"AB_DSP04 clipping {mode}")
        rows.append(f"{mode}: {len(pcm)} mẫu, clip=0")
    return "; ".join(rows)


def afe_hook(path):
    """Nhận tham số C sau review; thiếu bất kỳ trường nào thì BLOCKED."""
    cfg = json.loads(path.read_text(encoding="utf-8"))
    keys = ("gain_v_per_v", "coupling_poles_hz", "noise_psd_fs2_per_hz")
    check(all(k in cfg for k in keys), "AFE JSON thiếu gain/coupling/noise PSD")
    gain = cfg["gain_v_per_v"]
    poles = cfg["coupling_poles_hz"]
    noise = cfg["noise_psd_fs2_per_hz"]
    check(np.isfinite(gain) and gain > 0 and isinstance(poles, list)
          and all(np.isfinite(v) and v >= 0 for v in poles)
          and np.isfinite(noise) and noise >= 0, "AFE JSON có giá trị không hợp lệ")
    response = transfer(np.array([20., 100.]), 20., poles, gain=gain)
    check(np.all(np.isfinite(response)), "ANA_DSP03 transfer không hữu hạn")
    return "nạp tham số C; gain/cực/PSD hợp lệ, chưa xác nhận phần cứng"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default_afe = ROOT / "simulation/python/ana_dsp/afe_profile.json"
    parser.add_argument("--afe-json", type=Path, default=default_afe if default_afe.is_file() else None,
                        help="JSON tham số AFE đã được C review (mặc định: ana_dsp/afe_profile.json nếu có)")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc)
    base = MAIN / "runs"
    base.mkdir(parents=True, exist_ok=True)
    run = base / f"{stamp:%Y%m%dT%H%M%SZ}_DSP_REGRESSION_smoke"
    index = 2
    while run.exists():
        run = base / f"{stamp:%Y%m%dT%H%M%SZ}_DSP_REGRESSION_smoke{index}"
        index += 1
    run.mkdir()
    results = []
    def execute(name, fn):
        try:
            detail = fn()
            results.append((name, "PASS", detail))
        except Exception as exc:
            results.append((name, "FAIL", f"{type(exc).__name__}: {exc}"))
    execute("DSP01", dsp01)
    execute("DSP04/05", dsp04_05)
    execute("ANA_DSP02", ana_dsp02)
    execute("AB_DSP04", lambda: ab_dsp04(run))
    if args.afe_json:
        execute("ANA_DSP03_AFE", lambda: afe_hook(args.afe_json))
    else:
        results.append(("ANA_DSP03_AFE", "BLOCKED", "Chưa có JSON gain/coupling/noise PSD đã review từ C"))
    try:
        import pytest
        code = pytest.main(["-q", str(ROOT / "simulation/python/tests_dsp"),
                            "--basetemp", str(run / "pytest_tmp")])
        results.append(("DSP_CONTRACT", "PASS" if code == 0 else "FAIL", f"pytest exit={int(code)}"))
    except ImportError:
        results.append(("DSP_CONTRACT", "FAIL", "pytest chưa cài; cần cài theo requirements"))
    with (run / "results.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("id", "status", "detail"))
        writer.writerows(results)
    (run / "run.log").write_text("\n".join(f"{name}: {status}: {detail}" for name, status, detail in results) + "\n", encoding="utf-8")
    inputs = [ROOT / p for p in ("configs/phase1.json", "dsp/stetho_dsp/filters.py",
              "dsp/stetho_dsp/spectra.py", "dsp/stetho_dsp/pipeline.py",
              "simulation/python/ana_dsp/model.py", "simulation/python/tests_dsp/test_contract.py",
              "simulation/python/regress_all.py")]
    if args.afe_json:
        inputs.append(args.afe_json)
    manifest = {
        "run_id": run.name, "test_id": "DSP_REGRESSION", "evidence_level": "SYNTHETIC_TEST",
        "started_utc": stamp.isoformat(), "command": " ".join(sys.argv),
        "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "tool": {"python": platform.python_version(), "numpy": np.__version__,
                 "scipy": scipy.__version__},
        "inputs": [{"path": str(p.resolve()), "sha256": digest(p)} for p in inputs],
        "parameters": {"seed": 20261129, "canonical_fs_hz": FS_OUT,
                       "afe_json": str(args.afe_json) if args.afe_json else None},
        "assumptions": ["Tone/white noise tổng hợp; chỉ smoke, không replay toàn bộ."],
        "outputs": [{"path": p.name, "sha256": digest(p)} for p in run.iterdir() if p.is_file()],
        "outcome": ("FAIL" if any(row[1] == "FAIL" for row in results) else
                    "CONDITIONAL" if any(row[1] == "BLOCKED" for row in results) else "PASS"),
        "limitations": ["ANA_DSP03 chờ tham số AFE/ADC đã review từ C.",
                        "Không thay thế bench/phantom; DSP01 không chạy MATLAB trong smoke."],
    }
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, status, detail in results:
        print(f"{name:16} {status:7} {detail}")
    print(run)
    return 1 if manifest["outcome"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
