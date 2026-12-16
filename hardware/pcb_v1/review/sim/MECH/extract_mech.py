"""Trích thông số cơ khí từ .kicad_pcb (chạy bằng python của KiCad). Gốc toạ độ: góc dưới-trái bbox Edge.Cuts, X sang phải, Y lên trên, mm, nhìn từ mặt F."""
import sys, json, pcbnew
def mm(v): return round(pcbnew.ToMM(v), 3)
out = {}
for path in sys.argv[1:]:
    b = pcbnew.LoadBoard(path)
    ds = b.GetDesignSettings()
    bb = b.GetBoardEdgesBoundingBox()
    x0, y1 = bb.GetX(), bb.GetBottom()
    P = lambda p: (mm(p.x - x0), mm(y1 - p.y))
    edges = []
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            s = d.GetShapeStr() if hasattr(d, "GetShapeStr") else str(d.GetShape())
            e = {"shape": s, "start": P(d.GetStart()), "end": P(d.GetEnd())}
            if "Circle" in s or "Arc" in s or "rc" in s.lower():
                try: e["radius"] = mm(d.GetRadius()); e["center"] = P(d.GetCenter())
                except Exception: pass
            edges.append(e)
    fps, holes = [], []
    for f in b.GetFootprints():
        cy = f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd)
        cbb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
        models = [m.m_Filename for m in f.Models()]
        fps.append({"ref": f.GetReference(), "value": f.GetValue(), "fp": str(f.GetFPID().GetUniStringLibItemName()),
                    "side": "B" if f.IsFlipped() else "F", "pos": P(f.GetPosition()), "rot": f.GetOrientationDegrees(),
                    "court_min": P(pcbnew.VECTOR2I(cbb.GetX(), cbb.GetBottom())), "court_w": mm(cbb.GetWidth()), "court_h": mm(cbb.GetHeight()),
                    "tht": any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in f.Pads()), "models": models})
        for p in f.Pads():
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                ds_ = p.GetDrillSize()
                holes.append({"ref": f.GetReference(), "pad": p.GetNumber(), "type": "NPTH" if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH",
                              "pos": P(p.GetPosition()), "drill": (mm(ds_.x), mm(ds_.y)), "pad_size": (mm(p.GetSize().x), mm(p.GetSize().y))})
    out[path] = {"thickness": mm(ds.GetBoardThickness()), "copper_layers": ds.GetCopperLayerCount(),
                 "bbox_w": mm(bb.GetWidth()), "bbox_h": mm(bb.GetHeight()), "origin_abs": (mm(x0), mm(y1)),
                 "edges": edges, "footprints": sorted(fps, key=lambda r: r["ref"]), "holes": holes}
print(json.dumps(out, ensure_ascii=False, indent=1))
