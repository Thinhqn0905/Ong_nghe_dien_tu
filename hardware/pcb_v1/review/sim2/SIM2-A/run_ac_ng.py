"""SIM2-A doi chung ngspice (model hang MCP6021 Rev B): AC gain, PSRR, nhieu o mot so tan so. Dung: python run_ac_ng.py RUNDIR"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afe_ng import *
RUN = sys.argv[1]
p = dict(NOM, c2_bias=False, c2=22e-6 / (1 + (1.78 / 2.4) ** 2), mic_hp=False, psrr=True)
OPT = ".options reltol=1e-4 abstol=1e-12 vntol=1e-9 gmin=1e-12"
def ac(vana, v33, sig, an, vecs):
    body = afe_body(p, mic_sig=sig, vana=vana, v33=v33, extra="Badc adcd 0 V = v(adc_l)-v(vref)")
    return f"* ng ac\n.include {LIB}\n{body}\n{OPT}\n.control\nset ngbehavior=ps\n{an}\nset wr_vecnames\nwrdata @WR@ {vecs}\n.endc\n.end\n"
def rd(deck):
    out, d, wr = run_deck(deck, None); return np.loadtxt(wr, skiprows=1), out
res = {}
f_chk = (20, 100, 1e3, 7e3, 1e5, 1e6)
a, o = rd(ac("DC 5", "DC 3.3", "DC 0 AC 1", "ac dec 50 1 10meg", "mag(v(adcd)) mag(v(amp_out))"))
f = a[:, 0]; res["gain_adc_dB"] = {str(x): float(20 * np.log10(np.interp(x, f, a[:, 1]))) for x in f_chk}
a, o = rd(ac("DC 5 AC 1", "DC 3.3", "DC 0", "ac dec 50 1 10meg", "mag(v(adcd)) mag(v(amp_out))"))
res["psrr5_adc_dB"] = {str(x): float(20 * np.log10(np.interp(x, a[:, 0], a[:, 1]))) for x in (20, 50, 100, 217, 1e3, 4e3)}
a, o = rd(ac("DC 5", "DC 3.3 AC 1", "DC 0", "ac dec 50 1 10meg", "mag(v(adcd)) mag(v(amp_out))"))
res["psrr33_adc_dB"] = {str(x): float(20 * np.log10(np.interp(x, a[:, 0], a[:, 1]))) for x in (20, 100, 1e3, 4e3)}
deck = ac("DC 5", "DC 3.3", "DC 0 AC 1", "noise v(adcd) Vsig dec 20 1 1meg\nsetplot noise1", "onoise_spectrum")
out, d, wr = run_deck(deck, None)
try: a = np.loadtxt(wr, skiprows=1); res["noise_adc_nV_rtHz"] = {str(x): float(np.interp(x, a[:, 0], a[:, 1]) * 1e9) for x in (10, 100, 1e3, 1e4, 1e5)}
except Exception as e: res["noise_adc_nV_rtHz"] = "FAIL " + out[-200:]
json.dump(res, open(os.path.join(RUN, "ac_ng.json"), "w"), indent=1); print(json.dumps(res, indent=1))
