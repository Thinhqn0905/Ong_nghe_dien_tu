"""HV-A: nguon / EN / pin monitor cho Main_board (snapshot hardware/pcb_v1). Sinh deck ngspice, chay qua ngspice_run.py,
ghi ket qua vao <runs>/<UTC>_HWV1_HV-A/ cung manifest.json. Usage: python run_hva.py <runs_root>
Model: behavioral/macro. Gia dinh ghi trong tung deck (xem ASSUME)."""
import subprocess, sys, os, re, json, hashlib, datetime, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RUNNER = HERE.parent / "ngspice_run.py"
NET = HERE.parents[2] / "Main_board" / "Main_board.net"
KICAD = r"C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"
root = pathlib.Path(sys.argv[1])
ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
out = root / f"{ts}_HWV1_HV-A"; out.mkdir(parents=True)
decks = {}

# AO3401A (aosmd datasheet): Vth -0.5..-1.3 (typ -0.9); Rds(on) <=60 mohm @Vgs=-4.5V,Id=-3.5A; Vsd 0.7V@1A; Vgs max +-12V
# KP=4.63 -> 60 mohm @ -4.5 V (worst case); pessimistic at -2.5 V (135 mohm vs 85 max). IS=1.7e-12 -> body diode 0.7 V @ 1 A
MOS = ".model AO3401 PMOS (LEVEL=1 VTO=-0.9 KP=4.63 LAMBDA=0 IS=1.7e-12)\n"

def pp(name, vb=None, esr=0.15, vusb=None, j12=False, j23=False, il=0.35):
    L = [f"* powerpath {name}", MOS]
    if vb is not None: L += [f"Vb bi 0 {vb}", f"Rb bi BATRAW {esr+0.05}"]   # +50 mohm cable/XH contact (assumed)
    L += ["M1 BATRAW G VBATP VBATP AO3401", "R1 G 0 10k",
          f"Rj12 VBATP VBAT {'0.02' if j12 else '1e9'}", f"Rj23 VBUS VBAT {'0.02' if j23 else '1e9'}"]
    if vusb is not None: L += [f"Vu us 0 {vusb}", "Ru us VBUS 0.3"]
    L += ["Rleak VBUS 0 1e9", "Rl2 VBATP 0 1e9", "Rl3 VBAT 0 1e9", "Rl4 BATRAW 0 1e9",
          f"BL VBAT 0 I={il}*min(1,max(0,V(VBAT)/3))", "Cin VBAT 0 1u",
          ".control", "op",
          'echo "RES bat_raw= $&v(BATRAW) vbatp= $&v(VBATP) vbat= $&v(VBAT) vbus= $&v(VBUS) g= $&v(G) ib= $&i(Vb) iu= $&i(Vu)"' if (vb is not None and vusb is not None) else
          ('echo "RES bat_raw= $&v(BATRAW) vbatp= $&v(VBATP) vbat= $&v(VBAT) vbus= $&v(VBUS) g= $&v(G) ib= $&i(Vb) iu= 0"' if vb is not None else
           'echo "RES bat_raw= 0 vbatp= $&v(VBATP) vbat= $&v(VBAT) vbus= $&v(VBUS) g= $&v(G) ib= 0 iu= $&i(Vu)"'),
          ".endc", ".end"]
    decks["PP_" + name] = "\n".join(L)

pp("usb5_j23_nobat", vusb=5.0, j23=True)
pp("usb5_j23_bat4.2", vb=4.2, vusb=5.0, j23=True)
for v in (4.2, 3.7, 3.0): pp(f"bat{v}_j12", vb=v, j12=True)
pp("aa4.8_j12", vb=4.8, esr=0.45, j12=True)
pp("aa3.0_j12", vb=3.0, esr=0.9, j12=True)
pp("BOTHJ_usb5_bat4.2", vb=4.2, vusb=5.0, j12=True, j23=True)
pp("BOTHJ_usb5_aa4.8", vb=4.8, esr=0.45, vusb=5.0, j12=True, j23=True)
pp("rev4.2_j12", vb=-4.2, j12=True)
pp("rev4.8_j12", vb=-4.8, esr=0.45, j12=True)
pp("rev4.2_usb5_j23", vb=-4.2, vusb=5.0, j23=True)
pp("BOTHJ_usb5_rev4.2", vb=-4.2, vusb=5.0, j12=True, j23=True)

# Q2 / F1 (5V_LAB). RF = ASSUMED 2 ohm (datasheet 0ZCJ0020FF2E khong co trong repo -> NOT_VERIFIED)
for nm, v in (("lab5", 5.0), ("lab5.25", 5.25), ("lab12", 12.0), ("lab16", 16.0), ("labrev5", -5.0)):
    decks["Q2_" + nm] = f"""* Q2 {nm}
{MOS}
V5 s 0 {v}
RF s F1B 2
M2 F1B G ANA ANA AO3401
R16 G 0 10k
BL ANA 0 I=0.05*min(1,max(0,V(ANA)/3))
Rl ANA 0 1e9
Rl2 F1B 0 1e9
.control
op
echo "RES ana= $&v(ANA) g= $&v(G) f1b= $&v(F1B) i= $&i(V5)"
.endc
.end"""

# LDO macro (DC dropout + dynamic). ASSUMED (khong lay tu datasheet): loop gm=7 S (~100 kHz crossover), pole 0.16 us, DC gain 150 S, trim corner 2 kHz.
# DS39724 Rev2-2 tr.8: Vdrop 125/200 mV@300mA, 250/400 mV@600mA (typ/max); Iout(max) 600 mA; Iq 55/80 uA
def ldo(name, ocv, ri, rdo, istep, cout, vin_ramp="100u", tstop="4m", pulse=True):
    src = f"Vocv ocv 0 {ocv}" if not vin_ramp else f"Vocv ocv 0 PWL(0 0 {vin_ramp} {ocv} 100 {ocv})"
    if pulse:
        ld = f"IL out 0 PWL(0 {istep[0]} 1m {istep[0]} 1.001m {istep[1]} 2m {istep[1]} 2.001m {istep[0]} 10 {istep[0]})"
    else:
        ld = f"IL out 0 {istep[1]}"
    decks["LDO_" + name] = f"""* LDO {name}
{MOS}
{src}
Rs ocv bq {ri}
M1 bq G VBATP VBATP AO3401
R1 G 0 10k
Rj VBATP VBAT 0.02
C1 VBAT 0 1u
Iq VBAT 0 55u
Bi VBAT x I=max(0,min(min(0.6, V(f)+V(itr)), (V(VBAT)-V(out))/{rdo}))
Vs x out 0
Bf0 0 f I=7*(3.3-V(out))
Rf f 0 1
Cf f 0 0.16u
Bint 0 itr I=0.15*(3.3-V(out))
Ci itr 0 80n
Rint itr 0 1k
Cout out 0 {cout}
Rout out 0 1e9
{ld}
.options reltol=1e-4
.control
tran 0.2u {tstop}
meas tran vout_min min v(out) from=0.9m to=2.5m
meas tran vbat_min min v(VBAT) from=0.9m to=2.5m
meas tran vout_pre find v(out) at=0.9m
meas tran vout_late find v(out) at=1.9m
meas tran t3135 when v(out)=3.135 rise=1
echo "RES vout_min= $&vout_min vbat_min= $&vbat_min vout_pre= $&vout_pre vout_late= $&vout_late t3135= $&t3135"
.endc
.end"""

for ocv in (3.2, 3.4, 3.6, 3.8, 4.2):
    for ri in (0.2, 0.675):
        for istep in (0.355, 0.5):
            ldo(f"ocv{ocv}_ri{ri}_i{istep}_rdomax_c16u", ocv, ri, 0.667, (0.05, istep), "16u")
ldo("ocv3.7_ri0.2_i0.355_rdotyp_c16u", 3.7, 0.2, 0.4167, (0.05, 0.355), "16u")
ldo("ocv3.7_ri0.2_i0.355_rdotyp_c33u", 3.7, 0.2, 0.4167, (0.05, 0.355), "33u")
ldo("ocv3.7_ri0.2_i0.355_rdomax_c1u2", 3.7, 0.2, 0.667, (0.05, 0.355), "1.2u")  # chi C2+C4, khong C5/C6
ldo("startup_3.7V_100us", 3.7, 0.2, 0.667, (0.005, 0.005), "16u", tstop="4m", pulse=False)
ldo("startup_4.8V_100us", 4.8, 0.675, 0.667, (0.005, 0.005), "16u", tstop="4m", pulse=False)

# EN: R2=45k (3V3_SYS->EN), C3=1uF, ESP32 EN leakage IIH ~50 nA max (ESP32-S3 DS v2.2 Table 5-x DC chars, 50 nA)
def en(name, r, tr, hold=None, toff=None, diode=False):
    # 3V3 ramp 0->3.3V in tr; if toff: after settle, 3V3 collapses to 0 for toff then returns (1 ms ramps)
    pwl = f"0 0 {tr} 3.3 1 3.3" if toff is None else f"0 0 {tr} 3.3 0.8 3.3 0.8001 0 {0.8+toff} 0 {0.8+toff+0.001} 3.3 {1.5+toff} 3.3"
    stop = 0.8 + (toff if toff else 0) + 0.3
    D = "D1 EN V33 DCLAMP\n.model DCLAMP D (IS=1e-14)" if diode else ""
    decks["EN_" + name] = f"""* EN {name}
V33 V33 0 PWL({pwl})
R2 V33 EN {r}
C3 EN 0 1u
Rleak EN 0 {3.3/50e-9:.4g}
{D}
.options reltol=1e-4
.control
tran 10u {stop}
meas tran t_v33_2p8 when v(V33)=2.8 rise=1
meas tran t_en_hi when v(EN)=2.475 rise=1
meas tran en_min_after_t0 min v(EN) from=0.8 to={stop}
let td = t_en_hi - t_v33_2p8
echo "RES t_v33_2p8= $&t_v33_2p8 t_en_hi= $&t_en_hi delay= $&td en_min= $&en_min_after_t0"
.endc
.end"""
for r, rn in ((45e3, "45k"), (10e3, "10k")):
    for tr in (1e-4, 2e-3, 20e-3, 100e-3):
        en(f"{rn}_ramp{tr*1e3:g}ms", r, tr)
    for toff in (0.01, 0.05, 0.1, 0.3):
        en(f"{rn}_dip{toff*1e3:g}ms_nodiode", r, 1e-3, toff=toff)
        en(f"{rn}_dip{toff*1e3:g}ms_diode", r, 1e-3, toff=toff, diode=True)

# Hot-plug USB (J1 jumper 2-3): cable L/R -> C1 1uF. AP2112 abs max VIN 6.5 V (DS39724 tr.3)
for L in (0.5e-6, 1e-6, 2e-6):
    for R in (0.1, 0.3, 0.5):
        decks[f"HOT_L{L*1e6:g}u_R{R}"] = f"""* hotplug
Vu us 0 PWL(0 0 1u 5.25)
Ls us m {L}
Rc m VBAT {R}
C1 VBAT 0 1u
Rl VBAT 0 100
.options reltol=1e-4
.control
tran 5n 50u
meas tran vpk max v(VBAT)
echo "RES vpk= $&vpk"
.endc
.end"""

# Divider R14=160k / R15=51k / C8=100n -> IO1
for v in (2.7, 3.0, 3.6, 3.9, 4.2, 4.5, 4.8, 5.0, 5.25):
    decks[f"ADC_{v}"] = f"""* ADC divider
Vb VBAT 0 {v}
R14 VBAT A 160k
R15 A 0 51k
C8 A 0 100n
Rin A 0 1e12
.control
op
echo "RES vadc= $&v(A) ibat= $&i(Vb)"
.endc
.end"""

res = {}; logs = {}
def run(k, deck):
    p = out / f"{k}.cir"; p.write_text(deck + "\n")
    r = subprocess.run([sys.executable, str(RUNNER), str(p), str(out / f"{k}.out.txt")], capture_output=True, text=True)
    m = re.search(r"RES (.*)", r.stdout)
    d = {}
    if m:
        toks = m.group(1).split()
        for a, b in zip(toks[::2], toks[1::2]): 
            try: d[a.rstrip("=")] = float(b)
            except ValueError: d[a.rstrip("=")] = b
    else: d["ERROR"] = (r.stdout + r.stderr)[-300:]
    res[k] = d
for k, d in decks.items(): run(k, d)
(out / "results.json").write_text(json.dumps(res, indent=1))
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
ver = subprocess.run([KICAD, "version"], capture_output=True, text=True).stdout.strip()
man = {"id": "HV-A", "utc": ts, "cmd": f"python {pathlib.Path(__file__).name} {root}",
       "kicad_cli": ver, "ngspice": "ngspice-46 (KiCad 10.0.8 ngspice.dll, shared)",
       "inputs": {"Main_board.net": sha(NET), "run_hva.py": sha(__file__), "ngspice_run.py": sha(RUNNER),
                  "references/datasheets/AP2112.pdf": sha(HERE.parents[4] / "references/datasheets/AP2112.pdf"),
                  "references/datasheets/AO3401A.pdf": sha(HERE.parents[4] / "references/datasheets/AO3401A.pdf"),
                  "references/datasheets/ESP32-S3-WROOM-1.pdf": sha(HERE.parents[4] / "references/datasheets/ESP32-S3-WROOM-1.pdf"),
                  "references/datasheets/ESP32-S3.pdf": sha(HERE.parents[4] / "references/datasheets/ESP32-S3.pdf")},
       "n_decks": len(decks), "errors": [k for k, v in res.items() if "ERROR" in v]}
(out / "manifest.json").write_text(json.dumps(man, indent=1))
print(out, len(decks), "errors:", man["errors"])
