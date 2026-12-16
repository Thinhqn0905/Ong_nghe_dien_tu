"""HV-A DERIVED: OCV can de 3V3>=3.0, nhiet AP2112, ADC divider. Usage: python derived_hva.py <run_dir>
Nguon: AP2112 DS39724 Rev2-2 (Vdrop max 200mV@300mA, 400mV@600mA, thetaJA SOT25 184 C/W); Rq1 = Rds(on) max 60 mohm (AO3401A, Vgs=-4.5V) + 20 mohm jumper + 50 mohm day (ASSUMED)."""
import json, sys, pathlib
out = {}; rq1 = 0.060 + 0.02 + 0.05
for I in (0.1, 0.2, 0.355, 0.5):
    for nm, rdo in (("typ", 0.4167), ("max", 0.667)):
        for ri in (0.2, 0.45, 0.9):
            out[f"I{I}_{nm}_ri{ri}"] = round(3.0 + rdo * I + I * (ri + rq1) + 55e-6 * (ri + rq1), 3)
th = {}
for vin in (4.2, 4.8, 5.0, 5.25):
    for I in (0.05, 0.1, 0.15, 0.2, 0.355):
        P = (vin - 3.3) * I + vin * 80e-6
        th[f"vin{vin}_I{I}"] = dict(P_mW=round(P * 1e3, 1), dTj=round(P * 184, 1), Tj_at_TA40=round(40 + P * 184, 1), Tj_at_TA25=round(25 + P * 184, 1))
adc = {}
for v in (2.7, 3.0, 3.9, 4.2, 4.5, 4.8, 5.0, 5.25):
    for nm, (a, b) in (("nom", (160e3, 51e3)), ("tol1pct_hi", (160e3 * .99, 51e3 * 1.01)), ("tol1pct_lo", (160e3 * 1.01, 51e3 * .99))):
        adc[f"v{v}_{nm}"] = round(v * b / (a + b), 4)
rs = 160e3 * 51e3 / 211e3
json.dump(dict(ocv_needed_for_3V3_ge_3p0=out, rq1_assumed=rq1, thermal=th, adc=adc,
    divider_uA={f"{v}V": round(v / 211e3 * 1e6, 1) for v in (3.0, 3.6, 4.5, 4.8, 5.0)}, adc_source_R_ohm=rs,
    adc_RC_corner_Hz=1 / (2 * 3.14159 * rs * 100e-9),
    en_ms=dict(tau_45k=45.0, t_to_0p75Vdd_45k=45e3 * 1e-6 * 1.3863 * 1e3, t_to_0p75Vdd_10k=10e3 * 1e-6 * 1.3863 * 1e3)),
    open(pathlib.Path(sys.argv[1]) / "derived.json", "w"), indent=1)
