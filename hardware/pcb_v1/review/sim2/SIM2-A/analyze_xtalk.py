"""SIM2-A buoc 3: hau xu ly crosstalk. Lay mau ADC (modulator 1.024 MHz, pha phi quet), uoc luong DC/aliasing trong 0-8 kHz."""
import sys, os, json, numpy as np
RUN = sys.argv[1]; FM = 1.024e6; TM = 1 / FM; FS = 16e3
CMJ = json.load(open(os.path.join(RUN, "crosstalk_pcb.json")))
out = {"pcb": CMJ["pairs"], "meta": CMJ["meta"], "sim": {}}
band = np.sqrt(7260 / (FM / 2))     # ti le cong suat trong bang 0-7.26 kHz / (0-512 kHz)
for nm in ("BCLK+MCLK_tr2ns", "BCLK+MCLK_tr5ns", "WS_tr2ns", "WS_tr5ns", "DOUT_tr2ns", "DOUT_tr5ns"):
    p = os.path.join(RUN, f"xtalk_{nm}.npz")
    if not os.path.exists(p): continue
    a = np.load(p)["a"]; t = a[:, 0]
    per = {"BCLK+MCLK": TM, "WS": 1 / FS, "DOUT": 1 / 512e3}[nm.split("_")[0]]
    nper = 2 if nm.startswith("WS") else 4
    t1 = t[-1]; t0 = t1 - nper * per; m = (t >= t0)
    tg = np.arange(t0, t1, 0.1e-9); r = {}
    for i, n in ((1, "ADC_in(VINL-VREF)"), (3, "AMP_OUT"), (4, "AFE_IN"), (5, "VREF")):
        y = np.interp(tg, t[m], a[m, i]); y -= np.mean(y); r[n] = dict(pkpk_uV=float((y.max() - y.min()) * 1e6), rms_uV=float(np.sqrt(np.mean(y ** 2)) * 1e6))
    y = np.interp(tg, t[m], a[m, 1]); y -= np.mean(y)
    # lay mau o 1.024 MHz voi pha phi (quet 0..TM); dac so tuong duong sau decimation = trung binh tren cac mau (chuoi chu ky 1/fs -> DC)
    ph = np.arange(0, TM, 0.5e-9); idx = lambda phi: np.round((phi + np.arange(0, nper * per, TM)) / 0.1e-9).astype(int)
    vs = []; sl = []; vq = []
    dydt = np.gradient(y, 0.1e-9)
    for phi in ph:
        ii = idx(phi); ii = ii[ii < len(y)]; vs.append(np.mean(y[ii])); vq.append(np.sqrt(np.mean(y[ii] ** 2))); sl.append(np.sqrt(np.mean(dydt[ii] ** 2)))
    vs = np.array(vs); sl = np.array(sl); vq = np.array(vq)
    r['sample_rms_uV'] = dict(max_over_phase=float(vq.max() * 1e6), median=float(np.median(vq) * 1e6))
    r["sample_DC_offset_uV"] = dict(max_abs_over_phase=float(np.max(np.abs(vs)) * 1e6), rms_over_phase=float(np.sqrt(np.mean(vs ** 2)) * 1e6))
    r["slope_Vps_rms_at_samples"] = dict(max_over_phase=float(sl.max()), median=float(np.median(sl)))
    # nhieu do jitter tuong doi giua canh nan nhan va lay mau: sigma_err = slope * sigma_j ; trong bang 0-7.26k: * sqrt(7260/512k)
    r["jitter_inband_noise_uV"] = {f"{sj*1e12:.0f}ps": dict(worst_phase=float(sl.max() * sj * band * 1e6), median_phase=float(np.median(sl) * sj * band * 1e6)) for sj in (50e-12, 200e-12, 1000e-12)}
    # DOUT: du lieu ngau nhien, xac suat chuyen 0.5 -> sai so moi mau = +-A (A = bien do mau tai pha phi) ngau nhien: pho trang trong 0-fm/2
    if nm.startswith("DOUT"):
        r["DOUT_random_data_inband_uV"] = dict(worst_phase=float(vq.max() * np.sqrt(0.5) * band * 1e6), median_phase=float(np.median(vq) * np.sqrt(0.5) * band * 1e6))
    out["sim"][nm] = r
json.dump(out, open(os.path.join(RUN, "xtalk_results.json"), "w"), indent=1)
for k, v in out["sim"].items(): print(k, json.dumps(v)[:700])
