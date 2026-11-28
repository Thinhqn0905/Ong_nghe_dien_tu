"""Kiểm chứng độc lập artifact DSP03/06/07 và khảo sát thêm năm PCG."""

import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp.filters import bandpass_sos

OLD = {
    "DSP03": MAIN / "runs/20261128T122911Z_DSP03_default",
    "DSP06": MAIN / "runs/20261128T122709Z_DSP06_noise_snr",
    "DSP07": MAIN / "runs/20261128T122722Z_DSP07_ab_pcm16",
}
SAMPLES = MAIN / "references/samples/physionet_2016"
FS = 16000
BANDS = {"heart": (20, 500), "lung": (50, 2000)}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, data):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=data[0])
        writer.writeheader()
        writer.writerows(data)


def band_power(x, fs, low, high, include_high=False):
    # periodogram boxcar không detrend: Parseval một phía trên cùng thời lượng.
    hz, psd = signal.periodogram(x, fs, window="boxcar", detrend=False,
                                 scaling="spectrum", return_onesided=True)
    mask = (hz >= low) & ((hz <= high) if include_high else (hz < high))
    return float(psd[mask].sum())


def verify_hashes():
    count = 0
    for run in OLD.values():
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        for item in manifest["outputs"]:
            path = run / item["path"]
            assert path.is_file() and digest(path) == item["sha256"], path
            count += 1
        for item in manifest["inputs"]:
            path = Path(item["path"])
            if path.is_file():
                assert digest(path) == item["sha256"], path
    return count


def verify_snr():
    run = OLD["DSP06"]
    metrics = {(r["metric"], r["case"]): r for r in rows(run / "metrics.csv")}
    components = np.load(run / "components.npz")
    max_delta = 0.0
    checked = 0
    for src in ("tone", "pcg"):
        clean = components[f"{src}_signal"]
        for case in ("white_002", "white_006", "white_012", "rumble_hum", "rub_burst", "clipping"):
            linear = clean + components[f"{src}_{case}_noise"]
            mixed = np.clip(linear, -0.25, 0.25) if case == "clipping" else linear
            error = mixed - clean
            for mode, (low, high) in BANDS.items():
                sos = bandpass_sos(mode, FS, BANDS)
                filtered_clean = signal.sosfilt(sos, clean)
                filtered_error = signal.sosfilt(sos, mixed) - filtered_clean
                trim = FS // 4
                for metric, sig, err in (("snr_before", clean, error),
                                         ("snr_after", filtered_clean, filtered_error)):
                    expected = 10 * np.log10(band_power(sig[trim:], FS, low, high, True) /
                                              band_power(err[trim:], FS, low, high, True))
                    actual = float(metrics[(metric, f"{src}/{case}/{mode}")]["value"])
                    max_delta = max(max_delta, abs(actual - expected))
                    checked += 1
    assert max_delta < 1e-7, max_delta
    return checked, max_delta


def verify_pcm():
    run = OLD["DSP07"]
    count = 0
    max_lsb = 0
    for src in ("tone", "pcg"):
        native_fs, pcm = wavfile.read(SAMPLES / "a0001.wav") if src == "pcg" else (None, None)
        if src == "pcg":
            raw = signal.resample_poly(pcm.astype(np.float64) / 32768, FS // native_fs, 1)
        else:
            t = np.arange(2 * FS) / FS
            raw = 0.16 * np.sin(2 * np.pi * 100 * t) + 0.08 * np.sin(2 * np.pi * 280 * t)
        waveforms = {"raw": raw, "dc": raw - raw.mean()}
        for mode in BANDS:
            waveforms[mode] = signal.sosfilt(bandpass_sos(mode, FS, BANDS), raw)
        for branch, x in waveforms.items():
            filename = f"{src}_{branch}_16k"
            rate, actual = wavfile.read(run / f"{filename}.wav")
            expected = np.rint(np.clip(x, -1, 1) * 32767).astype(np.int16)
            assert rate == FS and actual.dtype == np.int16 and len(actual) == len(expected)
            max_lsb = max(max_lsb, int(np.max(np.abs(actual.astype(np.int32)-expected.astype(np.int32)))))
            metadata = json.loads((run / f"{filename}.json").read_text(encoding="utf-8"))
            assert metadata["pre_quantization_clip_count"] == int(np.count_nonzero(np.abs(x) > 1))
            count += 1
        for mode in BANDS:
            x = signal.resample_poly(waveforms[mode], 1, 2)
            rate, actual = wavfile.read(run / f"{src}_{mode}_8k.wav")
            expected = np.rint(np.clip(x, -1, 1) * 32767).astype(np.int16)
            assert rate == 8000 and actual.dtype == np.int16 and len(actual) == len(expected)
            max_lsb = max(max_lsb, int(np.max(np.abs(actual.astype(np.int32)-expected.astype(np.int32)))))
            count += 1
    assert max_lsb == 0, max_lsb
    # Dịch tương quan chỉ là đo hình dạng; thử quy ước dấu bằng tín hiệu tự tạo.
    impulse = np.zeros(1000)
    impulse[100] = 1
    delayed = np.roll(impulse, 7)
    lag = signal.correlation_lags(len(delayed), len(impulse), mode="full")
    assert lag[np.argmax(signal.correlate(delayed, impulse, mode="full"))] == 7
    return count, max_lsb


def verify_group_delay():
    metrics = {(r["metric"], r["case"]): float(r["value"])
               for r in rows(OLD["DSP07"] / "metrics.csv") if r["value"]}
    errors = []
    for mode, pivot in (("heart", 100), ("lung", 500)):
        b, a = signal.sos2tf(bandpass_sos(mode, FS, BANDS))
        _, samples = signal.group_delay((b, a), w=[pivot], fs=FS)
        expected_ms = samples[0] / FS * 1000
        for src in ("tone", "pcg"):
            actual = metrics[(f"group_delay_at_{pivot}hz", f"{src}/{mode}")]
            errors.append(abs(actual - expected_ms))
    assert max(errors) < 1e-6
    return max(errors)


def multi_pcg():
    fir = signal.firwin(641, 900, window=("kaiser", 8.6), fs=FS)
    b, a = signal.bilinear(*signal.butter(1, 2 * np.pi * 60,
                                         btype="highpass", analog=True), fs=FS)
    result = []
    for i in range(1, 6):
        path = SAMPLES / f"a{i:04d}.wav"
        fs, pcm = wavfile.read(path)
        assert fs == 2000 and pcm.ndim == 1 and pcm.dtype == np.int16
        x = signal.resample_poly(pcm.astype(np.float64) / 32768, 8, 1,
                                 window=fir, padtype="constant")
        y = signal.lfilter(b, a, x)
        before = band_power(x, FS, 20, 60)
        after = band_power(y, FS, 20, 60)
        total = band_power(x, FS, 0, 1000)
        result.append({"record": path.name, "source_sha256": digest(path), "native_fs_hz": fs,
                       "frames": len(pcm), "before_20_60_FS2": before,
                       "after_20_60_FS2": after, "before_0_1000_FS2": total,
                       "loss_of_band_pct": 100 * (before-after)/before,
                       "loss_of_total_pct": 100 * (before-after)/total,
                       "rms_ratio_after_before": np.sqrt(after/before)})
    old = rows(OLD["DSP03"] / "heart_energy_loss.csv")
    assert abs(result[0]["loss_of_band_pct"]-float(old[1]["loss_pct_of_before_20_60"])) < 0.001
    return result


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = MAIN / "runs" / f"{stamp}_DSP_VERIFY_wave3"
    run.mkdir(exist_ok=False)
    hash_count = verify_hashes()
    snr_count, snr_delta = verify_snr()
    pcm_count, pcm_lsb = verify_pcm()
    delay_delta = verify_group_delay()
    pcg = multi_pcg()
    write_csv(run / "heart_samples.csv", pcg)
    summary = [
        {"metric":"prior_artifact_hashes", "case":"DSP03/06/07", "value":hash_count, "unit":"file", "limit":"all match", "status":"PASS", "source_file":"prior manifests"},
        {"metric":"snr_max_abs_delta", "case":f"{snr_count} metrics", "value":snr_delta, "unit":"dB", "limit":"<1e-7", "status":"PASS", "source_file":"DSP06 metrics.csv/components.npz"},
        {"metric":"pcm16_max_difference", "case":f"{pcm_count} WAV", "value":pcm_lsb, "unit":"LSB", "limit":"0", "status":"PASS", "source_file":"DSP07 WAV/JSON"},
        {"metric":"group_delay_max_abs_delta", "case":"100/500 Hz", "value":delay_delta, "unit":"ms", "limit":"<1e-6", "status":"PASS", "source_file":"DSP07 metrics.csv"},
        {"metric":"pcg_loss_range", "case":"5 PhysioNet WAV, fc60", "value":f"{min(r['loss_of_band_pct'] for r in pcg):.6f}..{max(r['loss_of_band_pct'] for r in pcg):.6f}", "unit":"% of 20-60 Hz power", "limit":"descriptive", "status":"REPORTED", "source_file":"heart_samples.csv"},
    ]
    write_csv(run / "metrics.csv", summary)
    (run / "run.log").write_text(f"python simulation/python/dsp_verify/audit.py\nPython {platform.python_version()} NumPy {np.__version__} SciPy {scipy.__version__}\n", encoding="utf-8")
    inputs = [Path(__file__), ROOT / "dsp/stetho_dsp/filters.py",
              *[SAMPLES / f"a{i:04d}.wav" for i in range(1, 6)],
              *[OLD[k] / "manifest.json" for k in OLD]]
    manifest = {"run_id":run.name, "test_id":"DSP_VERIFY", "evidence_level":"MODEL_SIM",
                "started_utc":datetime.now(timezone.utc).isoformat(),
                "command":"python simulation/python/dsp_verify/audit.py",
                "tool":{"python":platform.python_version(), "numpy":np.__version__, "scipy":scipy.__version__},
                "inputs":[{"path":str(p), "sha256":digest(p)} for p in inputs],
                "parameters":{"fs_hz":FS,"fc_hz":60,"fir_taps":641,"fir_cutoff_hz":900,"fir_kaiser_beta":8.6,
                              "band_hz":[20,60],"total_band_hz":[0,1000]},
                "outputs":[{"path":p.name,"sha256":digest(p)} for p in run.iterdir() if p.is_file()],
                "outcome":"PASS checks; descriptive PCG results",
                "limitations":["Cùng tập training-a; không đại diện toàn bộ dataset.",
                               "PCG đã qua chuỗi thu khác, không phải INMP441 hoặc phantom.",
                               "SNR DSP06 có reference sạch mô phỏng; không dùng làm SNR bench."]}
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(run)
    for r in summary:
        print(r["metric"], r["value"], r["unit"])


if __name__ == "__main__":
    main()
