"""Sinh deck SPICE cho khoi nguon Main_board v1 (chung cho LTspice va ngspice).
Model hang KHONG tai duoc (BLOCKED): AP2112 / AO3401A / USBLC6 duoc dung behavioral, hieu chinh theo datasheet (xem README/bao cao)."""
import math, json
from pathlib import Path

PATHS = {(p["a"], p["b"]): p for p in json.load(open("E:/PROJECTS/ongnghe/temp/scratch/SIM2-P/pcb_paths.json")) if "L_loop_nH" in p}
_SC = {"L": 1.0, "R": 1.0}
def par(a, b, key="L_loop_nH"): return PATHS[(a, b)][key] * (_SC["R"] if key == "R_mohm" else _SC["L"])

DEFAULT = dict(
    sim="lt", T=25.0,
    # --- nguon USB ---
    vh=5.1, rsrc=0.05, chost=0.0, chost_esr=0.02, lc=1.0e-6, rc=0.2, tclose=20e-6, bounce=[], vramp=0.0,
    # --- ngoai vi bao ve ---
    vbr=6.1, rdz=0.5,                     # USBLC6-2SC6 (ST DS tr.2: VBR>=6V @1mA; text Rd=0.5 ohm, VBR 6.1V)
    tvs=None,                             # dict(vbr, rd) TVS ngoai tai vbus_a
    rser=0.0,                             # dien tro noi tiep VBUS (giam chan)
    c1=dict(c0=1e-6, vr=10, rhalf=0.65, tol=0.0, esr=0.025), c1_extra=None, elko=None,
    # --- pin ---
    batt=None,                            # dict(ocv, ri, kind) hoac None
    j12=True, j23=False, batt_reversed=False,
    # --- LDO AP2112K-3.3 (behavioral) ---
    vref=1.2, rscale=1.0, ilk0=0.19, ilk1=0.80, K=0.856, vth=0.8, lam=0.02, A0=340.0, Kp=17.0, fp=3000.0, eta=0.07,
    # --- AO3401A ---
    q_kp=28.0, q_vto=-0.9, q_rs=0.0186,
    # --- tu 3V3 ---
    c2=dict(c0=1e-6, vr=10, rhalf=0.65, tol=0.0, esr=0.025),
    c5=dict(c0=22e-6, vr=6.3, rhalf=0.45, tol=0.0, esr=0.006),
    c6=dict(c0=10e-6, vr=10, rhalf=0.40, tol=0.0, esr=0.008),
    c3=dict(c0=1e-6, vr=10, rhalf=0.65, tol=0.0, esr=0.025), r2=45e3,
    prof=None, bat_ramp=0.0, lscale=1.0, rscale_pcb=1.0, rwire=0.05, tstop=0.6e-3, tmax=50e-9, analysis="hotplug", tmeas=0.0, tprof0=0.0,
)

def mlcc(sim, name, n1, n2, c, tcap=1.0):
    """MLCC: ESL + ESR + C(V)=C0/(1+(V/V0)^2) (Q = C0*V0*atan(v/V0)), V0 tu C(Vr/2)/C0 = rhalf (nguon: Murata GRM X5R dien hinh, GIA DINH)"""
    c0 = c["c0"] * (1 + c["tol"]) * tcap
    v0 = (c["vr"] / 2) / math.sqrt(1 / c["rhalf"] - 1)
    a, b = f"{name}_a", f"{name}_b"
    q = (f"Q={c0}*{v0}*atan(x/{v0})" if sim == "lt" else f"q='{c0}*{v0}*atan(v({b},{n2})/{v0})'")
    return (f"L{name} {n1} {a} 0.7n\nR{name}e {a} {b} {c['esr']}\nC{name} {b} {n2} {q}\n")

def ldo(sim, p):
    """AP2112K-3.3 behavioral (KHONG phai model hang). Hieu chinh: dropout (DS39724 Fig. p.10: 255 mV @600 mA 25C),
    foldback ILIM (Fig. p.10: 0.80 A knee, 0.19 A short), PSRR ~65 dB 100Hz-1kHz (Fig. p.11), EN VIL 0.4/VIH 1.5 V, Rdchg 60 ohm."""
    K = p["K"] / (p["rscale"] * (1 + 0.0029 * (p["T"] - 25)))
    vov = f"max(V(xg)+{p['eta']}*(V(in)-4.3)-{p['vth']},0)"
    vds = "(V(in)-V(out))"
    vdsc = f"min({vds},{vov})"
    idr = f"{K}*({vov}*{vdsc}-{vdsc}*{vdsc}/2)*(1+{p['lam']}*max({vds},0))"
    ilim = f"({p['ilk0']}+({p['ilk1']}-{p['ilk0']})*min(max(V(out),0)/2.4,1))"
    cx = 1 / (2 * math.pi * 1e3 * p["fp"])
    return f""".subckt AP2112 in gnd en out
Rfa out fb 210k
Rfb fb gnd 120k
Benf enf gnd V=min(max((V(en)-0.4)/1.1,0),1)*min(max((V(in)-1.8)/0.2,0),1)
Renf enf gnd 1G
Bea ea gnd V=min(max({p['A0']}*({p['vref']}*V(enf)-V(fb)),-0.5),min(V(in),1.9+5*max(0,3.8-V(in))))
Rx ea x 1k
Cx x gnd {cx}
Bg g gnd V=min(max(V(x)+{p['Kp']}*({p['vref']}*V(enf)-V(fb)),0),V(in))
Rg g xg 1k
Cg xg gnd 20p
Rxx x gnd 1G
Bpass in out I=V(enf)*min({idr},{ilim})
Dbody out in DBODY
Biq in gnd I=45u*V(enf)
Bdis out gnd I=V(out)/60*(1-V(enf))
.model DBODY D(Is=1e-12 N=1.1 Rs=0.5)
.ends
"""

def build(cfg):
    p = dict(DEFAULT); p.update(cfg); sim = p["sim"]; T = p["T"]
    _SC["L"] = p["lscale"]; _SC["R"] = p["rscale_pcb"]
    tcap = 1.0 + (-0.03 if T < 10 else (-0.01 if T > 35 else 0.0))  # X5R dC/C vs T (GIA DINH, ~ +-3 %)
    rT = 1 + 0.0039 * (T - 25)                                        # Cu
    L = []; A = L.append
    A("* SIM2-P power deck (generated)"); A(f".options tnom=25 reltol={p.get('reltol',0.002)} abstol=1n"); A(".temp 25")
    if sim == "ng": A(".options gmin=1e-12")
    A(ldo(sim, p))
    # --- AO3401A (level-1 fit: Rds(on) 41/47/60 mohm @ Vgs=-10/-4.5/-2.5 V, VGS(th) -0.9 V typ; datasheet DS Rev 3) ---
    kp = p["q_kp"] * ((T + 273.15) / 298.15) ** -1.5; vto = p["q_vto"] + 0.002 * (T - 25) * (1 if p["q_vto"] < 0 else -1)
    A(f".model AO3401 PMOS(Level=1 Vto={vto} Kp={kp} Lambda=0.02 Rs={p['q_rs']*rT} Rd={p['q_rs']*rT} Is=6e-12 N=1.05 Cbd=0 Cbs=0)")
    # --- USBLC6 zener (behavioral) ---
    def zener(name, node, vbr, rd):
        return f"B{name} {node} 0 I=1m*exp(min((V({node})-{vbr})/0.06,30))+max(V({node})-{vbr}-0.2,0)/{rd}\n"
    analysis = p["analysis"]
    mode_usb = analysis in ("hotplug", "rev", "boot_usb")
    # ---------------- USB side ----------------
    if mode_usb:
        if p["vramp"] > 0: A(f"Vh vh 0 PWL(0 0 {p['vramp']} {p['vh']})")
        else: A(f"Vh vh 0 {p['vh']}")
        A(f"Rsrc vh h1 {p['rsrc']}")
        if p["chost"] > 0:
            A(f"Rhc h1 hc {p['chost_esr']}"); A(f"Chost hc 0 {p['chost']}")
        A(f"Lcab h1 c1 {p['lc']}"); A(f"Rcab c1 c2 {p['rc']}")
        if p["vramp"] > 0 or analysis == "rev":
            A("Rsw c2 vbus_a 0.01")
        else:
            tc = p["tclose"]; pts = [(0, 0), (tc, 0), (tc + 10e-9, 1)]
            t = tc
            for (ton, toff) in p["bounce"]:   # (thoi gian dong, thoi gian ho) sau lan dong dau
                pts.append((t + ton, 1)); pts.append((t + ton + 10e-9, 0)); t = t + ton + toff; pts.append((t, 0)); pts.append((t + 10e-9, 1))
            A("Vgsw gsw 0 PWL(" + " ".join(f"{a:.9g} {b:.9g}" for a, b in pts) + ")")
            A("Ssw c2 vbus_a gsw 0 SWM"); A(".model SWM SW(Vt=0.5 Vh=0.01 Ron=0.01 Roff=10Meg)")
            if p["bounce"]:   # nay tiep diem: tiep diem khong roi hoan toan -> duong 5 ohm (GIA DINH, tranh xung cam khang vo han cua cong tac ly tuong)
                A(f"Vgsw2 gsw2 0 PWL(0 0 {tc:.9g} 0 {tc+10e-9:.9g} 1)"); A("Rbn c2 cb 5"); A("Ssw2 cb vbus_a gsw2 0 SWM")
        if p["tvs"]:
            A(zener("tvs", "vbus_a", p["tvs"]["vbr"], p["tvs"]["rd"]).rstrip())
        # USB1 -> D1 tap -> J1.3 (extract tu .kicad_pcb)
        A(f"Rp1 vbus_a vbus_d {par('USB1.A4','D1.5','R_mohm')*1e-3}")
        A(f"Lp1 vbus_a pq1 {par('USB1.A4','D1.5')}n"); A(f"Rp1b pq1 vbus_d 1u")
        A(zener("d1", "vbus_d", p["vbr"], p["rdz"]).rstrip())
        A(f"Rp2 vbus_d pq2 {par('D1.5','J1.3','R_mohm')*1e-3 + p['rser']}"); A(f"Lp2 pq2 vj3 {par('D1.5','J1.3')}n")
        if p["j23"] or analysis == "hotplug":
            A("Rj23 vj3 pj23 0.015"); A("Lj23 pj23 vbat 10n")
    # ---------------- battery side ----------------
    b = p["batt"]
    if b:
        Rt = b["ri"] * b.get("tf", 1.0)
        sgn = -1 if p["batt_reversed"] else 1
        if p.get("bat_ramp", 0) > 0: A(f"Vocv b0 0 PWL(0 0 {p['bat_ramp']} {sgn*b['ocv']})")
        else: A(f"Vocv b0 0 {sgn*b['ocv']}")
        A(f"Rs b0 b1 {0.55*Rt}")
        A(f"Rpol b1 b2 {0.45*Rt}"); A(f"Cpol b1 b2 {b.get('cp',0.5)}")
        A("Vsens b2 batp 0"); A(f"Rwire batp bat_raw {p['rwire']}")
        # Q1: D=bat_raw, S=vbatp, G=g1 (R1 10k -> GND)
        A("R1 g1 0 10k"); A("Mq1 bat_raw g1 vbatp vbatp AO3401 W=1u L=1u")
        A("Cq1gs g1 vbatp 590p"); A("Cq1gd g1 bat_raw 55p")
        A("Rq1 vbatp pb1 0.004"); A(f"Lq1 pb1 pj {par('Q1.2','J1.1') if ('Q1.2','J1.1') in PATHS else 3}n")
        if p["j12"]:
            A("Rj12 pj pj12 0.015"); A("Lj12 pj12 vbat 10n")
    # ---------------- VBAT -> U1 ----------------
    A(f"Rp3 vbat pq3 {par('J1.2','C1.1','R_mohm')*1e-3}"); A(f"Lp3 pq3 vin {par('J1.2','C1.1')}n")
    A(mlcc(sim, "C1", "vin", 0, p["c1"], tcap)); 
    if p["c1_extra"]: A(mlcc(sim, "C1x", "vin", 0, p["c1_extra"], tcap))
    if p["elko"]:   # tu dien phan / polymer phia VBAT
        e = p["elko"]; A(f"Lel vin el1 3n"); A(f"Rel el1 el2 {e['esr']}"); A(f"Cel el2 0 {e['c']}")
    if p.get("tvs_vin"): A(zener("tvsv", "vin", p["tvs_vin"]["vbr"], p["tvs_vin"]["rd"]).rstrip())
    A("Rdiv vin 0 211k")  # chia ap R14+R15 (tai DC)
    A("XU1 vin 0 vin v33 AP2112")
    # ---------------- 3V3_SYS ----------------
    A(mlcc(sim, "C2", "v33", 0, p["c2"], tcap)); A("C4 v33 0 100n")
    A(f"Rp5 v33 q5 {par('U1.5','C5.1','R_mohm')*1e-3}"); A(f"Lp5 q5 q5b {par('U1.5','C5.1')}n")
    A(mlcc(sim, "C5", "q5b", 0, p["c5"], tcap))
    A("Rp6 v33 q6 0.04"); A("Lp6 q6 q6b 40n"); A(mlcc(sim, "C6", "q6b", 0, p["c6"], tcap)); A("C7 q6b 0 100n")
    A(f"Rp7 v33 q7 {par('U1.5','U2.2','R_mohm')*1e-3}"); A(f"Lp7 q7 v33e {par('U1.5','U2.2')}n")
    # EN
    A(f"R2 v33 en {p['r2']}"); A(mlcc(sim, "C3", "en", 0, p["c3"], tcap)); A("Ren_leak en 0 100Meg")
    # tai ESP32 + mic/cartridge
    if p["prof"]:
        pts = " ".join(f"{t:.9g} {i:.6g}" for t, i in p["prof"])
        A(f"Vprof prof 0 PWL({pts})")
        A("Bload v33e 0 I=V(prof)*min(max((V(v33e)-2.2)/0.6,0),1)")
    A("Cesp2 v33e 0 4.7u")  # tu noi bo/bypass phia module (GIA DINH 4.7 uF hieu dung)
    # ---------------- meas ----------------
    tm = p["tmeas"]
    if analysis == "hotplug":
        A(f".meas tran vpk MAX V(vin)"); A(".meas tran vpk_d MAX V(vbus_d)"); A(".meas tran vpk_a MAX V(vbus_a)")
        A(".meas tran v33max MAX V(v33)")
    elif analysis == "load":
        A(f".meas tran v33min MIN V(v33e) FROM={tm} TO={p['tstop']}"); A(f".meas tran v33pmin MIN V(v33) FROM={tm} TO={p['tstop']}")
        A(f".meas tran vinmin MIN V(vin) FROM={tm} TO={p['tstop']}"); A(f".meas tran v33avg AVG V(v33e) FROM={tm} TO={p['tstop']}")
        A(f".meas tran ibatpk MAX I(Vsens) FROM={tm} TO={p['tstop']}")
    elif analysis in ("boot", "boot_usb"):
        A(".meas tran t28 WHEN V(v33)=2.8 RISE=1"); A(".meas tran ten WHEN V(en)=2.475 RISE=1"); A(".meas tran tenl WHEN V(en)=0.825 RISE=1")
        A(".meas tran v33max MAX V(v33)"); A(".meas tran vinmax MAX V(vin)")
    elif analysis == "rev":
        A(f".meas tran ibat AVG I(Vsens) FROM={p['tstop']*0.7} TO={p['tstop']}")
        A(f".meas tran vbat_r AVG V(vbat) FROM={p['tstop']*0.7} TO={p['tstop']}"); A(f".meas tran v33_r AVG V(v33) FROM={p['tstop']*0.7} TO={p['tstop']}")
    A(f".tran {p['tmax']} {p['tstop']} 0 {p['tmax']}")
    A(".end")
    deck = "\n".join(x for x in L if x) + "\n"
    return deck
