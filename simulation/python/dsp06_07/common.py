"""Tiện ích chung cho hai phép chạy DSP06/07."""

import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from simulation.python.dsp04_05.common import CONFIG, REPO, csv_write, create_run, sha256, write_manifest, command_line

SAMPLE = Path("E:/PROJECTS/ong_nghe_dien_tu/references/samples/physionet_2016/a0001.wav")
METRIC_HEADER = ["metric", "case", "value", "unit", "limit", "status", "source_file"]


def settings():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    fs = config["acquisition"]["sample_rate_hz"]
    bands = {"heart": config["dsp"]["heart_band_hz"],
             "lung": config["dsp"]["lung_band_hz"]}
    return fs, bands


def sources(fs):
    if not SAMPLE.is_file():
        raise FileNotFoundError(SAMPLE)
    native_fs, pcm = wavfile.read(SAMPLE)
    if pcm.ndim != 1 or native_fs != 2000 or pcm.dtype != np.int16:
        raise ValueError("PCG cần WAV mono PCM16 tại Fs gốc 2 kHz")
    pcg = resample_poly(pcm.astype(np.float64) / 32768.0, fs // native_fs, 1)
    t = np.arange(2 * fs, dtype=np.float64) / fs
    tone = 0.16 * np.sin(2 * np.pi * 100 * t) + 0.08 * np.sin(2 * np.pi * 280 * t)
    return {"tone": tone, "pcg": pcg}, native_fs


def filter_causal(sos, x, block=257):
    from dsp.stetho_dsp import filter_block, initial_state
    state = initial_state(sos)
    out = np.empty(len(x), dtype=np.float64)
    for start in range(0, len(x), block):
        end = min(start + block, len(x))
        out[start:end], state = filter_block(sos, x[start:end], state)
    return out


def inband_power(x, fs, band, start=0):
    """Parseval trên các bin rFFT trong băng, cùng cửa sổ và chiều dài."""
    segment = np.asarray(x[start:], dtype=np.float64)
    if not len(segment):
        raise ValueError("Không còn mẫu để đo")
    spectrum = np.fft.rfft(segment)
    frequency = np.fft.rfftfreq(len(segment), 1 / fs)
    mask = (frequency >= band[0]) & (frequency <= band[1])
    weight = np.full(len(spectrum), 2.0)
    weight[0] = 1.0
    if len(segment) % 2 == 0:
        weight[-1] = 1.0
    return float(np.sum(weight[mask] * np.abs(spectrum[mask]) ** 2) / len(segment) ** 2)


def snr_db(signal, error, fs, band, start):
    p_signal = inband_power(signal, fs, band, start)
    p_error = inband_power(error, fs, band, start)
    if p_signal <= 0 or p_error <= 0:
        return None
    return float(10 * np.log10(p_signal / p_error))


def pcm16(x):
    clipped = np.clip(np.asarray(x), -1.0, 1.0)
    return np.rint(clipped * 32767).astype("<i2")


def write_wav(run, name, fs, x, source, processing):
    path = run / f"{name}.wav"
    wavfile.write(path, fs, pcm16(x))
    metadata = {"source": source, "source_sha256": sha256(SAMPLE) if source == "pcg" else None,
                "sample_rate_hz": fs, "channels": 1, "encoding": "PCM16_LE",
                "pcm_scale": 32767, "dither": "none", "processing": processing,
                "pre_quantization_peak": float(np.max(np.abs(x))),
                "pre_quantization_clip_count": int(np.count_nonzero(np.abs(x) > 1))}
    (run / f"{name}.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def manifest(run, test_id, entry, parameters, assumptions, limitations, outcome):
    inputs = [CONFIG, SAMPLE, entry, Path(__file__),
              REPO / "dsp/stetho_dsp/filters.py", REPO / "simulation/python/dsp04_05/common.py"]
    return write_manifest(run, test_id, inputs, parameters, assumptions, limitations,
                          outcome, command_line(), extra={"source": {"path": str(entry),
                              "sha256": sha256(entry)}, "source_files": [
                              {"path": str(p), "sha256": sha256(p)} for p in inputs[2:]]})
