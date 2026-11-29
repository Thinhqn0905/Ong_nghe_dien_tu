"""Kiểm chân phân cấp nối bằng dây thật, bỏ qua nhãn và ký hiệu nguồn."""
from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

from generate import balanced


def check(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    pins = defaultdict(set)
    sheets = list(re.finditer(r'\(sheet\s+\(at\s', source))
    for sheet in sheets:
        block = balanced(source, sheet.start())
        for name, x, y in re.findall(r'\(pin "([^"]+)" \w+ \(at ([\d.]+) ([\d.]+)', block):
            pins[name].add((float(x), float(y)))
    wires = []
    for wire in re.finditer(r'\(wire\s', source):
        points = re.findall(r'\(xy ([\d.]+) ([\d.]+)\)', balanced(source, wire.start()))
        wires.append(tuple((float(x), float(y)) for x, y in points))
    points = {point for wire in wires for point in wire}
    graph = defaultdict(set)
    for a, b in wires:
        assert a[0] == b[0] or a[1] == b[1], (a, b)
        for point in points:
            if (min(a[0], b[0]) <= point[0] <= max(a[0], b[0])
                    and min(a[1], b[1]) <= point[1] <= max(a[1], b[1])):
                graph[a].add(point)
                graph[point].add(a)
    occupied = set()
    for name, terminals in pins.items():
        reached, pending = set(), [next(iter(terminals))]
        while pending:
            point = pending.pop()
            if point not in reached:
                reached.add(point)
                pending.extend(graph[point] - reached)
        assert terminals <= reached, f"{name}: thiếu dây tới {terminals - reached}"
        assert not reached & occupied, f"{name}: chập net khác"
        assert terminals <= points, f"{name}: chân chưa có dây"
        occupied.update(reached)
    assert occupied == points, "Đoạn dây rời khỏi chân phân cấp"
    assert len(sheets) in (7, 8) and len(pins) == (14 if "DIN_ANA" in pins else 13 if len(sheets) == 8 else 11)
    print(f"PASS: {len(sheets)} khung, {sum(map(len, pins.values()))} chân / {len(pins)} net nối bằng dây; không dùng nhãn")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic", type=Path)
    check(parser.parse_args().schematic)
