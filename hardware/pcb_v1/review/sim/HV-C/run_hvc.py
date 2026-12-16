"""HV-C runner: python run_hvc.py  -> tao deck (cung thu muc), chay ngspice, ghi ket qua vao
E:/PROJECTS/ongnghe/temp/runs/<UTC>_HWV1_HV-C/ (+manifest.json), file lon vao temp/scratch/HV-C/."""
import os, sys, re, json, math, hashlib, subprocess, datetime, platform
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hvc_models import afe, deck
REPO = os.path.abspath(os.path.join(HERE, "../../../../.."))
TEMP = "E:/PROJECTS/ongnghe/temp"
UTC = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
RUN = f"{TEMP}/runs/{UTC}_HWV1_HV-C"; SCR = f"{TEMP}/scratch/HV-C"
os.makedirs(RUN); os.makedirs(SCR, exist_ok=True)
R = {}  # ket qua tong hop -> results.json

def sh(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def run(name, body, ctl):
    cir = f"{HERE}/{name}.cir"; open(cir, "w").write(deck(name, body, ctl))
    log = f"{RUN}/{name}.log"
    p = subprocess.run([sys.executable, f"{HERE}/ng.py", cir, log], capture_output=True, text=True)
    if p.returncode: print(p.stdout[-3000:]); raise SystemExit(f"{name} fail")
    txt = open(log, encoding="utf8").read()
    return {m.group(1): float(m.group(2)) for m in re.finditer(r"^(\w+)\s+=\s+([-+0-9.e]+)", txt, re.M)}, txt
def load(f): return np.loadtxt(f)

# ---------- 1. AC ----------
for tag, fhp, r1 in (("afe", 1e-3, "100k"), ("mic20", 20, "100k"), ("mic20_R1_10k", 20, "10k")):
    n = f"ac_{tag}"
    ctl = f"""op
print v(vmid) v(vbias) v(afe_in) v(amp_out) v(adc_l) v(vref) v(mic_p)
ac dec 40 0.01 10Meg
wrdata {SCR}/{n}.dat vdb(mic_p) vdb(afe_in) vdb(amp_out) vdb(adc_l) vp(adc_l) vp(amp_out)
"""
    m, txt = run(n, afe(mic_sig="DC 0 AC 1", mic_fhp=fhp, r1=r1), ctl)
    op = dict(re.findall(r"^(v\(\w+\))\s+=\s+([-+0-9.e]+)", txt, re.M))
    d = load(f"{SCR}/{n}.dat"); f = d[:, 0]
    cols = {k: d[:, 1 + 2 * i] for i, k in enumerate(["mic_p", "afe_in", "amp_out", "adc_l", "ph_adc", "ph_amp"])}
    g = lambda c, x: float(np.interp(math.log10(x), np.log10(f), cols[c]))
    gm = g("adc_l", 1000)
    def cross(c, lvl, lo, hi):  # tan so thap nhat trong [lo,hi]
        mk = (f >= lo) & (f <= hi); ff = f[mk]; y = cols[c][mk] - lvl
        idx = np.where(np.sign(y[:-1]) != np.sign(y[1:]))[0]
        if not len(idx): return None
        i = idx[0]; return float(10 ** np.interp(0, [y[i], y[i+1]] if y[i+1] > y[i] else [y[i+1], y[i]], [math.log10(ff[i]), math.log10(ff[i+1])] if y[i+1] > y[i] else [math.log10(ff[i+1]), math.log10(ff[i])]))
    pk = cols["adc_l"].max(); ipk = int(cols["adc_l"].argmax())
    R[n] = dict(op={k: float(v) for k, v in op.items()}, gain_dB_1k=gm,
        gain_dB={str(x): g("adc_l", x) for x in (1, 5, 10, 20, 50, 100, 300, 1000, 2000, 5000, 7000, 20000, 100000, 1e6)},
        phase_deg_adc={str(x): math.degrees(g("ph_adc", x)) for x in (20, 100, 1000, 2000)},
        fc_low_Hz=cross("adc_l", gm - 3, 0.01, 1000), fc_high_Hz=cross("adc_l", gm - 3, 1000, 1e7),
        peak_dB_over_1k=float(pk - gm), f_peak_Hz=float(f[ipk]),
        amp_out_gain_dB_1k=g("amp_out", 1000), afe_in_gain_dB_1k=g("afe_in", 1000),
        droop_20Hz_dB=g("adc_l", 20) - gm, droop_2kHz_dB=g("adc_l", 2000) - gm, droop_7kHz_dB=g("adc_l", 7000) - gm)
    print(n, json.dumps(R[n], indent=1)[:1500])

# ---------- 2. PSRR 5V_ANA ----------
ctl = f"""ac dec 20 0.1 1Meg
wrdata {SCR}/ac_psrr.dat vdb(amp_out) vdb(adc_l) vdb(vmid) vdb(vref) vdb(vbias) vdb(adcd)
"""
run("ac_psrr", afe(vana_src="DC 5 AC 1", mic_sig="DC 0 AC 0"), ctl)
d = load(f"{SCR}/ac_psrr.dat"); f = d[:, 0]
R["psrr_5vana_dB"] = {nm: {str(x): float(np.interp(math.log10(x), np.log10(f), d[:, 1 + 2 * i])) for x in (1, 10, 50, 100, 217, 1000, 10000, 100000)}
                      for i, nm in enumerate(["amp_out", "adc_l", "vmid", "vref", "vbias", "adc_minus_vref"])}

# ---------- 3. TRAN headroom ----------
SENS_RMS = 10 ** (-38 / 20)  # V rms @ 1 Pa (94 dB SPL), OUTPUT+ single-ended
R["tran_spl"] = {}
for spl in (94, 100, 105, 110, 112, 114, 117, 120, 123):
    A = SENS_RMS * math.sqrt(2) * 10 ** ((spl - 94) / 20)
    n = f"tran_spl{spl}"
    ctl = f"""tran 5u 60m
meas tran adc_max max v(adcd) from=40m to=60m
meas tran adc_min min v(adcd) from=40m to=60m
meas tran amp_max max v(amp_out) from=40m to=60m
meas tran amp_min min v(amp_out) from=40m to=60m
meas tran vbias_pp pp v(vbias) from=40m to=60m
meas tran mic_max max v(mic_p) from=40m to=60m
meas tran mic_min min v(mic_p) from=40m to=60m
"""
    m, _ = run(n, afe(mic_sig=f"SIN(0 {A} 1k)"), ctl)
    m["mic_emf_pk_V"] = A; R["tran_spl"][str(spl)] = m
    print(spl, {k: round(v, 4) for k, v in m.items()})

# ---------- 4. NOISE ----------
RN1 = 60.4  # 1 nV/rtHz @300K
for tag, rnm in (("mic1nV", RN1), ("nomic", 1e-6)):
    n = f"noise_{tag}"
    ctl = f"""noise v(adc_l,vref) Vsig dec 40 10 10Meg
setplot noise1
wrdata {SCR}/{n}.dat onoise_spectrum
"""
    run(n, afe(mic_sig="DC 0 AC 1", rnm=rnm), ctl)

# ---------- 5. STARTUP ----------
ramp = "PWL(0 0 1m 5)"; ramp3 = "PWL(0 0 1m 3.3)"
R["startup"] = {}
cases = {"as_built": {}, "C2_derated_11u": dict(c2="11u"), "R1_10k": dict(r1="10k"), "R1_22k": dict(r1="22k"),
         "rref_1k": dict(rref="1k"), "rref_10k": dict(rref="10k")}
for tag, kw in cases.items():
    n = f"start_{tag}"
    ctl = f"""tran 0.5m 14 0 2m
wrdata {SCR}/{n}.dat v(vmid) v(vbias) v(afe_in) v(amp_out) v(adc_l) v(vref)
"""
    run(n, afe(vana_src=ramp, v33_src=ramp3, mic_sig="DC 0", **kw), ctl)
    d = load(f"{SCR}/{n}.dat"); t = d[:, 0]
    V = {k: d[:, 1 + 2 * i] for i, k in enumerate(["vmid", "vbias", "afe_in", "amp_out", "adc_l", "vref"])}
    def settle(y, tgt, tol):
        bad = np.where(np.abs(y - tgt) > tol)[0]
        return float(t[bad[-1] + 1]) if len(bad) and bad[-1] + 1 < len(t) else (0.0 if not len(bad) else None)
    def tcl(sig, tgt, tol):
        return settle(V[sig], tgt, tol)
    R["startup"][tag] = dict(
        vmid_final=float(V["vmid"][-1]), vref_final=float(V["vref"][-1]),
        t_vmid_1pct=tcl("vmid", 2.5, 0.025), t_vref_1pct=tcl("vref", 2.5, 0.025),
        t_vbias_1pct=tcl("vbias", 2.5, 0.025),
        t_amp_out_within_50mV=settle(V["amp_out"] - V["vbias"], 0, 0.05),
        t_amp_out_within_5mV=settle(V["amp_out"] - V["vbias"], 0, 0.005),
        t_adc_in_within_5mV_of_vref=settle(V["adc_l"] - V["vref"], 0, 0.005),
        t_amp_out_within_500mV=settle(V["amp_out"] - V["vbias"], 0, 0.5),
        t_last_rail_clip=(lambda b: float(t[b[-1]]) if len(b) else 0.0)(np.where((t > 0.05) & ((V["amp_out"] < 0.05) | (V["amp_out"] > 4.95)))[0]),
        amp_out_min=float(V["amp_out"].min()), amp_out_max=float(V["amp_out"].max()),
        adc_dev_max_V=float(np.abs(V["adc_l"] - V["vref"]).max()), afe_in_at_14s=float(V["afe_in"][-1]))
    print(tag, R["startup"][tag])

# ---------- noise post-processing ----------
def aw(f):  # IEC 61672 A-weighting (dB->linear)
    f2 = f ** 2
    ra = 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra / (12194 ** 2 * 1000 ** 4 / ((1000 ** 2 + 20.6 ** 2) * np.sqrt((1000 ** 2 + 107.7 ** 2) * (1000 ** 2 + 737.9 ** 2)) * (1000 ** 2 + 12194 ** 2)))
def integ(f, S2, lo, hi, w=None):
    ff = np.logspace(math.log10(lo), math.log10(hi), 4000)
    s = np.interp(np.log10(ff), np.log10(f), S2)
    if w is not None: s = s * w(ff) ** 2
    return float(math.sqrt(np.trapz(s, ff)))
a = load(f"{SCR}/noise_mic1nV.dat"); b = load(f"{SCR}/noise_nomic.dat")
f = a[:, 0]; Sa = a[:, 1] ** 2; Sb = b[:, 1] ** 2; Smic = np.maximum(Sa - Sb, 1e-60)   # mic phan (1nV/rtHz)
# chuan hoa nhieu mic theo datasheet: SE noise = -38 dBV - 74 dB = -112 dBV(A) = 2.512 uV rms (20Hz-20kHz A-wt)
mic_A_target = 10 ** (-112 / 20)
# nhieu mic phang tai OUTPUT+ la En (V/rtHz), den ADC qua H(f)^2: Smic(1nV) tuong ung En=1nV
ffl = np.logspace(math.log10(20), math.log10(20000), 4000)
Aint = math.sqrt(np.trapz(aw(ffl) ** 2, ffl))        # sqrt(int A^2 df) tai mic
En = mic_A_target / Aint                              # V/rtHz phang tuong duong
scale = (En / 1e-9) ** 2
Smic *= scale
ADC_FS_RMS = 1.5 / math.sqrt(2); adc_noise_A = ADC_FS_RMS / 10 ** (99 / 20)   # SNR 99 dB typ (A-wt) so voi FS 3Vpp
out = dict(En_mic_flat_nV=En * 1e9, adc_noise_A_uV=adc_noise_A * 1e6, aw_int=Aint)
for band, (lo, hi) in {"20-20k": (20, 20000), "20-7.26k": (20, 7260)}.items():
    r = {}
    for nm, S in (("mic", Smic), ("opamp_R", Sb), ("afe_total", Smic + Sb)):
        r[nm + "_uV_unw"] = integ(f, S, lo, hi) * 1e6
        r[nm + "_uV_A"] = integ(f, S, lo, hi, aw) * 1e6
    sig = SENS_RMS * 10 ** (19.97 / 20)             # 94 dB SPL tai ADC (rms)
    adcn = adc_noise_A * 1e6
    for k in ("A",):
        tot = math.sqrt(r["afe_total_uV_A"] ** 2 + adcn ** 2)
        r["system_noise_uV_A"] = tot
        r["SNR_dBA_94dBSPL_system"] = 20 * math.log10(sig * 1e6 / tot)
        r["SNR_dBA_94dBSPL_mic_only"] = 20 * math.log10(sig * 1e6 / r["mic_uV_A"])
        r["SNR_dBA_94dBSPL_afe_only"] = 20 * math.log10(sig * 1e6 / r["afe_total_uV_A"])
        r["ADC_share_pct_power"] = 100 * adcn ** 2 / tot ** 2
    out[band] = r
# nhieu o dai quanh k*64fs (fold-in) fs=16k, ADC modulator 1.024 MHz
fm = 64 * 16000; fold = 0.0
for k in range(1, 10):
    fold += integ(f, Smic + Sb, max(k * fm - 7260, 10), k * fm + 7260) ** 2
out["foldin_uV_rms_unw_7.26k_around_k*1.024MHz"] = math.sqrt(fold) * 1e6
out["afe_out_density_nV_at"] = {str(x): float(math.sqrt(np.interp(math.log10(x), np.log10(f), Smic + Sb)) * 1e9) for x in (100, 1000, 10000, 100000, 1e6)}
out["opamp_R_density_nV_at"] = {str(x): float(math.sqrt(np.interp(math.log10(x), np.log10(f), Sb)) * 1e9) for x in (100, 1000, 10000)}
R["noise"] = out; print(json.dumps(out, indent=1))

json.dump(R, open(f"{RUN}/results.json", "w"), indent=1)
inputs = {p: sh(os.path.join(REPO, p)) for p in [
    "hardware/pcb_v1/Cartridge_board/Cartridge_board.net", "hardware/pcb_v1/Cartridge_board/Cartridge_board.csv",
    "hardware/pcb_v1/Cartridge_board/Cartridge_board.kicad_pcb",
    "references/datasheets/ICS-40730_DS-000139_Rev1.1.pdf", "references/datasheets/PCM1808_SLES177B.pdf",
    "references/datasheets/MCP6022_DS20001685F.pdf"]}
for fn in sorted(os.listdir(HERE)):
    if fn.endswith((".py", ".cir")): inputs[f"hardware/pcb_v1/review/sim/HV-C/{fn}"] = sh(f"{HERE}/{fn}")
ver = re.search(r"ngspice-\d+", open(f"{RUN}/ac_afe.log", encoding="utf8").read())
json.dump(dict(id="HV-C", utc=UTC, evidence_level="CIRCUIT_SIM (macro-model, behavioral) + DERIVED",
               ngspice=ver.group(0) if ver else "?", ngspice_dll="KiCad 10.0 bin/ngspice.dll", python=platform.python_version(),
               command="python hardware/pcb_v1/review/sim/HV-C/run_hvc.py", inputs=inputs,
               outputs=sorted(os.listdir(RUN)), scratch=SCR), open(f"{RUN}/manifest.json", "w"), indent=1)
print("RUN", RUN)
