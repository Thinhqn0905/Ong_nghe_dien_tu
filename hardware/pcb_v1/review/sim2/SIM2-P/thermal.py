"""Nhiet AP2112K SOT-23-5. P = (Vin-Vout)*Iavg + Vin*Ig ; Tj = Ta + P*thetaJA.
theta: 184 C/W (DS39724 tr.3, 'No heatsink' SOT25); GIA DINH 2 muc cho dong PCB (xem bao cao: mo hinh canh toa nhiet xuyen tam).
Vout=3.3 V; Ig(I) = 57 uA + 0.26 mA/A * I (DS39724 tr.10 Hinh 'Ground Current vs Output Current')."""
import json, sys, csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import profiles
out = sys.argv[1]
THETA = {"184 (datasheet, no heatsink)": 184.0, "140 (PCB, uoc luong)": 140.0, "110 (PCB, lac quan)": 110.0}
cases = {k: profiles.avg(profiles.profile(k, 0.2)) for k in ("ble_adv", "ble_conn", "ble_20dbm", "wifi_tx")}
cases["ble_conn_peak_cont(202mA+base)"] = 0.202 + 0.075 * 0  # dong lien tuc kiem tra
cases["wifi_tx_100pct(355mA)"] = 0.355 + 0.0
cases["wifi_tx_100pct+base(430mA)"] = 0.355 + profiles.BASE
VIN = {"USB 5.25 V": 5.25, "USB 5.0 V": 5.0, "3xAA 4.8 V (OCV, ~4.7 sau Ri)": 4.7, "Li-ion 4.2 V": 4.1, "3xAA 3.9 V": 3.8}
rows = []
for cn, I in cases.items():
    for vn, vin in VIN.items():
        P = (vin - 3.3) * I + vin * (57e-6 + 0.26e-3 * I)
        for tn, th in THETA.items():
            for Ta in (25, 45):
                rows.append(dict(profile=cn, Iavg_mA=round(I * 1e3, 1), Vin=vn, P_mW=round(P * 1e3, 1), theta=tn, Ta=Ta, Tj=round(Ta + P * th, 1)))
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r["theta"].startswith(("184", "140")) and r["Ta"] == 45 and r["Vin"].startswith(("USB 5.25", "3xAA 4.8")): print(r)
