"""Do phu dong quanh U1 (SOT-23-5) tren Main_board.kicad_pcb (doc-chi). KiCad python."""
import pcbnew, sys, math, json
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
u1 = [f for f in b.GetFootprints() if f.GetReference() == "U1"][0]; c = u1.GetPosition()
pad = {p.GetNumber(): (p.GetNetname(), mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in u1.Pads()}
zones = list(b.Zones()); F, B = b.GetLayerID("F.Cu"), b.GetLayerID("B.Cu")
def covered(x, y, layer, nets=None):
    pt = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for z in zones:
        if z.IsOnLayer(layer) and (nets is None or z.GetNetname() in nets) and z.HitTestFilledArea(layer, pt, 0): return True
    for t in b.GetTracks():
        if t.GetClass() != "PCB_VIA" and t.GetLayer() == layer and t.HitTest(pt, 0): return True
    return False
res = {"pads": pad}
cx, cy = mm(c.x), mm(c.y)
for R in (3, 6, 10, 15):
    n = f = bb = g = 0
    for i in range(-R * 4, R * 4 + 1):
        for j in range(-R * 4, R * 4 + 1):
            x, y = cx + i * 0.25, cy + j * 0.25
            if math.hypot(i * .25, j * .25) > R: continue
            n += 1; f += covered(x, y, F); bb += covered(x, y, B); g += covered(x, y, F, {"GND"})
    res[f"R{R}mm"] = dict(F_cu_frac=f / n, B_cu_frac=bb / n, F_GND_frac=g / n)
print(json.dumps(res, indent=1)); json.dump(res, open(sys.argv[2], "w"), indent=1)
