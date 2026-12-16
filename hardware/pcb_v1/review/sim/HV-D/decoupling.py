"""Decoupling: voi moi IC, liet ke chan cap (net khac GND) va tu C gan nhat cung net (khoang cach pad-pad, mm).
Dung: kicad python decoupling.py <pcb> REF [REF...]"""
import sys, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
def xy(p): q = p.GetPosition(); return mm(q.x), mm(q.y)
caps = [f for f in b.GetFootprints() if f.GetReference().startswith('C')]
for ref in sys.argv[2:]:
    fp = b.FindFootprintByReference(ref)
    print('==', ref, fp.GetValue())
    for p in fp.Pads():
        n = p.GetNetname()
        print(f"  pad {p.GetNumber():>3} {str(p.GetPinFunction()):12} {n:38}", end='')
        if n in ('GND', '') or n.startswith('unconnected'): print(); continue
        best = []
        for c in caps:
            for cp in c.Pads():
                if cp.GetNetname() == n:
                    (x1, y1), (x2, y2) = xy(p), xy(cp)
                    best.append((math.hypot(x1 - x2, y1 - y2), c.GetReference(), c.GetValue()))
        best.sort()
        print('  nearest caps:', [f"{r}({v}) {d:.1f}mm" for d, r, v in best[:3]])
