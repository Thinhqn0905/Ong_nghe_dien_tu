"""Đối chiếu đầy đủ các đầu chân trên mỗi net của KiCad."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from generate import balanced

# Kỳ vọng theo D23/D28, datasheet và reference schematic §6.
EXPECTED = {
    "AA_PLUS": "J1:1 SW1:1",
    "VBAT": "SW1:2 U2:1 U2:3 C1:1 C2:1 R11:1 TP1:1",
    "3V3_SYS": "U2:5 C3:1 C4:1 U3:3 C5:1 R14:1 U1:2 C7:1 C8:1 R10:1 R5:1 J4:4 TP2:1",
    "GND": (
        "J1:2 U2:2 C1:2 C2:2 C3:2 C4:2 U3:1 C5:2 SW2:2 C6:2 "
        "U1:1 U1:40 U1:41 C7:2 C8:2 SW3:2 J4:1 J5:2 "
        "J2:2 J2:6 C9:2 C11:2 R4:2 J3:A1 J3:A12 J3:B1 J3:B12 "
        "R6:2 R7:2 R12:2 C10:2 TP4:1"
    ),
    "EN": "U3:2 R14:2 SW2:1 C6:1 U1:3 TP3:1",
    "BOOT_N": "U1:27 R10:2 SW3:1",
    "I2S_SCK_MCU": "U1:4 R2:1",
    "I2S_WS_MCU": "U1:5 R3:1",
    "I2S_SCK": "R2:2 J2:3 TP5:1",
    "I2S_WS": "R3:2 J2:4 TP6:1",
    "I2S_SD": "U1:6 J2:5 R4:1 TP7:1",
    "3V3_MIC": "R5:2 J2:1 C9:1 C11:1",
    "USB_VBUS": "J3:A4 J3:A9 J3:B4 J3:B9 SW1:3",
    "CC1": "J3:A5 R6:1",
    "CC2": "J3:B5 R7:1",
    "USB_DP": "J3:A6 J3:B6 R8:1",
    "USB_DM": "J3:A7 J3:B7 R9:1",
    "USB_DP_MCU": "R8:2 U1:14",
    "USB_DM_MCU": "R9:2 U1:13",
    "VBAT_ADC": "R11:2 R12:1 C10:1 U1:39",
    "UART0_TX": "U1:37 J4:2",
    "UART0_RX": "U1:36 J4:3",
    "UART1_TX": "U1:10 J5:1",
}

NC = {"U2:4", "J3:A8", "J3:B8", "J3:S1"} | {
    f"U1:{pad}" for pad in set(range(1, 42))
    - {1, 2, 3, 4, 5, 6, 10, 13, 14, 27, 36, 37, 39, 40, 41}
}


VALUES = {
    "R6": "5.1k", "R7": "5.1k", "R10": "10k", "R11": "120k 1%", "R12": "47k 1%",
    "R14": "10k", "C5": "100nF", "C7": "22µF", "C8": "100nF", "C9": "100nF",
    "C10": "100nF", "C11": "4.7µF", "U1": "ESP32-S3-WROOM-1-N8R8", "U2": "AP2112K-3.3",
}


def component_values(path: Path) -> dict[str, str]:
    source = path.read_text(encoding="utf-8")
    return dict(re.findall(r'\(comp\s+\(ref\s+"([^"]+)"\)\s+\(value\s+"([^"]+)"\)', source))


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


def check(path: Path) -> None:
    nets, nc = read_netlist(path)
    expected = {name: set(pins.split()) for name, pins in EXPECTED.items()}
    failures = []
    for name in sorted(nets.keys() | expected.keys()):
        actual, wanted = nets.get(name, set()), expected.get(name, set())
        if actual != wanted:
            failures.append(f"{name}: thiếu {sorted(wanted - actual)}, thừa {sorted(actual - wanted)}")
    if nc != NC:
        failures.append(f"NC: thiếu {sorted(NC - nc)}, thừa {sorted(nc - NC)}")
    values = component_values(path)
    for ref, wanted in VALUES.items():
        if values.get(ref) != wanted:
            failures.append(f"{ref}: giá trị {values.get(ref)!r}, kỳ vọng {wanted!r}")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"PASS: {len(expected)} net ({sum(map(len, expected.values()))} đầu chân), {len(nc)} NC")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    check(parser.parse_args().netlist)
