"""Đối chiếu đầy đủ các đầu chân trên mỗi net của KiCad."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from generate import balanced

# Kỳ vọng theo D23/D28/D30, datasheet và reset_alt_model_params.md.
EXPECTED = {
    "BAT_RAW": "J1:1 Q1:3",
    "AA_PLUS": "Q1:2 SW1:1",
    "Q1_GATE": "Q1:1 R25:1",
    "VBAT": "SW1:2 U2:1 U2:3 C1:1 C2:1 R11:1 TP1:1",
    "3V3_SYS": "U2:5 C3:1 C4:1 R14:1 U1:2 C7:1 C8:1 R10:1 R5:1 TP2:1",
    "GND": (
        "J1:2 U2:2 C1:2 C2:2 C3:2 C4:2 SW2:2 C6:2 "
        "U1:1 U1:40 U1:41 C7:2 C8:2 SW3:2 J4:1 J5:2 "
        "J2:2 J2:6 C9:2 C11:2 R4:2 J3:A1 J3:A12 J3:B1 J3:B12 J3:S1 "
        "R6:2 R7:2 R12:2 C10:2 TP4:1 R25:2 U5:2"
    ),
    "EN": "R14:2 SW2:1 C6:1 U1:3 TP3:1",
    "BOOT_N": "U1:27 R10:2 SW3:1",
    "I2S_SCK_MCU": "U1:4 R2:1",
    "I2S_WS_MCU": "U1:5 R3:1",
    "I2S_SCK": "R2:2 J2:3 TP5:1",
    "I2S_WS": "R3:2 J2:4 TP6:1",
    "I2S_SD": "U1:6 J2:5 R4:1 TP7:1",
    "3V3_MIC": "R5:2 J2:1 C9:1 C11:1",
    "USB_VBUS": "J3:A4 J3:A9 J3:B4 J3:B9 SW1:3 U5:5",
    "CC1": "J3:A5 R6:1",
    "CC2": "J3:B5 R7:1",
    "USB_DP": "J3:A6 J3:B6 R8:1 U5:1 U5:6",
    "USB_DM": "J3:A7 J3:B7 R9:1 U5:3 U5:4",
    "USB_DP_MCU": "R8:2 U1:14",
    "USB_DM_MCU": "R9:2 U1:13",
    "VBAT_ADC": "R11:2 R12:1 C10:1 U1:39",
    "UART0_TX": "U1:37 J4:2",
    "UART0_RX": "U1:36 J4:3",
    "UART1_TX": "U1:10 J5:1",
}

NC = {"U2:4", "J3:A8", "J3:B8"} | {
    f"U1:{pad}" for pad in set(range(1, 42))
    - {1, 2, 3, 4, 5, 6, 10, 13, 14, 27, 36, 37, 39, 40, 41}
}

# ICD08/D-V2-09/10/20: giữ nguyên 25 net V1.
V2_EXPECTED = dict(EXPECTED)
for net, pins in {
    "3V3_MIC": "J7:1", "GND": "J7:2 J7:5 J6:2 R26:2",
    "I2S_SCK": "J7:3", "I2S_WS": "J7:4", "I2S_SD": "J7:6",
}.items():
    V2_EXPECTED[net] += " " + pins
V2_EXPECTED.update({
    "MCLK_MCU": "U1:12 R27:1",
    "MCLK": "R27:2 J7:7 TP8:1",
    "5V_LAB_RAW": "J6:1 F1:1",
    "5V_LAB_FUSED": "F1:2 Q2:3",
    "Q2_GATE": "Q2:1 R26:1",
    "5V_ANA": "Q2:2 J7:8 TP9:1",
})
V2_NC = NC - {"U1:12"}

# D-V3M-06/07: chỉ tách DIN analog; clock và nguồn giữ nguyên.
DUAL_EXPECTED = V2_EXPECTED | {
    "I2S_SD": EXPECTED["I2S_SD"],
    "DIN_ANA": "J7:6 R28:2",
    "DIN_ANA_MCU": "R28:1 U1:17 TP10:1",
}
DUAL_NC = V2_NC - {"U1:17"}


VALUES = {
    "R6": "5.1k", "R7": "5.1k", "R10": "10k", "R11": "160k 1%", "R12": "51k 1%",
    "R14": "10k 1%", "R25": "10k", "Q1": "AO3401A", "U5": "USBLC6-2SC6", "C6": "1µF",
    "C7": "22µF", "C8": "100nF", "C9": "100nF",
    "C10": "100nF", "C11": "4.7µF", "U1": "ESP32-S3-WROOM-1-N8R8", "U2": "AP2112K-3.3",
}
FOOTPRINTS = {
    "Q1": "Package_TO_SOT_SMD:SOT-23",
    "U5": "Package_TO_SOT_SMD:SOT-23-6",
}
DNP = set()
V2_VALUES = {"J7": "J_CART", "J6": "5V LAB", "Q2": "AO3401A",
             "R26": "10k", "R27": "0Ω", "F1": "MF-NSMF020X-2", "TP8": "TP_MCLK", "TP9": "TP_5V_ANA"}
V2_FOOTPRINTS = {
    "J7": "Connector_JST:JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical",
    "J6": "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
    "Q2": "Package_TO_SOT_SMD:SOT-23", "F1": "Fuse:Fuse_1206_3216Metric",
    "R27": "Resistor_SMD:R_0603_1608Metric",
}
V2_MPNS = {"F1": "MF-NSMF020X-2", "R27": "0603WAF0000T5E"}


def components(path: Path) -> dict[str, str]:
    source = path.read_text(encoding="utf-8")
    return {match[1]: balanced(source, match.start())
            for match in re.finditer(r'\(comp\s+\(ref\s+"([^"]+)"\)', source)}


def read_netlist(path: Path) -> tuple[dict[str, set[str]], set[str]]:
    source = path.read_text(encoding="utf-8")
    nets = {}
    nc = set()
    for match in re.finditer(r'\(net\s+\(code\s+"?\d+"?\)', source):
        block = balanced(source, match.start())
        name, = re.findall(r'\(name\s+"([^"]+)"\)', block)
        nodes = {f"{ref}:{pin}" for ref, pin in re.findall(
            r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', block
        )}
        if name.startswith("unconnected-") and len(nodes) == 1:
            nc.update(nodes)
        else:
            short_name = name.rsplit("/", 1)[-1]
            if short_name in nets:
                raise ValueError(f"Net trùng tên ở nhiều nhánh: {name}")
            nets[short_name] = nodes
    return nets, nc


def check(path: Path, case: str = "v3_dual") -> None:
    nets, nc = read_netlist(path)
    table, wanted_nc = {"v1": (EXPECTED, NC), "v2_main": (V2_EXPECTED, V2_NC),
                        "v3_dual": (DUAL_EXPECTED, DUAL_NC)}[case]
    values = VALUES | (V2_VALUES if case != "v1" else {})
    footprints = FOOTPRINTS | (V2_FOOTPRINTS if case != "v1" else {})
    mpns = dict(V2_MPNS)
    if case == "v3_dual":
        values.update(R28="0Ω", TP10="TP_DIN_ANA")
        footprints.update(J2="Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical",
                          R28="Resistor_SMD:R_0603_1608Metric", TP10="TestPoint:TestPoint_Pad_D1.5mm")
        mpns.update(J2="B6B-XH-A(LF)(SN)", R28="0603WAF0000T5E")
    expected = {name: set(pins.split()) for name, pins in table.items()}
    failures = []
    for name in sorted(nets.keys() | expected.keys()):
        actual, wanted = nets.get(name, set()), expected.get(name, set())
        if actual != wanted:
            failures.append(f"{name}: thiếu {sorted(wanted - actual)}, thừa {sorted(actual - wanted)}")
    if nc != wanted_nc:
        failures.append(f"NC: thiếu {sorted(wanted_nc - nc)}, thừa {sorted(nc - wanted_nc)}")
    parts = components(path)
    for ref, wanted in values.items():
        value = re.match(r'\(comp\s+\(ref "[^"]+"\)\s+\(value "([^"]*)"\)', parts.get(ref, ""))
        if value is None or value[1] != wanted:
            failures.append(f"{ref}: kỳ vọng giá trị {wanted!r}")
    for ref, wanted in footprints.items():
        if f'(footprint "{wanted}")' not in parts.get(ref, ""):
            failures.append(f"{ref}: kỳ vọng footprint {wanted!r}")
    if case != "v1":
        for ref, wanted in mpns.items():
            if not re.search(rf'\(field\s+\(name "MPN"\)\s+"{re.escape(wanted)}"\)', parts.get(ref, "")):
                failures.append(f"{ref}: kỳ vọng MPN {wanted!r}")
    dnp = {ref for ref, part in parts.items() if '(name "dnp")' in part}
    if dnp != DNP:
        failures.append(f"DNP: thiếu {sorted(DNP - dnp)}, thừa {sorted(dnp - DNP)}")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"PASS: {len(expected)} net ({sum(map(len, expected.values()))} đầu chân), {len(nc)} NC, "
          f"{len(values)} giá trị, {len(footprints)} footprint, {len(dnp)} DNP")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("--case", choices=("v1", "v2_main", "v3_dual"), default="v3_dual")
    args = parser.parse_args()
    check(args.netlist, args.case)
