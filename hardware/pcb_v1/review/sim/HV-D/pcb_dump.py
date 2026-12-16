"""Doc board bang pcbnew (KiCad python), in: lop, outline bbox, footprint, pad NPTH, track width theo net, via, zone, khoang cach decoupling.
Dung: kicad python pcb_dump.py <file.kicad_pcb>"""
import sys, collections, math
import pcbnew
f = sys.argv[1]
b = pcbnew.LoadBoard(f)
mm = pcbnew.ToMM
print('copper layers', b.GetCopperLayerCount())
bb = b.GetBoardEdgesBoundingBox()
print('outline bbox mm', mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetWidth()), mm(bb.GetHeight()))
ds = b.GetDesignSettings()
print('min track', mm(ds.m_TrackMinWidth), 'min via dia', mm(ds.m_ViasMinSize), 'min drill', mm(ds.m_MinThroughDrill))
print('--- footprints')
for fp in sorted(b.GetFootprints(), key=lambda x: x.GetReference()):
    p = fp.GetPosition()
    print(f"FP {fp.GetReference():8} {fp.GetValue():22} {str(fp.GetFPID().GetLibItemName()):34} layer={'B' if fp.IsFlipped() else 'F'} ({mm(p.x):.2f},{mm(p.y):.2f}) rot={fp.GetOrientationDegrees():.0f}")
    for pad in fp.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            q = pad.GetPosition(); print(f"    NPTH drill={mm(pad.GetDrillSize().x):.2f} at ({mm(q.x):.2f},{mm(q.y):.2f})")
print('--- tracks width by net')
w = collections.defaultdict(collections.Counter); length = collections.defaultdict(float)
vias = collections.defaultdict(collections.Counter)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.Type() == pcbnew.PCB_VIA_T:
        vias[n][(round(mm(t.GetWidth(pcbnew.F_Cu)), 2), round(mm(t.GetDrillValue()), 2))] += 1
    else:
        w[n][round(mm(t.GetWidth()), 3)] += 1; length[n] += mm(t.GetLength())
for n in sorted(w): print(f"NET {n:40} len={length[n]:7.1f} widths={dict(w[n])} vias={dict(vias.get(n, {}))}")
print('--- zones')
for z in b.Zones():
    print('ZONE', z.GetNetname(), [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], 'filled' if z.IsFilled() else 'NOT FILLED', 'keepout' if z.GetIsRuleArea() else '',
          'noCopper' if z.GetIsRuleArea() and z.GetDoNotAllowZoneFills() else '', 'bbox', [round(mm(v), 2) for v in (z.GetBoundingBox().GetX(), z.GetBoundingBox().GetY(), z.GetBoundingBox().GetWidth(), z.GetBoundingBox().GetHeight())],
          'area_mm2 %.1f' % (z.GetFilledArea() / 1e12) if z.IsFilled() else '')
print('--- graphics on Edge.Cuts')
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        print('EDGE', d.GetShapeStr(), [round(mm(v), 2) for v in (d.GetStart().x, d.GetStart().y, d.GetEnd().x, d.GetEnd().y)])
print('--- pad nets of selected refs (for decoupling distance)')
def padinfo(ref):
    fp = b.FindFootprintByReference(ref)
    return [(p.GetNumber(), p.GetPinFunction(), p.GetNetname(), mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in fp.Pads()] if fp else []
if len(sys.argv) > 2:
    for ref in sys.argv[2:]:
        print(ref, padinfo(ref))

