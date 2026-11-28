"""Hợp đồng xử lý PCM native sang WAV mono 16 kHz."""

from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

from .filters import bandpass_sos, filter_block, initial_state


FS_OUT = 16000
BANDS = {"heart": (20, 500), "lung": (50, 2000)}


def native_to_mono(samples, fs_native, *, full_scale, gain=1.0, offset=0.0,
                   gap_mask=None):
    """Scale/offset từng kênh, resample rồi lấy trung bình kênh."""
    x = np.asarray(samples)
    if x.ndim not in (1, 2) or not x.size or x.shape[0] == 0:
        raise ValueError("native phải có shape (frames[, channels]) và khác rỗng")
    if isinstance(fs_native, (bool, np.bool_)) or not isinstance(fs_native, (int, np.integer)) or fs_native <= 0:
        raise ValueError("Fs native phải là số nguyên dương")
    if not all(np.isfinite(v) for v in (full_scale, gain, offset)) or full_scale <= 0:
        raise ValueError("full_scale/gain/offset không hợp lệ")
    if gap_mask is not None:
        gaps = np.asarray(gap_mask)
        if gaps.shape != (x.shape[0],) or gaps.dtype != np.bool_:
            raise ValueError("gap_mask phải là bool theo frame native")
        if gaps.any():
            raise ValueError("Có mẫu gián đoạn; cần xử lý ở capture trước DSP")
    if not np.issubdtype(x.dtype, np.number) or not np.all(np.isfinite(x)):
        raise ValueError("native chứa mẫu không hữu hạn/không phải số")
    scaled = (x.astype(np.float64) - offset) * (gain / full_scale)
    if not np.all(np.isfinite(scaled)):
        raise ValueError("scale tạo mẫu không hữu hạn")
    if fs_native != FS_OUT:
        ratio = Fraction(FS_OUT, int(fs_native))
        scaled = signal.resample_poly(scaled, ratio.numerator, ratio.denominator, axis=0)
    mono = scaled.mean(axis=1) if scaled.ndim == 2 else scaled
    return mono


def filter_mono(samples, mode, *, block_size=257):
    """Giữ SOS state liên tục giữa các block; output float chưa cắt đỉnh."""
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or not x.size or not np.all(np.isfinite(x)):
        raise ValueError("samples phải là mono hữu hạn khác rỗng")
    if not isinstance(block_size, int) or block_size <= 0:
        raise ValueError("block_size phải nguyên dương")
    sos = bandpass_sos(mode, FS_OUT, BANDS)
    state = initial_state(sos)
    out = np.empty_like(x)
    for start in range(0, len(x), block_size):
        stop = start + block_size
        out[start:stop], state = filter_block(sos, x[start:stop], state)
    return out


def pcm16(samples):
    """Full scale đối xứng: -1 -> -32768, +1 -> +32767."""
    x = np.asarray(samples, dtype=np.float64)
    if not np.all(np.isfinite(x)):
        raise ValueError("WAV không nhận NaN/Inf")
    return np.rint(np.clip(x, -1, 1) * np.where(x < 0, 32768, 32767)).astype("<i2")


def write_wav(path, samples, fs_hz=FS_OUT):
    if fs_hz != FS_OUT:
        raise ValueError("WAV output phải 16 kHz")
    wavfile.write(Path(path), fs_hz, pcm16(samples))


def process_native(samples, fs_native, mode, *, full_scale, gain=1.0,
                   offset=0.0, gap_mask=None, block_size=257):
    if mode not in BANDS:
        raise ValueError("mode không hợp lệ")
    if isinstance(fs_native, (bool, np.bool_)) or not isinstance(fs_native, (int, np.integer)) or fs_native <= 0:
        raise ValueError("Fs native phải là số nguyên dương")
    if fs_native / 2 <= BANDS[mode][1]:
        raise ValueError("Native Nyquist không đủ cho toàn dải DSP")
    mono = native_to_mono(samples, fs_native, full_scale=full_scale,
                          gain=gain, offset=offset, gap_mask=gap_mask)
    return mono, filter_mono(mono, mode, block_size=block_size)
