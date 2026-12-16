"""Tong hop ket qua nominal + MC tu run dir -> CSV + in bang. Usage: python analyze.py <rundir>"""
import sys, json, csv, re
import numpy as np
from pathlib import Path
d = Path(sys.argv[1])
def load(l):
    p = d / f"{l}.json"
    if not p.exists(): return None
    j = json.load(open(p))
    if l.startswith("mc_"):   # chi giu 200 mau dau (quy tac <=200)
        import re as _re
        j = {s: {n: r for n, r in v.items() if int(_re.search(r"\|(\d{3})(\||$)", n).group(1)) < 200} for s, v in j.items()}
    return j
out = {}
def stats(x): x = np.array([v for v in x if v is not None and np.isfinite(v)]); return dict(n=len(x), min=x.min(), p5=np.percentile(x, 5), med=np.median(x), p95=np.percentile(x, 95), max=x.max()) if len(x) else {}
def fmt(s): return " ".join(f"{k}={v:.4g}" if k != "n" else f"n={v}" for k, v in s.items())
# ---- hotplug nominal ----
H = load("hotplug")
if H:
    rows = {}
    for sim in ("lt", "ng"):
        for n, r in H[sim].items():
            _, var, *rest = n.split("|"); rows.setdefault(var, {}).setdefault(sim, []).append((n, r.get("vpk")))
    print("== HOTPLUG nominal grid: vpk(VIN U1) per variant ==")
    for var, v in rows.items():
        s = {}
        for sim in ("lt", "ng"):
            vals = [x for _, x in v.get(sim, []) if x is not None]
            if vals: s[sim] = (min(vals), max(vals), sum(1 for x in vals if x > 6.5), len(vals))
        print(f"{var:12s}", {k: f"min {a:.2f} max {b:.2f}  >6.5V: {c}/{n}" for k, (a, b, c, n) in s.items()})
    # so khop LT vs ng
    diffs = [abs(H["lt"][n]["vpk"] - H["ng"][n]["vpk"]) for n in H["lt"] if n in H["ng"] and "vpk" in H["lt"][n] and "vpk" in H["ng"][n]]
    if diffs: print("LT-vs-ng |dvpk| : max %.3f V  median %.3f V  (n=%d)" % (max(diffs), np.median(diffs), len(diffs)))
# ---- load ----
Ld = load("load")
if Ld:
    print("\n== LOAD: v33min tai chan ESP32 (V), LT / ng, [ve moc 3.0 / 2.98] ==")
    for n, r in Ld["lt"].items():
        g = Ld["ng"].get(n, {})
        print(f"{n:42s} LT v33min={r.get('v33min',float('nan')):.3f} ng={g.get('v33min',float('nan')):.3f}  vinmin={r.get('vinmin',float('nan')):.3f} ibatpk={r.get('ibatpk',float('nan')):.3f}")
E = load("en")
if E:
    print("\n== EN delay (ten - t28) ==")
    for n, r in E["lt"].items():
        g = E["ng"].get(n, {})
        f = lambda q: (q.get("ten", np.nan) - q.get("t28", np.nan)) * 1e3
        print(f"{n:34s} LT dt={f(r):.2f} ms  ng={f(g):.2f} ms  t28={r.get('t28',0)*1e3:.2f} ms")
R = load("rev")
if R:
    print("\n== REV (dong vao pin, A; duong = nap) ==")
    for n, r in R["lt"].items():
        g = R["ng"].get(n, {})
        print(f"{n:34s} LT ichg={-r.get('ibat',np.nan):.3f} A  ng={-g.get('ibat',np.nan):.3f} A  Vbat={r.get('vbat_r',np.nan):.2f}")

# ================= MONTE CARLO =================
def cmp_sim(L, key, scale=1.0):
    a = [(L["lt"][n].get(key), L["ng"][n].get(key)) for n in L["lt"] if n in L["ng"]]
    a = [(x * scale, y * scale) for x, y in a if x is not None and y is not None]
    dif = np.array([abs(x - y) for x, y in a]); return len(a), dif.max(), np.median(dif)
rows_mc = []
for lab in ("mc_hotplug_base", "mc_hotplug_TVS4u7"):
    M = load(lab)
    if not M: continue
    for sim in ("lt", "ng"):
        v = [r.get("vpk") for r in M[sim].values()]; s = stats(v); v = np.array([x for x in v if x is not None])
        print(f"\n[{lab}/{sim}] vpk(VIN U1) {fmt(s)}  P(>6.5V)={np.mean(v>6.5):.3f}  P(>6.0V)={np.mean(v>6.0):.3f}  err={sum(1 for r in M[sim].values() if r.get('_err'))}")
    print("  LT-vs-ng:", cmp_sim(M, "vpk"))
M = load("mc_load")
if M:
    cfg = json.load(open(d / "mc_load_cfg.json"))
    for sim in ("lt", "ng"):
        names = list(M[sim]); v = np.array([M[sim][n].get("v33min", np.nan) for n in names])
        print(f"\n[mc_load/{sim}] v33min(ESP32 VDD) {fmt(stats(v))}  P(<3.0)={np.nanmean(v<3.0):.3f}  P(<2.98)={np.nanmean(v<2.98):.3f}  P(<3.135)={np.nanmean(v<3.135):.3f}")
        if sim == "lt":
            for prof in ("ble_conn", "ble_adv", "ble_20dbm", "wifi_tx"):
                vv = np.array([M[sim][n].get("v33min", np.nan) for n in names if n.endswith(prof)]); print(f"   {prof:10s} n={len(vv)} min={np.nanmin(vv):.3f} p5={np.nanpercentile(vv,5):.3f} P(<3.0)={np.nanmean(vv<3.0):.3f} P(<2.98)={np.nanmean(vv<2.98):.3f}")
            for T in (0, 25, 45):
                vv = np.array([M[sim][n].get("v33min", np.nan) for n in names if cfg[n]["T"] == T]); print(f"   T={T:2d} n={len(vv)} min={np.nanmin(vv):.3f} P(<3.0)={np.nanmean(vv<3.0):.3f}")
    print("  LT-vs-ng:", cmp_sim(M, "v33min"))
M = load("mc_en")
if M:
    for sim in ("lt", "ng"):
        dt = np.array([(r.get("ten", np.nan) - r.get("t28", np.nan)) * 1e3 for r in M[sim].values()])
        print(f"\n[mc_en/{sim}] EN delay after 3V3>2.8V (ms) {fmt(stats(dt))}  n_nan={int(np.isnan(dt).sum())}")
    print("  LT-vs-ng (ten):", cmp_sim(M, "ten"))
M = load("mc_rev")
if M:
    cfg = json.load(open(d / "mc_rev_cfg.json"))
    for sim in ("lt", "ng"):
        for kind in ("AA", "Li"):
            v = np.array([-r.get("ibat", np.nan) for n, r in M[sim].items() if f"|{kind}|" in n])
            print(f"\n[mc_rev/{sim}/{kind}] charge current A {fmt(stats(v))}  P(>0.5A)={np.mean(v>0.5):.3f} P(>1A)={np.mean(v>1.0):.3f}")
    print("  LT-vs-ng:", cmp_sim(M, "ibat"))
