"""DSP04: đáp tuyến và transient của Butterworth hai mode."""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.signal import sosfilt, sosfreqz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp import bandpass_sos, filter_block, initial_state
from simulation.python.dsp04_05.common import (CONFIG, command_line, create_run,
    csv_write, source_inputs, write_manifest)


def response(sos, fs, frequency):
    _, h = sosfreqz(sos, worN=np.asarray(frequency), fs=fs)
    return h


def group_delay_ms(sos, fs, frequency):
    """Đạo hàm pha đối xứng với bước riêng, tránh lưới gần trùng nhau."""
    delta = np.maximum(0.001, np.asarray(frequency) * 1e-4)
    h_plus = response(sos, fs, frequency + delta)
    h_minus = response(sos, fs, frequency - delta)
    return -np.angle(h_plus / h_minus) / (4 * np.pi * delta) * 1000


def cutoff_pair(sos, fs):
    def power(f):
        return abs(response(sos, fs, [f])[0]) ** 2
    optimum = minimize_scalar(lambda f: -power(f), bounds=(1, fs / 2 - 1), method="bounded")
    peak = optimum.x
    half = power(peak) / 2
    return (brentq(lambda f: power(f) - half, 0.01, peak),
            brentq(lambda f: power(f) - half, peak, fs / 2 - 0.01))


def block_check(sos, x, block=257):
    pieces = []
    state = initial_state(sos)
    for start in range(0, len(x), block):
        y, state = filter_block(sos, x[start:start + block], state)
        pieces.append(y)
    joined = np.concatenate(pieces)
    one_pass = sosfilt(sos, x)
    error = float(np.max(np.abs(joined - one_pass)))
    assert error <= 1e-12, f"block-wise sai khác {error}"
    return joined, error


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    fs = config["acquisition"]["sample_rate_hz"]
    bands = {"heart": config["dsp"]["heart_band_hz"],
             "lung": config["dsp"]["lung_band_hz"]}
    markers = [20, 30, 40, 60, 100, 500, 1000, 2000]
    run = create_run("DSP04", "butterworth")
    response_rows, transient_rows, metrics = [], [], []
    response_plots = {}
    transient_plots = {}
    for mode, band in bands.items():
        sos = bandpass_sos(mode, fs, bands, order=2)
        assert sos.shape == (2, 6)
        low3, high3 = cutoff_pair(sos, fs)
        grid = np.unique(np.concatenate([np.geomspace(5, 5000, 30000), markers, [low3, high3]]))
        h = response(sos, fs, grid)
        gain = 20 * np.log10(np.maximum(np.abs(h), 1e-15))
        phase = np.unwrap(np.angle(h))
        delay_ms = group_delay_ms(sos, fs, grid)
        response_rows += [(mode, f, g, p * 180 / np.pi, d)
                          for f, g, p, d in zip(grid, gain, phase, delay_ms)]
        in_band = (grid >= band[0]) & (grid <= band[1])
        delay_max = float(np.max(delay_ms[in_band]))
        response_plots[mode] = (grid, gain, phase * 180 / np.pi, delay_ms, band)
        metrics.extend([
            ("cutoff_low_3db", mode, low3, "Hz", f"abs(actual-{band[0]})<=0.01 Hz",
             "PASS" if abs(low3 - band[0]) <= 0.01 else "FAIL", "response.csv"),
            ("cutoff_high_3db", mode, high3, "Hz", f"abs(actual-{band[1]})<=0.01 Hz",
             "PASS" if abs(high3 - band[1]) <= 0.01 else "FAIL", "response.csv"),
            ("group_delay_max_in_band", mode, delay_max, "ms", "", "INFO", "response.csv"),
        ])
        for f in markers:
            value = float(20 * np.log10(abs(response(sos, fs, [f])[0])))
            metrics.append((f"gain_{f}hz", mode, value, "dB", "", "INFO", "response.csv"))
        t = np.arange(fs) / fs
        active = (t >= 0.1) & (t < 0.5)
        step = active.astype(float)
        tone = active * np.sin(2 * np.pi * 100 * t)
        y_step, err_step = block_check(sos, step)
        y_tone, err_tone = block_check(sos, tone)
        transient_rows += [(mode, a, b, c, d, e) for a, b, c, d, e in
                           zip(t, step, y_step, tone, y_tone)]
        transient_plots[mode] = (t, step, y_step, tone, y_tone)
        error = max(err_step, err_tone)
        metrics.append(("block_vs_one_pass_max_error", mode, error, "linear amplitude",
                        "<=1e-12", "PASS" if error <= 1e-12 else "FAIL", "transient.csv"))
    csv_write(run / "response.csv", ["mode", "frequency_hz", "gain_db", "phase_deg",
                                      "group_delay_ms"], response_rows)
    csv_write(run / "transient.csv", ["mode", "time_s", "step_input", "step_output",
                                       "tone_input", "tone_output"], transient_rows)
    csv_write(run / "metrics.csv", ["metric", "case", "value", "unit", "limit",
                                     "status", "source_file"], metrics)
    fig, axes = plt.subplots(3, 1, figsize=(10, 10), sharex=True, constrained_layout=True)
    for mode, (f, g, p, d, band) in response_plots.items():
        for ax, y in zip(axes, (g, p, d)):
            ax.semilogx(f, y, label=f"{mode} {band[0]}–{band[1]} Hz")
    for ax in axes:
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    axes[0].set_ylabel("Gain (dB)")
    axes[0].set_ylim(-60, 5)
    axes[1].set_ylabel("Pha unwrap (độ)")
    axes[2].set_ylabel("Group delay (ms)")
    axes[2].set_xlabel("Tần số (Hz)")
    fig.suptitle("DSP04 · Butterworth BPF, SOS causal, Fs=16 kHz")
    fig.savefig(run / "frequency_response.png", dpi=300)
    fig.savefig(run / "frequency_response.pdf")
    plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(12, 6), constrained_layout=True)
    for col, mode in enumerate(bands):
        t, step, y_step, tone, y_tone = transient_plots[mode]
        axes[0, col].plot(t, step, label="input", lw=1)
        axes[0, col].plot(t, y_step, label="output", lw=1)
        axes[1, col].plot(t, tone, label="input", lw=1)
        axes[1, col].plot(t, y_tone, label="output", lw=1)
        for ax in axes[:, col]:
            ax.set_xlim(0.075, 0.55)
            ax.grid(alpha=0.3)
            ax.legend()
            ax.set_xlabel("Thời gian (s)")
            ax.set_ylabel("Biên độ tuyến tính (không thứ nguyên)")
        axes[0, col].set_title(f"{mode}: bước start/stop")
        axes[1, col].set_title(f"{mode}: tone 100 Hz start/stop")
    fig.savefig(run / "transient.png", dpi=300)
    fig.savefig(run / "transient.pdf")
    plt.close(fig)
    (run / "run.log").write_text(f"command: {command_line()}\nFs: {fs} Hz\nmetrics: {len(metrics)}\n", encoding="utf-8")
    outcome = "PASS" if all(row[5] != "FAIL" for row in metrics) else "FAIL"
    write_manifest(run, "DSP04", source_inputs(Path(__file__)),
                   {"sample_rate_hz": fs, "modes_hz": bands, "prototype_order": 2,
                    "total_bandpass_poles": 4, "block_samples": 257,
                    "frequency_grid_hz": "geomspace(5,5000,30000)+markers+cutoffs",
                    "step_interval_s": [0.1, 0.5], "tone_hz": 100},
                   ["Bộ lọc lý tưởng theo mô hình SciPy, không gồm đáp tuyến mic/ghép âm.",
                    "Group delay tính bằng sai phân pha đối xứng trên lưới tần số."],
                   ["Chưa có dữ liệu phantom hay bench; không suy ra chất lượng nghe thực."],
                   outcome, command_line())
    print(run)
    print(outcome)


if __name__ == "__main__":
    main()
