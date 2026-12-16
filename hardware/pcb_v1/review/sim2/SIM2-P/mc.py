"""Monte Carlo SIM2-P (N>=200/metric, seed co dinh). Usage: python mc.py <rundir> [N]
Phan phoi: R +-1 % (uniform), C1/C2/C3 +-10 %, C5/C6 +-20 % (uniform), duong cong DC-bias (rhalf) +-0.1, Vth Q1 -0.5..-1.3 V (min/max datasheet),
Rds(on) (Kp) 0.7-1.15 x, VBUS 5.0-5.25 V, nhiet do {0,25,45} C, VBR USBLC6 6.0-7.0 V (chi co gia tri min trong datasheet; max la GIA DINH)."""
import sys, json, copy, time, random
import numpy as np
from pathlib import Path
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import sim2p, netlist, profiles
from sim2p import aa, li, C1_47, TVS_SMF, run_all

def U(r, a, b): return float(r.uniform(a, b))
def cap(r, base, tol, rh_unc=0.1):
    c = dict(base); c["tol"] = U(r, -tol, tol); c["rhalf"] = float(np.clip(base["rhalf"] + U(r, -rh_unc, rh_unc), 0.2, 0.95)); c["esr"] = base["esr"] * U(r, 0.6, 1.6); return c
def common(r):
    T = int(r.choice([0, 25, 45]))
    return dict(T=T, q_vto=-U(r, 0.5, 1.3), q_kp=28.0 * U(r, 0.7, 1.15), vref=1.2 * (1 + U(r, -0.015, 0.015)), rscale=U(r, 1.0, 1.6),
                ilk1=U(r, 0.6, 0.9), ilk0=U(r, 0.15, 0.25), lscale=U(r, 0.8, 1.3), rscale_pcb=U(r, 0.9, 1.2))
def mc_hotplug(N, r, variant):
    out = []
    for k in range(N):
        c = common(r); cfg = dict(analysis="hotplug", j23=True, tstop=0.25e-3, tmax=50e-9, **c)
        cfg.update(vh=U(r, 5.0, 5.25), lc=U(r, 0.5e-6, 2e-6), rc=U(r, 0.1, 0.3), chost=float(r.choice([0, 10e-6, 100e-6])),
                   vbr=U(r, 6.0, 7.0), rdz=U(r, 0.4, 0.8), tclose=20e-6)
        base1 = dict(netlist.DEFAULT["c1"]) if variant != "TVS+4u7" else dict(C1_47)
        cfg["c1"] = cap(r, base1, 0.10); cfg["c2"] = cap(r, netlist.DEFAULT["c2"], 0.10)
        nb = int(r.choice([0, 1, 2, 3])); cfg["bounce"] = [(U(r, 1e-6, 20e-6), U(r, 1e-6, 20e-6)) for _ in range(nb)]
        tv = dict(vbr=U(r, 6.4, 7.07), rd=U(r, 0.08, 0.2))
        if variant == "TVS+4u7": cfg["tvs"] = tv
        out.append((f"MCHP|{variant}|{k:03d}", cfg))
    return out
def mc_load(N, r):
    out = []
    for k in range(N):
        c = common(r); prof = str(r.choice(["ble_conn", "ble_adv", "ble_20dbm", "wifi_tx"])); ts = 0.05
        ocv = U(r, 3.6, 4.5); ri = U(r, 0.45, 0.9)
        cfg = dict(analysis="load", batt=aa(ocv, ri, c["T"]), prof=profiles.profile(prof, ts), tstop=ts, tmeas=1e-3, tmax=2e-6, rwire=U(r, 0.03, 0.08), **c)
        cfg["c1"] = cap(r, netlist.DEFAULT["c1"], 0.10); cfg["c2"] = cap(r, netlist.DEFAULT["c2"], 0.10)
        cfg["c5"] = cap(r, netlist.DEFAULT["c5"], 0.20); cfg["c6"] = cap(r, netlist.DEFAULT["c6"], 0.20)
        cfg["_meta"] = dict(prof=prof, ocv=ocv, ri=ri)
        out.append((f"MCLD|{k:03d}|{prof}", cfg))
    return out
def mc_en(N, r):
    out = []
    for k in range(N):
        c = common(r); ocv = U(r, 3.6, 4.5)
        ramp = float(np.exp(U(r, np.log(0.1e-3), np.log(20e-3))))
        cfg = dict(analysis="boot", batt=aa(ocv, U(r, 0.45, 0.9), c["T"]), bat_ramp=ramp, r2=45e3 * (1 + U(r, -0.01, 0.01)), tstop=0.13, tmax=10e-6, **c)
        cfg["c3"] = cap(r, netlist.DEFAULT["c3"], 0.10, 0.1); cfg["c2"] = cap(r, netlist.DEFAULT["c2"], 0.10)
        cfg["c5"] = cap(r, netlist.DEFAULT["c5"], 0.20); cfg["c6"] = cap(r, netlist.DEFAULT["c6"], 0.20)
        out.append((f"MCEN|{k:03d}", cfg))
    return out
def mc_rev(N, r):
    out = []
    for k in range(N):
        c = common(r); kind = "AA" if r.random() < 0.6 else "Li"
        b = aa(U(r, 3.3, 4.8), U(r, 0.45, 0.9), c["T"]) if kind == "AA" else li(U(r, 3.0, 4.2), U(r, 0.10, 0.25), c["T"])
        cfg = dict(analysis="rev", j12=True, j23=True, batt=b, vh=U(r, 5.0, 5.25), rc=U(r, 0.1, 0.3), lc=U(r, 0.5e-6, 2e-6), vramp=50e-6, bat_ramp=50e-6, tstop=3e-3, tmax=0.5e-6,
                   rwire=U(r, 0.03, 0.08), **c)
        out.append((f"MCREV|{kind}|{k:03d}", cfg))
    return out

if __name__ == "__main__":
    d = Path(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    r = np.random.default_rng(20261216)
    sets = [("mc_hotplug_base", mc_hotplug(N, np.random.default_rng(1), "base_D1")), ("mc_hotplug_TVS4u7", mc_hotplug(N, np.random.default_rng(1), "TVS+4u7")),
            ("mc_load", mc_load(N, np.random.default_rng(2))), ("mc_en", mc_en(N, np.random.default_rng(3))), ("mc_rev", mc_rev(N, np.random.default_rng(4)))]
    for lab, cs in sets:
        if (d / f"{lab}.json").exists() and lab == 'mc_hotplug_base': continue
        meta = {n: c.pop("_meta", None) for n, c in cs}
        json.dump({n: c for n, c in cs}, open(d / f"{lab}_cfg.json", "w"), default=float)
        t = time.time(); lt, ng = run_all(cs, d, lab); print(lab, len(cs), "cases", round(time.time() - t), "s", flush=True)
