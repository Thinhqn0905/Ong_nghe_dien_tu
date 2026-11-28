"""Replay DSP02 và khảo sát DSP03 theo cấu hình Phase 1."""

import argparse
import json
import shutil
import subprocess
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from scipy import fft, signal
from scipy.io import wavfile

matplotlib.use("Agg")
from matplotlib import pyplot as plt

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "simulation/python"))
sys.path.insert(0, str(REPO))
from dsp01 import dsp01
from dsp.stetho_dsp.spectra import stft_spectrogram, welch_psd
from simulation.python.dsp02_03 import kauh_input


MAIN = dsp01.MAIN_REPO
CONFIG = REPO / "configs/phase1.json"
HEART = MAIN / "references/samples/physionet_2016/a0001.wav"
PHYSIONET = "https://physionet.org/content/challenge-2016/1.0.0"
HEART_SHA = "54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0"
DSP01_COMMIT = "427243ff701138f10a58162e9e0e7e22fdf992fd"
TONE_HZ = (20, 30, 40, 60, 100, 250, 500, 1200)
LUNG_SEED = 20261128
FIR = {"numtaps": 641, "cutoff_hz": 900, "kaiser_beta": 8.6, "padtype": "constant"}
KAUH_FIR = {**FIR, "numtaps": 1601, "cutoff_hz": 1900}
KAUH_ROOT = MAIN / "references/samples/kauh_lung_v3"
SYNTH_REPLAY = MAIN / "runs/20261128T122857Z_DSP02_default"
SYNTH_ANALYSIS = MAIN / "runs/20261128T122911Z_DSP03_default"
LUNG_BANDS = ((20, 60), (50, 2000), (50, 1800))
RESPONSE_LIMIT_DB = 0.01
TONE_LIMIT_DB = 0.001
BLOCKED_LUNG = "Thiếu WAV ICBHI và metadata đi kèm. Lần tải ghi trong references/README.md gặp lỗi chứng chỉ."
KINDS = {
    "tone": "TONE · Tổng hợp",
    "heart_a0001": "PCG · PhysioNet a0001",
    "lung_synthetic": "SYNTHETIC · Âm phổi tổng hợp",
}


def file_entry(path, relative_to=None):
    name = path if relative_to is None else path.relative_to(relative_to)
    return {"path": name.as_posix(), "sha256": dsp01.sha256(path)}


def check(metrics, name, case, value, unit, limit, passed, source):
    metrics.append((name, case, value, unit, limit, "PASS" if passed else "FAIL", source))


def plot_save(fig, run, name):
    fig.savefig(run / f"{name}.png", dpi=300)
    fig.savefig(run / f"{name}.pdf")
    plt.close(fig)


def lung_signal(fs, band):
    time = np.arange(24 * fs) / fs
    white = np.random.Generator(np.random.PCG64(LUNG_SEED)).standard_normal(time.size)
    hz = fft.rfftfreq(time.size, 1 / fs)
    mask = (hz >= band[0]) & (hz <= band[1])
    pink = np.zeros(hz.size, dtype=complex)
    pink[mask] = fft.rfft(white)[mask] / np.sqrt(hz[mask])
    envelope = 0.55 - 0.45 * np.cos(2 * np.pi * time / 4)
    shaped = fft.rfft(fft.irfft(pink, n=time.size) * envelope)
    shaped[~mask] = 0
    samples = fft.irfft(shaped, n=time.size)
    return 0.5 * samples / np.max(np.abs(samples))


def load_heart(run, fs, metrics, inputs):
    inputs.append(file_entry(HEART))
    shutil.copyfile(HEART, run / "a0001_original.wav")
    source = run / "a0001_original.wav"
    source_hash = dsp01.sha256(source)
    src_fs, pcm = wavfile.read(source)
    check(metrics, "sha256_wav", "heart_a0001", source_hash, "", HEART_SHA,
          source_hash == HEART_SHA, source.name)
    check(metrics, "native_fs", "heart_a0001", src_fs, "Hz", "2000", src_fs == 2000, source.name)
    check(metrics, "native_frames", "heart_a0001", len(pcm), "frames", "71332",
          len(pcm) == 71332, source.name)
    check(metrics, "native_channels", "heart_a0001", 1 if pcm.ndim == 1 else pcm.shape[1], "channels",
          "1", pcm.ndim == 1, source.name)
    check(metrics, "native_encoding", "heart_a0001", pcm.dtype.name, "", "int16 PCM",
          pcm.dtype == np.int16, source.name)
    if any(row[5] == "FAIL" for row in metrics):
        raise ValueError("WAV không khớp metadata PhysioNet hoặc checksum công bố")

    taps = signal.firwin(FIR["numtaps"], FIR["cutoff_hz"], window=("kaiser", FIR["kaiser_beta"]), fs=fs)
    up = fs // src_fs
    if up * src_fs != fs:
        raise ValueError("Profile cần tỉ lệ nội suy nguyên từ WAV 2 kHz")
    samples = signal.resample_poly(pcm.astype(float) / 32768, up, 1, window=taps, padtype=FIR["padtype"])
    dsp01.write_csv(run / "resample_fir.csv", ("index", "coefficient"), enumerate(taps))
    hz = np.arange(fs // 2 + 1, dtype=float)
    _, h = signal.freqz(taps, worN=hz, fs=fs)
    db = 20 * np.log10(np.maximum(abs(h), np.finfo(float).tiny))
    pass_error = float(np.max(abs(db[hz <= 500])))
    stop_peak = float(np.max(db[hz >= 1000]))
    check(metrics, "fir_max_abs_passband_error", "heart_a0001", pass_error, "dB",
          "<= 0.05 at 0–500 Hz", pass_error <= 0.05, "resample_fir.csv")
    check(metrics, "fir_max_image_band_gain", "heart_a0001", stop_peak, "dB",
          "<= -70 at 1000–8000 Hz", stop_peak <= -70, "resample_fir.csv")
    check(metrics, "replay_frames", "heart_a0001", samples.size, "frames", str(len(pcm) * up),
          samples.size == len(pcm) * up, "heart_a0001_before.wav")
    metadata = {
        "dataset": "PhysioNet/CinC Challenge 2016 v1.0.0, training-a, MITHSDB",
        "license": "Open Data Commons Attribution License v1.0",
        "record_header": f"{PHYSIONET}/training-a/a0001.hea",
        "publisher_checksum": f"{PHYSIONET}/training-a/SHA256SUMS",
        "sha256": source_hash, "wav_fs_hz": src_fs, "wav_nyquist_hz": src_fs / 2,
        "wav_frames": len(pcm), "wav_channels": 1, "wav_duration_s": len(pcm) / src_fs,
        "wav_encoding": "signed PCM16; normalized value = PCM / 32768",
        "acquisition_hardware": "Welch Allyn Meditron electronic stethoscope",
        "acquisition_fs_hz": 44100,
        "acquisition_metadata_scope": "SOURCE_REPORTED ở cấp MITHSDB, Liu et al. (2016), bảng 1, bảng 4 và §2.1",
        "acquisition_metadata_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7199391/",
        "resampling": {"function": "scipy.signal.resample_poly", "up": up, "down": 1,
                       "filter": "FIR low-pass đối xứng, khử ảnh phổ và chống alias",
                       "taps_file": "resample_fir.csv", "design_fs_hz": fs, **FIR},
    }
    dsp01.write_json(run / "heart_a0001_source.json", metadata)
    return samples


def replay_plot(run, label, kind, samples, fs, cap_hz, nominal):
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), layout="constrained")
    fig.suptitle(label)
    kauh = kind.startswith("kauh_")
    wave, power, before_stft, after_stft = axes.flat
    shown = slice(0, min(len(samples[0]), (8 if kind == "lung_synthetic" else 2) * fs))
    time = np.arange(len(samples[0]))[shown] / fs
    spectra = []
    for cutoff, data in samples.items():
        label = f"fc {cutoff} Hz" if cutoff else "Trước model"
        wave.plot(time, data[shown], lw=0.8, label=label)
        if kauh:
            hz, psd = welch_psd(data, fs, nperseg=8192, nfft=8192)
        else:
            hz, psd = signal.welch(data, fs=fs, window="hann", nperseg=8192, noverlap=4096,
                                   detrend="constant", scaling="density")
        spectra.append(psd)
        power.plot(hz, 10 * np.log10(np.maximum(psd, 1e-24)), lw=0.8, label=label)
    wave.set(xlabel="Thời gian (s)", ylabel="Biên độ (FS)")
    wave.legend(loc="upper right", fontsize=8, ncol=2)
    power.set(xlim=(10, cap_hz), xscale="log", xlabel="Tần số (Hz)", ylabel="PSD (dB re FS²/Hz)")
    power.axvspan(20, 60, color="0.9", zorder=0)
    power.set_ylim(top=max(10 * np.log10(psd.max()) for psd in spectra) + 5,
                   bottom=-130)
    dsp01.write_csv(run / f"{kind}_welch.csv",
                    ("frequency_hz", "before_FS2_per_hz", *(f"fc{fc}_FS2_per_hz" for fc in samples if fc)),
                    zip(hz, *spectra))

    stft_panels = []
    for data in (samples[0], samples[nominal]):
        if kauh:
            hz, time, magnitude = stft_spectrogram(data, fs, nperseg=4096, nfft=4096)
        else:
            hz, time, spectrum = signal.stft(data, fs=fs, window="hann", nperseg=4096, noverlap=3072,
                                             boundary=None, padded=False, scaling="spectrum")
            magnitude = abs(spectrum)
        db = 20 * np.log10(np.maximum(magnitude[hz <= cap_hz], 1e-12))
        stft_panels.append(db)
    top = max(db.max() for db in stft_panels)
    for panel, db, label in zip((before_stft, after_stft), stft_panels,
                                ("Trước model", f"Sau model · fc {nominal} Hz"), strict=True):
        image = panel.pcolormesh(time, hz[hz <= cap_hz], db, vmin=top - 70, vmax=top,
                                 shading="auto", rasterized=True)
        panel.set(title=label, xlabel="Thời gian (s)", ylabel="Tần số (Hz)")
    fig.colorbar(image, ax=(before_stft, after_stft), label="Biên độ STFT (dB re FS)")
    plot_save(fig, run, f"{kind}_replay")


def replay(run, cfg, filters, metrics, inputs):
    fs = cfg["acquisition"]["sample_rate_hz"]
    duration = 5
    time = np.arange(duration * fs) / fs
    tone = 0.05 * np.sin(2 * np.pi * np.outer(time, TONE_HZ)).sum(axis=1)
    lung = lung_signal(fs, cfg["dsp"]["lung_band_hz"])
    stimulus = {"tone": tone, "lung_synthetic": lung}
    if HEART.is_file():
        stimulus["heart_a0001"] = load_heart(run, fs, metrics, inputs)
    else:
        metrics.append(("heart_wav", "heart_a0001", "", "", "Có a0001.wav", "BLOCKED", HEART.as_posix()))

    for kind, data in stimulus.items():
        source = "heart_a0001_source.json" if kind == "heart_a0001" else None
        write_replay(run, cfg, filters, metrics, kind, data, KINDS[kind], source)


def write_replay(run, cfg, filters, metrics, kind, data, label, source_metadata,
                 scale="1.0 FS tr?n c?ng thang cho c? tr??c/sau. Kh?ng ??i gain sau l?c."):
    fs = cfg["acquisition"]["sample_rate_hz"]
    cases = {0: data} | {fc: signal.lfilter(b, a, data) for fc, (b, a) in filters.items()}
    stored = {}
    for fc, samples in cases.items():
        suffix = f"fc{fc}" if fc else "before"
        name = f"{kind}_{suffix}.wav"
        actual = samples.astype(np.float32)
        peak = float(np.max(np.abs(actual)))
        check(metrics, "wav_peak", f"{kind}_{suffix}", peak, "FS", "<= 1 và hữu hạn",
              np.all(np.isfinite(actual)) and peak <= 1, name)
        wavfile.write(run / name, fs, actual)
        data_fs, readback = wavfile.read(run / name)
        check(metrics, "wav_round_trip", f"{kind}_{suffix}", readback.size, "frames",
              "Fs, mono, float32, số mẫu và dữ liệu khớp",
              data_fs == fs and readback.dtype == np.float32 and np.array_equal(readback, actual), name)
        stored[fc] = readback
        metadata = {
            "wav": name, "sha256": dsp01.sha256(run / name), "case": kind,
            "source_label": label, "sample_rate_hz": fs, "frames": len(actual),
            "channels": 1, "duration_s": len(actual) / fs, "encoding": "WAV IEEE float32",
            "scale": "1.0 FS trên cùng thang cho cả trước/sau. Không đổi gain sau lọc.",
            "cutoff_hz": fc or None, "source_metadata": source_metadata,
            "replay_reference": f"{kind}_before.wav" if fc else None,
        }
        dsp01.write_json((run / name).with_suffix(".json"), metadata)
    cap_hz = 1000 if kind == "heart_a0001" else 2000
    replay_plot(run, label, kind, stored, fs, cap_hz, cfg["dsp"]["mic_nominal_cutoff_hz"])


def band_powers(samples, fs, bands):
    hz = fft.rfftfreq(samples.size, 1 / fs)
    bins = (abs(fft.rfft(samples)) / samples.size) ** 2
    last = -1 if samples.size % 2 == 0 else None
    bins[1:last] *= 2
    powers = [bins[(hz >= lo) & (hz < hi)].sum() for lo, hi in bands]
    return hz, bins, powers


def replay_kauh(run, cfg, filters, metrics, inputs):
    fs = cfg["acquisition"]["sample_rate_hz"]
    if fs != 16000:
        raise ValueError("Profile KAUH dùng 4 → 16 kHz")
    taps = signal.firwin(KAUH_FIR["numtaps"], KAUH_FIR["cutoff_hz"],
                         window=("kaiser", KAUH_FIR["kaiser_beta"]), fs=fs)
    dsp01.write_csv(run / "kauh_resample_fir.csv", ("index", "coefficient"), enumerate(taps))
    hz, h = signal.freqz(taps, worN=np.arange(fs // 2 + 1), fs=fs)
    db = 20 * np.log10(np.maximum(abs(h), np.finfo(float).tiny))
    pass_error = float(np.max(abs(db[hz <= 1800])))
    stop_peak = float(np.max(db[hz >= 2000]))
    source = "kauh_resample_fir.csv"
    check(metrics, "fir_max_abs_passband_error", "KAUH", pass_error, "dB",
          "<= 0.05 at 0–1800 Hz", pass_error <= 0.05, source)
    check(metrics, "fir_max_image_band_gain", "KAUH", stop_peak, "dB",
          "<= -70 at 2000–8000 Hz", stop_peak <= -70, source)
    dsp01.write_csv(run / "kauh_resample_response.csv", ("frequency_hz", "gain_db"), zip(hz, db))
    for kind, raw, pcm, info in kauh_input.records(KAUH_ROOT, inputs, file_entry):
        original = run / "original" / info["original_filename"]
        original.parent.mkdir(exist_ok=True)
        original.write_bytes(raw)
        samples = signal.resample_poly(pcm.astype(float) / 32768 * kauh_input.SOURCE_SCALE,
                                       4, 1, window=taps, padtype=KAUH_FIR["padtype"])
        check(metrics, "replay_frames", kind, samples.size, "frames", str(pcm.size * 4),
              samples.size == pcm.size * 4, f"{kind}_before.wav")
        info.update(original_copy=original.relative_to(run).as_posix(),
                    resampling={"function": "scipy.signal.resample_poly", "up": 4, "down": 1,
                                "taps_file": source, "design_fs_hz": fs, **KAUH_FIR},
                    wav_export_gain_vs_source_FS=kauh_input.SOURCE_SCALE)
        meta = f"{kind}_source.json"
        dsp01.write_json(run / meta, info)
        write_replay(run, cfg, filters, metrics, kind, samples,
                     f"KAUH · {kind.removeprefix('kauh_')} · {info['diagnosis']}", meta,
                     "WAV = 0.5 × biên độ theo FS gốc; cùng gain trước/sau model.")
    shutil.copyfile(KAUH_ROOT / kauh_input.ANNOTATION, run / kauh_input.ANNOTATION)


def analyze_kauh(run, cfg, filters, metrics, inputs, replay_run):
    fs = cfg["acquisition"]["sample_rate_hz"]
    rows = []
    replay_manifest = json.loads((replay_run / "manifest.json").read_text(encoding="utf-8"))
    outputs = {item["path"]: item["sha256"] for item in replay_manifest["outputs"]}
    cases = [(kind, replay_run, outputs) for kind in kauh_input.CASES]
    archived = SYNTH_ANALYSIS / "manifest.json"
    synthetic_wavs = [SYNTH_REPLAY / f"lung_synthetic_{suffix}.wav"
                      for suffix in ("before", *(f"fc{fc}" for fc in filters))]
    missing = next((path for path in (archived, *synthetic_wavs) if not path.is_file()), None)
    if missing is not None:
        metrics.append(("synthetic_comparison", "SYNTHETIC", "", "", "Có run Wave 2", "BLOCKED", str(missing)))
    else:
        inputs.append(file_entry(archived))
        prior = json.loads(archived.read_text(encoding="utf-8"))
        hashes = {Path(item["path"]).name: item["sha256"] for item in prior["inputs"]}
        cases.append(("lung_synthetic", SYNTH_REPLAY, hashes))

    for kind, folder, hashes in cases:
        group = "SYNTHETIC"
        scale = 1.0
        if folder == replay_run:
            meta = folder / f"{kind}_source.json"
            inputs.append(file_entry(meta))
            if inputs[-1]["sha256"] != hashes[meta.name]:
                raise ValueError(f"Metadata replay khác manifest: {meta.name}")
            info = json.loads(meta.read_text(encoding="utf-8"))
            group = info["group"]
            scale = info["wav_export_gain_vs_source_FS"]
        before = None
        for fc in (0, *filters):
            name = f"{kind}_fc{fc}.wav" if fc else f"{kind}_before.wav"
            path = folder / name
            entry = file_entry(path)
            if entry["sha256"] != hashes.get(name):
                raise ValueError(f"WAV replay khác manifest: {path}")
            inputs.append(entry)
            wav_fs, pcm = wavfile.read(path)
            if wav_fs != fs or pcm.ndim != 1 or pcm.dtype != np.float32 or not np.all(np.isfinite(pcm)):
                raise ValueError(f"WAV replay sai định dạng: {path}")
            data = pcm.astype(float) / scale
            _, bins, powers = band_powers(data, fs, LUNG_BANDS)
            error = float(abs(bins.sum() - np.mean(data**2)))
            check(metrics, "parseval_abs_error", f"{kind}_fc{fc}", error, "FS^2", "<= 1e-12",
                  error <= 1e-12, path.as_posix())
            if fc == 0:
                before = powers
            for band, p0, p1 in zip(LUNG_BANDS, before, powers, strict=True):
                loss = 100 * (p0 - p1) / p0 if p0 > 0 else ""
                rows.append((kind, group, fc or "", *band, p0, p1, np.sqrt(p0), np.sqrt(p1), loss,
                             path.as_posix()))
                if fc:
                    label = f"{kind}_fc{fc}_{band[0]}_{band[1]}"
                    metrics.append(("lung_energy_loss", label, loss, "%", "",
                                    "REPORTED" if p0 > 0 else "BLOCKED", "lung_band_energy.csv"))

    dsp01.write_csv(run / "lung_band_energy.csv",
                    ("signal", "group", "cutoff_hz", "band_low_hz", "band_high_hz", "before_FS2",
                     "after_FS2", "before_rms_FS", "after_rms_FS", "loss_pct_of_before_band",
                     "replay_source_file"), rows)


def analyze(run, cfg, filters, metrics, inputs, replay_run):
    dsp = cfg["dsp"]
    fs = cfg["acquisition"]["sample_rate_hz"]
    ref = dsp["relative_reference_hz"]
    analog_csv = run / "response_analog_dsp01.csv"
    dsp01.compute_python(dsp, analog_csv)
    hz = dsp01.frequency_grid(dsp)
    curves = dsp01.read_response(analog_csv, dsp01.PYTHON_METHODS, hz, list(filters), dsp["checkpoint_hz"])
    reference_idx = np.searchsorted(hz, ref)
    response_rows = []
    gain_rows = []
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for fc, coeff in filters.items():
        analog, analog_rel = curves[fc]["scipy_freqs"].T
        _, h = signal.freqz(*coeff, worN=hz, fs=fs)
        digital = 20 * np.log10(abs(h))
        relative = digital - digital[reference_idx]
        error = digital - analog
        tolerance_max = float(np.max(abs(error[(hz >= 20) & (hz <= 2000)])))
        check(metrics, "max_digital_analog_error", f"fc{fc}", tolerance_max, "dB",
              "<= 0.01 tại 20–2000 Hz (lưới DSP01)", tolerance_max <= RESPONSE_LIMIT_DB, "response.csv")
        response_rows.extend((f, fc, a, d, e, r) for f, a, d, e, r in zip(hz, analog, digital, error, relative))
        for f in (20, 30, 40, 60, ref):
            idx = np.searchsorted(hz, f)
            gain_rows.append((f, fc, analog[idx], digital[idx], analog_rel[idx], relative[idx]))
        for ax in axes:
            line, = ax.plot(hz, relative, label=f"Số · {fc} Hz")
            ax.plot(hz, analog_rel, linestyle="--", color=line.get_color(), alpha=0.65)
    axes[0].set(xscale="log", xlim=(10, 2000), title="Đường liền số · Đường đứt DSP01")
    axes[0].legend(fontsize=8)
    axes[1].set(xlim=(20, 60), ylim=(-11, 0), xticks=(20, 30, 40, 50, 60), title="Vùng 20–60 Hz")
    for ax in axes:
        ax.axvspan(20, 60, color="0.9", zorder=0)
        ax.set(xlabel="Tần số (Hz)", ylabel=f"Gain so với {ref} Hz (dB)")
        ax.grid(alpha=0.2)
    plot_save(fig, run, "frequency_response")
    dsp01.write_csv(run / "response.csv",
                    ("frequency_hz", "cutoff_hz", "analog_gain_db", "digital_gain_db",
                     "digital_minus_analog_db", "digital_relative_to_100hz_db"),
                    sorted(response_rows))
    dsp01.write_csv(run / "gain_relative_100hz.csv",
                    ("frequency_hz", "cutoff_hz", "analog_gain_db", "digital_gain_db",
                     "analog_relative_to_100hz_db", "digital_relative_to_100hz_db"), sorted(gain_rows))

    bands = [(0, 20), (20, 60), (60, 100), (100, 500), (500, 1000), (1000, 2000)]
    band_rows, heart_rows, tone_rows = [], [], []
    for kind in KINDS:
        waves = {}
        before = None
        cap = 1000 if kind == "heart_a0001" else 2000
        signal_bands = [(lo, hi) for lo, hi in bands if hi <= cap]
        for fc in (0, *filters):
            suffix = f"fc{fc}" if fc else "before"
            path = replay_run / f"{kind}_{suffix}.wav"
            if kind == "heart_a0001" and fc == 0 and not path.is_file():
                metrics.append(("heart_energy_loss", kind, "", "%", "Có PCG replay", "BLOCKED", path.as_posix()))
                break
            inputs.append(file_entry(path))
            wav_fs, pcm = wavfile.read(path)
            if wav_fs != fs or pcm.dtype != np.float32 or pcm.ndim != 1 or not np.all(np.isfinite(pcm)):
                raise ValueError(f"WAV replay sai định dạng: {path.name}")
            data = pcm.astype(float)
            waves[fc] = data
            wave_hz, bins, values = band_powers(data, fs, signal_bands)
            source_file = f"../{replay_run.name}/{path.name}"
            band_rows.extend((kind, KINDS[kind], fc or "", lo, hi, p, np.sqrt(p), source_file)
                             for (lo, hi), p in zip(signal_bands, values, strict=True))
            parseval_error = float(abs(bins.sum() - np.mean(data**2)))
            check(metrics, "parseval_abs_error", f"{kind}_{suffix}", parseval_error, "FS^2",
                  "<= 1e-12", parseval_error <= 1e-12, source_file)
            if kind == "lung_synthetic" and fc == 0:
                lo, hi = dsp["lung_band_hz"]
                out_of_band = float(bins[(wave_hz < lo) | (wave_hz > hi)].sum() / bins.sum())
                check(metrics, "synthetic_out_of_band_power_fraction", kind, out_of_band, "fraction",
                      "<= 1e-12 ngoài [50, 2000] Hz", out_of_band <= 1e-12, source_file)
            if kind == "heart_a0001":
                if fc == 0:
                    before = values
                else:
                    # Tổng tham chiếu chỉ dùng miền gốc của PCG.
                    lost = before[1] - values[1]
                    heart_rows.append((fc, before[1], values[1], sum(before), 100 * before[1] / sum(before),
                                       100 * lost / before[1], 100 * lost / sum(before)))

        if kind == "tone":
            freq, pre, _ = band_powers(waves[0][fs:], fs, ())
            mask = np.searchsorted(freq, TONE_HZ)
            for fc, coeff in filters.items():
                _, post, _ = band_powers(waves[fc][fs:], fs, ())
                actual = 10 * np.log10(post[mask] / pre[mask])
                _, h = signal.freqz(*coeff, worN=TONE_HZ, fs=fs)
                expected = 20 * np.log10(abs(h))
                deltas = actual - expected
                tone_rows.extend(zip(TONE_HZ, [fc] * len(TONE_HZ), actual, expected, deltas, strict=True))
                error = float(np.max(abs(deltas)))
                check(metrics, "tone_max_gain_error", f"fc{fc}", error, "dB",
                      "<= 0.001", error <= TONE_LIMIT_DB, "tone_gain.csv")
    dsp01.write_csv(run / "band_rms.csv",
                    ("signal", "source_label", "cutoff_hz", "band_low_hz", "band_high_hz",
                     "mean_square_FS2", "rms_FS", "replay_source_file"), band_rows)
    dsp01.write_csv(run / "heart_energy_loss.csv",
                    ("cutoff_hz", "before_20_60_FS2", "after_20_60_FS2", "before_0_1000_FS2",
                     "before_20_60_share_pct", "loss_pct_of_before_20_60", "loss_pct_of_before_0_1000"), heart_rows)
    dsp01.write_csv(run / "tone_gain.csv", ("frequency_hz", "cutoff_hz", "measured_db", "expected_db", "delta_db"),
                    tone_rows)
    for fc, _, _, _, share, loss, total_loss in heart_rows:
        for metric, value in (("heart_20_60_share", share), ("heart_20_60_relative_loss", loss),
                              ("heart_total_loss_from_20_60", total_loss)):
            metrics.append((metric, f"fc{fc}", value, "%", "", "REPORTED", "heart_energy_loss.csv"))


def execute(test_id, cfg, filters, stage, replay_run=None, *, kauh=False):
    started = datetime.now(timezone.utc)
    stamp = started
    profile = "kauh_v3" if kauh else "default"
    while True:
        run = MAIN / "runs" / f"{stamp:%Y%m%dT%H%M%SZ}_{test_id}_{profile}"
        try:
            run.mkdir()
            break
        except FileExistsError:
            stamp += timedelta(seconds=1)

    sources = (Path(__file__).resolve(), Path(dsp01.__file__).resolve(), CONFIG,
               REPO / "dsp/__init__.py", REPO / "dsp/stetho_dsp/__init__.py",
               REPO / "dsp/stetho_dsp/spectra.py", REPO / "dsp/stetho_dsp/filters.py",
               Path(kauh_input.__file__).resolve())
    inputs = [file_entry(path) for path in sources]
    metrics = [] if kauh else [("real_lung_wav", "ICBHI", "", "", BLOCKED_LUNG, "BLOCKED", "manifest.json")]
    error = ""
    missing_input = ""
    try:
        for path in sources:
            snapshot = run / "source" / path.relative_to(REPO)
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, snapshot)
        if replay_run is not None:
            inputs.append(file_entry(replay_run / "manifest.json"))
            stage(run, cfg, filters, metrics, inputs, replay_run)
        else:
            stage(run, cfg, filters, metrics, inputs)
    except FileNotFoundError as exc:
        if kauh:
            missing_input = str(exc)
            metrics.append(("required_input", "KAUH", "", "", missing_input, "BLOCKED", exc.filename or ""))
        else:
            error = traceback.format_exc()
    except Exception:
        error = traceback.format_exc()

    status = "FAIL" if error or any(row[5] == "FAIL" for row in metrics) else "PASS"
    if status == "PASS" and any(row[5] == "BLOCKED" and row[1] != "ICBHI" for row in metrics):
        status = "BLOCKED"
    if kauh:
        real_status = status if status == "FAIL" or missing_input or any(
            row[5] == "BLOCKED" and row[0] == "lung_energy_loss" and row[1].startswith("kauh_")
            for row in metrics
        ) else "REPORTED"
        real_lung = {"status": real_status, "dataset": "KAUH v3", "doi": kauh_input.DOI,
                     "evidence_level": "MODEL_SIM", "reason": missing_input or error}
    else:
        real_lung = {"status": "BLOCKED", "reason": BLOCKED_LUNG}
    dsp01.write_csv(run / "metrics.csv", dsp01.METRIC_FIELDS, metrics)
    argv = [sys.executable, *sys.argv]
    command = subprocess.list2cmdline(argv)
    lung_log = f"KAUH: {real_lung['status']}. {missing_input}" if kauh else f"ICBHI: BLOCKED. {BLOCKED_LUNG}"
    (run / "run.log").write_text(f"{command}\n{test_id}: {status}\n{lung_log}\n{error}", encoding="utf-8")
    dsp01.write_json(run / "manifest.json", {
        "run_id": run.name, "test_id": test_id, "profile": profile, "evidence_level": "MODEL_SIM",
        "started_utc": started.isoformat(), "command": command, "argv": argv, "cwd": str(Path.cwd()),
        "tool": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
                 "matplotlib": matplotlib.__version__},
        "baseline": {"worktree_head": dsp01.git_revision("HEAD"), "dsp01_commit": DSP01_COMMIT,
                     "dsp01_source_sha256": inputs[1]["sha256"], "config_sha256": inputs[2]["sha256"]},
        "inputs": inputs,
        "parameters": {
            "sample_rate_hz": cfg["acquisition"]["sample_rate_hz"],
            "filter": {"method": "DSP01 bậc một; scipy.signal.butter analog; bilinear không prewarp; lfilter zero-state",
                       "coefficients_by_cutoff_hz": {fc: {"b": b.tolist(), "a": a.tolist()}
                                                     for fc, (b, a) in filters.items()}},
            "relative_reference_hz": cfg["dsp"]["relative_reference_hz"], "resampling_fir": FIR,
            "tone": {"frequencies_hz": TONE_HZ, "duration_s": 5, "amplitude_FS_per_tone": 0.05,
                     "gain_check_skip_s": 1},
            "lung_synthetic": {"seed": LUNG_SEED, "rng": "PCG64", "band_hz": cfg["dsp"]["lung_band_hz"],
                               "duration_s": 24, "breath_period_s": 4, "peak_FS": 0.5,
                               "envelope": "0.55 - 0.45*cos(2*pi*t/4)"},
            "welch": {"window": "hann", "nperseg": 8192, "nfft": 8192, "noverlap": 4096,
                      "detrend": "constant", "scaling": "density"},
            "stft": {"window": "hann", "nperseg": 4096, "nfft": 4096, "noverlap": 3072,
                     "boundary": None, "padded": False, "scaling": "spectrum"},
            "band_rms": "rFFT chữ nhật toàn bản ghi, bình phương chuẩn Parseval một phía, dải [lo, hi)",
            **({"kauh": {"cases": kauh_input.CASES, "bands_hz": LUNG_BANDS,
                         "source_rate_hz": 4000, "source_nyquist_hz": 2000,
                         "resampling_fir": KAUH_FIR, "resampling_ratio": [4, 1],
                         "wav_export_gain_vs_source_FS": kauh_input.SOURCE_SCALE,
                         "loss_unit": "% năng lượng trước model trong cùng dải",
                         "rms_unit": "FS gốc riêng của mỗi nguồn"}} if kauh else {}),
        },
        "assumptions": [
            ("WAV KAUH là bản xuất Diaphragm của Littmann 3200. Replay áp thêm đáp tuyến model."
             if kauh else "PCG của Challenge đã qua chuỗi thu gốc. Replay áp thêm đáp tuyến model."),
            "SYNTHETIC là nhiễu hồng giới hạn băng 50–2000 Hz điều chế theo nhịp thở; giới hạn băng sau điều chế.",
            "Một thang FS chung trước/sau; không áp thêm bộ lọc số bên trong mic.",
        ],
        "limitations": [
            ("KAUH gốc có Nyquist 2 kHz. FIR giảm biên độ tại biên và nội suy không khôi phục băng gốc."
             if kauh else "PCG gốc có Nyquist 1 kHz. FIR nội suy có dải chuyển tiếp gần mép băng."),
            "RMS dải giữ cả quá độ zero-state và ảnh hưởng cửa sổ hữu hạn; báo riêng đối chứng tone ổn định.",
            ("Tập con chọn có chủ đích; FS khác nguồn chưa hiệu chuẩn cùng mức áp suất âm. T04–T06/G2 chưa đo."
             if kauh else "Một mẫu PCG; chưa có phantom, adapter, phép đo sensor hay kiểm G2."),
        ],
        "outcome": {"status": status, "real_lung": real_lung},
        "outputs": [file_entry(path, run) for path in sorted(run.rglob("*")) if path.is_file()],
    })
    print(f"{test_id}: {status} | {run.as_posix()}", flush=True)
    if status == "FAIL":
        print(error or "Xem metrics.csv để biết phép kiểm lỗi.", file=sys.stderr)
    return run, status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kauh", action="store_true", help="Replay KAUH v3 và đối chiếu SYNTHETIC Wave 2")
    args = parser.parse_args()
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    fs = cfg["acquisition"]["sample_rate_hz"]
    filters = {}
    for fc in sorted(cfg["dsp"]["model_cutoffs_hz"]):
        prototype = signal.butter(1, 2 * np.pi * fc, btype="highpass", analog=True)
        filters[fc] = signal.bilinear(*prototype, fs=fs)
    replay_stage, analysis_stage = (replay_kauh, analyze_kauh) if args.kauh else (replay, analyze)
    replay_run, replay_status = execute("DSP02", cfg, filters, replay_stage, kauh=args.kauh)
    if replay_status == "FAIL" or (args.kauh and replay_status == "BLOCKED"):
        return 1
    _, analysis_status = execute("DSP03", cfg, filters, analysis_stage, replay_run, kauh=args.kauh)
    return 0 if replay_status == analysis_status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
