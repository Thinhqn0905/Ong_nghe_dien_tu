"""GND pour: so dao (outline) tren moi lop, cac dao nho (dead copper), tham so zone, so GND via. Dung: kicad python gnd_pour.py <pcb>"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for z in b.Zones():
    if z.GetNetname() != 'GND' or z.GetIsRuleArea(): continue
    print('GND zone layers', [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], 'clearance', mm(z.GetLocalClearance() or 0), 'min_thick', mm(z.GetMinThickness()), 'pad conn', z.GetPadConnection(), 'island mode', z.GetIslandRemovalMode(), 'thermal gap', mm(z.GetThermalReliefGap()), 'spoke', mm(z.GetThermalReliefSpokeWidth()))
    for lid in z.GetLayerSet().Seq():
        ps = z.GetFilledPolysList(lid); n = ps.OutlineCount()
        areas = sorted([ps.Outline(i).Area() / 1e12 for i in range(n)], reverse=True)
        print(' ', b.GetLayerName(lid), 'outlines', n, 'largest %.0f mm2' % areas[0], 'islands<20mm2:', [round(a, 1) for a in areas[1:] if a < 20][:12], 'count', len([a for a in areas[1:]]))
print('vias GND', sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND'), 'all vias', sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T))
