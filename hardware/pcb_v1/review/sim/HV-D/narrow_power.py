"""Doan track nguon hep (<0.4 mm) kem toa do + vi tri; do do dai song song digital-analog cartridge. Dung: kicad python narrow_power.py <pcb> <net1,net2,...> [--aD]"""
import sys, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
nets = set(sys.argv[2].split(','))
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() not in nets: continue
    w = mm(t.GetWidth())
    if w < 0.4:
        s, e = t.GetStart(), t.GetEnd()
        print(f"{t.GetNetname():34} w={w:.2f} len={mm(t.GetLength()):5.2f} {b.GetLayerName(t.GetLayer())} ({mm(s.x):.1f},{mm(s.y):.1f})->({mm(e.x):.1f},{mm(e.y):.1f})")
