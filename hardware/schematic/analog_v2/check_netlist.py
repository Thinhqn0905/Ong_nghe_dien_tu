"""Kỳ vọng độc lập theo D-V2-08/09/20/21 và ICD 08."""
from __future__ import annotations

import argparse
import csv
import xml.etree.ElementTree as ET
from pathlib import Path

EXPECTED = {
    "3V3_CART": "J1:1 U1:1 C1:1 U3:4 C11:1 C12:1 TP9:1",
    "5V_ANA": "J1:8 U2:8 R4:1 C4:1 C5:1 U3:3 C9:1 C10:1 TP8:1",
    "GND": ("J1:2 J1:5 U1:4 C1:2 U2:4 R5:2 C3:2 C4:2 C5:2 C6:2 "
            "U3:2 U3:5 R7:2 R8:2 R9:2 C8:2 C9:2 C10:2 C11:2 C12:2 C13:2 C14:2 TP10:1"),
    "MD0": "U3:10 R7:1",
    "MD1": "U3:11 R8:1",
    "FMT": "U3:12 R9:1",
    "MIC_P": "U1:2 C2:1 TP11:1",
    "AFE_IN": "C2:2 R1:1 U2:3 TP12:1",
    "VMID": "R4:2 R5:1 C3:1 U2:5 TP13:1",
    "VBIAS": "U2:6 U2:7 R1:2 R3:2 TP1:1",
    "FB": "U2:2 R2:2 R3:1",
    "AMP_OUT": "U2:1 R2:1 R6:1 TP2:1",
    "AA": "R6:2 C6:1 C7:1",
    "ADC_L": "C7:2 U3:13 TP14:1",
    "ADC_R": "C8:1 U3:14",
    "ADC_VREF": "U3:1 C13:1 C14:1 TP3:1",
    "MCLK": "J1:7 U3:6 TP4:1",
    "BCLK": "J1:3 U3:8 TP5:1",
    "WS": "J1:4 U3:7 TP6:1",
    "ADC_DOUT_SRC": "U3:9 R28:1",
    "ADC_DOUT": "R28:2 J1:6 TP7:1",
}
NC = {"U1:3"}
VALUES = {
    "U1": "ICS-40730", "U2": "MCP6022-I/SN", "U3": "PCM1808PWR",
    "J1": "B8B-XH-A(LF)(SN)",
    "R1": "100k 1%", "R2": "9k 0.1%", "R3": "1k 0.1%",
    "R4": "10k 1%", "R5": "10k 1%", "R6": "100R 1%",
    "R7": "10k 1%", "R8": "10k 1%", "R9": "10k 1%",
    "R28": "0Ω",
    **{f"C{i}": value for i, value in enumerate([
        "100nF", "2.2uF 25V", "47uF 10V", "100nF", "1uF 10V", "10nF C0G",
        "2.2uF 25V", "2.2uF >=10V", "100nF", "10uF 16V", "100nF",
        "10uF 16V", "100nF", "10uF 16V"], 1)},
}
FOOTPRINTS = {
    "U1": "AnalogV2:ICS-40730_DS000139",
    "U2": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "U3": "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
    "J1": "Connector_JST:JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical",
    "C3": "Capacitor_SMD:CP_Elec_5x5.4",
    "R28": "Resistor_SMD:R_0603_1608Metric",
    **dict.fromkeys(("C2", "C7"), "Capacitor_SMD:C_0805_2012Metric"),
    **{ref:"Capacitor_SMD:CP_Elec_4x5.4" for ref in ["C10","C12","C14"]},
}
CAP_SYMBOLS = {
    **dict.fromkeys(("C2", "C7"), ("C2012X7R1E225K125AB", "C")),
    **dict.fromkeys(("C10", "C12", "C14"), ("UWT1C100MCL1GB", "C_Polarized")),
}
MPNS = {"R28": "0603WAF0000T5E", **{ref: mpn for ref, (mpn, _) in CAP_SYMBOLS.items()}}
VALUES.update({f"TP{i}": net for i, net in enumerate([
    "VBIAS", "AMP_OUT", "ADC_VREF", "MCLK", "BCLK", "WS", "ADC_DOUT",
    "5V_ANA", "3V3_CART", "GND", "MIC_P", "AFE_IN", "VMID", "ADC_L"], 1)})


def read_netlist(path: Path):
    root = ET.parse(path).getroot()
    nets, unused = {}, set()
    for net in root.findall("nets/net"):
        pins = {f'{n.attrib["ref"]}:{n.attrib["pin"]}' for n in net.findall("node")}
        name = net.attrib["name"].rsplit("/", 1)[-1]
        if name.startswith("unconnected-"):
            assert len(pins) == 1
            unused.update(pins)
        else:
            assert name not in nets, name
            nets[name] = pins
    return nets, unused


def check(path: Path, bom: Path) -> None:
    nets, unused = read_netlist(path)
    expected = {name: set(pins.split()) for name, pins in EXPECTED.items()}
    assert nets == expected, {name: (nets.get(name), expected.get(name))
                              for name in nets.keys() | expected.keys()
                              if nets.get(name) != expected.get(name)}
    assert unused == NC, unused
    parts = {c.attrib["ref"]: c for c in ET.parse(path).findall("components/comp")}
    assert set(parts) == set(VALUES) | {f"TP{i}" for i in range(1, 15)}
    for ref, value in VALUES.items():
        assert parts[ref].findtext("value") == value, ref
    with bom.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(parts)
    assert {r["ref"] for r in rows} == parts.keys()
    for row in rows:
        ref = row["ref"]
        assert row["value"] and parts[ref].findtext("value") == row["value"], ref
        assert row["footprint"] and parts[ref].findtext("footprint") == row["footprint"], ref
        assert row["footprint_status"] == "PROVISIONAL", ref
        if ref in FOOTPRINTS:
            assert row["footprint"] == FOOTPRINTS[ref], ref
        if ref in MPNS:
            assert row["mpn"] == parts[ref].findtext("fields/field[@name='MPN']") == MPNS[ref], ref
        if ref in CAP_SYMBOLS:
            assert parts[ref].find("libsource").attrib["part"] == CAP_SYMBOLS[ref][1], ref
            assert row["procurement_status"] == "PENDING_PROCUREMENT", ref
        assert not any(p.attrib.get("name") == "dnp" for p in parts[ref].findall("property")), ref
    print(f"PASS: {len(nets)} net, {sum(map(len, nets.values()))} chân nối, 1 NC; "
          f"{len(rows)}/{len(parts)} BOM/footprint; gain 10x; strap 000 qua 3 x 10k")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("--bom", type=Path, default=Path(__file__).resolve().parent / "bom_analog.csv")
    args = parser.parse_args()
    check(args.netlist, args.bom)
