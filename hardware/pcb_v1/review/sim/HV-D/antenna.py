"""Anten ESP32-S3-WROOM-1 (U2 Main): bbox module, khoang cach toi mep board, co dong (zone fill/track/via) duoi vung anten khong, co rule-area keepout khong.
Dung: kicad python antenna.py <Main_board.kicad_pcb>"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
u = b.FindFootprintByReference('U2')
print('U2 pos', mm(u.GetPosition().x), mm(u.GetPosition().y), 'rot', u.GetOrientationDegrees())
pads = [(p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in u.Pads()]
print('pad1', [p for p in pads if p[0] == '1'], 'pad14', [p for p in pads if p[0] == '14'], 'pad15', [p for p in pads if p[0] == '15'])
for layer in (pcbnew.F_Fab, pcbnew.F_CrtYd, pcbnew.F_SilkS):
    bb = pcbnew.BOX2I()
    first = True
    for g in u.GraphicalItems():
        if g.GetLayer() == layer:
            if first: bb = g.GetBoundingBox(); first = False
            else: bb.Merge(g.GetBoundingBox())
    if not first: print(b.GetLayerName(layer), 'bbox x %.2f..%.2f y %.2f..%.2f' % (mm(bb.GetX()), mm(bb.GetRight()), mm(bb.GetY()), mm(bb.GetBottom())))
eb = b.GetBoardEdgesBoundingBox(); print('board bbox x %.2f..%.2f y %.2f..%.2f' % (mm(eb.GetX()), mm(eb.GetRight()), mm(eb.GetY()), mm(eb.GetBottom())))
print('rule areas (keepout):', [(z.GetZoneName(), z.GetDoNotAllowCopperPour(), z.GetDoNotAllowTracks()) for z in b.Zones() if z.GetIsRuleArea()])
# lay vung anten = dai y tu mep tren module xuong 6.5 mm (pin1 hang tren cung; WROOM-1: anten o dau co chan 1)
ys = [p[2] for p in pads if p[0] in ('1', '2', '3')]
top_pad_y = min(p[2] for p in pads if p[0] != '41_1' and not p[0].startswith('41'))
print('top pad row y', top_pad_y)
cy = [g.GetBoundingBox() for g in u.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]
x0 = min(mm(r.GetX()) for r in cy); x1 = max(mm(r.GetRight()) for r in cy); y0 = min(mm(r.GetY()) for r in cy); ybot = max(mm(r.GetBottom()) for r in cy)
ant_y1 = top_pad_y - 0.5
print('vung anten uoc luong: x %.2f..%.2f y %.2f..%.2f' % (x0, x1, y0, ant_y1))
import numpy as np
cnt = {'F.Cu': [0, 0], 'B.Cu': [0, 0]}
gnd_zones = [z for z in b.Zones() if z.GetNetname() == 'GND' and not z.GetIsRuleArea()]
tot = 0
for xi in np.arange(x0 + 0.25, x1, 0.5):
    for yi in np.arange(y0 + 0.25, ant_y1, 0.5):
        tot += 1
        pt = pcbnew.VECTOR2I(pcbnew.FromMM(float(xi)), pcbnew.FromMM(float(yi)))
        for ln, lid in (('F.Cu', pcbnew.F_Cu), ('B.Cu', pcbnew.B_Cu)):
            hit = any(z.HitTestFilledArea(lid, pt) for z in b.Zones() if not z.GetIsRuleArea() and z.IsOnLayer(lid))
            if hit: cnt[ln][0] += 1
            near = [t for t in b.GetTracks() if t.IsOnLayer(lid) and t.HitTest(pt, pcbnew.FromMM(0.25))]
            if near: cnt[ln][1] += 1
print('samples', tot, 'copper fill hits', {k: v[0] for k, v in cnt.items()}, 'track hits', {k: v[1] for k, v in cnt.items()})
# nhung diem cuoi: vi tri 4 goc module so voi board
print('module crtyd to board edge: top %.2f left %.2f right %.2f bottom %.2f' % (y0 - mm(eb.GetY()), x0 - mm(eb.GetX()), mm(eb.GetRight()) - x1, mm(eb.GetBottom()) - ybot))



