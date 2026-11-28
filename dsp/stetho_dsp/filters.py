"""Butterworth BPF causal với state tường minh qua từng block."""

import numpy as np
from scipy.signal import butter, sosfilt


def bandpass_sos(mode: str, fs_hz: float, bands_hz: dict, order: int = 2) -> np.ndarray:
    """Trả SOS BPF; order=2 tạo bộ lọc tổng cộng bốn cực."""
    if mode not in bands_hz:
        raise ValueError(f"Mode không hợp lệ: {mode}")
    low, high = bands_hz[mode]
    if not (0 < low < high < fs_hz / 2):
        raise ValueError("Dải lọc phải nằm trong (0, Nyquist)")
    if order < 1:
        raise ValueError("order phải >= 1")
    return butter(order, (low, high), btype="bandpass", fs=fs_hz, output="sos")


def initial_state(sos: np.ndarray) -> np.ndarray:
    """State zero-input/zero-output cho một luồng mono mới."""
    return np.zeros((len(sos), 2), dtype=np.float64)


def filter_block(sos: np.ndarray, samples: np.ndarray, state: np.ndarray):
    """Lọc một block mono; caller giữ state trả về cho block kế tiếp."""
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or np.asarray(state).shape != (len(sos), 2):
        raise ValueError("samples phải mono 1D và state có shape (n_sections, 2)")
    return sosfilt(sos, x, zi=state)
