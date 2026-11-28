"""DSP06: SNR in-band với signal/noise tách riêng và seed cố định."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp import bandpass_sos
from simulation.python.dsp06_07.common import (METRIC_HEADER, csv_write, create_run,
    filter_causal, manifest, settings, snr_db, sources)

SEED = 20261128


def noise_cases(n, fs, rng):
    t = np.arange(n) / fs
    white = rng.standard_normal(n)
    burst = rng.standard_normal(n) * ((t % 1.0 >= 0.35) & (t % 1.0 < 0.48))
    return {
        "white_002": 0.02 * white,
        "white_006": 0.06 * white,
        "white_012": 0.12 * white,
        "rumble_hum": (0.09 * np.sin(2 * np.pi * 15 * t)
                       + 0.04 * np.sin(2 * np.pi * 50 * t)
                       + 0.025 * np.sin(2 * np.pi * 100 * t)
                       + 0.015 * np.sin(2 * np.pi * 150 * t)),
        "rub_burst": 0.16 * burst,
    }


def main():
    fs, bands = settings()
    signals, native_fs = sources(fs)
    rng = np.random.default_rng(SEED)
    run = create_run("DSP06", "noise_snr")
    rows, details = [], []
    components = {}
    snr_by_source = {}
    trim = int(0.25 * fs)
    for source, signal in signals.items():
        components[f"{source}_signal"] = signal
        cases = noise_cases(len(signal), fs, rng)
        # Clip cố ý ở mức này; residual gồm cả méo phi tuyến.
        cases["clipping"] = 0.12 * rng.standard_normal(len(signal))
        for case, noise in cases.items():
            components[f"{source}_{case}_noise"] = noise
            mixed_linear = signal + noise
            mixed = np.clip(mixed_linear, -0.25, 0.25) if case == "clipping" else mixed_linear
            error = mixed - signal
            clipped = int(np.count_nonzero(mixed != mixed_linear))
            details.append((source, case, len(signal), clipped,
                            float(np.max(np.abs(mixed_linear)))))
            rows.append(("clipped_samples", f"{source}/{case}", clipped, "sample",
                         "chưa có limit", "INFO", "cases.csv"))
            for mode, band in bands.items():
                sos = bandpass_sos(mode, fs, bands)
                clean_out = filter_causal(sos, signal)
                mixed_out = filter_causal(sos, mixed)
                before = snr_db(signal, error, fs, band, trim)
                after = snr_db(clean_out, mixed_out - clean_out, fs, band, trim)
                label = f"{source}/{case}/{mode}"
                for name, value in (("snr_before", before), ("snr_after", after),
                                    ("snr_delta", None if before is None or after is None else after-before)):
                    rows.append((name, label, "" if value is None else value, "dB",
                                 "chưa có limit", "INFO" if value is not None else "BLOCKED", "metrics.csv"))
                if case.startswith("white_"):
                    snr_by_source[(source, mode, case)] = before
    for source in signals:
        for mode in bands:
            values = [snr_by_source[(source, mode, c)] for c in ("white_002", "white_006", "white_012")]
            assert all(v is not None for v in values)
            passed = values[0] > values[1] > values[2]
            rows.append(("white_snr_monotonic", f"{source}/{mode}", int(passed), "boolean",
                         "1", "PASS" if passed else "FAIL", "metrics.csv"))
    csv_write(run / "cases.csv", ["source", "case", "sample_count", "clipped_samples",
                                   "linear_peak"], details)
    np.savez_compressed(run / "components.npz", **components)
    csv_write(run / "metrics.csv", METRIC_HEADER, rows)
    (run / "run.log").write_text(f"seed={SEED}\nFs={fs} Hz\nrows={len(rows)}\n", encoding="utf-8")
    outcome = "FAIL" if any(row[5] == "FAIL" for row in rows) else "PASS"
    manifest(run, "DSP06", Path(__file__),
             {"sample_rate_hz": fs, "pcg_native_sample_rate_hz": native_fs,
              "pcg_resample_poly_up_down": [fs // native_fs, 1], "bands_hz": bands,
              "seed": SEED, "transient_trim_s": 0.25, "clipping_level": 0.25,
              "power_method": "rFFT Parseval, same frequency bins and duration",
              "component_archive": "components.npz; mixed=signal+noise, clipping case saturates at +/-0.25"},
             ["Tone và noise là mô hình; PCG là dữ liệu công bố, không phải phantom.",
              "resample_poly dùng FIR chống ảnh phổ khi nâng 2 kHz lên 16 kHz.",
              "SNR sau lọc dùng hiệu giữa output hỗn hợp và output signal sạch; clipping gồm méo phi tuyến."],
             ["PCG gốc 2 kHz chỉ chứa thông tin dưới Nyquist 1 kHz; lung 1–2 kHz không được kiểm chứng.",
              "Không có limit thiết kế DSP06; kết quả SNR là mô phỏng, không phải SNR hệ thống."], outcome)
    print(run)
    print(outcome)


if __name__ == "__main__":
    main()
