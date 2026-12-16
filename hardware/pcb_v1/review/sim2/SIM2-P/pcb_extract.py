"""Trich track/zone/pad theo net tu Main_board.kicad_pcb (chi doc). Chay bang KiCad python."""
import pcbnew, json, math, sys
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
out = {}
nets = ["/VBUS","VBAT","VBAT+","3V3_SYS","GND","EN","BAT_RAW","3V3_MIC"]
for n in b.GetNetsByName():
    pass
names = [str(k) for k in b.GetNetsByName().keys()]
out["all_nets_like"] = [k for k in names if any(s in k for s in ("VBUS","VBAT","3V3","GND","EN"))]
for t in b.GetTracks():
    nn = t.GetNetname()
    d = out.setdefault(nn, {"tracks": [], "vias": 0})
    if t.GetClass() == "PCB_VIA": d["vias"] += 1; continue
    d["tracks"].append({"layer": b.GetLayerName(t.GetLayer()), "len": mm(t.GetLength()), "w": mm(t.GetWidth()),
        "x0": mm(t.GetStart().x), "y0": mm(t.GetStart().y), "x1": mm(t.GetEnd().x), "y1": mm(t.GetEnd().y)})
zs = []
for z in b.Zones():
    zs.append({"net": z.GetNetname(), "layer": b.GetLayerName(z.GetFirstLayer()), "area_mm2": mm(mm(1)) and z.GetFilledArea()/1e12})
out["zones"] = zs
fp = {}
for f in b.GetFootprints():
    if f.GetReference() in ("U1","C1","C2","C4","C5","C6","J1","D1","Q1","USB1","U2","C3","R2","TP1","TP2"):
        p = f.GetPosition(); fp[f.GetReference()] = [mm(p.x), mm(p.y), b.GetLayerName(f.GetLayer())]
out["fp"] = fp
bb = b.GetBoardEdgesBoundingBox(); out["board_mm"] = [mm(bb.GetWidth()), mm(bb.GetHeight())]
json.dump(out, open(sys.argv[2], "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict) and "tracks" in v:
        L = sum(t["len"] for t in v["tracks"]); ws = sorted({round(t["w"],3) for t in v["tracks"]})
        print(k, "n=%d len=%.1f mm widths=%s vias=%d" % (len(v["tracks"]), L, ws, v["vias"]))
print(zs); print(fp); print(out["board_mm"])
