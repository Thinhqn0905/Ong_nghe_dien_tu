"""SIM2-A: xu ly AC/nhieu/headroom/PSRR -> ac_results.json + hinh. Dung: python analyze_ac.py RUNDIR"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
RUN = sys.argv[1]; Z = np.load(os.path.join(RUN, "ac_lt_raw.npz")); FS = 16000.0; FM = 64 * FS
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-30))
SENS = 10 ** (-38 / 20)         # V rms / Pa, SE, 94 dB SPL (DS-000139 tr.3, typ)
E_MIC_A = 2.512e-6              # nhieu mic A-wt SE = -38 dBV - 74 dB = -112 dBV (SNR 74 dBA SE, tr.3)
FS_ADC_PK = lambda vcc: 0.3 * vcc  # 0.6*VCC p-p (SLES177B tr.6)
E_ADC_A = (0.3 * 5 / np.sqrt(2)) / 10 ** (99 / 20)   # = 11.9 uV A-wt @ fs48k (S/N 99 dB typ, tr.6)
fg = np.arange(1.0, 8000.0, 1.0)                     # luoi tuyen tinh cho tich phan
fw = np.arange(20.0, 20000.0, 1.0); NBWA = np.sqrt(np.trapezoid(AW(fw) ** 2, fw))
e_mic = E_MIC_A / NBWA; e_adc = E_ADC_A / NBWA     # mat do pho phang (V/rtHz)
out = dict(e_mic_nV=e_mic * 1e9, e_adc_nV=e_adc * 1e9, NBW_A_Hz=float(NBWA), mic_fit=dict(fc=MIC_P[0], f0=MIC_P[1], Q=MIC_P[2], rmse_dB=MIC_RMSE))
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
for tag in ("R1_100k", "R1_10k"):
    f = Z[f"f_{tag}"]; Hadc = Z[f"Hadc_{tag}"]; Hs = lambda x: np.interp(x, f, np.abs(Hadc))
    G1k = float(Hs(1000.0)); res = {}
    Hhpf = lambda x: (1j * x / 0.304) / (1 + 1j * x / 0.304)
    # --- dap ung end-to-end (10 Hz-8 kHz), tuong doi 1 kHz
    fe = np.unique(np.concatenate([np.geomspace(10, 8000, 300), [20, 50, 100, 200, 500, 1000, 2000, 4000, 7000, 7260, 8000]]))
    Hafe = np.interp(fe, f, Hadc.real) + 1j * np.interp(fe, f, Hadc.imag)
    Htot = mic_h(fe) * Hafe * dec_h(fe, FS) * Hhpf(fe)
    Hrel = db(Htot) - db(Htot[np.argmin(abs(fe - 1000))])
    res["resp_dB_re_1k"] = {str(int(x)): float(np.interp(x, fe, Hrel)) for x in (10, 20, 50, 100, 200, 500, 1000, 2000, 4000, 6000, 7000, 7260, 8000)}
    k3 = lambda cond: float(fe[np.where(cond)[0][0]])
    res["f_lo_3dB"] = k3((Hrel > -3) & (fe > 1)); w_ = np.where((Hrel < -3) & (fe > 1000))[0]; res["f_hi_3dB"] = float(fe[w_[0]]) if len(w_) else None
    res["G_afe_1k_dB"] = float(db(G1k)); res["G_afe_1k"] = G1k
    res["afe_hp_3dB_Hz"] = float(f[np.where((np.abs(Hadc) > G1k * 0.7071) & (f > 0.1))[0][0]])
    # --- nhieu
    fn = Z[f"fn_{tag}"]; on = Z[f"on_{tag}"]
    Safe = np.interp(fg, fn, on ** 2)
    Hm = np.interp(fg, f, np.abs(Hadc)); Smic = (e_mic * Hm) ** 2
    # luoi cao tan cho gap (mic + AFE den 10 MHz)
    fh = np.geomspace(1, 1e7, 4000); Shi = np.interp(fh, fn, on ** 2) + (e_mic * np.interp(fh, f, np.abs(Hadc))) ** 2
    fout = fg
    Sfold = fold_noise(fh, Shi, FS, FM, fout)       # mic+AFE sau AA, lay mau, loc, gap
    taps = dec_filter(FS); Hd = dec_h(fg, FS, taps)
    Sadc = e_adc ** 2 * Hd ** 2
    Stot = Sfold + Sadc
    Spar = dict(mic=Smic * Hd ** 2, afe=Safe * Hd ** 2, adc=Sadc)
    band = lambda S, lo, hi, w=None: float(np.sqrt(np.trapezoid((S * (AW(fg) ** 2 if w else 1))[(fg >= lo) & (fg <= hi)], fg[(fg >= lo) & (fg <= hi)])))
    Vsig94 = SENS * G1k
    res["Vsig94_mVrms"] = Vsig94 * 1e3; res["Vsig94_dBFS"] = float(db(Vsig94 * np.sqrt(2) / FS_ADC_PK(5.0)))
    res["noise_A_20_7260_uV"] = {k: band(v, 20, 7260, True) * 1e6 for k, v in Spar.items()}
    res["noise_A_20_7260_uV"]["total_incl_fold"] = band(Stot, 20, 7260, True) * 1e6
    res["noise_A_20_7260_uV"]["fold_extra_uV"] = float(np.sqrt(max(res["noise_A_20_7260_uV"]["total_incl_fold"] ** 2 - sum(res["noise_A_20_7260_uV"][k] ** 2 for k in ("mic", "afe", "adc")), 0)))
    res["SNR_dBA_20_7260"] = float(db(Vsig94 / (res["noise_A_20_7260_uV"]["total_incl_fold"] * 1e-6)))
    res["EIN_dBA_SPL_20_7260"] = 94 - res["SNR_dBA_20_7260"]
    nh = band(Stot, 20, 200); res["noise_20_200_unweighted_uV"] = nh * 1e6
    res["SNR_heart_20_200_dB_vs94SPL_1k_ref"] = float(db(Vsig94 / nh)); res["EIN_20_200_dBSPL_flat"] = 94 - res["SNR_heart_20_200_dB_vs94SPL_1k_ref"]
    # EIN tai 20-200 Hz neu tinh theo dap ung mic tai tan so (tin hieu am hoc bi mic cat o thap)
    Gmic_f = np.abs(mic_h(fg)) * Hm * Hd
    Sin = Stot / (SENS * Gmic_f) ** 2
    res["EIN_20_200_dBSPL_with_mic_rolloff"] = float(94 + db(np.sqrt(np.trapezoid(Sin[(fg >= 20) & (fg <= 200)], fg[(fg >= 20) & (fg <= 200)])) / 1.0) )  # Pa tuong duong -> dB SPL
    # --- headroom
    vcc = {"nom": 5.0, "VCC4.75": 4.75, "VCC5.25": 5.25}
    hr = {}
    for nm, v in vcc.items():
        hr[f"clip_ADC_dBSPL_{nm}"] = float(94 + db(FS_ADC_PK(v) / (np.sqrt(2) * Vsig94)))
    hr["clip_ADC_dBSPL_worst(mic+2dB,gain+0.2dB,VCC4.75)"] = hr["clip_ADC_dBSPL_VCC4.75"] - 2 - 0.2
    hr["clip_opamp_dBSPL(2.48Vpk swing, nom)"] = float(94 + db(2.48 / (np.sqrt(2) * Vsig94)))
    hr["dBFS_at"] = {str(L): float(db(np.sqrt(2) * Vsig94 * 10 ** ((L - 94) / 20) / FS_ADC_PK(5.0))) for L in (94, 110, 120)}
    hr["ADC_pk_V_at"] = {str(L): float(np.sqrt(2) * Vsig94 * 10 ** ((L - 94) / 20)) for L in (94, 110, 120)}
    res["headroom"] = hr
    # --- PSRR
    ps = {}
    for nm, key in (("5V_ANA->ADC", f"P5adc_{tag}"), ("5V_ANA->AMP_OUT", f"P5amp_{tag}"), ("3V3_CART->ADC", f"P33adc_{tag}"), ("3V3_CART->AMP_OUT", f"P33amp_{tag}")):
        P = Z[key]; ps[nm] = {str(x): float(db(np.interp(x, f, np.abs(P)))) for x in (20, 50, 100, 217, 500, 1000, 4000, 8000)}
    res["PSRR_dB_V_per_V"] = ps
    res["_Hadc_dB"] = None; out[tag] = res
    if tag == "R1_100k":
        ax[0].semilogx(fe, Hrel, label="end-to-end (mic fit x AFE x PCM1808 fs=16k)"); ax[0].semilogx(fe, db(mic_h(fe)), "--", label="mic fit")
        ax[0].semilogx(fe, db(Hafe) - db(Hafe[np.argmin(abs(fe - 1000))]), ":", label="AFE")
        ax[0].set_ylim(-12, 4); ax[0].grid(True, which="both"); ax[0].legend(fontsize=7); ax[0].set_title("Dap ung (dB re 1 kHz)"); ax[0].set_xlabel("Hz")
        ax[1].loglog(fg, np.sqrt(Stot) * 1e9, label="tong"); [ax[1].loglog(fg, np.sqrt(v) * 1e9, "--", label=k) for k, v in Spar.items()]
        ax[1].set_title("Mat do nhieu tai ADC (nV/rtHz)"); ax[1].legend(fontsize=7); ax[1].grid(True, which="both"); ax[1].set_xlabel("Hz")
        ax[2].semilogx(f, db(Z[f"P5adc_{tag}"]), label="5V_ANA->ADC"); ax[2].semilogx(f, db(Z[f"P33adc_{tag}"]), label="3V3_CART->ADC (mic PSRR -45 dB)")
        ax[2].set_xlim(1, 1e5); ax[2].grid(True, which="both"); ax[2].legend(fontsize=7); ax[2].set_title("PSRR (dB V/V)")
plt.tight_layout(); plt.savefig(os.path.join(RUN, "ac_summary.png"), dpi=110)
json.dump(out, open(os.path.join(RUN, "ac_results.json"), "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float)[:6000])
