"""Pad cua cac footprint REF** (standoff) va USB1 pad GND gan NPTH; do song song digital/analog cartridge. Dung: kicad python misc.py <pcb> [cart]"""
import sys, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for f in b.GetFootprints():
    if f.GetReference() == 'REF**':
        for p in f.Pads():
            print('REF**', f.GetPosition().x / 1e6, 'pad', p.GetNumber(), 'attr', p.GetAttribute(), 'shape', p.GetShape(), 'size', mm(p.GetSizeX()), mm(p.GetSizeY()), 'drill', mm(p.GetDrillSizeX()), 'at', round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2), 'layers', [b.GetLayerName(l) for l in p.GetLayerSet().Seq()])
if len(sys.argv) > 2:
    DIG = {'/MCLK', '/BCLK', '/WS', '/ADC_DOUT'}; ANA = {'/MIC_P', '/AFE_IN', '/AMP_OUT', '/VMID', '/VBIAS', '/ADC_L', '/ADC_VREF'}
    tr = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    def pts(t, step=0.1):
        s, e = t.GetStart(), t.GetEnd(); n = max(1, int(mm(t.GetLength()) / step))
        return [(mm(s.x) + (mm(e.x) - mm(s.x)) * i / n, mm(s.y) + (mm(e.y) - mm(s.y)) * i / n) for i in range(n + 1)]
    for dn in sorted(DIG):
        tot = {}
        for d in tr:
            if d.GetNetname() != dn: continue
            for q in pts(d):
                for a in tr:
                    if a.GetNetname() in ANA and a.GetLayer() == d.GetLayer():
                        s, e = a.GetStart(), a.GetEnd()
                        x1, y1, x2, y2 = mm(s.x), mm(s.y), mm(e.x), mm(e.y); dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
                        u = 0 if L == 0 else max(0, min(1, ((q[0] - x1) * dx + (q[1] - y1) * dy) / L))
                        g = math.hypot(q[0] - x1 - u * dx, q[1] - y1 - u * dy) - 0.2
                        if g < 1.0: tot[a.GetNetname()] = tot.get(a.GetNetname(), 0) + 0.1
        print(dn, 'chieu dai (mm) trong <1.0mm khoang ho toi track analog cung lop:', {k: round(v, 1) for k, v in tot.items()}, 'tong chieu dai net', round(sum(mm(t.GetLength()) for t in tr if t.GetNetname() == dn), 1))
