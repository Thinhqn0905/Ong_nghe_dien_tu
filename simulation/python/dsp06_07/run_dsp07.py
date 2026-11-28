"""DSP07: A/B trên cùng raw, đo trễ và hình dạng, xuất PCM16."""

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import correlate, correlation_lags, resample_poly, sosfreqz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp import bandpass_sos
from simulation.python.dsp06_07.common import (METRIC_HEADER, csv_write, create_run,
    filter_causal, manifest, settings, sources, write_wav)


def aligned_shape(reference, candidate, fs):
    """Độ dịch tương quan có thể âm; phép đo hình dạng cho phép một gain LS."""
    trim = fs // 4
    ref, cand = reference[trim:], candidate[trim:]
    max_lag = int(0.1 * fs)
    cross = correlate(cand, ref, mode="full", method="fft")
    lags = correlation_lags(len(cand), len(ref), mode="full")
    valid = np.abs(lags) <= max_lag
    lag = int(lags[valid][np.argmax(cross[valid])])
    if lag >= 0:
        a, b = ref[:len(ref)-lag], cand[lag:]
    else:
        a, b = ref[-lag:], cand[:len(cand)+lag]
    if np.dot(b, b) == 0 or np.dot(a, a) == 0:
        return lag, None, None
    gain = float(np.dot(a, b) / np.dot(b, b))
    corr = float(np.corrcoef(a, b)[0, 1])
    nrmse = float(np.sqrt(np.mean((a - gain * b) ** 2) / np.mean(a ** 2)))
    return lag, corr, nrmse


def group_delay_ms(sos, fs, pivot_hz):
    delta = 0.01
    _, response = sosfreqz(sos, worN=[pivot_hz - delta, pivot_hz + delta], fs=fs)
    return float(-np.angle(response[1] / response[0]) / (4 * np.pi * delta) * 1000)


def main():
    fs, bands = settings()
    signals, native_fs = sources(fs)
    # Tone 6 kHz phải bị triệt trước khi xuống Fs 8 kHz.
    t_check = np.arange(fs) / fs
    alias_check = resample_poly(np.sin(2 * np.pi * 6000 * t_check), 1, 2)
    alias_rms = float(np.sqrt(np.mean(alias_check[100:-100] ** 2)))
    assert alias_rms < 0.01
    run = create_run("DSP07", "ab_pcm16")
    metrics = [("anti_alias_6khz_rms", "resample_16k_to_8k", alias_rms,
                "full-scale RMS", "<0.01", "PASS", "metrics.csv")]
    for source, raw in signals.items():
        dc = raw - np.mean(raw)
        waveforms = {"raw": raw, "dc": dc}
        write_wav(run, f"{source}_raw_16k", fs, raw, source,
                  "raw; PCG resample_poly từ 2 kHz nếu áp dụng")
        write_wav(run, f"{source}_dc_16k", fs, dc, source, "trừ mean toàn bản ghi")
        for branch, data in (("raw", raw), ("dc", dc)):
            metrics.append(("pre_pcm_clip_count", f"{source}/{branch}",
                            int(np.count_nonzero(np.abs(data) > 1)), "sample",
                            "chưa có limit", "INFO", f"{source}_{branch}_16k.json"))
        for mode in bands:
            sos = bandpass_sos(mode, fs, bands)
            filtered = filter_causal(sos, raw)
            waveforms[mode] = filtered
            # Trừ mean raw trước BPF không đổi tín hiệu steady-state; đây là cùng raw A/B.
            lag, corr, nrmse = aligned_shape(dc, filtered, fs)
            name = f"{source}_{mode}_16k"
            write_wav(run, name, fs, filtered, source,
                      f"Butterworth SOS causal order 2 BPF {bands[mode]} Hz, block 257")
            pivot_hz = 100 if mode == "heart" else 500
            for metric, value, unit in (("alignment_shift", lag, "sample"),
                                        ("alignment_shift_ms", lag / fs * 1000, "ms"),
                                        (f"group_delay_at_{pivot_hz}hz", group_delay_ms(sos, fs, pivot_hz), "ms"),
                                        ("shape_correlation", corr, "1"),
                                        ("shape_nrmse_gain_aligned", nrmse, "1"),
                                        ("pre_pcm_clip_count", int(np.count_nonzero(np.abs(filtered) > 1)), "sample")):
                metrics.append((metric, f"{source}/{mode}", "" if value is None else value,
                                unit, "chưa có limit", "BLOCKED" if value is None else "INFO",
                                f"{name}.json"))
            down = resample_poly(filtered, 1, 2)
            down_name = f"{source}_{mode}_8k"
            write_wav(run, down_name, fs // 2, down, source,
                      "resample_poly(1,2), FIR chống alias trước decimation; dither none")
            rate_check, pcm_check = wavfile.read(run / f"{down_name}.wav")
            assert rate_check == fs // 2 and pcm_check.dtype == np.int16 and len(pcm_check) == len(down)
            metrics.append(("wav_8k_roundtrip", f"{source}/{mode}", 1, "boolean",
                            "1", "PASS", f"{down_name}.wav"))
            metrics.append(("export_8k_samples", f"{source}/{mode}", len(down), "sample",
                            "chưa có limit", "INFO", f"{down_name}.wav"))
        count = min(len(raw), int(1.5 * fs))
        time = np.arange(count) / fs
        fig, ax = plt.subplots(figsize=(12, 4), constrained_layout=True)
        for branch, data in waveforms.items():
            ax.plot(time, data[:count], label=branch, lw=0.75, alpha=0.8)
        ax.set(xlabel="Thời gian (s)", ylabel="Biên độ full scale", title=f"DSP07 A/B · {source}")
        ax.grid(alpha=0.3)
        ax.legend()
        fig.savefig(run / f"{source}_waveform.png", dpi=300)
        fig.savefig(run / f"{source}_waveform.pdf")
        plt.close(fig)
    csv_write(run / "metrics.csv", METRIC_HEADER, metrics)
    (run / "run.log").write_text(f"Fs={fs} Hz; PCG native={native_fs} Hz; PCM16 dither=none\n",
                                 encoding="utf-8")
    manifest(run, "DSP07", Path(__file__),
             {"sample_rate_hz": fs, "pcg_native_sample_rate_hz": native_fs,
              "pcg_resample_poly_up_down": [fs // native_fs, 1], "bands_hz": bands,
              "block_samples": 257, "alignment_search_ms": 100,
              "alignment_trim_s": 0.25, "group_delay_pivot_hz": {"heart": 100, "lung": 500},
              "pcm_scale": 32767,
              "pcm_quantization": "round-to-nearest and saturate", "dither": "none",
              "export_8k_resample_poly_up_down": [1, 2]},
             ["A/B dùng cùng raw 16 kHz và một scale PCM; DC-only trừ mean toàn bản ghi.",
              "Độ dịch căn chỉnh lấy từ cross-correlation, có thể âm với tone tuần hoàn; group delay là đạo hàm pha tại tần số pivot.",
              "Lỗi hình dạng dùng gain LS sau align, chỉ là chỉ số mô tả.",
              "PCG là dữ liệu công bố, không phải phantom; 8 kHz dùng FIR chống alias của resample_poly."],
             ["PCG Fs gốc 2 kHz không kiểm chứng vùng phổi 1–2 kHz.",
              "Chưa có limit thiết kế cho correlation, NRMSE, clipping hay delay; không kết luận PASS hiệu năng."],
             "PASS")
    print(run)
    print("PASS (artifact/self-check; metric hiệu năng INFO)")


if __name__ == "__main__":
    main()
