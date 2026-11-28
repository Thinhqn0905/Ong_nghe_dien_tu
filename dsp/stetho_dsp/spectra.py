"""FFT biên độ một phía, Welch PSD và STFT với trục Hz."""

import numpy as np
from scipy.signal import get_window, stft, welch


def amplitude_fft(samples, fs_hz, *, window="hann", nfft=None):
    """Biên độ đỉnh của tone đúng bin, chuẩn hóa coherent gain của window."""
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or not len(x) or fs_hz <= 0:
        raise ValueError("samples phải mono 1D khác rỗng; fs_hz > 0")
    nfft = len(x) if nfft is None else int(nfft)
    if nfft < len(x):
        raise ValueError("nfft không được nhỏ hơn số mẫu")
    w = get_window(window, len(x), fftbins=True)
    spectrum = np.abs(np.fft.rfft(x * w, n=nfft)) / np.sum(w)
    if nfft % 2 == 0:
        spectrum[1:-1] *= 2
    else:
        spectrum[1:] *= 2
    return np.fft.rfftfreq(nfft, 1 / fs_hz), spectrum


def welch_psd(samples, fs_hz, *, window="hann", nperseg=1024,
              nfft=None, overlap=0.5, scaling="density"):
    """PSD/công suất phổ theo scaling SciPy; overlap là tỷ lệ [0, 1)."""
    if not (0 <= overlap < 1):
        raise ValueError("overlap phải trong [0, 1)")
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or not len(x) or fs_hz <= 0:
        raise ValueError("samples phải mono 1D khác rỗng; fs_hz > 0")
    segment = min(int(nperseg), len(x))
    if segment < 2 or (nfft is not None and nfft < segment):
        raise ValueError("nperseg/nfft không hợp lệ")
    return welch(x, fs=fs_hz, window=window, nperseg=segment,
                 noverlap=int(segment * overlap), nfft=nfft, scaling=scaling)


def stft_spectrogram(samples, fs_hz, *, window="hann", nperseg=512,
                     nfft=None, overlap=0.75, scaling="spectrum"):
    """Trả (Hz, giây, biên độ STFT); không padding ở hai đầu."""
    if not (0 <= overlap < 1):
        raise ValueError("overlap phải trong [0, 1)")
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or not len(x) or fs_hz <= 0:
        raise ValueError("samples phải mono 1D khác rỗng; fs_hz > 0")
    segment = min(int(nperseg), len(x))
    if segment < 2 or (nfft is not None and nfft < segment):
        raise ValueError("nperseg/nfft không hợp lệ")
    f, t, z = stft(x, fs=fs_hz, window=window, nperseg=segment,
                   noverlap=int(segment * overlap), nfft=nfft,
                   boundary=None, padded=False, scaling=scaling)
    return f, t, np.abs(z)
