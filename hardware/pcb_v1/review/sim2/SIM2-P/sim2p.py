"""SIM2-P: dieu phoi cac ca nominal/goc + Monte Carlo. Usage: python sim2p.py <stage> [N]
stage: nominal | mc | all    (run dir moi trong E:/PROJECTS/ongnghe/temp/runs/<UTC>_HWV1_SIM2-P/)"""
import sys, os, json, csv, time, copy, itertools, random, hashlib, subprocess, platform
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import netlist, simlib, profiles

RUNS = Path("E:/PROJECTS/ongnghe/temp/runs")
def mkrun():
    d = RUNS / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_HWV1_SIM2-P"); d.mkdir(parents=True); return d

C1_1 = dict(c0=1e-6, vr=10, rhalf=0.65, tol=0, esr=0.025)
C1_47 = dict(c0=4.7e-6, vr=10, rhalf=0.50, tol=0, esr=0.012)
C1_10 = dict(c0=10e-6, vr=10, rhalf=0.40, tol=0, esr=0.008)
TVS_SMF = dict(vbr=6.7, rd=0.12)          # SMF5.0A typ (GIA DINH; datasheet khong co trong repo): VBR 6.40-7.07 V, VC 9.2 V
ELKO = dict(c=47e-6, esr=0.5)
def aa(ocv, ri, T=25): return dict(ocv=ocv, ri=ri, tf={0: 1.8, 25: 1.0, 45: 0.85}.get(T, 1.0), cp=0.5, kind="AA")
def li(ocv, ri=0.15, T=25): return dict(ocv=ocv, ri=ri, tf={0: 1.6, 25: 1.0, 45: 0.9}.get(T, 1.0), cp=2.0, kind="Li")

VARIANTS = {
  "base_D1":      dict(),
  "noD1":         dict(vbr=50.0),
  "C1_4u7":       dict(c1=C1_47),
  "C1_10u":       dict(c1=C1_10),
  "TVS@USB":      dict(tvs=TVS_SMF),
  "TVS@VIN":      dict(tvs_vin=TVS_SMF),
  "TVS@VIN+4u7":  dict(tvs_vin=TVS_SMF, c1=C1_47),
  "elko47+1u":    dict(elko=ELKO),
  "R0.5+4u7":     dict(rser=0.5, c1=C1_47),
  "R1+4u7":       dict(rser=1.0, c1=C1_47),
  "R1+10u":       dict(rser=1.0, c1=C1_10),
}
def hotplug_cases():
    out = []
    for var, kw in VARIANTS.items():
        for L, R, vh, ch in itertools.product((0.5e-6, 1e-6, 2e-6), (0.1, 0.2, 0.3), (5.0, 5.25), (0.0, 100e-6)):
            c = dict(analysis="hotplug", j23=True, tstop=0.25e-3, tmax=50e-9, lc=L, rc=R, vh=vh, chost=ch); c.update(kw)
            out.append((f"HP|{var}|L{L*1e6:g}u|R{R}|V{vh}|Ch{ch*1e6:g}u", c))
    # USB-C host co soft-start (1 ms) / cap 10 uF host
    for var in ("base_D1", "noD1"):
        c = dict(analysis="hotplug", j23=True, tstop=1.5e-3, tmax=50e-9, lc=1e-6, rc=0.2, vh=5.25, vramp=1e-3); c.update(VARIANTS[var])
        out.append((f"HP|{var}|softstart1ms|L1u|R0.2|V5.25|Ch0u", c))
    return out
def load_cases():
    out = []
    for ocv, ri, prof, T in itertools.product((4.5, 4.2, 3.9, 3.6), (0.45, 0.9), ("ble_conn", "ble_adv", "wifi_tx", "ble_20dbm"), (0, 25, 45)):
        if T != 25 and not (ocv in (3.6, 4.5) and ri == 0.9): continue
        ts = 0.05
        out.append((f"LD|AA|ocv{ocv}|ri{ri}|{prof}|T{T}", dict(analysis="load", batt=aa(ocv, ri, T), T=T, prof=profiles.profile(prof, ts), tstop=ts, tmeas=1e-3, tmax=2e-6)))
    for ocv, prof, T in itertools.product((4.2, 3.7, 3.5, 3.3), ("ble_conn", "wifi_tx"), (0, 25)):
        ts = 0.05
        out.append((f"LD|Li|ocv{ocv}|ri0.15|{prof}|T{T}", dict(analysis="load", batt=li(ocv, 0.15, T), T=T, prof=profiles.profile(prof, ts), tstop=ts, tmeas=1e-3, tmax=2e-6)))
    for ocv, ri in ((4.5, 0.45), (3.9, 0.9), (3.6, 0.9)):   # boot day du
        out.append((f"LD|AA|ocv{ocv}|ri{ri}|boot|T25", dict(analysis="load", batt=aa(ocv, ri), prof=profiles.profile("boot", 0.25), tstop=0.25, tmeas=1e-3, tmax=10e-6)))
    return out
def en_cases():
    out = []
    for ramp in (0.1e-3, 2e-3, 20e-3):
        for r2 in (45e3, 10e3):
            c = dict(analysis="boot", batt=aa(4.5, 0.45), bat_ramp=ramp, r2=r2, tstop=0.15, tmax=10e-6); out.append((f"EN|bat|ramp{ramp*1e3:g}ms|R2_{r2/1e3:g}k", c))
    c = dict(analysis="boot_usb", j23=True, vh=5.1, vramp=1e-3, lc=1e-6, rc=0.2, tstop=0.15, tmax=10e-6); out.append(("EN|usb|ramp1ms|R2_45k", c))
    return out
def rev_cases():
    out = []
    for kind, ocv, ri in (("AA", 4.8, 0.45), ("AA", 4.8, 0.9), ("AA", 3.6, 0.9), ("Li", 4.2, 0.15), ("Li", 3.7, 0.15), ("Li", 3.0, 0.15)):
        for vh in (5.0, 5.25):
            b = aa(ocv, ri) if kind == "AA" else li(ocv, ri)
            out.append((f"REV|{kind}|ocv{ocv}|ri{ri}|V{vh}", dict(analysis="rev", j12=True, j23=True, batt=b, vh=vh, rc=0.2, lc=0.5e-6, vramp=50e-6, bat_ramp=50e-6, tstop=3e-3, tmax=0.5e-6)))
    for kind, ocv, ri in (("AA", 4.8, 0.45), ("Li", 4.2, 0.15)):
        b = aa(ocv, ri) if kind == "AA" else li(ocv, ri)
        out.append((f"REV|{kind}|reversed|ocv{ocv}|V5.1", dict(analysis="rev", j12=True, j23=True, batt=b, batt_reversed=True, vh=5.1, rc=0.2, lc=0.5e-6, vramp=50e-6, bat_ramp=50e-6, tstop=3e-3, tmax=0.5e-6)))
    return out

# ---------- chay ----------
def _lt(args):
    name, cfg, d = args; safe = name.replace("|", "_").replace(".", "p")
    deck = netlist.build(dict(cfg, sim="lt")); t = time.time()
    r = simlib.run_lt(deck, safe, d / "lt"); r["_t"] = time.time() - t; return name, r
_ng = None
def _ngw(args):
    global _ng
    name, cfg, d = args; safe = name.replace("|", "_").replace(".", "p")
    if _ng is None: _ng = simlib.NG()
    deck = netlist.build(dict(cfg, sim="ng")); (d / "ng").mkdir(exist_ok=True); (d / "ng" / f"{safe}.cir").write_text(deck)
    t = time.time(); r = _ng.run(deck); r["_t"] = time.time() - t; r.pop("_txt", None); return name, r
def run_all(cases, d, label, do_ng=True, ng_limit=None, nlt=4):
    (d / "lt").mkdir(exist_ok=True)
    with ThreadPoolExecutor(nlt) as ex: lt = dict(ex.map(_lt, [(n, c, d) for n, c in cases]))
    ng = {}
    if do_ng:
        sel = cases if ng_limit is None else cases[:ng_limit]
        with Pool(4) as pool: ng = dict(pool.map(_ngw, [(n, c, d) for n, c in sel], chunksize=4))
    json.dump({"lt": lt, "ng": ng}, open(d / f"{label}.json", "w"), indent=0, default=float)
    return lt, ng

if __name__ == "__main__":
    stage = sys.argv[1]
    d = Path(sys.argv[2]) if len(sys.argv) > 2 else mkrun()
    print("RUN DIR", d)
    if stage in ("nominal", "all"):
        for lab, cs in (("hotplug", hotplug_cases()), ("load", load_cases()), ("en", en_cases()), ("rev", rev_cases())):
            t = time.time(); lt, ng = run_all(cs, d, lab); print(lab, len(cs), "cases", round(time.time() - t), "s")
