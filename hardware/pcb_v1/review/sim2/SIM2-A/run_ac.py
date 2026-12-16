"""SIM2-A buoc 2+4: AC / nhieu / PSRR bang LTspice + model hang MCP6021; xu ly DSP (mic fit, loc PCM1808 fs=16k) trong Python. Dung: python run_ac.py RUNDIR"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afe_lt import *
from dsp import *
RUN = sys.argv[1]; WD = os.path.join("E:/PROJECTS/ongnghe/temp/scratch/SIM2-A", "lt_ac"); os.makedirs(WD, exist_ok=True)
FS = 16000.0; FM = 64 * FS
res = {}; npz = {}
for tag, r1 in (("R1_100k", 100e3), ("R1_10k", 10e3)):
    body = afe(r1=r1)
    n, a = run(f"ac_{tag}", body, ".ac dec 100 0.1 10Meg", WD, params=dict(ACS=1))
    f = a[:, 0].real; H = col(n, a, "V(adc_l)") - col(n, a, "V(vref)"); Ho = col(n, a, "V(amp_out)")
    npz[f"f_{tag}"] = f; npz[f"Hadc_{tag}"] = H; npz[f"Hamp_{tag}"] = Ho
    n, a = run(f"ps5_{tag}", body, ".ac dec 100 0.1 10Meg", WD, params=dict(AC5=1))
    npz[f"P5adc_{tag}"] = col(n, a, "V(adc_l)") - col(n, a, "V(vref)"); npz[f"P5amp_{tag}"] = col(n, a, "V(amp_out)"); npz[f"P5vref_{tag}"] = col(n, a, "V(vref)")
    n, a = run(f"ps33_{tag}", body, ".ac dec 100 0.1 10Meg", WD, params=dict(AC33=1))
    npz[f"P33adc_{tag}"] = col(n, a, "V(adc_l)") - col(n, a, "V(vref)"); npz[f"P33amp_{tag}"] = col(n, a, "V(amp_out)")
    n, a = run(f"nz_{tag}", body, ".noise V(adc_l,vref) Vsig dec 50 1 10Meg", WD, params=dict(ACS=1), save="V(onoise) V(inoise)")
    npz[f"fn_{tag}"] = a[:, 0].real; npz[f"on_{tag}"] = np.abs(col(n, a, "V(onoise)"))  # V/rtHz tai ADC (khong gom nhieu mic, khong gom nhieu ADC)
    n, a = run(f"nzamp_{tag}", body, ".noise V(amp_out) Vsig dec 50 1 10Meg", WD, params=dict(ACS=1), save="V(onoise)")
    npz[f"onamp_{tag}"] = np.abs(col(n, a, "V(onoise)"))
# nhieu rieng op-amp: follower don vi (kiem model vs datasheet: en 8.7 nV/rtHz @10k, 29 nV @1k)
bodyf = "Vana vana 0 5\nVin in 0 DC 2.5 AC 1\nXU1 in out vana 0 out MCP6021\nRl out 0 100k\n"
n, a = run("en_follow", bodyf, ".noise V(out) Vin dec 50 0.1 1Meg", WD, save="V(onoise)")
fn = a[:, 0].real; on = np.abs(col(n, a, "V(onoise)"))
res["opamp_en_nV_rtHz"] = {str(k): float(np.interp(k, fn, on) * 1e9) for k in (1, 10, 100, 1e3, 1e4, 1e5)}
np.savez_compressed(os.path.join(RUN, "ac_lt_raw.npz"), **npz)
json.dump(res, open(os.path.join(RUN, "ac_lt_misc.json"), "w"), indent=1)
print("LT done", res)
