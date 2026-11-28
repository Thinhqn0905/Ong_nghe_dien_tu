"""DSP05: FFT dài, Welch PSD và STFT ngắn cho tone và PCG gốc."""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp import amplitude_fft, stft_spectrogram, welch_psd
from simulation.python.dsp04_05.common import (CONFIG, MAIN_REPO, command_line,
    create_run, csv_write, source_inputs, write_manifest)

PCG = MAIN_REPO / "references/samples/physionet_2016/a0001.wav"


def inspect_signal(run, case, x, fs, nperseg, stft_length, fft_rows, psd_rows,
                   metrics, plot_data):
    nfft = 1 << (len(x) - 1).bit_length()
    f_fft, amplitude = amplitude_fft(x, fs, window="hann", nfft=nfft)
    f_psd, psd = welch_psd(x, fs, window="hann", nperseg=nperseg,
                           nfft=2 * nperseg, overlap=0.5, scaling="density")
    f_stft, t_stft, magnitude = stft_spectrogram(
        x, fs, window="hann", nperseg=stft_length,
        nfft=stft_length, overlap=0.75, scaling="spectrum")
    fft_rows.extend((case, f, a) for f, a in zip(f_fft, amplitude))
    psd_rows.extend((case, f, p) for f, p in zip(f_psd, psd))
    np.savez_compressed(run / f"stft_{case}.npz", frequency_hz=f_stft,
                        time_s=t_stft, magnitude=magnitude)
    metrics.extend([
        ("sample_rate", case, fs, "Hz", "", "INFO", f"stft_{case}.npz"),
        ("sample_count", case, len(x), "sample", "", "INFO", f"stft_{case}.npz"),
        ("duration", case, len(x) / fs, "s", "", "INFO", f"stft_{case}.npz"),
        ("fft_bin_width", case, fs / nfft, "Hz", "", "INFO", "fft.csv"),
        ("fft_record_resolution", case, fs / len(x), "Hz", "", "INFO", "fft.csv"),
        ("stft_bin_width", case, fs / stft_length, "Hz", "", "INFO",
         f"stft_{case}.npz"),
    ])
    plot_data[case] = (x, fs, f_fft, amplitude, f_psd, psd,
                       f_stft, t_stft, magnitude)
    return f_fft, amplitude, nfft


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    fs_tone = config["acquisition"]["sample_rate_hz"]
    rng = np.random.default_rng(20261128)
    t = np.arange(4 * fs_tone) / fs_tone
    frequencies = (30, 100, 1000)
    amplitudes = (0.6, 0.3, 0.1)
    tone = sum(a * np.sin(2 * np.pi * f * t) for f, a in zip(frequencies, amplitudes))
    tone += 0.01 * rng.standard_normal(len(t))
    fs_pcg, pcm = wavfile.read(PCG)
    if pcm.ndim != 1 or fs_pcg != 2000:
        raise ValueError("a0001.wav phải mono, native Fs=2000 Hz")
    if np.issubdtype(pcm.dtype, np.integer):
        pcg = pcm.astype(np.float64) / max(abs(np.iinfo(pcm.dtype).min),
                                           np.iinfo(pcm.dtype).max)
    else:
        pcg = pcm.astype(np.float64)
    run = create_run("DSP05", "tone_pcg_native")
    fft_rows, psd_rows, metrics, plot_data = [], [], [], {}
    f, spectrum, nfft = inspect_signal(run, "tone", tone, fs_tone, 2048, 512,
                                       fft_rows, psd_rows, metrics, plot_data)
    for target in frequencies:
        vicinity = np.abs(f - target) <= 5
        actual = float(f[vicinity][np.argmax(spectrum[vicinity])])
        tolerance = fs_tone / nfft
        metrics.append((f"peak_{target}hz", "tone", actual, "Hz",
                        f"abs(actual-{target})<={tolerance} Hz",
                        "PASS" if abs(actual - target) <= tolerance else "FAIL", "fft.csv"))
    inspect_signal(run, "pcg_native", pcg, fs_pcg, 512, 256,
                   fft_rows, psd_rows, metrics, plot_data)
    csv_write(run / "fft.csv", ["case", "frequency_hz", "amplitude_peak"], fft_rows)
    csv_write(run / "welch_psd.csv", ["case", "frequency_hz", "power_per_hz"], psd_rows)
    csv_write(run / "metrics.csv", ["metric", "case", "value", "unit", "limit",
                                     "status", "source_file"], metrics)
    for case, (x, fs, f_fft, amp, f_psd, psd, f_stft, t_stft, z) in plot_data.items():
        fig, axes = plt.subplots(2, 2, figsize=(12, 7), constrained_layout=True)
        times = np.arange(len(x)) / fs
        axes[0, 0].plot(times, x, lw=0.5)
        axes[0, 0].set(xlabel="Thời gian (s)", ylabel="Biên độ chuẩn hóa",
                       title=f"Waveform · {case} · Fs={fs} Hz")
        axes[0, 1].plot(f_fft, amp, lw=0.7)
        axes[0, 1].set(xlim=(20, 60), xlabel="Tần số (Hz)",
                       ylabel="Biên độ đỉnh", title="FFT dài · vùng 20–60 Hz")
        axes[1, 0].semilogy(f_psd, np.maximum(psd, 1e-20), lw=0.8)
        axes[1, 0].set(xlim=(0, min(fs / 2, 2200)), xlabel="Tần số (Hz)",
                       ylabel="PSD (biên độ²/Hz)", title="Welch · Hann · density")
        im = axes[1, 1].pcolormesh(t_stft, f_stft, 20 * np.log10(np.maximum(z, 1e-12)),
                                   shading="auto", cmap="viridis")
        axes[1, 1].set(ylim=(0, min(fs / 2, 2200)), xlabel="Thời gian (s)",
                       ylabel="Tần số (Hz)", title="STFT ngắn · dB biên độ")
        fig.colorbar(im, ax=axes[1, 1], label="dBFS tương đối")
        for ax in (axes[0, 0], axes[0, 1], axes[1, 0]):
            ax.grid(alpha=0.3)
        fig.savefig(run / f"spectra_{case}.png", dpi=300)
        fig.savefig(run / f"spectra_{case}.pdf")
        plt.close(fig)
    parameters = {
        "tone": {"fs_hz": fs_tone, "duration_s": 4, "frequencies_hz": frequencies,
                 "amplitudes_peak": amplitudes, "noise_sigma": 0.01, "seed": 20261128,
                 "fft_window": "hann", "fft_nfft": 1 << (len(tone) - 1).bit_length(),
                 "welch_window": "hann", "welch_nperseg": 2048,
                 "welch_nfft": 4096, "welch_overlap": 0.5, "welch_scaling": "density",
                 "stft_window": "hann", "stft_nperseg": 512,
                 "stft_nfft": 512, "stft_overlap": 0.75, "stft_scaling": "spectrum"},
        "pcg_native": {"fs_hz": fs_pcg, "sample_count": len(pcg),
                       "input_dtype": str(pcm.dtype), "channel": "mono",
                       "normalization": "int16 / 32768" if pcm.dtype == np.int16 else "integer full scale",
                       "resampled": False, "fft_window": "hann",
                       "fft_nfft": 1 << (len(pcg) - 1).bit_length(),
                       "welch_window": "hann", "welch_nperseg": 512,
                       "welch_nfft": 1024, "welch_overlap": 0.5,
                       "welch_scaling": "density", "stft_window": "hann",
                       "stft_nperseg": 256, "stft_nfft": 256,
                       "stft_overlap": 0.75, "stft_scaling": "spectrum"},
    }
    (run / "parameters.json").write_text(json.dumps(parameters, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (run / "run.log").write_text(f"command: {command_line()}\ninput: {PCG}\n", encoding="utf-8")
    outcome = "PASS" if all(row[5] != "FAIL" for row in metrics) else "FAIL"
    write_manifest(run, "DSP05", source_inputs(Path(__file__)) +
                   [ROOT / "references/downloads.json", PCG], parameters,
                   ["Tone tổng hợp có seed cố định; PCG là mẫu công bố PhysioNet Challenge 2016.",
                    "FFT dài zero-pad; độ phân giải thực là Fs / số mẫu, không phải Fs / nfft.",
                    "a0001.wav phân tích ở Fs gốc 2 kHz, không resample."],
                   ["PCG công bố không phải đo phantom hoặc bench của dự án.",
                    "Nyquist của PCG là 1 kHz; không thể đánh giá dải phổi tới 2 kHz."],
                   outcome, command_line(),
                   {"dataset": {"name": "PhysioNet/CinC Challenge 2016 training-a a0001.wav",
                                "url": "https://physionet.org/files/challenge-2016/1.0.0/training-a/a0001.wav"}})
    print(run)
    print(outcome)


if __name__ == "__main__":
    main()
