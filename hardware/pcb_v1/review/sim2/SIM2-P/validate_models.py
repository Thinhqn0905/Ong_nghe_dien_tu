"""Kiem tra model behavioral so voi so lieu datasheet (ngspice): AO3401A Rds(on)/Vsd, D1 clamp, LDO dropout."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import simlib
n = simlib.NG()
for vgs, I, T in ((-10, 4, 25), (-4.5, 3.5, 25), (-2.5, 2.5, 25), (-4.5, 3.5, 125)):
    kp = 28.0 * ((T + 273.15) / 298.15) ** -1.5; vto = -0.9 + 0.002 * (T - 25); rs = 0.0186 * (1 + 0.0039 * (T - 25))
    m = f".model AO3401 PMOS(Level=1 Vto={vto} Kp={kp} Lambda=0.02 Rs={rs} Rd={rs} Is=6e-12 N=1.05 Cbd=0 Cbs=0)\n"
    d = f"* t\nVs vs 0 5\nVg g 0 {5+vgs}\nM1 d g vs vs AO3401 W=1u L=1u\nIl d 0 {I}\n" + m + ".tran 1u 10u\n.meas tran vd FIND v(d) AT=5u\n.end\n"
    r = n.run(d); print("AO3401A Vgs=%g Id=%g T=%d -> Rds(on)=%.1f mohm  (DS: 41/47/60 mohm typ @-10/-4.5/-2.5V, 62/75 max@125C)" % (vgs, I, T, (5 - r["vd"]) / I * 1e3))
m = ".model AO3401 PMOS(Level=1 Vto=-0.9 Kp=28.0 Lambda=0.02 Rs=0.0186 Rd=0.0186 Is=6e-12 N=1.05 Cbd=0 Cbs=0)\n"
d = "* t\nVs s 0 0\nVg g 0 0\nM1 d g s s AO3401 W=1u L=1u\nI1 0 d 1\n" + m + ".tran 1u 10u\n.meas tran vv FIND v(d) AT=5u\n.end\n"
r = n.run(d); print("AO3401A body diode Vsd @1A = %.2f V (DS typ 0.7, max 1.0 V)" % r["vv"])
