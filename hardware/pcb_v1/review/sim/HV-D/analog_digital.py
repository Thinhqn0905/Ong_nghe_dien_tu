"""Cartridge: khoang cach cac doan track digital (MCLK/BCLK/WS/ADC_DOUT) toi track/pad analog; cuc tinh tu dien phan. Dung: kicad python analog_digital.py <Cartridge_board.kicad_pcb>"""
import sys, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
DIG = {'/MCLK', '/BCLK', '/WS', '/ADC_DOUT', '/03_PCM1808/ADC_DOUT_SRC'}
ANA = {'/MIC_P', '/AFE_IN', '/AMP_OUT', '/VMID', '/VBIAS', '/ADC_L', '/ADC_VREF', '/02_Bias_gain/FB', '/02_Bias_gain/AA', '/03_PCM1808/ADC_R'}
def seg(t): return (mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y))
def pd(px, py, s):
    x1, y1, x2, y2 = s; dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - u * dx, py - y1 - u * dy)
def sd(a, c):
    # khoang cach hai doan (xap xi: min khoang cach dau mut toi doan kia; dung khi khong cat nhau)
    return min(pd(a[0], a[1], c), pd(a[2], a[3], c), pd(c[0], c[1], a), pd(c[2], c[3], a))
tr = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
res = []
for d in tr:
    if d.GetNetname() not in DIG: continue
    for a in tr:
        if a.GetNetname() in ANA and a.GetLayer() == d.GetLayer():
            g = sd(seg(d), seg(a)) - (mm(d.GetWidth()) + mm(a.GetWidth())) / 2
            res.append((g, d.GetNetname(), a.GetNetname(), b.GetLayerName(d.GetLayer()), seg(d)))
res.sort()
print('Digital-vs-analog track gap nho nhat (mm, cung lop):')
for r in res[:12]: print(f"  gap={r[0]:.2f} {r[1]} <-> {r[2]} {r[3]} at ({r[4][0]:.1f},{r[4][1]:.1f})")
# pad analog gan track digital
pads = [(p, p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() in ANA]
out = []
for d in tr:
    if d.GetNetname() not in DIG: continue
    for p, n in pads:
        q = p.GetPosition(); g = pd(mm(q.x), mm(q.y), seg(d)) - mm(d.GetWidth()) / 2 - max(mm(p.GetSizeX()), mm(p.GetSizeY())) / 2
        out.append((g, d.GetNetname(), n, p.GetParentFootprint().GetReference() + '.' + p.GetNumber()))
out.sort(); print('Pad analog gan track digital nhat:')
for r in out[:8]: print(f"  gap={r[0]:.2f} {r[1]} <-> {r[2]} {r[3]}")
# vi tri chinh
for ref in ('U1', 'U2', 'U3', 'CN3'):
    f = b.FindFootprintByReference(ref); print(ref, '(%.1f,%.1f)' % (mm(f.GetPosition().x), mm(f.GetPosition().y)))
# GND via stitching: so via GND va khoang cach lon nhat tu 1 diem trong board toi via GND gan nhat
v = [(mm(t.GetPosition().x), mm(t.GetPosition().y)) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND']
print('GND vias', len(v))
# cuc tinh tu dien phan
for ref in ('C5', 'C8', 'C10', 'C12'):
    f = b.FindFootprintByReference(ref)
    print(ref, f.GetValue(), [(p.GetNumber(), p.GetNetname(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2)) for p in f.Pads()], 'rot', f.GetOrientationDegrees())
    for g in f.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS:
            bb = g.GetBoundingBox(); print('   silk', g.GetShapeStr() if hasattr(g, 'GetShapeStr') else type(g).__name__, round(mm(bb.GetX()), 1), round(mm(bb.GetY()), 1), round(mm(bb.GetWidth()), 1), round(mm(bb.GetHeight()), 1))
