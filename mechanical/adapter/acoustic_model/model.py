"""Mô hình âm học 1D (transmission-line có tổn hao nhớt-nhiệt) cho adapter V3 A/B1/B2.

Chỉ là MODEL_SIM sàng lọc hình học; không gồm đáp ứng mic/AFE (không HPF mic).
Phương pháp: ống tròn Zwikker-Kosten (hàm Bessel), ma trận ABCD nối tiếp, nhánh song song
tại junction, cavity cuối là compliance. Ống không tròn (rãnh B1) dùng bán kính thủy lực
cho tổn hao và diện tích thật cho khối lượng/compliance (xấp xỉ, ghi trong assumptions.md).
"""
import numpy as np
from scipy.special import jv

# Không khí 25 °C, 101,325 kPa
AIR = dict(rho=1.184, c=346.1, eta=1.849e-5, gamma=1.4, Pr=0.707)


def _bessel_ratio(k_a):
    return 2 * jv(1, k_a) / (k_a * jv(0, k_a))


def tube_abcd(f, length, area, perim=None, air=AIR):
    """ABCD (p, U) của ống dài `length` [m], tiết diện `area` [m²]; perim=None → ống tròn."""
    rho, c, eta, g, Pr = (air[k] for k in ("rho", "c", "eta", "gamma", "Pr"))
    w = 2 * np.pi * np.asarray(f, float)
    a = np.sqrt(area / np.pi) if perim is None else 2 * area / perim  # bán kính (thủy lực nếu không tròn)
    kv = np.sqrt(-1j * w * rho / eta) * a
    kt = np.sqrt(-1j * w * rho * Pr / eta) * a
    Zs = 1j * w * rho / (1 - _bessel_ratio(kv)) / area                 # trở kháng nối tiếp / m
    Ysh = 1j * w * area / (rho * c**2) * (1 + (g - 1) * _bessel_ratio(kt))  # dẫn nạp song song / m
    G = np.sqrt(Zs * Ysh)
    Zc = np.sqrt(Zs / Ysh)
    ch, sh = np.cosh(G * length), np.sinh(G * length)
    return np.array([[ch, Zc * sh], [sh / Zc, ch]])


def mass_abcd(f, dl, area, air=AIR):
    """Hiệu chỉnh đầu ống (inertance thuần) tại thay đổi tiết diện."""
    w = 2 * np.pi * np.asarray(f, float)
    one = np.ones_like(w, dtype=complex)
    return np.array([[one, 1j * w * air["rho"] * dl / area], [0 * one, one]])


def shunt_abcd(Y):
    one = np.ones_like(Y)
    return np.array([[one, 0 * one], [Y, one]])


def cavity_Y(f, vol, air=AIR):
    return 1j * 2 * np.pi * np.asarray(f, float) * vol / (air["rho"] * air["c"] ** 2)


def chain(mats):
    out = mats[0]
    for m in mats[1:]:
        out = np.einsum("ij...,jk...->ik...", out, m)
    return out


def leak_Y(f, d_leak, l_leak=1e-3):
    """Rò ra môi trường: ống hẹp Ø d_leak dài l_leak, đầu kia p = 0."""
    if d_leak <= 0:
        return np.zeros(len(np.atleast_1d(f)), complex)
    T = tube_abcd(f, l_leak, np.pi * d_leak**2 / 4)
    return T[1, 1] / T[0, 1]  # dẫn nạp đầu vào khi đầu kia ngắn mạch áp suất


def end_corr(a_small, a_big):
    """Hiệu chỉnh đầu Karal xấp xỉ cho bước tiết diện (m)."""
    if a_big <= a_small:
        return 0.0
    return 0.82 * a_small * (1 - 1.35 * a_small / a_big) if a_small / a_big < 0.74 else 0.0


def seg_abcd(f, seg):
    """seg: dict(kind=tube|cavity|leak, ...)."""
    k = seg["kind"]
    if k == "tube":
        return tube_abcd(f, seg["L"], seg["A"], seg.get("P"))
    if k == "mass":
        return mass_abcd(f, seg["dl"], seg["A"])
    if k == "cavity":
        return shunt_abcd(cavity_Y(f, seg["V"]))
    if k == "leak":
        return shunt_abcd(leak_Y(f, seg["d"]))
    raise ValueError(k)


def path_with_corr(segs):
    """Chèn hiệu chỉnh đầu giữa hai ống liên tiếp khác tiết diện."""
    out, prev = [], None
    for s in segs:
        if s["kind"] == "tube" and prev is not None:
            a1, a2 = np.sqrt(prev["A"] / np.pi), np.sqrt(s["A"] / np.pi)
            small, big = min(a1, a2), max(a1, a2)
            dl = end_corr(small, big)
            if dl > 0:
                out.append(dict(kind="mass", dl=dl, A=min(prev["A"], s["A"])))
        out.append(s)
        if s["kind"] == "tube":
            prev = s
    return out


def arm_response(f, arm):
    """Trả (Y_in nhìn vào nhánh, hàm p_end/p_in). Nhánh kết thúc bằng cavity kín `term_V`."""
    M = chain([seg_abcd(f, s) for s in path_with_corr(arm["segs"])])
    YL = cavity_Y(f, arm["term_V"])
    A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    Yin = (C + D * YL) / (A + B * YL)
    H = 1 / (A + B * YL)
    return Yin, H


def network(f, cfg, source):
    """cfg: upstream segs + arms (dict tên→arm). source: ('pressure',) hoặc ('volume', V_cp)."""
    f = np.asarray(f, float)
    arms = {n: arm_response(f, a) for n, a in cfg["arms"].items()}
    YJ = sum(v[0] for v in arms.values()) + sum(cavity_Y(f, v) for v in cfg.get("junction_V", []))
    up = chain([seg_abcd(f, s) for s in path_with_corr(cfg["up"])])
    A, B, C, D = up[0, 0], up[0, 1], up[1, 0], up[1, 1]
    pJ_over_pin = 1 / (A + B * YJ)
    if source[0] == "pressure":
        gain_in = np.ones_like(f, complex)                       # p_in = p_s
    else:
        Yin_up = (C + D * YJ) / (A + B * YJ)
        gain_in = 1 / (cavity_Y(f, source[1]) + Yin_up)          # p_in / U_s
    return {n: gain_in * pJ_over_pin * v[1] for n, v in arms.items()}
