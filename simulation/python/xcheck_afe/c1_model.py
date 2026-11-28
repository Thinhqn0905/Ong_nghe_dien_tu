"""Mô hình nút độc lập của A1 theo D-V2-08."""

import itertools

import numpy as np
from scipy.integrate import simpson

import model


FS = 16000
MIC_CORNER_HZ = 20
CIN_F = COUT_F = 2.2e-6
RBIAS_OHM = 100_000
RG_OHM = 1000
RISO_OHM = 100
CAA_F = 10e-9
A0 = 100_000
GBW_HZ = 10e6
ROUT_OHM = 50
REF_DIVIDER_EQ_OHM = 10_000 / 2
REF_CAP_F = 47e-6


def highpass(f, corner):
    return 1j * f / (corner + 1j * f)


def solve(f, gain, cap_scale=1, bias_scale=1, adc_scale=1, aa_scale=1):
    """Mỗi cột vế phải là một kích thích độc lập, mỗi hàng là một nút."""
    f = np.atleast_1d(f)
    s = 2j * np.pi * f
    source_y = 1 / (model.MIC_OUT_PLUS_OHM + 1 / (s * CIN_F * cap_scale))
    bias_y = 1 / (RBIAS_OHM * bias_scale)
    iso_y = 1 / RISO_OHM
    coupling_y = s * COUT_F * cap_scale
    adc_y = 1 / (model.ADC_INPUT_OHM * adc_scale)
    amp_y = 1 / ROUT_OHM
    open_loop = A0 / (1 + s * A0 / (2 * np.pi * GBW_HZ))
    plus, minus, out, aa, adc = range(5)
    sources = ("signal", "opamp", "rf", "rg", "bias_r", "input_current", "reference", "aa_r")
    signal, opamp, rf, rg, bias_r, current, reference, aa_r = range(len(sources))
    a = np.zeros((f.size, 5, 5), dtype=complex)
    b = np.zeros((f.size, 5, len(sources)), dtype=complex)
    a[:, plus, plus] = source_y + bias_y
    b[:, plus, signal] = source_y
    b[:, plus, bias_r] = b[:, plus, reference] = bias_y
    b[:, plus, current] = 1
    if gain == 1:
        a[:, minus, minus], a[:, minus, out] = 1, -1
        feedback_y = 0
    else:
        feedback_y = 1 / ((gain - 1) * RG_OHM)
        ground_y = 1 / RG_OHM
        a[:, minus, minus] = feedback_y + ground_y
        a[:, minus, out] = -feedback_y
        b[:, minus, rf] = feedback_y
        b[:, minus, rg] = b[:, minus, reference] = ground_y
        b[:, out, rf] = -feedback_y
    a[:, out, plus] = -amp_y * open_loop
    a[:, out, minus] = amp_y * open_loop - feedback_y
    a[:, out, out] = amp_y + feedback_y + iso_y
    a[:, out, aa] = a[:, aa, out] = -iso_y
    b[:, out, opamp] = amp_y * open_loop
    b[:, out, aa_r], b[:, aa, aa_r] = -iso_y, iso_y
    a[:, aa, aa] = iso_y + s * CAA_F * aa_scale + coupling_y
    a[:, aa, adc] = a[:, adc, aa] = -coupling_y
    a[:, adc, adc] = adc_y + coupling_y
    h = np.linalg.solve(a, b)[:, adc, :] * highpass(f, FS * model.ADC_HPF_RATIO)[:, None]
    return dict(zip(sources, h.T))


def loss_20_100(**scales):
    at_20, at_100 = np.abs(solve([20, 100], 10, **scales)["signal"])
    return 20 * np.log10(at_20 / at_100)


def corners():
    for cap, bias, adc, aa in itertools.product((0.5, 0.8, 1.2), (0.99, 1.01),
                                                (0.5, 1, 1.5), (0.8, 1.2)):
        yield (cap, bias, adc, aa), loss_20_100(cap_scale=cap, bias_scale=bias,
                                              adc_scale=adc, aa_scale=aa)


def noise(lo, hi, flicker, adc_multiplier):
    f = np.geomspace(lo, hi, 1201)
    h = solve(f, 10)
    power = {name: np.abs(transfer)**2 for name, transfer in h.items()}
    white = model.E_WHITE_V_SQRT_HZ**2 * (1 + flicker / f)
    ref_lp_sq = 1 / (1 + (2 * np.pi * f * REF_DIVIDER_EQ_OHM * REF_CAP_F)**2)
    thermal = 4 * model.BOLTZMANN_J_PER_K * model.TEMPERATURE_K
    adc_proxy = (adc_multiplier * model.ADC_FULL_SCALE_VRMS * 10**(-99 / 20))**2 / 20000
    psd = {
        "opamp": power["opamp"] * white,
        "feedback_r": thermal * RG_OHM * (9 * power["rf"] + power["rg"]),
        "bias_r": thermal * RBIAS_OHM * power["bias_r"],
        "source_r_extra": thermal * model.MIC_OUT_PLUS_OHM * power["signal"],
        "input_current": (3e-15)**2 * power["input_current"],
        "reference_correlated": (white + thermal * REF_DIVIDER_EQ_OHM * ref_lp_sq) * power["reference"],
        "aa_r": thermal * RISO_OHM * power["aa_r"],
        "adc_proxy": np.full(f.shape, adc_proxy),
    }
    uv_sq = {name: simpson(values, x=f) * (1e6 / 10)**2 for name, values in psd.items()}
    afe = sum(value for name, value in uv_sq.items() if name != "adc_proxy")
    return {**{name: np.sqrt(value) for name, value in uv_sq.items()},
            "afe_without_adc": np.sqrt(afe), "total_electronics": np.sqrt(sum(uv_sq.values()))}
