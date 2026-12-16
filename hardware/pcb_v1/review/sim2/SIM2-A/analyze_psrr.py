"""SIM2-A buoc 4: PSRR voi gon gia dinh. Profile (GIA DINH, xem bao cao): BLE event = xung chu nhat rong w=2 ms, chu ky T=7.5/20/50 ms; USB 1 kHz & 8 kHz; SMPS 100 kHz."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
RUN = sys.argv[1]; Z = np.load(os.path.join(RUN, "ac_lt_raw.npz")); R = json.load(open(os.path.join(RUN, "ac_results.json")))
tag = "R1_100k"; f = Z[f"f_{tag}"]; FS = 16e3
P5 = lambda x: np.interp(x, f, np.abs(Z[f"P5adc_{tag}"])); P33 = lambda x: np.interp(x, f, np.abs(Z[f"P33adc_{tag}"]))
Vref_sig = R[tag]["Vsig94_mVrms"] * 1e-3; noiseA = R[tag]["noise_A_20_7260_uV"]["total_incl_fold"] * 1e-6
spl = lambda v: 94 + 20 * np.log10(max(v, 1e-30) / Vref_sig)
def pulse_train(Vpp, w, T, P, nh=2000):
    out = []; 
    for n in range(1, nh):
        fn = n / T
        if fn > 7260: break
        a = 2 * Vpp / (n * np.pi) * abs(np.sin(np.pi * n * w / T))   # bien do hai hoa n
        out.append((fn, a / np.sqrt(2) * float(P(fn)) * float(np.ravel(dec_h(fn, FS))[0])))
    arr = np.array(out); return float(np.sqrt(np.sum(arr[:, 1] ** 2))), float(np.sqrt(np.sum((arr[:, 1] * AW(arr[:, 0])) ** 2)))
res = {"assumptions": dict(BLE_pulse_width_ms=2.0, V3V3_pp_mV=20.0, V5_pp_mV=50.0, USB_1kHz_mVpp=10.0, USB_8kHz_mVpp=5.0, SMPS_100kHz_mVpp=50.0)}
for T in (7.5e-3, 20e-3, 50e-3):
    r3 = pulse_train(0.020, 2e-3, T, P33); r5 = pulse_train(0.050, 2e-3, T, P5)
    res[f"BLE_T{T*1e3:g}ms"] = dict(f_Hz=1 / T, adc_3V3_rms_uV_flat=r3[0] * 1e6, adc_3V3_rms_uV_A=r3[1] * 1e6, SPL_eq_3V3_dBSPL_flat=spl(r3[0]), SPL_eq_3V3_dBA=spl(r3[1]),
                                    adc_5V_rms_uV_flat=r5[0] * 1e6, adc_5V_rms_uV_A=r5[1] * 1e6, SPL_eq_5V_dBSPL_flat=spl(r5[0]), SPL_eq_5V_dBA=spl(r5[1]))
usb = {}
for fr, vpp in ((1000.0, 0.010), (8000.0, 0.005), (100e3, 0.050)):
    v = vpp / 2 / np.sqrt(2) * P5(fr) * (1.0 if fr <= 7260 else float(np.ravel(dec_h(fr, FS))[0])); usb[f"{fr:g}Hz"] = dict(adc_uV=v * 1e6, in_band=bool(fr <= 7260), SPL_eq_flat=spl(v), note="ngoai bang: nhan them -65 dB loc decimation (bao thu)" if fr > 7260 else "")
res["USB_5V"] = usb
# do nhay don vi: 1 mVrms sine tai rail -> SPL tuong duong
res["SPL_eq_per_1mVrms_rail"] = {str(x): dict(from_5V=spl(1e-3 * P5(x)), from_3V3=spl(1e-3 * P33(x))) for x in (20, 50, 100, 217, 1000, 4000)}
res["noise_floor_A_uV"] = noiseA * 1e6; res["noise_floor_dBSPL_A"] = spl(noiseA)
# ripple cho phep de nhieu do <= 1/3 san nhieu (SPL tuong duong <= san - 9.5 dB)
tgt = noiseA / 3
res["allowed_rms_mV_for_0.33xnoise"] = {str(x): dict(on_5V=tgt / P5(x) * 1e3, on_3V3=tgt / P33(x) * 1e3) for x in (20, 100, 217, 1000, 4000)}
json.dump(res, open(os.path.join(RUN, "psrr_profiles.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
