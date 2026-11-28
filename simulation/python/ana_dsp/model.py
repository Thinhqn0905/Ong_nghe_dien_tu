"""Hàm truyền tham số cho ANA_DSP02/03; đơn vị áp suất là giả định replay."""

import numpy as np
from scipy import signal


def hpf_db(f_hz, fc_hz):
    f = np.asarray(f_hz, dtype=float)
    return -10*np.log10(1+(fc_hz/f)**2)


def coefficients(fs, fc_hz):
    if not 0 < fc_hz < fs/2:
        raise ValueError("fc ngoài Nyquist")
    return signal.bilinear(*signal.butter(1, 2*np.pi*fc_hz, "highpass", analog=True), fs=fs)


def transfer(f_hz, mic_fc_hz, coupling_poles_hz=(), adc_hpf_hz=None, gain=1.0):
    """Không thêm response đã số hóa vào mic_fc; chọn đúng một model mic."""
    f = np.asarray(f_hz, dtype=float)
    h = np.full(f.shape, complex(gain), dtype=complex)
    for fc in (mic_fc_hz, *coupling_poles_hz):
        h *= 1j*f/(fc+1j*f)
    if adc_hpf_hz is not None:
        h *= 1j*f/(adc_hpf_hz+1j*f)
    return h


def apply_poles(x, fs, mic_fc_hz, coupling_poles_hz=(), adc_hpf_hz=None, block=257):
    y = np.asarray(x, dtype=float)
    for fc in (mic_fc_hz, *coupling_poles_hz, *(() if adc_hpf_hz is None else (adc_hpf_hz,))):
        b, a = coefficients(fs, fc)
        state = np.zeros(max(len(a), len(b))-1)
        out = np.empty_like(y)
        for start in range(0, len(y), block):
            stop = min(start+block, len(y))
            out[start:stop], state = signal.lfilter(b, a, y[start:stop], zi=state)
        y = out
    return y
