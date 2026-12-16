"""SIM2-A: netlist ngspice (model hang Microchip MCP6021 Rev B -> MCP6022) cho Cartridge_board v1, theo Cartridge_board.net.
Mic ICS-40730 = behavioral (offset DC, Zout 180R, HP fit Fig.3). PCM1808 = Zin 60k ve VREF = 0.5*VCC sau Rref (GIA DINH).
C2 = MLCC 22u 0603 X5R voi dien dung giam theo DC-bias: C(V)=C0/(1+(V/V0)^2)  =>  Q(V)=C0*V0*atan(V/V0)  (GIA DINH dang Murata GRM X5R 6.3V/10V)."""
import os, subprocess, sys, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = "E:/PROJECTS/ongnghe/temp/scratch/SIM2-A/models/MCP6021_ngspice.lib"
NGRUN = "E:/PROJECTS/ongnghe/ong_nghe_dien_tu/hardware/pcb_v1/review/sim/ngspice_run.py"
PY = sys.executable

NOM = dict(r1=100e3, r2=10e3, r3=10e3, r4=100.0, r5=9e3, r6=1e3, c2=22e-6, v0=1.8, c5=47e-6, c6=10e-9, c7=2.2e-6, c12=10e-6, c13=100e-9,
           c15=100e-9, esr5=1.0, esr12=3.0, zin=60e3, rref=2.5e3, vmic=0.72, v5=5.0, v33=3.3, tr5=1e-3, d33=0.0, tr33=1e-3, temp=25.0, c2_bias=True, psrr=False, mic_hp=True)

def afe_body(p, mic_sig="0", vana="DC 5", v33="DC 3.3", extra=""):
    q = p
    c2 = (f"C2 mic_p afe_in q = '{q['c2']}*{q['v0']}*atan((v(mic_p)-v(afe_in))/{q['v0']})'" if q["c2_bias"]
          else f"C2 mic_p afe_in {q['c2']}")
    return f"""
Vana vana 0 {vana}
V33 v33 0 {v33}
* --- mic ICS-40730 OUTPUT+ (behavioral): offset ~ VDD ramp, Zout 180R, HP fc 20 Hz (fit Fig.3, xem bao cao), sig = EMF
Vsig sig 0 {mic_sig}
Chp sig h 1u
Rhp h 0 7.9577k
Bmic mo 0 V = {q['vmic']}*min(v(v33)/3.3,1) + {'v(h)' if q['mic_hp'] else 'v(sig)'}{' + 0.005623413*(v(v33)-3.3)' if q['psrr'] else ''}
Rzo mo mic_p 180
{c2}
R1 vbias afe_in {q['r1']}
XU2A afe_in fb vana 0 amp_out MCP6021
R5 amp_out fb {q['r5']}
R6 fb vbias {q['r6']}
XU2B vmid vbias vana 0 vbias MCP6021
R2 vana vmid {q['r2']}
R3 vmid 0 {q['r3']}
C5 vmid c5x {q['c5']}
Resr5 c5x 0 {q['esr5']}
C15 vmid 0 {q['c15']}
R4 amp_out aa {q['r4']}
C6 aa 0 {q['c6']}
C7 aa adc_l {q['c7']}
* --- PCM1808 (GIA DINH Rref): VREF = VCC/2 sau Rref, C12 10u (ESR) + C13 100n, Zin 60k VINL->VREF
Bref rin 0 V = 0.5*v(vana)
Rref rin vref {q['rref']}
C12 vref c12x {q['c12']}
Resr12 c12x 0 {q['esr12']}
C13 vref 0 {q['c13']}
Rinl adc_l vref {q['zin']}
{extra}
"""

def run_deck(deck, outfile):
    d = tempfile.mkdtemp(prefix="ng_", dir="E:/PROJECTS/ongnghe/temp/scratch/SIM2-A")
    wr = os.path.join(d, "wr.txt").replace("\\", "/"); deck = deck.replace("@WR@", wr)
    f = os.path.join(d, "d.cir"); open(f, "w").write(deck)
    r = subprocess.run([PY, NGRUN, f, os.path.join(d, "o.txt")], capture_output=True, text=True, timeout=900)
    return r.stdout + r.stderr, d, wr

def startup_deck(p, tstop=40.0, wr="@WR@"):
    t0 = p["d33"]
    body = afe_body(p, mic_sig="0", vana=f"PWL(0 0 {p['tr5']} {p['v5']})",
                    v33=f"PWL(0 0 {t0} 0 {t0 + p['tr33']} {p['v33']})" if t0 > 0 else f"PWL(0 0 {p['tr33']} {p['v33']})",
                    extra="Badc adcd 0 V = v(adc_l)-v(vref)")
    return f"""* SIM2-A startup
.include {LIB}
{body}
.options reltol=1e-2 abstol=1e-9 vntol=1e-4 gmin=1e-9 cshunt=1p method=gear temp={p['temp']}
.control
set ngbehavior=ps
tran 5m {tstop} 0 20m
set wr_singlescale
set wr_vecnames
wrdata {wr} v(amp_out) v(adcd) v(vbias) v(vmid) v(vref) v(afe_in)
.endc
.end
"""

def load_wr(path):
    a = np.loadtxt(path, skiprows=1); return a
