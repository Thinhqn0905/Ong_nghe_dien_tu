"""HV-C: macro-model + netlist builder cho chuoi analog Cartridge (ICS-40730 -> MCP6022 -> PCM1808).
Nguon su that ket noi/gia tri: Cartridge_board.net + .csv. Thong so IC: datasheet trong references/datasheets (xem docs trong bao cao).
ASSUMPTION (khong co trong datasheet): Ro op-amp 100R, cuc 2 op-amp 21.4MHz (PM 65deg), Rout VREF PCM1808, 1/f noise bo qua."""

OPAMP = """
* MCP6022 macro-model (DS20001685F): SR ~7V/us (clamp I=110mA / Cx), x kep trong ray bang diode; Aol 110dB, GBW 10MHz, PM 65deg, PSRR 90dB(DC), en 8.7nV/rtHz, Vos param, swing VSS+15mV..VDD-20mV
.model DM D(Is=1e-12 n=1)
.subckt MCP6022 inp inn out vdd vss params: vos=0
Rn inp ip 4.57k
Bvs ip ip2 V = {vos} + (V(vdd,vss)-5)/31623
Bd d 0 V = 1000*V(ip2,inn)
Bg 0 x I = 1m*(V(d)>110 ? 110 : (V(d)<-110 ? -110 : V(d)))
Rx x 0 316k
Cx x 0 15.9n
Bcp cp 0 V = V(vdd)+0.3
Bcn cn 0 V = V(vss)-0.3
D1 x cp DM
D2 cn x DM
By y 0 V = V(x)>V(vdd)-0.02 ? V(vdd)-0.02 : (V(x)<V(vss)+0.015 ? V(vss)+0.015 : V(x))
Rp y z 1k
Cp z 0 7.43p
Eb w 0 z 0 1
Ro w out 100
.ends
"""

MIC = """
* ICS-40730 OUTPUT+ (single-ended): offset 0.72V, Zout 180R, sens -38dBV@94dBSPL, LF -3dB 20Hz (DS-000139 Rev1.1)
* sig = EMF acoustic (V). Rnm tao nhiem nhieu trang (density = sqrt(4kT*rnm)).
.subckt ICS40730_SE vdd gnd out sig params: fhp=20 rnm=1
Chp sig h 1u
Rhp h gnd {1/(6.2832*fhp*1u)}
Vz nz gnd 0
Rnm nz nzb {rnm}
Bo mo gnd V = 0.72*min(V(vdd,gnd)/3.3,1) + V(h,gnd) + V(nzb,gnd)
Rs mo out 180
.ends
"""

ADC = """
* PCM1808 analog input: VREF=0.5*VCC behind Rref (ASSUMPTION), Zin 60k (DS table), noise cua R noi bo tat (tinh rieng)
.subckt PCM1808_AIN vcc vref vinl vinr params: rref=2.5k
Bref rin 0 V = 0.5*V(vcc)
Rref rin vref {rref} noisy=0
Rinl vinl vref 60k noisy=0
Rinr vinr vref 60k noisy=0
.ends
"""

def afe(vana_src="DC 5", v33_src="DC 3.3", mic_sig="DC 0", c2="22u", r1="100k", rnm=1, mic_fhp=20,
        vos_a=0, vos_b=0, rref="2.5k", extra_ac="", c5="47u", ac_vana=False):
    """Netlist theo Cartridge_board.net (ref giu nguyen)."""
    return f"""
Vana vana 0 {vana_src}
V33 v33 0 {v33_src}
Vsig sig 0 {mic_sig}
XU1 v33 0 mic_p sig ICS40730_SE params: fhp={mic_fhp} rnm={rnm}
C1 v33 0 100n
C10 v33 0 10u
C11 v33 0 100n
C2 mic_p afe_in {c2}
R1 vbias afe_in {r1}
XU2A afe_in fb amp_out vana 0 MCP6022 params: vos={vos_a}
R5 amp_out fb 9k
R6 fb vbias 1k
XU2B vmid vbias vbias vana 0 MCP6022 params: vos={vos_b}
R2 vana vmid 10k
R3 vmid 0 10k
C5 vmid 0 {c5}
C15 vmid 0 100n
C3 vana 0 100n
C4 vana 0 10u
C8 vana 0 10u
C9 vana 0 100n
R4 amp_out aa 100
C6 aa 0 10n
C7 aa adc_l 2.2u
C14 adc_r 0 2.2u
XU3 vana vref adc_l adc_r PCM1808_AIN params: rref={rref}
C12 vref 0 10u
C13 vref 0 100n
{extra_ac}
Badc adcd 0 V = V(adc_l)-V(vref)
"""

def deck(title, body, control):
    return f"* {title}\n{OPAMP}{MIC}{ADC}{body}\n.options reltol=1e-4 vntol=1e-9 abstol=1e-12 gmin=1e-13\n.control\n{control}\n.endc\n.end\n"
