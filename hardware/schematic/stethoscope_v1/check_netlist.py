"""Đối chiếu các net then chốt sau khi KiCad export netlist."""
from __future__ import annotations

import re
import sys
from pathlib import Path


EXPECTED = {
    'EN': {'U1:3', 'R1:2', 'C6:1', 'SW2:1', 'TP3:1'},
    'RESET_N': {'U3:2', 'R1:1', 'R13:1'},
    '3V3_SYS': {'U1:2', 'U3:3', 'C5:1'},
    'GND': {'U3:1', 'R13:2', 'C5:2', 'C6:2', 'SW2:2'},
    'I2S_BCLK': {'J2:3', 'R2:2', 'TP5:1'},
    'I2S_WS': {'J2:4', 'R3:2', 'TP6:1'},
    'I2S_SD': {'U1:6', 'J2:5', 'R4:1', 'TP7:1'},
    '3V3_MIC': {'U4:7', 'U4:8', 'J2:1', 'R5:2', 'C9:1'},
    'USB_DM_MCU': {'U1:13', 'R9:2'},
    'USB_DP_MCU': {'U1:14', 'R8:2'},
    'VSENSE': {'U1:39', 'R11:2', 'R12:1', 'C10:1'},
    'VIN': {'U2:1', 'U2:3', 'SW1:2', 'R11:1'},
}


def balanced(text: str, start: int) -> str:
    depth, quoted, escaped = 0, False, False
    for end in range(start, len(text)):
        c = text[end]
        if quoted:
            if escaped:
                escaped = False
            elif c == '\\':
                escaped = True
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:end+1]
    raise ValueError('Netlist không cân ngoặc')


def main(path: Path) -> int:
    source = path.read_text(encoding='utf-8')
    nets: dict[str, set[str]] = {}
    for match in re.finditer(r'\(net\s+\(code\s+"\d+"\)', source):
        block = balanced(source, match.start())
        name = re.search(r'\(name\s+"([^"]+)"\)', block)
        if name:
            nodes = set()
            for node_match in re.finditer(r'\(node\s+\(ref\s+"[^"]+"\)', block):
                node = balanced(block, node_match.start())
                ref = re.search(r'\(ref\s+"([^"]+)"\)', node)
                pin = re.search(r'\(pin\s+"([^"]+)"\)', node)
                if ref and pin:
                    nodes.add(ref.group(1) + ':' + pin.group(1))
            nets[name.group(1)] = nodes
    failures = []
    for name, expected in EXPECTED.items():
        actual = nets.get(name, set())
        missing = expected - actual
        if missing:
            failures.append(f'{name}: thiếu {sorted(missing)}')
        if name in {'EN', 'RESET_N'} and (extra := actual - expected):
            failures.append(f'{name}: thừa {sorted(extra)}')
    if failures:
        print('\n'.join(failures))
        return 1
    print(f'PASS: {len(EXPECTED)} net then chốt, {len(nets)} net trong netlist')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(Path(sys.argv[1])))
