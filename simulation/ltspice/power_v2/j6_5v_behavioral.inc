* MODEL_SIM: J6 -> F1 -> Q2 -> J_CART.8 -> A1.
* F1 MF-NSMF020X-2: 3.3 ohm R1max @23C; 3.5/5 ohm tieu chi D-V2-16.
* shortcut: R co dinh khong model nhiet/trip, do mau khi co F1.
RWIN vin j6 {RWIRE/2}
RF1 j6 fused {RFUSE}
RWOUT source ana {RWIRE/2}
R26 gate 0 10k
* Q2: D=fused, S=source, G=gate. 60mOhm max @-4.5V, AOS Rev3.1 p2.
* shortcut: conductance/C/diode don gian, thay bang model/trace khi co mau.
BQ2 fused source I=V(fused,source)*(1/5Meg+limit((V(source,gate)-0.5)/2,0,1)/{RON})
DBODY fused source Q2BODY
.model Q2BODY D(Is=1p N=1 Rs=20m)
CGS gate source 590p
CGD gate fused 55p
CDS fused source 25p
* A1 netlist: C4/C5 U2; C9/C10 U3; C3 sau R4/R5.
C4 ana 0 {100n*CSCALE}
C5 ana 0 {1u*CSCALE}
C9 ana 0 {100n*CSCALE}
C10 ana 0 {10u*CSCALE}
R4 ana vmid 10k
R5 vmid 0 10k
C3 vmid 0 {47u*CSCALE}
* 11m ADC + 2.7m opamp + 0.25m phu; divider them ~0.25m @5V.
* shortcut: tai tat duoi rail va xung gia dinh, thay bang trace A1 khi do bench.
BLOAD ana 0 I=(13.95m+{ISTEP}*V(step))*limit(V(ana)/2.5,0,1)
* Gear tranh dao dong so cua tu ly tuong va ky sinh Q2 rat nhanh.
.options plotwinsize=0 reltol=1e-5 abstol=1p method=gear threads=1
.temp 25
.save V(vin) V(j6) V(fused) V(source) V(ana) V(gate) V(vmid) I(VJ6) I(BQ2) I(DBODY) I(C4) I(C5) I(C9) I(C10) I(R4)
