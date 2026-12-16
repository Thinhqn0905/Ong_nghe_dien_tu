import sys, os, json, numpy as np, math
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
RUN = sys.argv[1]; R = json.load(open(os.path.join(RUN, "startup_mc.json")))
M = ("amp_50m", "amp_5m", "adc_50m", "adc_5m", "dig_50m", "dig_5m", "amp_clip_end", "amp_500m")
out = {}; pops = {}
for r in R:
    if r["ok"]: pops.setdefault(r["pop"], []).append(r)
for pop, v in pops.items():
    if not pop.startswith("R1"): continue
    d = {"N": len(v)}
    for m in M:
        a = np.array([x[m] for x in v]); d[m] = dict(median=float(np.median(a)), p95=float(np.percentile(a, 95)), p99=float(np.percentile(a, 99)), max=float(a.max()))
    a = np.array([x["amp_5m"] for x in v])
    d["spearman_amp_5m"] = {k: float(spearmanr([x[k] for x in v], a)[0]) for k in ("r1", "c2", "v0", "tr5", "temp", "vmic", "v5")}
    out[pop] = d
for r in R:
    if r["pop"].startswith(("nom", "corner")): out[r["pop"]] = {m: r[m] for m in M}
# de xuat: 1.15 x max(MC max, corner khong derating), lam tron len 0.5 s
for r1 in ("100k", "10k"):
    rec = {}
    for m in ("amp_50m", "amp_5m", "adc_50m", "adc_5m", "dig_50m", "dig_5m"):
        mx = max(out[f"R1={r1}_Rtol=1%"][m]["max"], out[f"R1={r1}_Rtol=5%"][m]["max"], out[f"corner_nobias_R1={r1}"][m])
        rec[m] = dict(worst=mx, recommend_s=math.ceil(1.15 * mx * 2) / 2)
    out[f"recommend_R1={r1}"] = rec
json.dump(out, open(os.path.join(RUN, "startup_summary.json"), "w"), indent=1)
fig, ax = plt.subplots(1, 3, figsize=(16, 4.3))
for nm, c in (("nom_R1=100k", "C0"), ("corner_nobias_R1=100k", "C3"), ("nom_R1=10k", "C2")):
    z = np.load(os.path.join(RUN, f"wave_{nm}.npz")); ax[0].plot(z["t"], z["amp"] - z["amp"][-1], c, label="AMP_OUT " + nm); ax[0].plot(z["t"], z["adc"], c + "--", label="ADC " + nm, lw=.8)
ax[0].set_xlim(0, 25); ax[0].set_ylim(-2.7, 2.7); ax[0].legend(fontsize=6); ax[0].set_xlabel("s"); ax[0].set_title("Khoi dong (ngspice + MCP6021 hang)"); ax[0].grid(True)
for pop, c in (("R1=100k_Rtol=1%", "C0"), ("R1=100k_Rtol=5%", "C1"), ("R1=10k_Rtol=1%", "C2"), ("R1=10k_Rtol=5%", "C3")):
    for m, ls, axx in (("amp_5m", "-", ax[1]), ("adc_5m", "-", ax[2])):
        a = np.sort([x[m] for x in pops[pop]]); axx.plot(a, np.arange(1, len(a) + 1) / len(a), c, label=pop)
for axx, tt in ((ax[1], "CDF t(|AMP_OUT-final|<5 mV)"), (ax[2], "CDF t(|VINL-VREF|<5 mV)")): axx.set_title(tt); axx.set_xlabel("s"); axx.grid(True); axx.legend(fontsize=6)
plt.tight_layout(); plt.savefig(os.path.join(RUN, "startup_summary.png"), dpi=110)
print(json.dumps({k: v for k, v in out.items() if k.startswith("recommend") or k.startswith(("nom", "corner"))}, indent=1))
for k, v in out.items():
    if k.startswith("R1"): print(k, {m: (round(v[m]["median"], 2), round(v[m]["p99"], 2), round(v[m]["max"], 2)) for m in M}, v["spearman_amp_5m"])
