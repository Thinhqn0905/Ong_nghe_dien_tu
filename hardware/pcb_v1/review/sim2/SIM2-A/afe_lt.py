"""SIM2-A: deck LTspice (model hang Microchip MCP6021 Rev B da chuyen cu phap: conv_model.py) cho AC / noise / PSRR / crosstalk.
C2 tuyen tinh voi dien dung tang them tai diem lam viec DC-bias (C_incr = C0/(1+(Vb/V0)^2), Vb=1.78 V)."""
import os, subprocess, tempfile, numpy as np, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ltraw import read_raw
EXE = "D:/Subject_ProjectClass/AnalogDesign/LTspice.exe"
LIB = "E:/PROJECTS/ongnghe/temp/scratch/SIM2-A/models/MCP6021_ltspice.lib"
def afe(r1=100e3, c2=22e-6, v0=2.4, vb=1.78, rref=2.5e3, vmic=0.72, extra="", mic_psrr=True, c7=2.2e-6, mic_en=0.0, mic_hp=False):
    c2e = c2 / (1 + (vb / v0) ** 2)
    return f"""
Vana vana 0 DC 5 AC {{AC5}}
V33 v33 0 DC 3.3 AC {{AC33}}
Vsig sig 0 DC 0 AC {{ACS}}
Chp sig h 1u
Rhp h 0 7.9577k
Bmic mo 0 V = {vmic} + {'v(h)' if mic_hp else 'v(sig)'} + {10**(-45/20)}*(v(v33)-3.3) + {mic_en}*v(nz)
Rnz nz 0 1
Rzo mo mic_p 180
C2 mic_p afe_in {c2e}
R1 vbias afe_in {r1}
XU2A afe_in fb vana 0 amp_out MCP6021
R5 amp_out fb 9k
R6 fb vbias 1k
XU2B vmid vbias vana 0 vbias MCP6021
R2 vana vmid 10k
R3 vmid 0 10k
C5 vmid c5x 47u
Resr5 c5x 0 1
C15 vmid 0 100n
R4 amp_out aa 100
C6 aa 0 10n
C7 aa adc_l {c7}
Bref rin 0 V = 0.5*v(vana)
Rref rin vref {rref}
C12 vref c12x 10u
Resr12 c12x 0 3
C13 vref 0 100n
Rinl adc_l vref 60k
{extra}
"""
def run(name, body, analysis, outdir, params=None, save="V(amp_out) V(adc_l) V(vref) V(afe_in) V(vbias) V(aa)", opts="", tmo=120):
    pr = dict(AC5=0, AC33=0, ACS=0); pr.update(params or {})
    pl = "\n".join(f".param {k}={v}" for k, v in pr.items())
    deck = f"* {name}\n.include {LIB}\n{pl}\n{body}\n{analysis}\n.options plotwinsize=0 {opts}\n.save {save}\n.end\n"
    f = os.path.join(outdir, name + ".cir"); open(f, "w").write(deck)
    for ext in (".raw", ".log"):
        try: os.remove(os.path.join(outdir, name + ext))
        except OSError: pass
    try: subprocess.run([EXE, "-b", f], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=tmo)
    except subprocess.TimeoutExpired: subprocess.run("taskkill /F /IM LTspice.exe", shell=True, capture_output=True)
    rawp = os.path.join(outdir, name + ".raw")
    if not os.path.exists(rawp): raise RuntimeError("LTspice fail " + name)
    return read_raw(rawp)
def col(names, a, key): return a[:, names.index(key)]
