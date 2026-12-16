"""SIM2-A buoc 2(headroom)+3(crosstalk): ngspice tran voi model hang MCP6021 (trang thai on dinh tu DC op). Dung: python run_tran_ng.py RUNDIR"""
import sys, os, json, math, shutil, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afe_ng import *
RUN = sys.argv[1]
OPT = ".options reltol=1e-4 abstol=1e-12 vntol=1e-9 gmin=1e-12"
SENS = 10 ** (-38 / 20)
def ss_deck(p, mic_sig, extra, tran, vecs):
    body = afe_body(dict(p, c2_bias=False, c2=22e-6 / (1 + (1.78 / 2.4) ** 2)), mic_sig=mic_sig, vana="DC 5", v33="DC 3.3", extra="Badc adcd 0 V = v(adc_l)-v(vref)\n" + extra)
    return f"* SIM2-A ss\n.include {LIB}\n{body}\n{OPT}\n.control\nset ngbehavior=ps\n{tran}\nset wr_singlescale\nset wr_vecnames\nwrdata @WR@ {vecs}\n.endc\n.end\n"
def go(deck):
    out, d, wr = run_deck(deck, None)
    try: a = np.loadtxt(wr, skiprows=1)
    except Exception: a = None
    ok = a is not None and "aborted" not in out
    shutil.rmtree(d, ignore_errors=True); return ok, a, out[-300:]
# ---- headroom 1 kHz
def head(L):
    A = math.sqrt(2) * SENS * 10 ** ((L - 94) / 20)
    ok, a, lg = go(ss_deck(NOM, f"SIN(0 {A} 1k)", "", "tran 2u 60m 0 2u", "v(adcd) v(amp_out) v(adc_l)"))
    if not ok: return dict(L=L, ok=False, log=lg)
    t = a[:, 0]; m = t > 30e-3; tt = t[m]; y = a[m, 1]; yo = a[m, 3] if False else a[m, 3]
    tg = np.arange(tt[0], tt[0] + 20e-3, 2e-6); yg = np.interp(tg, tt, y); amp = np.interp(tg, tt, a[m, 2])
    F = np.fft.rfft(yg * np.hanning(len(yg))); mag = np.abs(F); k1 = int(round(1000 * len(yg) * 2e-6))
    h = [mag[k1 * i] for i in range(2, 8)]; thd = math.sqrt(sum(x * x for x in h)) / mag[k1]
    return dict(L=L, ok=True, adc_pk=float(np.max(np.abs(yg))), amp_out_pk=float(np.max(np.abs(amp - np.mean(amp)))), amp_out_min=float(amp.min()), amp_out_max=float(amp.max()), thd_pct=100 * thd, emf_pk=A)
# ---- crosstalk
CM = json.load(open(os.path.join(RUN, "crosstalk_pcb.json")))["pairs"]
def xt(scen):
    tr, upper = scen["tr"], scen.get("scale", 1.0)
    srcs = []; caps = []
    def clk(name, f, extra_td=0.0):
        T = 1 / f; srcs.append(f"V{name} {name.lower()} 0 PULSE(0 3.3 {extra_td} {tr} {tr} {T/2 - tr} {T})")
    for nm, f in scen["clocks"].items(): clk(nm, f)
    for key, cm in CM.items():
        a, v = key.split("->"); an = a[1:]; vn = {"/ADC_L": "adc_l", "/ADC_VREF": "vref", "/AFE_IN": "afe_in", "/AMP_OUT": "amp_out"}.get(v)
        if an in scen["clocks"] and vn and cm["Cm_fF"] > 0:
            caps.append(f"Cx_{an}_{vn} {an.lower()} {vn} {cm['Cm_fF']*upper}f")
    extra = "\n".join(srcs + caps)
    tstop = scen["tstop"]
    ok, a, lg = go(ss_deck(NOM, "0", extra, f"tran {scen['tmax']} {tstop} 0 {scen['tmax']}", "v(adcd) v(adc_l) v(amp_out) v(afe_in) v(vref)"))
    return ok, a, lg
if __name__ == "__main__":
    res = {}
    with ThreadPoolExecutor(6) as ex: hs = list(ex.map(head, (94, 100, 110, 112, 114, 117, 120)))
    res["headroom_tran"] = hs
    print(hs, flush=True)
    scs = {"BCLK+MCLK_tr2ns": dict(clocks={"BCLK": 1.024e6, "MCLK": 4.096e6}, tr=2e-9, tstop=8e-6, tmax=0.25e-9),
           "BCLK+MCLK_tr5ns": dict(clocks={"BCLK": 1.024e6, "MCLK": 4.096e6}, tr=5e-9, tstop=8e-6, tmax=0.25e-9),
           "WS_tr2ns": dict(clocks={"WS": 16e3}, tr=2e-9, tstop=140e-6, tmax=2e-9),
           "WS_tr5ns": dict(clocks={"WS": 16e3}, tr=5e-9, tstop=140e-6, tmax=2e-9),
           "DOUT_tr2ns": dict(clocks={"ADC_DOUT": 512e3}, tr=2e-9, tstop=10e-6, tmax=0.25e-9),   # mau xen ke 0101.. = moi bit deu chuyen (can tren)
           "DOUT_tr5ns": dict(clocks={"ADC_DOUT": 512e3}, tr=5e-9, tstop=10e-6, tmax=0.25e-9)}
    xr = {}
    for nm, sc in scs.items():
        ok, a, lg = xt(sc); print(nm, ok, lg[-150:] if not ok else a.shape, flush=True)
        if ok: np.savez_compressed(os.path.join(RUN, f"xtalk_{nm}.npz"), a=a)
        xr[nm] = ok
    res["xtalk_runs"] = xr
    json.dump(res, open(os.path.join(RUN, "tran_ng_raw.json"), "w"), indent=1)
