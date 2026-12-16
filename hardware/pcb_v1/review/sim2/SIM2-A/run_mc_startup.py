"""SIM2-A buoc 1: Monte Carlo khoi dong (ngspice + model hang MCP6021 Rev B + MLCC DC-bias). Dung: python run_mc_startup.py RUNDIR [N]"""
import sys, os, json, csv, time, shutil, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afe_ng import *
from scipy.signal import lfilter
RUN = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
TSTOP = 45.0
def last_cross(t, y, th):
    idx = np.where(np.abs(y) > th)[0]
    if len(idx) == 0: return 0.0
    i = idx[-1]
    if i + 1 >= len(t): return float("inf")
    a, b = abs(y[i]), abs(y[i + 1]); return float(t[i] + (t[i + 1] - t[i]) * (a - th) / (a - b))
def sample(rng, r1, rtol, temp):
    u = lambda lo, hi: float(rng.uniform(lo, hi)); tolr = lambda v: v * (1 + u(-rtol, rtol))
    esr_f = 1 + 0.04 * max(0, 25 - temp)  # ESR dien phan tang khi lanh (GIA DINH)
    p = dict(NOM)
    p.update(r1=tolr(r1), r2=tolr(10e3), r3=tolr(10e3), r4=tolr(100.0), r5=tolr(9e3), r6=tolr(1e3),
             c2=22e-6 * (1 + u(-.2, .2)), v0=u(1.5, 3.5), c5=47e-6 * (1 + u(-.2, .2)), c7=2.2e-6 * (1 + u(-.2, .2)),
             c12=10e-6 * (1 + u(-.2, .2)), c6=10e-9 * (1 + u(-.1, .1)), esr5=u(.5, 2) * esr_f, esr12=u(1.5, 5) * esr_f,
             zin=u(48e3, 72e3), rref=float(np.exp(rng.uniform(np.log(1e3), np.log(10e3)))), vmic=u(.72 * .85, .72 * 1.15),
             v5=u(4.75, 5.25), v33=u(3.2, 3.4), tr5=float(np.exp(rng.uniform(np.log(.2e-3), np.log(5e-3)))), d33=u(0, .02),
             tr33=float(np.exp(rng.uniform(np.log(.2e-3), np.log(5e-3)))), temp=temp)
    return p
def run_one(args):
    k, p, keep = args
    out, d, wr = run_deck(startup_deck(p, TSTOP), None)
    try:
        a = load_wr(wr)
    except Exception:
        shutil.rmtree(d, ignore_errors=True); return dict(k=k, ok=False, log=out[-300:], **p)
    t, amp, adc = a[:, 0], a[:, 1], a[:, 2]
    if t[-1] < TSTOP - 1e-6: shutil.rmtree(d, ignore_errors=True); return dict(k=k, ok=False, log=out[-300:], **p)
    ref = amp[-1]; dev = amp - ref
    tg = np.arange(0, TSTOP, 0.01); adcg = np.interp(tg, t, adc)
    fs = 100.0; w = np.exp(-2 * np.pi * 0.304 / fs); adcc = np.clip(adcg, -0.3 * p['v5'], 0.3 * p['v5'])  # FS PCM1808 = 0.6*VCC p-p
    dig = lfilter([(1 + w) / 2, -(1 + w) / 2], [1, -w], adcc)  # HPF 0.304 Hz (0.019*fs/1000 @ 16 kHz)
    r = dict(k=k, ok=True, **p)
    for th, nm in ((0.5, "500m"), (0.05, "50m"), (0.005, "5m")):
        r[f"amp_{nm}"] = last_cross(t, dev, th); r[f"adc_{nm}"] = last_cross(t, adc, th); r[f"dig_{nm}"] = last_cross(tg, dig, th)
    r["amp_clip_end"] = last_cross(t, amp - 2.5 + 0.0, 2.3)  # |AMP_OUT-2.5| > 2.3 V (gan ray)
    r["amp_final"] = float(ref); r["adc_final"] = float(adc[-1]); r["adc_peak"] = float(np.max(np.abs(adc[t > 5e-3])))
    if keep: np.savez_compressed(os.path.join(RUN, f"wave_{keep}.npz"), t=t, amp=amp, adc=adc, tg=tg, dig=dig)
    shutil.rmtree(d, ignore_errors=True); return r
def pops():
    rng = np.random.default_rng(20261216)
    for r1 in (100e3, 10e3):
        for rtol in (0.01, 0.05):
            for k in range(N):
                yield (f"R1={int(r1/1e3)}k_Rtol={int(rtol*100)}%", k, sample(rng, r1, rtol, [0, 25, 45][k % 3]))
if __name__ == "__main__":
    t0 = time.time(); jobs = []; names = []
    # nominal (khong dung sai) + corner 'khong derating'
    for r1 in (100e3, 10e3):
        pn = dict(NOM, r1=r1); jobs.append((f"nom_R1={int(r1/1e3)}k", 0, pn)); 
        pc = dict(NOM, r1=r1*1.05, c2=22e-6*1.2, c2_bias=False, vmic=.72*.85, v5=5.25); jobs.append((f"corner_nobias_R1={int(r1/1e3)}k", 0, pc))
    jobs += list(pops())
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda j: dict(pop=j[0], **run_one((j[1], j[2], j[0] if j[0].startswith(("nom", "corner")) else None))), jobs))
    json.dump(res, open(os.path.join(RUN, "startup_mc.json"), "w"), indent=0)
    cols = sorted({k for r in res for k in r}); 
    with open(os.path.join(RUN, "startup_mc.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow(r) for r in res]
    print("done", len(res), "failed", sum(not r["ok"] for r in res), round(time.time() - t0), "s")
