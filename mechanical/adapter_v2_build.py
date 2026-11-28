"""Dựng, kiểm và render adapter kép FT-801 bằng FreeCAD."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys


SOURCE = Path(__file__).resolve()
ROOT = SOURCE.parents[1]
REFERENCE_ROOT = Path("E:/PROJECTS/ong_nghe_dien_tu/references")
REFERENCES = (
    "datasheets/FT-801_Matsuyoshi_att_00115788.pdf",
    "datasheets/INMP441.pdf",
    "datasheets/ICS-40730_DS-000139.pdf",
    "datasheets/PCM1808_SLES177B.pdf",
    "datasheets/AP2112.pdf",
    "upstream/mech/thingiverse_6069614/files/mic-holder-inmp441.stl",
)
PARTS = ("adapter_v2_base", "mount_inmp441", "mount_ics40730")
BRANCHES = {"inmp441": (PARTS[1], "INMP441 · HS1271V"), "ics40730": (PARTS[2], "ICS-40730 · carrier PCB")}
PARAMETERS = (
    ("TubeNominalID", "4 mm", "VERIFIED", "FT-801, Matsuyoshi tr. 1 · ID danh nghĩa ống Y-05"),
    ("TubeShort", "15 mm", "PROVISIONAL", "§9.2 · chiều dài tự do mục tiêu"),
    ("TubeMedium", "30 mm", "PROVISIONAL", "§9.2 · chiều dài tự do mục tiêu"),
    ("TubeLong", "60 mm", "PROVISIONAL", "§9.2 · chiều dài tự do mục tiêu"),
    ("TubeRefOD", "6 mm", "PROVISIONAL", "V1 · bao minh họa PVC, chờ đo"),
    ("BarbTip", "3.85 mm", "PROVISIONAL", "V1 · đầu dẫn"),
    ("BarbPeak", "5 mm", "PROVISIONAL", "V1 · tham chiếu Ø5 ống kim loại gọng tai, không phải Ø shaft"),
    ("BarbRoot", "4 mm", "PROVISIONAL", "V1 · chân gờ, thử trên ống thật"),
    ("BarbRamp", "4.5 mm", "PROVISIONAL", "V1 · chiều dài côn vào"),
    ("BarbHeel", "2.5 mm", "PROVISIONAL", "V1 · chiều dài côn hồi"),
    ("DeckT", "4 mm", "PROVISIONAL", "V2 · thân và tai bắt vít"),
    ("DeckW", "38 mm", "PROVISIONAL", "V2 · bao chung theo X"),
    ("DeckL", "22 mm", "PROVISIONAL", "V2 · bao chung theo Y"),
    ("Bore", "2.6 mm", "PROVISIONAL", "V2 · giữ thông với gioăng và carrier hai loại"),
    ("GasketID", "2.8 mm", "PROVISIONAL", "V2 · ID sau ép dự kiến, cần kiểm biến dạng"),
    ("GasketOD", "5.4 mm", "PROVISIONAL", "V2 · OD vòng kín silicone"),
    ("GasketFree", "1.25 mm", "PROVISIONAL", "V2 · chiều dày tự do, đo mẫu"),
    ("SeatDia", "5.6 mm", "PROVISIONAL", "V2 · đường kính hốc định vị"),
    ("SeatDepth", "0.2 mm", "PROVISIONAL", "V2 · chiều sâu hốc tính từ Z=0"),
    ("BoardGap", "0.8 mm", "PROVISIONAL", "V2 · cao độ cữ cứng dưới PCB"),
    ("SupportX", "6.3 mm", "PROVISIONAL", "V2 · tâm cữ mép PCB, cần kiểm linh kiện/chân"),
    ("SupportW", "1 mm", "PROVISIONAL", "V2 · bề rộng mỗi cữ"),
    ("SupportL", "2.4 mm", "PROVISIONAL", "V2 · bề dài cữ dọc Y"),
    ("BoltX", "14 mm", "PROVISIONAL", "V2 · tâm vít M3, khoảng cách hai hàng theo X là 28 mm"),
    ("BoltKeyY", "2 mm", "PROVISIONAL", "V2 · vít +X lệch Y, khác vít -X ở Y=0"),
    ("BoltHole", "3.3 mm", "PROVISIONAL", "V2 · lỗ suốt M3, dùng đệm và ê-cu"),
    ("TieX", "4 mm", "PROVISIONAL", "V2 · tâm hai lỗ dây rút ±X"),
    ("TieY", "16 mm", "PROVISIONAL", "V2 · đường dây ra phía +Y"),
    ("TieHole", "3 mm", "PROVISIONAL", "V2 · đo dây rút thật"),
    ("TabW", "13 mm", "PROVISIONAL", "V2 · tai giữ dây chung"),
    ("TabReach", "9 mm", "PROVISIONAL", "V2 · chiều dài tai ngoài thân"),
    ("ClampT", "3.2 mm", "PROVISIONAL", "V2 · cao kẹp ngoài vùng khoét"),
    ("WindowW", "10.6 mm", "PROVISIONAL", "V2 · cửa mở phía trên giữa hai mép kẹp"),
    ("WindowL", "16.8 mm", "PROVISIONAL", "V2 · cửa mở theo Y"),
    ("ConnectorW", "7 mm", "PROVISIONAL", "V2 · khe dây giữa, đo cả phích cắm và bán kính uốn"),
    ("ConnectorSill", "1.2 mm", "PROVISIONAL", "V2 · cầu vật liệu dưới khe dây hai đầu"),
    ("SideClear", "0.2 mm", "PROVISIONAL", "V2 · khe hở mỗi phía giữa PCB và kẹp"),
    ("BoardT", "1.6 mm", "PROVISIONAL", "V2 · proxy cả hai PCB, sửa từng nhánh nếu khác"),
    ("DigitalDia", "14 mm", "PROVISIONAL", "V1 · proxy ảnh HS1271V, đo thật"),
    ("DigitalCX", "0.1 mm", "PROVISIONAL", "V1 · tâm PCB so với tâm lỗ âm"),
    ("DigitalCY", "0.2 mm", "PROVISIONAL", "V1 · tâm PCB so với tâm lỗ âm"),
    ("DigitalHole", "0.8 mm", "PROVISIONAL", "V1 · proxy trong dải Ø0,5–1 mm của INMP441 tr. 17"),
    ("DigitalPort", "0.25 mm", "VERIFIED", "DS-INMP441-00 Rev. 1.1 tr. 17, Hình 14"),
    ("DigitalChipX", "4.72 mm", "VERIFIED", "DS-INMP441-00 Rev. 1.1 tr. 19, Hình 16"),
    ("DigitalChipY", "3.76 mm", "VERIFIED", "DS-INMP441-00 Rev. 1.1 tr. 19, Hình 16"),
    ("DigitalChipZ", "1 mm", "VERIFIED", "DS-INMP441-00 Rev. 1.1 tr. 19, Hình 16"),
    ("DigitalPortFromEdge", "3.65 mm", "PROVISIONAL", "V2 · hình đặt package minh họa theo Hình 15; kiểm hướng breakout"),
    ("AnalogPCBWidth", "14 mm", "PROVISIONAL", "V2 · bao carrier cơ khí, chờ PCB thật"),
    ("AnalogPCBLength", "16 mm", "PROVISIONAL", "V2 · bao carrier cơ khí, chờ PCB thật"),
    ("AnalogBoardT", "=BoardT", "PROVISIONAL", "V2 · proxy PCB analog, có thể ghi đè riêng"),
    ("AnalogHole", "2 mm", "PROVISIONAL", "TDK DS-000139 Rev. 1.1 tr. 11 · Ø khuyến nghị, thực tế chờ G0"),
    ("AnalogPort", "1.5 mm", "VERIFIED", "DS-000139 Rev. 1.1 tr. 11 và Hình 10"),
    ("AnalogChipX", "4.72 mm", "VERIFIED", "DS-000139 Rev. 1.1 tr. 13, Hình 10, D danh nghĩa"),
    ("AnalogChipY", "3.76 mm", "VERIFIED", "DS-000139 Rev. 1.1 tr. 13, Hình 10, E danh nghĩa"),
    ("AnalogChipZ", "3.50 mm", "VERIFIED", "DS-000139 Rev. 1.1 tr. 13, Hình 10, A danh nghĩa"),
    ("AnalogPortFromEdge", "3.02 mm", "VERIFIED", "DS-000139 Rev. 1.1 tr. 13, Hình 10, kích thước tham chiếu"),
    ("PortEntry", "0.25 mm", "PROVISIONAL", "V2 · chiều sâu minh họa cổng package, không mô hình bên trong mic"),
    ("PortOffsetBudget", "0.2 mm", "PROVISIONAL", "V2 · ngân sách lệch tâm hướng kính, kiểm riêng từng giao diện"),
    ("PVCExtension", "5 mm", "PROVISIONAL", "V2 · phần ống vẽ dưới đầu barb, không quy định chiều dài thử"),
)
ALIASES = {row[0] for row in PARAMETERS}


def create_model(app, doc, overrides):
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.Label = "Thông số adapter V2"
    for col, title, width in zip("ABCD", ("Tham số", "Giá trị", "Trạng thái", "Nguồn"), (175, 115, 125, 570)):
        sheet.set(col + "1", title)
        sheet.setColumnWidth(col, width)
    sheet.setStyle("A1:D1", "bold", "add")
    sheet.setBackground("A1:D1", (0.80, 0.91, 0.94))
    for i, (key, value, status, source) in enumerate(PARAMETERS, 2):
        sheet.set(f"A{i}", key)
        sheet.set(f"B{i}", overrides.get(key, value))
        sheet.setAlias(f"B{i}", key)
        sheet.set(f"C{i}", status)
        sheet.set(f"D{i}", source if key not in overrides else f"Override PROVISIONAL · {source}")

    def dimension(obj, prop, formula):
        if isinstance(formula, str):
            expression = re.sub(r"\b[A-Za-z][A-Za-z0-9]*\b",
                                lambda m: f"Parameters.{m[0]}" if m[0] in ALIASES else m[0], formula)
            obj.setExpression(prop, expression)
        else:
            setattr(obj, prop, formula)

    def primitive(kind, name, dims, xyz):
        obj = doc.addObject(f"Part::{kind}", name)
        for key, formula in dims.items():
            dimension(obj, key, formula)
        for axis, formula in zip("xyz", xyz):
            if formula != 0:
                dimension(obj, f"Placement.Base.{axis}", formula)
        return obj

    def box(name, w, l, h, x, y, z):
        return primitive("Box", name, dict(Length=w, Width=l, Height=h), (x, y, z))

    def cyl(name, d, h, x, y, z):
        return primitive("Cylinder", name, dict(Radius=f"({d})/2", Height=h), (x, y, z))

    def cone(name, d0, d1, h, z):
        return primitive("Cone", name, dict(Radius1=f"{d0}/2", Radius2=f"{d1}/2", Height=h), (0, 0, z))

    def fuse(name, *objects):
        obj = doc.addObject("Part::MultiFuse", name)
        obj.Shapes, obj.Refine = objects, True
        return obj

    def cut(name, stock, *tools):
        for index, tool in enumerate(tools, 1):
            obj = doc.addObject("Part::Cut", name if index == len(tools) else f"{name}Cut{index}")
            obj.Base, obj.Tool, obj.Refine = stock, tool, True
            stock = obj
        return stock

    def bolt_holes(prefix, height, z):
        return (cyl(prefix+"Left", "BoltHole", height, "-BoltX", 0, z),
                cyl(prefix+"Right", "BoltHole", height, "BoltX", "BoltKeyY", z))

    barb_z = "-DeckT-BarbRamp-BarbHeel"
    deck = box("Deck", "DeckW", "DeckL", "DeckT", "-DeckW/2", "-DeckL/2", "-DeckT")
    ramp = cone("BarbRampSolid", "BarbTip", "BarbPeak", "BarbRamp", barb_z)
    heel = cone("BarbHeelSolid", "BarbPeak", "BarbRoot", "BarbHeel", "-DeckT-BarbHeel")
    tab = box("StrainReliefTab", "TabW", "TabReach", "DeckT", "-TabW/2", "DeckL/2", "-DeckT")
    support_left = box("PCBSeatLeft", "SupportW", "SupportL", "BoardGap", "-SupportX-SupportW/2", "-SupportL/2", 0)
    support_right = box("PCBSeatRight", "SupportW", "SupportL", "BoardGap", "SupportX-SupportW/2", "-SupportL/2", 0)
    body = fuse("BaseStock", deck, ramp, heel, tab, support_left, support_right)
    floor = cut(PARTS[0], body,
                cyl("AcousticBore", "Bore", "DeckT+BarbRamp+BarbHeel", 0, 0, barb_z),
                cyl("SealSeat", "SeatDia", "SeatDepth", 0, 0, "-SeatDepth"),
                *bolt_holes("BaseBolt", "DeckT", "-DeckT"),
                cyl("TieLeft", "TieHole", "DeckT", "-TieX", "TieY", "-DeckT"),
                cyl("TieRight", "TieHole", "DeckT", "TieX", "TieY", "-DeckT"))
    gasket = cut("Gasket", cyl("GasketBlank", "GasketOD", "BoardGap+SeatDepth", 0, 0, "-SeatDepth"),
                 cyl("GasketOpening", "GasketID", "BoardGap+SeatDepth", 0, 0, "-SeatDepth"))

    pvc_top = "-DeckT"
    pvc_bottom = barb_z+"-PVCExtension"
    # ID giãn minh họa ở vùng lắp, ID danh nghĩa ở đoạn tự do.
    pvc = cut("PVC", cyl("PVCOuter", "TubeRefOD", "BarbRamp+BarbHeel+PVCExtension", 0, 0, pvc_bottom),
              cyl("PVCFreeBore", "TubeNominalID", "PVCExtension", 0, 0, pvc_bottom),
              cone("PVCHeelEnvelope", "BarbPeak", "BarbRoot", "BarbHeel", pvc_top+"-BarbHeel"),
              cone("PVCRampEnvelope", "BarbTip", "BarbPeak", "BarbRamp", barb_z),
              cyl("PVCInletBore", "TubeNominalID", "BarbRamp", 0, 0, barb_z))

    visible = [floor, gasket, pvc]
    for key, (mount_name, name) in BRANCHES.items():
        analog = key == "ics40730"
        prefix = "Analog" if analog else "Digital"
        board_t = "AnalogBoardT" if analog else "BoardT"
        top = f"BoardGap+{board_t}"
        if analog:
            board_stock = box(prefix+"PCBBlank", "AnalogPCBWidth", "AnalogPCBLength", board_t,
                              "-AnalogPCBWidth/2", "-AnalogPCBLength/2", "BoardGap")
            pocket = box(prefix+"Pocket", "AnalogPCBWidth+2*SideClear", "AnalogPCBLength+2*SideClear", top,
                         "-AnalogPCBWidth/2-SideClear", "-AnalogPCBLength/2-SideClear", 0)
        else:
            board_stock = cyl(prefix+"PCBBlank", "DigitalDia", board_t, "DigitalCX", "DigitalCY", "BoardGap")
            pocket = cyl(prefix+"Pocket", "DigitalDia+2*SideClear", top, "DigitalCX", "DigitalCY", 0)
        pcb = cut(prefix+"PCB", board_stock, cyl(prefix+"PCBOpening", prefix+"Hole", board_t, 0, 0, "BoardGap"))
        chip = cut(prefix+"Chip",
                   box(prefix+"Package", prefix+"ChipX", prefix+"ChipY", prefix+"ChipZ",
                       f"-{prefix}PortFromEdge", f"-{prefix}ChipY/2", top),
                   cyl(prefix+"PortTip", prefix+"Port", "PortEntry", 0, 0, top))
        clamp = box(prefix+"ClampBlank", "DeckW", "DeckL", "ClampT", "-DeckW/2", "-DeckL/2", 0)
        mount = cut(mount_name, clamp, pocket,
                    box(prefix+"Window", "WindowW", "WindowL", "ClampT", "-WindowW/2", "-WindowL/2", 0),
                    box(prefix+"CableSlot", "ConnectorW", "DeckL", "ClampT-ConnectorSill",
                        "-ConnectorW/2", "-DeckL/2", "ConnectorSill"),
                    *bolt_holes(prefix+"Bolt", "ClampT", 0))
        group = doc.addObject("App::DocumentObjectGroup", prefix+"Cartridge")
        group.Label = name + " · lắp luân phiên"
        group.Group = [mount, pcb, chip]
        visible.extend((mount, pcb, chip))
        mount.Label = f"{mount_name} · PROVISIONAL"
        pcb.Label = f"Bao PCB {prefix} · PROVISIONAL"
        chip.Label = f"Bao package {prefix} · tham chiếu"
    floor.Label = "adapter_v2_base · PROVISIONAL"
    gasket.Label = "Gioăng sau nén · tham chiếu"
    pvc.Label = "PVC tại barb · tham chiếu"
    doc.recompute()
    for obj in doc.Objects:
        obj.Visibility = obj in visible and not obj.Name.startswith(("Analog", PARTS[2]))
        if obj.TypeId == "App::DocumentObjectGroup":
            obj.Visibility = obj.Name == "DigitalCartridge"
    return sheet


def read_parameters(sheet):
    return {key: getattr(sheet, key).Value for key, _, _, _ in PARAMETERS}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_and_extract(app, part, doc, p):
    def shape(name):
        value = doc.getObject(name).Shape
        require(value.isValid() and len(value.Solids) == 1, f"Hình học không hợp lệ: {name}")
        return value

    base, gasket, pvc = (shape(name) for name in (PARTS[0], "Gasket", "PVC"))
    barb_bottom = -p["DeckT"]-p["BarbRamp"]-p["BarbHeel"]
    seal_stack = p["BoardGap"]+p["SeatDepth"]
    clearance = p["PortOffsetBudget"]
    require(min(p["BarbTip"], p["BarbRoot"])-p["Bore"] >= 1.0, "Thành barb dưới 0,5 mm theo CAD")
    require(0 < seal_stack < p["GasketFree"], "Không có nén gioăng")
    require(p["GasketID"] < p["GasketOD"] <= p["SeatDia"], "Vòng gioăng không vừa hốc")
    require(min(p["GasketID"], p["Bore"]) >= max(p["AnalogHole"], p["DigitalHole"])+2*clearance,
            "Đường âm chung che lỗ PCB khi lệch tâm")
    require(p["AnalogHole"] >= p["AnalogPort"]+2*clearance, "Lỗ PCB analog che cổng package khi lệch tâm")
    require(p["DigitalHole"] >= p["DigitalPort"]+2*clearance, "Lỗ PCB digital che cổng package khi lệch tâm")
    require(base.common(pvc).Volume < 1e-6 and base.common(gasket).Volume < 1e-6, "Vật thể tham chiếu xuyên base")
    points = [app.Vector(x, 0, z) for x, z in ((-100, -100), (100, -100), (100, 100), (-100, 100), (-100, -100))]
    plane = part.Face(part.makePolygon(points))
    figures = {}
    results = {}
    for key, (mount_name, _) in BRANCHES.items():
        prefix = "Analog" if key == "ics40730" else "Digital"
        names = (PARTS[0], "Gasket", "PVC", mount_name, prefix+"PCB", prefix+"Chip")
        model = dict(zip(("base", "gasket", "pvc", "clamp", "pcb", "chip"), map(shape, names)))
        solids = list(model.values())
        collisions = [a.common(b).Volume for i, a in enumerate(solids) for b in solids[i+1:]]
        require(max(collisions) < 1e-6, f"Chi tiết xuyên nhau: {key}")
        support_area = base.common(model["pcb"]).Area
        clamp_area = model["clamp"].common(model["pcb"]).Area
        # Kiểm tiếp xúc qua dịch chuyển nhỏ hai phía mặt danh nghĩa.
        contact_areas = []
        for stationary, sign in ((base, -1), (model["clamp"], 1)):
            moved = model["pcb"].copy()
            moved.translate(app.Vector(0, 0, sign*0.001))
            contact_areas.append(stationary.common(moved).Volume / 0.001)
        require(min(contact_areas) > 1, f"Mép PCB thiếu mặt đỡ hoặc mặt kẹp: {key}")
        top = p["BoardGap"] + p["AnalogBoardT" if key == "ics40730" else "BoardT"]
        # Đầu dò là thể tích rỗng nối từ PVC tới sâu trong cổng mic.
        port = p[prefix+"Port"]
        bore_probe = part.makeCylinder(p["Bore"]/2-0.01, p["BarbRamp"]+p["BarbHeel"]+p["DeckT"]-p["SeatDepth"],
                                       app.Vector(0, 0, barb_bottom))
        require(base.common(bore_probe).Volume < 1e-6, f"Lỗ base bị nghẽn: {key}")
        probe = part.makeCylinder(port/2-0.01, top+p["PortEntry"]/2-barb_bottom,
                                  app.Vector(0, 0, barb_bottom))
        require(all(s.common(probe).Volume < 1e-6 for s in solids), f"Chuỗi cổng âm bị nghẽn: {key}")
        for x, y in ((-p["BoltX"], 0), (p["BoltX"], p["BoltKeyY"])):
            fastener = part.makeCylinder(1.5, p["DeckT"]+p["ClampT"], app.Vector(x, y, -p["DeckT"]))
            require(all(s.common(fastener).Volume < 1e-6 for s in solids), f"Lỗ vít cản vít M3: {key}")
        for start_y in (p["WindowL"]/2-1, -p["DeckL"]/2):
            cable_zone = part.makeBox(p["ConnectorW"]-0.1, (p["DeckL"]-p["WindowL"])/2+1,
                                      max(1.0, p["ClampT"]-top+0.1),
                                      app.Vector(-(p["ConnectorW"]-0.1)/2, start_y, top))
            require(all(s.common(cable_zone).Volume < 1e-6 for s in solids), f"Khe dây bị chặn: {key}")
        results[key] = {
            "max_overlap_mm3": round(max(collisions), 8),
            "board_support_mm2": round(max(support_area, contact_areas[0]), 4),
            "board_clamp_mm2": round(max(clamp_area, contact_areas[1]), 4),
            "mount_volume_mm3": round(model["clamp"].Volume, 6),
        }
        figures[key] = {}
        for feature, solid in model.items():
            vertices, faces = solid.tessellate(0.045)
            section = solid.common(plane)
            section_vertices, section_faces = section.tessellate(0.035)
            figures[key][feature] = {
                "mesh": [[list(v) for v in vertices], faces],
                "section": [[[v.x, v.z] for v in section_vertices], section_faces],
            }
    results["seal_compression_pct"] = round(100*(1-seal_stack/p["GasketFree"]), 4)
    results["min_barb_wall_mm"] = round((min(p["BarbTip"], p["BarbRoot"])-p["Bore"])/2, 4)
    return results, figures


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True)+"\n", encoding="utf-8")


def record(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def build(run, overrides):
    import FreeCAD as app
    import Mesh
    import Part

    run.mkdir(parents=True, exist_ok=False)
    inputs = [SOURCE, ROOT/"mechanical/adapter_v1_build.py", ROOT/"docs/v2/MASTER_PROMPT_V2.md",
              ROOT/"decisions/DECISIONS.md", *(REFERENCE_ROOT/path for path in REFERENCES)]
    manifest = {
        "run_id": run.name, "test_id": "W1E-CAD", "evidence_level": "DESIGN_ASSUMPTION",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "command": [sys.executable, *sys.argv], "tool": {"FreeCAD": ".".join(app.Version()[:3]), "Python": sys.version},
        "baseline": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "inputs": [record(path) for path in inputs], "overrides": overrides,
        "parameters_unit": "mm, trừ tỷ lệ nén %", "assumptions": "Kích thước giao diện là PROVISIONAL.",
        "limitations": "Kiểm CAD danh nghĩa. G0, dung sai và đo bench/phantom chờ mẫu.",
        "outcome": "BLOCKED",
    }
    try:
        doc = app.newDocument("AdapterV2")
        create_model(app, doc, overrides)
        fc_file = run/"adapter_v2.FCStd"
        doc.saveAs(str(fc_file))
        app.closeDocument(doc.Name)
        doc = app.openDocument(str(fc_file))
        doc.recompute()
        p = read_parameters(doc.Parameters)
        results, figures = verify_and_extract(app, Part, doc, p)
        exports = {}
        for name in PARTS:
            product = doc.getObject(name)
            stl = run/f"{name}_PROVISIONAL_PREVIEW.stl"
            step = run/f"{name}_PROVISIONAL_PREVIEW.step"
            Mesh.export([product], str(stl))
            Part.export([product], str(step))
            step.write_bytes(b"\n".join(line.rstrip() for line in step.read_bytes().splitlines())+b"\n")
            mesh = Mesh.Mesh(str(stl))
            solid = Part.read(str(step))
            require(mesh.isSolid() and mesh.countComponents() == 1, f"STL hở hoặc có nhiều khối: {name}")
            require(solid.isValid() and len(solid.Solids) == 1, f"STEP không phải một solid: {name}")
            require(math.isclose(solid.Volume, product.Shape.Volume, rel_tol=1e-7), f"STEP sai thể tích: {name}")
            require(math.isclose(mesh.Volume, solid.Volume, rel_tol=0.01), f"STL sai thể tích: {name}")
            exports[name] = {"facets": mesh.CountFacets, "step_volume_mm3": round(solid.Volume, 6),
                             "stl_volume_mm3": round(mesh.Volume, 6)}
        write_json(run/"cad_render_data.json", figures)
        write_json(run/"results.json", {"parameters_mm": p, "geometry": results, "exports": exports})
        manifest["parameters_mm"] = p
        manifest["outcome"] = "PASS kiểm hình học CAD; Gate E CONDITIONAL, G0 PENDING_HARDWARE"
    except Exception as error:
        manifest["outcome"] = "FAIL"
        manifest["error"] = str(error)
        raise
    finally:
        manifest["outputs"] = [record(path) for path in sorted(run.iterdir()) if path.is_file()]
        write_json(run/"manifest.json", manifest)


def render(run):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import to_rgb
    from matplotlib.patches import Patch
    import numpy as np

    colors = {"base": "#418899", "gasket": "#eb9634", "pvc": "#a3aebd",
              "clamp": "#3d516a", "pcb": "#6aab59", "chip": "#233d32"}
    labels = {"base": "Thân chung và tai giữ dây", "gasket": "Gioăng", "pvc": "PVC",
              "clamp": "Kẹp tháo lắp", "pcb": "Bao PCB có lỗ âm", "chip": "Bao mic bottom-port"}
    offsets = {"base": 0, "gasket": 9, "pvc": -15, "clamp": 37, "pcb": 19, "chip": 19}
    figures = json.loads((run/"cad_render_data.json").read_text(encoding="utf-8"))
    parameters = json.loads((run/"results.json").read_text(encoding="utf-8"))["parameters_mm"]
    handles = [Patch(color=colors[key], label=value) for key, value in labels.items()]
    observer = np.array((1., 1.45, 1.2))
    observer /= np.linalg.norm(observer)
    right = np.cross([0, 0, 1], observer)
    right /= np.linalg.norm(right)
    up = np.cross(observer, right)
    for key, (_, title) in BRANCHES.items():
        fig, ax = plt.subplots(figsize=(8.6, 8), facecolor="#f5f8fa")
        fig.suptitle(title, weight="bold", fontsize=20)
        ax.set_title("Phối cảnh tách lớp · PROVISIONAL", fontsize=11)
        triangles = []
        for name, data in figures[key].items():
            vertices, faces = data["mesh"]
            xyz = np.asarray(vertices)+[0, 0, offsets[name]]
            for triangle in xyz[np.asarray(faces)]:
                n = np.cross(triangle[1]-triangle[0], triangle[2]-triangle[0])
                if n@observer <= 0:
                    continue
                shade = 0.74+0.26*max(0, n@np.array([0.23, 0.5, 0.83])/np.linalg.norm(n))
                triangles.append((np.mean(triangle@observer), np.column_stack([triangle@right, triangle@up]),
                                  np.asarray(to_rgb(colors[name]))*shade))
        triangles.sort(key=lambda item: item[0])
        ax.add_collection(PolyCollection([item[1] for item in triangles], facecolors=[item[2] for item in triangles],
                                         edgecolors="face", linewidths=0.22))
        axis = np.array([[0, 0, -32], [0, 0, 43]])
        ax.plot(axis@right, axis@up, "--", color="#708391", zorder=0)
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")
        fig.text(0.5, 0.108, "Tai giữ dây hướng +Y; dựng một cartridge tại một thời điểm.", ha="center", fontsize=10)
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.023), ncols=3, frameon=False)
        fig.subplots_adjust(top=0.90, bottom=0.13)
        fig.savefig(run/f"adapter_v2_{key}_exploded.png", dpi=170)
        plt.close(fig)

        fig, (ax, detail) = plt.subplots(1, 2, figsize=(12, 6.3), facecolor="#f5f8fa")
        fig.suptitle(title, weight="bold", fontsize=20)
        for panel in (ax, detail):
            for name, data in figures[key].items():
                vertices, faces = data["section"]
                if faces:
                    panel.add_collection(PolyCollection(np.asarray(vertices)[np.asarray(faces)],
                                                        facecolor=colors[name], edgecolor="face", linewidths=0.25))
            panel.axvline(0, color="#758694", ls="--", lw=0.8)
            panel.set_aspect("equal")
            panel.set(xlabel="X (mm)", ylabel="Z (mm)")
        ax.autoscale()
        ax.set_title("Mặt cắt X–Z qua Y = 0 · PROVISIONAL")
        prefix = "Analog" if key == "ics40730" else "Digital"
        board_t = parameters["AnalogBoardT" if key == "ics40730" else "BoardT"]
        gap = parameters["BoardGap"]
        top = gap + board_t
        detail.set(xlim=(-4.2, 4.2), ylim=(-1.6, top+parameters[prefix+"ChipZ"]+0.85))
        detail.set_title("Vùng gioăng, lỗ PCB và cổng âm")
        detail.annotate("Cổng package", xy=(0, top+parameters["PortEntry"]/2), xytext=(1.2, gap+board_t/2),
                        arrowprops={"arrowstyle": "->", "color": "#172b36"}, fontsize=9)
        detail.annotate("Lỗ PCB", xy=(0, gap+board_t/2), xytext=(1.35, gap*0.85),
                        arrowprops={"arrowstyle": "->", "color": "#172b36"}, fontsize=9)
        detail.annotate("Gioăng nén", xy=(-(parameters["GasketID"]+parameters["GasketOD"])/4, gap/2), xytext=(-4, -0.85),
                        arrowprops={"arrowstyle": "->", "color": "#172b36"}, fontsize=9)
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.02), ncols=3, frameon=False)
        fig.subplots_adjust(left=0.07, right=0.98, top=0.83, bottom=0.20, wspace=0.30)
        fig.savefig(run/f"adapter_v2_{key}_section.png", dpi=170)
        plt.close(fig)

    manifest_path = run/"manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["render_command"] = [sys.executable, *sys.argv]
    manifest["tool"].update({"Matplotlib": matplotlib.__version__, "NumPy": np.__version__, "render Python": sys.version})
    manifest["outputs"] = [record(path) for path in sorted(run.iterdir()) if path.is_file() and path != manifest_path]
    write_json(manifest_path, manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run", type=Path, help="Run mới cho bước FreeCAD")
    modes.add_argument("--render", type=Path, help="Render PNG từ run CAD bằng Python 3.10")
    parser.add_argument("--set", action="append", default=[], metavar="ALIAS=VALUE")
    args = parser.parse_args()
    if args.render:
        if args.set:
            parser.error("--set chỉ dùng với --run")
        render(args.render.resolve())
        return
    writable = {key for key, _, status, _ in PARAMETERS if status == "PROVISIONAL"}
    overrides = {}
    for item in args.set:
        key, sep, value = item.partition("=")
        if not sep or key not in writable or not value.strip():
            parser.error(f"Tham số PROVISIONAL không hợp lệ: {item}")
        overrides[key] = value
    build(args.run.resolve(), overrides)


if __name__ == "__main__":
    main()
