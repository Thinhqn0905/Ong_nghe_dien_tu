"""SIM2-A doi chung: LTspice khoi dong nominal voi op-amp gia dinh repo (opamp_assumed.lib, KHONG phai model hang) + C2 phi tuyen Q(V). Dung: python run_lt_startup.py RUNDIR"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afe_lt import run
from run_mc_startup import last_cross
RUN = sys.argv[1]; WD = "E:/PROJECTS/ongnghe/temp/scratch/SIM2-A/lt_start"; os.makedirs(WD, exist_ok=True)
ASSUMED = "E:/PROJECTS/ongnghe/ong_nghe_dien_tu/simulation/ltspice/analog/opamp_assumed.lib"
def deck(r1, bias):
    c2 = "C2 mic_p afe_in Q=22u*1.8*atan(x/1.8)" if bias else "C2 mic_p afe_in 22u"
    return f"""
.include {ASSUMED}
Vana vana 0 PWL(0 0 1m 5)
V33 v33 0 PWL(0 0 1m 3.3)
Bmic mo 0 V = 0.72*min(v(v33)/3.3,1)
Rzo mo mic_p 180
{c2}
R1 vbias afe_in {r1}
XU2A afe_in fb vana 0 amp_out AFE_ASSUMED
R5 amp_out fb 9k
R6 fb vbias 1k
XU2B vmid vbias vana 0 vbias AFE_ASSUMED
R2 vana vmid 10k
R3 vmid 0 10k
C5 vmid c5x 47u
Resr5 c5x 0 1
C15 vmid 0 100n
R4 amp_out aa 100
C6 aa 0 10n
C7 aa adc_l 2.2u
Bref rin 0 V = 0.5*v(vana)
Rref rin vref 2.5k
C12 vref c12x 10u
Resr12 c12x 0 3
C13 vref 0 100n
Rinl adc_l vref 60k
Badc adcd 0 V = v(adc_l)-v(vref)
"""
res = {}
for r1 in (100e3, 10e3):
    for bias in (True, False):
        nm = f"R1_{int(r1/1e3)}k_bias{int(bias)}"
        try:
            n, a = run("st_" + nm, deck(r1, bias), ".tran 0 45 0 5m", WD, save="V(amp_out) V(adcd)", opts="", tmo=300)
            t = a[:, 0]; amp = a[:, n.index("V(amp_out)")]; adc = a[:, n.index("V(adcd)")]; dev = amp - amp[-1]
            res[nm] = {f"{k}_{th}": last_cross(t, y, v) for k, y in (("amp", dev), ("adc", adc)) for th, v in (("50m", 0.05), ("5m", 0.005))}
            res[nm]["t_end"] = float(t[-1]); res[nm]["n_points"] = int(len(t))
        except Exception as e: res[nm] = dict(error=str(e))
        print(nm, res[nm], flush=True)
json.dump(res, open(os.path.join(RUN, "lt_startup_assumed.json"), "w"), indent=1)
