"""Kiểm hợp đồng DSP bằng nguồn tổng hợp cố định."""

import struct
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dsp.stetho_dsp.filters import bandpass_sos, filter_block, initial_state
from dsp.stetho_dsp.pipeline import (BANDS, FS_OUT, filter_mono, native_to_mono,
                                      pcm16, process_native, write_wav)


def test_scale_offset_resample_mono():
    fs = 8000
    t = np.arange(fs) / fs
    tone = np.rint(2000 * np.sin(2 * np.pi * 100 * t)).astype(np.int16)
    native = np.column_stack((tone + 100, tone + 100))
    mono = native_to_mono(native, fs, full_scale=4000, gain=2, offset=100)
    assert len(mono) == FS_OUT
    assert abs(np.std(mono[200:-200]) - 1 / np.sqrt(2)) < 0.002
    assert abs(np.mean(mono[200:-200])) < 1e-4


@pytest.mark.parametrize("mode", ["heart", "lung"])
def test_dc_impulse_and_block_boundary(mode):
    sos = bandpass_sos(mode, FS_OUT, BANDS)
    x = np.zeros(4097)
    x[[0, 256, 257, 258, 4096]] = [1, .2, -.3, .4, -.1]
    rng = np.random.default_rng(20261129)
    x += .001 * rng.standard_normal(len(x))
    for block in (1, 17, 257, 4097):
        y = filter_mono(x, mode, block_size=block)
        np.testing.assert_allclose(y, signal.sosfilt(sos, x), atol=1e-12, rtol=0)
    dc = filter_mono(np.ones(32000), mode)
    assert abs(np.mean(dc[-8000:])) < 1e-7
    state = initial_state(sos)
    _, state = filter_block(sos, x[:257], state)
    assert np.any(state != 0)


@pytest.mark.parametrize("mode,frequency", [("heart", 100), ("lung", 1000)])
def test_tone(mode, frequency):
    t = np.arange(FS_OUT) / FS_OUT
    x = .25 * np.sin(2 * np.pi * frequency * t)
    y = filter_mono(x, mode)
    _, h = signal.sosfreqz(bandpass_sos(mode, FS_OUT, BANDS), worN=[frequency], fs=FS_OUT)
    ratio = np.std(y[4000:]) / np.std(x[4000:])
    assert abs(ratio - abs(h[0])) < .002


def test_clipping_pcm16_and_wav():
    x = np.array([-2, -1, -.5, 0, .5, 1, 2], dtype=float)
    expected = [-32768, -32768, -16384, 0, 16384, 32767, 32767]
    np.testing.assert_array_equal(pcm16(x), expected)
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
        path = Path(directory) / "out.wav"
        write_wav(path, x)
        raw = path.read_bytes()
        assert raw[:4] == b"RIFF" and raw[8:12] == b"WAVE"
        assert raw[12:16] == b"fmt " and raw[36:40] == b"data"
        assert struct.unpack_from("<HHIIHH", raw, 20) == (1, 1, FS_OUT, FS_OUT * 2, 2, 16)
        assert struct.unpack_from("<I", raw, 40)[0] == len(x) * 2
        fs, readback = wavfile.read(path)
        assert fs == FS_OUT and readback.dtype == np.int16
        np.testing.assert_array_equal(readback, expected)


def test_gap_rejected():
    gap = np.zeros(100, dtype=bool)
    gap[37] = True
    with pytest.raises(ValueError, match="gián đoạn"):
        native_to_mono(np.zeros(100), FS_OUT, full_scale=1, gap_mask=gap)


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_nonfinite_rejected(value):
    x = np.zeros(100)
    x[4] = value
    with pytest.raises(ValueError):
        native_to_mono(x, FS_OUT, full_scale=1)
    with pytest.raises(ValueError):
        filter_mono(x, "heart")
    with pytest.raises(ValueError):
        pcm16(x)


@pytest.mark.parametrize("fs", [0, -1, 16000.5, "16000", True])
def test_invalid_fs(fs):
    with pytest.raises(ValueError):
        native_to_mono(np.zeros(100), fs, full_scale=1)
    with pytest.raises(ValueError):
        process_native(np.zeros(100), fs, "heart", full_scale=1)


def test_native_nyquist_and_full_pipeline():
    with pytest.raises(ValueError, match="Nyquist"):
        process_native(np.zeros(2000), 2000, "lung", full_scale=1)
    with pytest.raises(ValueError, match="Nyquist"):
        process_native(np.zeros(4000), 4000, "lung", full_scale=1)
    t = np.arange(48000) / 48000
    x = .1 * np.sin(2 * np.pi * 100 * t)
    mono, filtered = process_native(x, 48000, "heart", full_scale=1)
    assert len(mono) == len(filtered) == FS_OUT
    assert np.max(np.abs(filtered)) <= 1
