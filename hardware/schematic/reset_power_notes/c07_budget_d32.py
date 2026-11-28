"""C07 VBAT error budget recomputed for D32 divider (160k/51k) and D31 thresholds (4.0/4.1 V).
Same method and sources as C07_adc_error_budget.md (D23 version); only k, Rth and thresholds change."""
import itertools
import math

RT, RB, C, TOL, CTOL = 160e3, 51e3, 100e-9, 0.01, 0.20
ADC_MV = 10.0          # ±10 mV ATTEN2 after calibration (ESP32-S3 datasheet v2.2 p.66)
LEAK_A = 50e-9         # pad leakage sensitivity (datasheet p.65, digital pad, not an analog bound)
T_WAIT = 30e-3         # firmware settle wait (D36; 20 ms gave a 166.5 mV bound)
k = RB / (RT + RB)


def budget(vin):
    ratios = [RB * b / (RT * t + RB * b) for t, b in itertools.product((1 - TOL, 1 + TOL), repeat=2)]
    over = max(vin * (r / k - 1) for r in ratios) * 1e3
    under = min(vin * (r / k - 1) for r in ratios) * 1e3
    adc = ADC_MV / k
    leak = LEAK_A * RT * (1 + TOL) * 1e3
    rth_max = (RT * (1 + TOL)) * (RB * (1 + TOL)) / (RT * (1 + TOL) + RB * (1 + TOL))
    tau_max = rth_max * C * (1 + CTOL)
    start = vin * math.exp(-T_WAIT / tau_max) * 1e3
    static_over = over + adc + leak
    bound = max(abs(over), abs(under)) + adc + leak + start
    return dict(vin=vin, ratio_over=over, ratio_under=under, adc=adc, leak=leak,
                start=start, tau_ms=tau_max * 1e3, static_over=static_over, bound=bound)


if __name__ == "__main__":
    rows = [budget(v) for v in (4.0, 4.1)]
    # self-check: the formula reproduces the published D23 bound (129.53 mV at 4.0 V) when k=47/167
    RT, RB = 120e3, 47e3
    k = RB / (RT + RB)
    T_WAIT = 20e-3  # the published D23 bound used a 20 ms wait
    assert abs(budget(4.0)["bound"] - 129.53) < 0.05, budget(4.0)["bound"]
    print("k=51/211 =", round(51 / 211, 6))
    for r in rows:
        print(" | ".join(f"{key}={val:.2f}" for key, val in r.items()))
