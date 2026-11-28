"""Dựng adapter FreeCAD bằng tham số và lưu bằng chứng vào một run mới."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import sys

SOURCE = Path(__file__).resolve()
PARTS = ("Body", "ClampLeft", "ClampRight")
COLORS = {
    "Body": "#428a9b", "ClampLeft": "#384d62", "ClampRight": "#384d62",
    "Gasket": "#eb9634", "Board": "#68a350", "PortChip": "#233c32",
    "WireZone": "#b980b1", "WireZoneFront": "#b980b1", "Tube": "#9ea9b4",
}
# Tên, giá trị, nguồn. Kích thước dùng mm, trừ SoundSpeed (m/s).
INPUTS = (
    ("TubeNominalId", "4 mm", "FT-801 Matsuyoshi tr. 1 · ID danh nghĩa"),
    ("TubeNominalLength", "600 mm", "FT-801 Matsuyoshi tr. 1 · cả ống nguyên bản"),
    ("BellDia", "30 mm", "FT-801 Matsuyoshi tr. 1"),
    ("HeadFaceDia", "47 mm", "FT-801 Matsuyoshi tr. 1 · mặt diaphragm"),
    ("MembraneDia", "44 mm", "FT-801 Matsuyoshi tr. 1 · màng rời"),
    ("PackagePort", "0.25 mm", "DS-INMP441-00 Rev. 1.1 tr. 17 · package"),
    ("PCBPortRecMin", "0.5 mm", "DS-INMP441-00 Rev. 1.1 tr. 17 · khuyến nghị PCB"),
    ("PCBPortRecMax", "1 mm", "DS-INMP441-00 Rev. 1.1 tr. 17 · khuyến nghị PCB"),
    ("TubeFitId", "=TubeNominalId", "Giá trị dựng thử · thay bằng ID đầu cắt đo được"),
    ("TubeOd", "6 mm", "Giá trị dựng thử · OD đầu cắt"),
    ("TipRelief", "0.15 mm", "Giá trị dựng thử · giảm đường kính đầu dẫn"),
    ("BarbInterference", "1 mm", "Đỉnh barb Ø5 mm = ống binaural FT-801 Ø5 mm mà ống PVC ID 4 mm vốn lồng lên (Matsuyoshi tr.1) · PROVISIONAL chờ đo"),
    ("BarbLength", "7 mm", "Giá trị dựng thử · đánh dấu độ ngập"),
    ("BarbRamp", "4.5 mm", "Giá trị dựng thử · chiều dài côn dẫn"),
    ("TubeShownLength", "8 mm", "Đoạn PVC minh họa dưới đầu barb"),
    ("TubeA", "15 mm", "T07 · chiều dài tự do mục tiêu"),
    ("TubeB", "30 mm", "T07 · chiều dài tự do mục tiêu"),
    ("TubeC", "60 mm", "T07 · chiều dài tự do mục tiêu"),
    ("BoreDia", "1.6 mm", "Giá trị dựng thử · đường âm thân"),
    ("MinWall", "1 mm", "Tiêu chí CAD tạm · chiều dày hướng kính"),
    ("BaseT", "3 mm", "Giá trị dựng thử · thân tại tâm"),
    ("PCBWidth", "14 mm", "Đường kính dựng thử · ảnh Hshop 0201/Codex-D"),
    ("PCBT", "1.6 mm", "Giá trị dựng thử · HS1271V phải đo"),
    ("PortX", "6.9 mm", "Giá trị dựng thử · từ tiếp tuyến −X sau quy đổi hướng"),
    ("PortY", "6.8 mm", "Giá trị dựng thử · từ tiếp tuyến −Y sau quy đổi hướng"),
    ("PCBPort", "0.8 mm", "Giá trị dựng thử · đo breakout, theo dải gợi ý DS"),
    ("AlignMargin", "0.2 mm", "Ngân sách lệch tâm tạm · gồm sai số định vị/in"),
    ("SideClear", "0.12 mm", "Khe mỗi bên X/Y tại cữ"),
    ("NotchR", "1.05 mm", "Bán kính hai khuyết proxy từ ảnh 0201 · đo thật"),
    ("NotchOut", "0.15 mm", "Tâm khuyết ra ngoài đường tròn tại ±X · đo thật"),
    ("NotchY", "0 mm", "Lệch Y của trục qua hai khuyết · đo thật"),
    ("EdgeContact", "1.8 mm", "Bề rộng vùng mép PCB cho cữ/kẹp"),
    ("SideRailLength", "8 mm", "Chiều dài vùng tiếp xúc hai mép bên tại Y=0"),
    ("EndStopWidth", "3 mm", "Bề rộng cữ dọc Y tại X=0"),
    ("KeeperT", "1.8 mm", "Chiều cao cữ và chiều dày kẹp"),
    ("ScrewOffset", "4.2 mm", "Tâm vít cách mép PCB theo X"),
    ("ScrewClear", "3.3 mm", "Lỗ thông cho vít M3, đo coupon"),
    ("WasherOd", "6.5 mm", "Bao vòng đệm/đầu vít/ê-cu M3 · đo đồ gá"),
    ("BossWidth", "7.6 mm", "Bề rộng chân kẹp ngoài PCB"),
    ("GasketId", "2 mm", "Đường kính trong khi lắp · phải đo sau ép"),
    ("GasketOd", "5 mm", "Đường kính ngoài khi lắp · phải đo sau ép"),
    ("GasketFreeT", "1.4 mm", "Chiều dày vòng xốp/silicone khi tự do"),
    ("GasketPocketDepth", "0.25 mm", "Hốc định vị vòng trên mặt thân"),
    ("GasketPocketClear", "0.2 mm", "Khe hốc theo đường kính"),
    ("BoardGap", "0.85 mm", "Cữ cứng PCB trên mặt thân"),
    ("UnderBoardH", "0.4 mm", "Bao nhô mặt dưới ngoài vùng mép/gioăng · phải đo"),
    ("ChipW", "4.8 mm", "Bao package minh họa · đối chiếu mặt/component thật"),
    ("ChipL", "3.8 mm", "Bao package minh họa · đối chiếu mặt/component thật"),
    ("ChipH", "1.1 mm", "Bao package minh họa · đo breakout"),
    ("ChipEntry", "0.25 mm", "Chỉ minh họa lối vào kín đầu, chiều sâu giả định"),
    ("ChipDx", "0.7 mm", "Lệch tâm package về +X so với lỗ âm"),
    ("WireX", "0 mm", "Tâm envelope connector/dây so với trục âm"),
    ("WireW", "7 mm", "Bề rộng envelope mỗi hàng connector/dây"),
    ("PinPitch", "2.54 mm", "Bước chân dựng thử · đo hai tâm kề nhau"),
    ("PinSpan", "5.08 mm", "Hai tâm ngoài cùng mỗi hàng 3 chân · phải đo"),
    ("HeaderOffset", "4.3 mm", "Lệch tâm hàng chân về ±Y từ tâm vòng PCB"),
    ("HeaderDepth", "2.7 mm", "Độ sâu vùng chân hoặc đầu connector dọc Y"),
    ("WireH", "6 mm", "Khoảng hở trên PCB cho connector + dây"),
    ("WireReach", "11 mm", "Khoảng trống dây sau mép +Y · đo bán kính uốn"),
    ("CableTabW", "14 mm", "Rộng tai giảm căng dây"),
    ("CableTabL", "10 mm", "Tai nhô sau mép +Y của PCB"),
    ("TiePitch", "10 mm", "Khoảng tâm hai lỗ luồn dây rút"),
    ("TieHole", "3 mm", "Đường kính lỗ dây rút · đo dây rút"),
    ("SoundSpeed", "343 m/s", "Không khí khoảng 20 °C · mô hình cứng, không tổn hao"),
)
DERIVED = (
    ("BoardX", "=-PortX"), ("BoardY", "=-PortY"), ("BoardTop", "=BoardGap+PCBT"),
    ("BoardCx", "=BoardX+PCBWidth/2"), ("BoardCy", "=BoardY+PCBWidth/2"),
    ("BarbTip", "=TubeFitId-TipRelief"), ("BarbPeak", "=TubeFitId+BarbInterference"),
    ("BarbBottom", "=-BaseT-BarbLength"), ("BarbHeel", "=BarbLength-BarbRamp"),
    ("PocketDia", "=GasketOd+GasketPocketClear"), ("SealStack", "=GasketPocketDepth+BoardGap"),
    ("OuterWall", "=(BarbTip-BoreDia)/2"), ("FrontH", "=BoardGap+GasketPocketDepth"),
)
DISPLAY_NAMES = {
    "Body": "Thân PETG và barb", "ClampLeft": "Kẹp mép −X", "ClampRight": "Kẹp mép +X",
    "Gasket": "Gioăng đã nén (tham chiếu)", "Board": "Breakout HS1271V (bao giả định)",
    "PortChip": "INMP441 (bao và lỗ package)", "WireZone": "Vùng chừa connector và dây",
    "WireZoneFront": "Vùng chừa connector và dây đối diện",
    "Tube": "PVC Y-05 tại mối nối (tham chiếu)",
}


def make_sheet(doc, values):
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.Label = "Tham số adapter V1"
    headers = ("Tham số / alias", "Giá trị", "Trạng thái", "Nguồn hoặc điều kiện")
    for col, header, width in zip("ABCD", headers, (190, 115, 135, 475)):
        sheet.set(col + "1", header)
        sheet.setColumnWidth(col, width)
    sheet.setStyle("A1:D1", "bold", "add")
    sheet.setBackground("A1:D1", (0.78, 0.88, 0.93))
    for row, (key, value, source) in enumerate(INPUTS, 2):
        sheet.set("A" + str(row), key)
        sheet.set("B" + str(row), values.get(key, value))
        sheet.setAlias("B" + str(row), key)
        sheet.set("C" + str(row), "VERIFIED" if row < 10 else "PROVISIONAL")
        sheet.set("D" + str(row), source if key not in values else f"Ghi đè run · {source}")
    for row, (key, expr) in enumerate(DERIVED, 2 + len(INPUTS)):
        sheet.set("A" + str(row), key)
        sheet.set("B" + str(row), expr)
        sheet.setAlias("B" + str(row), key)
        sheet.set("C" + str(row), "PROVISIONAL")
        sheet.set("D" + str(row), "Suy ra từ các ô cùng bảng")
    row = str(2 + len(INPUTS) + len(DERIVED))
    sheet.set("A" + row, "Độ cứng PVC")
    sheet.set("B" + row, "Chờ đo")
    sheet.set("C" + row, "PROVISIONAL")
    sheet.set("D" + row, "Shore A trên mẫu phẳng hợp lệ hoặc tải/độ bóp của ống")
    return sheet


def build(doc, overrides):
    import re

    sheet = make_sheet(doc, overrides)
    aliases = {row[0] for row in INPUTS + DERIVED}

    def expr(feature, prop, formula):
        if isinstance(formula, int):
            setattr(feature, prop, formula)
        else:
            qualified = re.sub(
                r"[A-Za-z][A-Za-z0-9]*",
                lambda m: f"Parameters.{m[0]}" if m[0] in aliases else m[0], formula,
            )
            feature.setExpression(prop, qualified)

    def primitive(kind, name, dims, center):
        feature = doc.addObject("Part::" + kind, name)
        for prop, formula in dims.items():
            expr(feature, prop, formula)
        for axis, formula in zip("xyz", center):
            if formula:
                expr(feature, "Placement.Base." + axis, formula)
        return feature

    def box(name, width, length, height, x, y, z):
        return primitive("Box", name, dict(Length=width, Width=length, Height=height), (x, y, z))

    def cylinder(name, diameter, height, x=0, y=0, z=0):
        return primitive("Cylinder", name, dict(Radius=f"({diameter})/2", Height=height), (x, y, z))

    def cone(name, d1, d2, height, z):
        return primitive("Cone", name, dict(Radius1=f"({d1})/2", Radius2=f"({d2})/2", Height=height),
                         (0, 0, z))

    consumed = []

    def fuse(name, *objects):
        result = doc.addObject("Part::MultiFuse", name)
        result.Shapes = objects
        result.Refine = True
        consumed.extend(objects)
        return result

    def cut(name, base, *tools):
        for index, tool in enumerate(tools, 1):
            stage = doc.addObject("Part::Cut", name if index == len(tools) else f"{name}Pass{index}")
            stage.Base, stage.Tool, stage.Refine = base, tool, True
            consumed.extend((base, tool))
            base = stage
        return base

    base = box("Deck", "PCBWidth", "PCBWidth", "BaseT", "BoardX", "BoardY", "-BaseT")
    ramp = cone("BarbRampSolid", "BarbTip", "BarbPeak", "BarbRamp", "BarbBottom")
    heel = cone("BarbHeelSolid", "BarbPeak", "TubeFitId", "BarbHeel", "BarbBottom+BarbRamp")
    outer_barb = fuse("BarbExterior", ramp, heel)
    tab = box("CableTab", "CableTabW", "CableTabL", "BaseT", "WireX-CableTabW/2",
              "BoardY+PCBWidth", "-BaseT")
    solid_body = [base, outer_barb, tab]
    cutters = [
        cylinder("DuctCut", "BoreDia", "-BarbBottom", z="BarbBottom"),
        cylinder("SealPocket", "PocketDia", "GasketPocketDepth", z="-GasketPocketDepth"),
    ]
    notch_cuts = []
    for suffix, sign in (("Left", "-"), ("Right", "+")):
        edge = "BoardX" if sign == "-" else "BoardX+PCBWidth"
        rail_x = edge if sign == "-" else f"{edge}-EdgeContact"
        boss_x = f"{edge}-BossWidth" if sign == "-" else edge
        wall_x = f"{edge}-SideClear-KeeperT" if sign == "-" else f"{edge}+SideClear"
        pad_x = boss_x if sign == "-" else rail_x
        screw_x = f"{edge}{sign}ScrewOffset"
        notch_x = f"{edge}{sign}NotchOut"
        boss_rise = "BoardTop"
        solid_body += [
            box("Rail" + suffix, "EdgeContact", "SideRailLength", "BoardGap",
                rail_x, "-SideRailLength/2", 0),
            box("BossBase" + suffix, "BossWidth", "SideRailLength", "BaseT",
                boss_x, "-SideRailLength/2", "-BaseT"),
            box("Boss" + suffix, "BossWidth-SideClear", "SideRailLength", boss_rise,
                boss_x if sign == "-" else f"{boss_x}+SideClear", "-SideRailLength/2", 0),
            box("SideCurb" + suffix, "KeeperT", "SideRailLength", "BoardGap",
                wall_x, "-SideRailLength/2", 0),
            cylinder("Locator" + suffix, "2*(NotchR-SideClear)", "PCBT",
                     notch_x, "BoardCy+NotchY", "BoardGap"),
        ]
        notch_cuts.append(cylinder("Notch" + suffix, "2*NotchR", "PCBT",
                                   notch_x, "BoardCy+NotchY", "BoardGap"))
        clamp_blank = box("ClampBlank" + suffix, "BossWidth+EdgeContact", "SideRailLength",
                          "KeeperT", pad_x, "-SideRailLength/2", "BoardTop")
        clamp_hole = cylinder("ClampDrill" + suffix, "ScrewClear", "KeeperT", screw_x, z="BoardTop")
        cut("Clamp" + suffix, clamp_blank, clamp_hole)
        cutters.append(cylinder("BossDrill" + suffix, "ScrewClear", "BaseT+BoardTop",
                                screw_x, z="-BaseT"))

    for suffix, y, root_y in (
        ("Front", "BoardY-SideClear-KeeperT", "BoardY-SideClear-KeeperT"),
        ("Back", "BoardY+PCBWidth+SideClear", "BoardY+PCBWidth"),
    ):
        solid_body += [
            box("EndBase" + suffix, "EndStopWidth", "KeeperT+SideClear", "BaseT",
                "-EndStopWidth/2", root_y, "-BaseT"),
            box("EndCurb" + suffix, "EndStopWidth", "KeeperT", "BoardGap+PCBT/2",
                "-EndStopWidth/2", y, 0),
        ]

    for suffix, sign in (("Left", "-"), ("Right", "+")):
        cutters.append(cylinder("TieDrill" + suffix, "TieHole", "BaseT",
                                f"WireX{sign}TiePitch/2", "BoardY+PCBWidth+CableTabL/2", "-BaseT"))
    cut("Body", fuse("BodyBlank", *solid_body), *cutters)

    cut("Gasket", cylinder("SealBlank", "GasketOd", "SealStack", z="-GasketPocketDepth"),
        cylinder("SealOpening", "GasketId", "SealStack", z="-GasketPocketDepth"))
    cut("Board", cylinder("PCBBlank", "PCBWidth", "PCBT", "BoardCx", "BoardCy", "BoardGap"),
        cylinder("PCBOpening", "PCBPort", "PCBT", z="BoardGap"), *notch_cuts)
    cut("PortChip", box("ChipBlank", "ChipW", "ChipL", "ChipH",
                        "ChipDx-ChipW/2", "-ChipL/2", "BoardTop"),
        cylinder("ChipOpening", "PackagePort", "ChipEntry", z="BoardTop"))
    for name, y in (("WireZone", "BoardCy+HeaderOffset-HeaderDepth/2"),
                    ("WireZoneFront", "BoardCy-HeaderOffset-HeaderDepth/2-WireReach")):
        box(name, "max(WireW; PinSpan+PinPitch)", "HeaderDepth+WireReach", "WireH",
            "WireX-max(WireW; PinSpan+PinPitch)/2", y, "BoardTop")
    cut("Tube", cylinder("TubeBlank", "TubeOd", "TubeShownLength+BarbLength",
                         z="BarbBottom-TubeShownLength"),
        cylinder("TubeOpening", "TubeFitId", "TubeShownLength+BarbLength",
                 z="BarbBottom-TubeShownLength"), outer_barb)

    doc.recompute()
    for feature in consumed:
        feature.Visibility = False
    for name, label in DISPLAY_NAMES.items():
        feature = doc.getObject(name)
        feature.Label = label
        feature.Visibility = not name.startswith("WireZone")
        if feature.ViewObject:
            rgb = COLORS[name].lstrip("#")
            feature.ViewObject.ShapeColor = tuple(int(rgb[i:i+2], 16)/255 for i in (0, 2, 4))
            if name == "Tube":
                feature.ViewObject.Transparency = 55
    return sheet


def read_parameters(sheet):
    return {row[0]: float(getattr(sheet, row[0]).Value) for row in INPUTS + DERIVED}


def check_model(app, doc):
    import Part

    doc.recompute()
    p = read_parameters(doc.Parameters)
    for feature in doc.Objects:
        if "Invalid" in feature.State or "Error" in feature.State:
            raise RuntimeError(f"{feature.Name} · {feature.State} · {feature.getStatusString()}")
        if hasattr(feature, "Shape") and (feature.Shape.isNull() or not feature.Shape.isValid()):
            raise RuntimeError(f"{feature.Name} · invalid or empty shape")
    shape = {key: doc.getObject(key).Shape for key in DISPLAY_NAMES}
    if any(len(s.Solids) != 1 for s in shape.values()):
        raise ValueError("Expected one solid per visible component")

    def cyl(radius, low, high):
        return Part.makeCylinder(radius, high-low, app.Vector(0, 0, low))

    def empty(common, message):
        if common.Volume > 1e-6:
            raise ValueError(f"{message}: {common.Volume:.8f} mm³")

    bottom, pocket = p["BarbBottom"], -p["GasketPocketDepth"]
    lens = p["BoreDia"]/2
    margin = p["AlignMargin"] + math.sqrt(2)*p["SideClear"]
    wall = p["MinWall"]
    if p["OuterWall"] < wall:
        raise ValueError("Barb tip wall below MinWall")
    if not p["PackagePort"] <= p["PCBPort"] <= min(p["BoreDia"], p["GasketId"])-2*margin:
        raise ValueError("Port diameter or alignment allowance outside clear aperture")
    if p["GasketId"] < p["BoreDia"] or not p["BoreDia"] < p["BarbTip"] <= p["BarbPeak"] < p["TubeOd"]:
        raise ValueError("Invalid gasket or PVC/barb dimensions")
    if not 0 < p["ChipEntry"] < p["ChipH"]:
        raise ValueError("Package inlet proxy must terminate within the chip")
    if p["UnderBoardH"] >= p["BoardGap"]:
        raise ValueError("Insufficient underside component clearance")
    if not p["SideClear"] < p["NotchR"] or not p["NotchOut"] < p["NotchR"]:
        raise ValueError("Locator pins or PCB notches have no engagement")
    bearing_radius = p["WasherOd"]/2
    if not p["ScrewClear"]/2 < bearing_radius <= min(
        p["ScrewOffset"]-p["SideClear"], p["BossWidth"]-p["ScrewOffset"], p["SideRailLength"]/2
    ):
        # Kiểm mặt tỳ vòng đệm, theo mép chân kẹp hẹp nhất.
        raise ValueError("Fastener bearing wider than boss/clamp")
    for key in ("ClampLeft", "ClampRight", "Board", "Gasket", "Tube"):
        empty(shape["Body"].common(shape[key]), f"Body collides with {key}")
    for key in ("ClampLeft", "ClampRight"):
        empty(shape[key].common(shape["Board"]), f"{key} overlaps PCB")
        empty(shape[key].common(shape["PortChip"]), f"{key} overlaps microphone")
    for key in ("WireZone", "WireZoneFront"):
        for other in ("ClampLeft", "ClampRight", "PortChip"):
            empty(shape[key].common(shape[other]), f"{other} overlaps {key}")

    spans = (
        ("barb và thân", lens, bottom, pocket),
        ("hốc và gioăng", p["GasketId"]/2, pocket, p["BoardGap"]),
        ("lỗ PCB", p["PCBPort"]/2, p["BoardGap"], p["BoardTop"]),
        ("miệng package", p["PackagePort"]/2, p["BoardTop"], p["BoardTop"]+p["ChipEntry"]),
    )
    cavity = [cyl(r, low, high) for _, r, low, high in spans]
    total_void = cavity[0].multiFuse(cavity[1:]).removeSplitter()
    if not total_void.isValid() or len(total_void.Solids) != 1:
        raise ValueError("Acoustic passage tool is disconnected")
    for key in ("Body", "Gasket", "Board", "PortChip", "Tube", "ClampLeft", "ClampRight"):
        empty(total_void.common(shape[key]), f"{key} obstructs acoustic passage")
    for r, low, high in ((lens, bottom, pocket), (p["PocketDia"]/2, pocket, 0)):
        sleeve = cyl(r+wall, low, high).cut(cyl(r, low, high))
        empty(sleeve.cut(shape["Body"]), "Missing minimum radial wall or lateral acoustic leak")
    witness_depth = min(p["PCBT"], p["BaseT"]-p["GasketPocketDepth"])/20
    for solid, low, high in (("Body", pocket-witness_depth, pocket),
                             ("Board", p["BoardGap"], p["BoardGap"]+witness_depth)):
        footprint = cyl(p["GasketOd"]/2, low, high).cut(cyl(p["GasketId"]/2, low, high))
        empty(footprint.cut(shape[solid]), f"{solid} does not support the full gasket annulus")

    if p["TiePitch"]/2 + p["TieHole"]/2 >= p["CableTabW"]/2 or p["TieHole"] >= p["CableTabL"]:
        raise ValueError("Tie holes break through cable tab")
    seal_compression = (1-p["SealStack"]/p["GasketFreeT"])*100
    if not 0 < seal_compression < 100:
        raise ValueError("No positive gasket compression")
    results = {
        "body_volume_mm3": shape["Body"].Volume,
        "barb_tip_mm": p["BarbTip"],
        "board_xmin_mm": shape["Board"].BoundBox.XMin,
        "min_checked_wall_mm": p["OuterWall"],
        "gasket_compression_pct": seal_compression,
        "front_volume_mm3": cavity[1].Volume,
        "adapter_air_mm3": cavity[0].Volume+cavity[1].Volume,
        "pcb_hole_mm3": cavity[2].Volume,
        "acoustic_bore_mm": p["BoreDia"],
        "connected_probe_solids": len(total_void.Solids),
        "gasket_contact_faces": 2,
    }
    return p, results


def get_render_data(app, doc, parameters):
    import Part

    span = 2*max(parameters["PCBWidth"]+2*parameters["BossWidth"], parameters["TubeNominalId"],
                 parameters["BarbLength"]+parameters["TubeShownLength"]+parameters["BaseT"],
                 parameters["BoardTop"]+parameters["WireH"])
    # Part.Face tai mat phang y=0, qua tam lo am that trong CAD.
    points = [app.Vector(x, 0, z) for x, z in ((-span, -span), (span, -span),
                                               (span, span), (-span, span), (-span, -span))]
    plane = Part.Face(Part.makePolygon(points))
    figures = {}
    for name in DISPLAY_NAMES:
        shape = doc.getObject(name).Shape
        section = shape.common(plane)
        vertices, faces = shape.tessellate(0.045)
        section_vertices, section_faces = section.tessellate(0.025)
        figures[name] = {
            "mesh": [[list(v) for v in vertices], faces],
            "section": [[[v.x, v.z] for v in section_vertices], section_faces],
        }
    return figures


def acoustic_estimates(p, result):
    c = p["SoundSpeed"]/1000  # FreeCAD Velocity Value: mm/s.
    front = result["front_volume_mm3"]
    bore = p["BoreDia"]
    neck_mm = -p["BarbBottom"]-p["GasketPocketDepth"]+0.85*bore
    area_mm2 = math.pi*bore*bore/4
    helmholtz = c*1000/(2*math.pi)*math.sqrt(area_mm2/(neck_mm*front))
    rows = []
    for length in (p["TubeA"], p["TubeB"], p["TubeC"], p["TubeNominalLength"]):
        rows.append({
            "length_free_mm": length,
            "tube_air_mm3": math.pi*p["TubeFitId"]**2*length/4,
            "quarter_wave_hz": c*1000/(4*(length-p["BarbBottom"]+p["BoardGap"])),
        })
    return {"c_m_s": c, "neck_effective_mm": neck_mm, "helmholtz_hz": helmholtz, "cases": rows}


def run_build(run, reference_root, overrides):
    import FreeCAD as app
    import Mesh
    import Part

    started = datetime.now(timezone.utc).isoformat()
    run.mkdir(parents=True, exist_ok=False)
    doc = app.newDocument("AdapterV1")
    doc.Label = "Adapter FT-801 – INMP441 V1 · PROVISIONAL"
    build(doc, overrides)
    p, results = check_model(app, doc)
    model_file = run/"adapter_v1.FCStd"
    doc.saveAs(str(model_file))
    app.closeDocument(doc.Name)

    reopened = app.openDocument(str(model_file))
    reopened.recompute([], True)
    saved_p, saved_results = check_model(app, reopened)
    if saved_p != p or any(not math.isclose(results[k], saved_results[k], abs_tol=1e-7) for k in results):
        raise ValueError("Reopened geometry or parameters differ")
    solids = [reopened.getObject(name).Shape for name in PARTS]
    preview = run/"adapter_v1_PROVISIONAL_PREVIEW.step"
    Part.export([reopened.getObject(name) for name in PARTS], str(preview))
    step = Part.read(str(preview))
    if not step.isValid() or len(step.Solids) != len(PARTS):
        raise ValueError("STEP round trip invalid")
    expected_volumes = sorted(s.Volume for s in solids)
    if any(not math.isclose(a, b, rel_tol=1e-7)
           for a, b in zip(sorted(s.Volume for s in step.Solids), expected_volumes)):
        raise ValueError("STEP round trip changed part volume")
    for name in PARTS:
        mesh = Mesh.Mesh()
        vertices, faces = reopened.getObject(name).Shape.tessellate(0.045)
        mesh.addFacets([tuple(vertices[i] for i in face) for face in faces])
        target = run/f"adapter_v1_{name}_PROVISIONAL_PREVIEW.stl"
        mesh.write(str(target))
        restored = Mesh.Mesh(str(target))
        if not restored.isSolid() or not math.isclose(
            abs(restored.Volume), reopened.getObject(name).Shape.Volume, rel_tol=0.02
        ):
            raise ValueError(f"STL is not a closed preview: {target.name}")

    render_data = get_render_data(app, reopened, p)
    sheet = reopened.Parameters
    sheet.set(sheet.getCellFromAlias("TubeFitId"), f"{p['TubeFitId']+0.1:.9f} mm")
    sheet.set(sheet.getCellFromAlias("PortX"), f"{p['PortX']+0.2:.9f} mm")
    reopened.recompute([], True)
    _, changed = check_model(app, reopened)
    if not math.isclose(changed["barb_tip_mm"]-results["barb_tip_mm"], 0.1, abs_tol=1e-7):
        raise ValueError("Barb did not follow modified tube ID")
    tip_z = p["BarbBottom"]
    tip_face = min(reopened.BarbRampSolid.Shape.Faces, key=lambda f: f.CenterOfMass.z)
    if abs(tip_face.CenterOfMass.z-tip_z) > 1e-7 or not math.isclose(
        tip_face.Area, math.pi*(results["barb_tip_mm"]+0.1)**2/4, abs_tol=1e-7
    ):
        raise ValueError("Actual barb tip face did not follow modified tube ID")
    if not math.isclose(changed["board_xmin_mm"]-results["board_xmin_mm"], -0.2, abs_tol=1e-7):
        raise ValueError("Board did not follow modified X port dimension")
    # Thử hai đầu vào lỗi trên bản mở lại, không lưu thay đổi.
    rejection_cases = (
        ("MinWall", f"{changed['min_checked_wall_mm']+0.2} mm", "Barb tip wall"),
        ("PCBPort", f"{p['BoreDia']} mm", "Port diameter"),
    )
    for alias, value, expected in rejection_cases:
        cell = sheet.getCellFromAlias(alias)
        original = sheet.getContents(cell)
        sheet.set(cell, value)
        try:
            check_model(app, reopened)
        except ValueError as exc:
            if expected not in str(exc):
                raise
        else:
            raise ValueError(f"Invalid input went undetected: {alias}")
        sheet.set(cell, original)
    app.closeDocument(reopened.Name)

    payload = {
        "parameters": p, "geometry": results, "changed_after_reopen": changed,
        "models": acoustic_estimates(p, results), "freecad_version": app.Version(),
        "step_solids": len(step.Solids), "source_volume_mm3": [s.Volume for s in solids],
        "rejections": [row[0] for row in rejection_cases],
    }
    write_json(run/"results.json", payload)
    write_json(run/"cad_render_data.json", render_data)
    refs = (
        reference_root/"datasheets"/"FT-801_Matsuyoshi_att_00115788.pdf",
        reference_root/"datasheets"/"INMP441.pdf",
    )
    write_json(run/"build_metadata.json", {
        "started_utc": started, "source": file_record(SOURCE),
        "inputs": [file_record(ref) for ref in refs], "parameter_overrides": overrides,
        "command": [sys.executable, *sys.argv], "python": platform.python_version(),
    })
    print(json.dumps(payload["geometry"], indent=2))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def file_record(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def render(run):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import to_rgb
    from matplotlib.patches import Patch
    import numpy as np

    data = json.loads((run/"cad_render_data.json").read_text(encoding="utf-8"))
    result = json.loads((run/"results.json").read_text(encoding="utf-8"))
    p, geometry, models = (result[k] for k in ("parameters", "geometry", "models"))
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#1d3040",
                         "axes.labelcolor": "#1d3040", "axes.edgecolor": "#516679",
                         "xtick.color": "#516679", "ytick.color": "#516679"})
    background = "#f5f8fa"

    def header(fig, title, subtitle):
        fig.text(0.065, 0.935, title, fontsize=20, weight="bold")
        fig.text(0.065, 0.887, subtitle, fontsize=10, color="#445b6e")

    fig, ax = plt.subplots(figsize=(9.4, 7.5), facecolor=background)
    fig.subplots_adjust(left=0.055, right=0.945, top=0.86, bottom=0.145)
    ax.set_facecolor(background)
    header(fig, "Adapter FT-801 ↔ INMP441", "Phối cảnh tách lớp  ·  PROVISIONAL  ·  Hình bao PCB và dây dùng để kiểm bố trí")
    observer = np.array((1, -1.4, 0.92))
    observer /= np.linalg.norm(observer)
    right = np.cross([0, 0, 1], observer)
    right /= np.linalg.norm(right)
    up = np.cross(observer, right)
    scale = max(p["PCBWidth"], 14)/16
    exploded = {
        "Tube": (0, 0, -p["BarbLength"]-2*scale), "Body": (0, 0, 0), "Gasket": (0, 0, 7*scale),
        "Board": (0, 0, 16*scale), "PortChip": (0, 0, 16*scale),
        "ClampLeft": (-3*scale, 0, 22*scale), "ClampRight": (3*scale, 0, 22*scale),
        "WireZone": (0, 0, 16*scale), "WireZoneFront": (0, 0, 16*scale),
    }
    triangles = []
    wire_edges = []
    light = np.array((0.25, -0.45, 0.86))
    for key, shift in exploded.items():
        nodes, facets = data[key]["mesh"]
        xyz = np.asarray(nodes)+shift
        if key.startswith("WireZone"):
            corners = np.unique(xyz, axis=0)
            for i, a in enumerate(corners):
                for b in corners[i+1:]:
                    if np.count_nonzero(a != b) == 1:
                        wire_edges.append((a, b))
            continue
        for triangle in xyz[np.asarray(facets)]:
            normal = np.cross(triangle[1]-triangle[0], triangle[2]-triangle[0])
            norm = np.linalg.norm(normal)
            if norm == 0 or np.dot(normal, observer) <= 0:
                continue
            shade = 0.76+0.24*max(0, np.dot(normal/norm, light))
            color = np.array(to_rgb(COLORS[key]))*shade
            projected = np.column_stack([triangle@right, triangle@up])
            triangles.append((np.mean(triangle@observer), projected, color))
    triangles.sort(key=lambda item: item[0])
    ax.add_collection(PolyCollection([t[1] for t in triangles], facecolors=[t[2] for t in triangles],
                                     edgecolors="face", linewidths=0.24))
    for edge in wire_edges:
        vertices = np.array(edge)
        ax.plot(vertices@right, vertices@up, "--", color=COLORS["WireZone"], lw=1.25, zorder=3)
    axis_path = np.array([(0, 0, -25*scale), (0, 0, 33*scale)])
    ax.plot(axis_path@right, axis_path@up, "--", color="#8299aa", lw=1, zorder=0)
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    display = ("Tube", "Body", "Gasket", "Board", "PortChip", "WireZone")
    handles = [Patch(facecolor=COLORS[k], label=DISPLAY_NAMES[k]) for k in display]
    handles.insert(3, Patch(facecolor=COLORS["ClampLeft"], label="Hai kẹp và lỗ vít M3"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.025), ncol=3,
               frameon=False, fontsize=9)
    fig.savefig(run/"exploded_view.png", dpi=220)
    plt.close(fig)

    fig, (ax, detail) = plt.subplots(1, 2, figsize=(11.8, 6.7), facecolor=background,
                                     gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.20, wspace=0.3)
    header(fig, "Mặt cắt qua trục đường âm", "Mặt phẳng Y = 0 từ hình học FreeCAD  ·  PROVISIONAL")
    keys = ("Body", "ClampLeft", "ClampRight", "Gasket", "Board", "PortChip", "Tube")
    for panel in (ax, detail):
        panel.set_facecolor("#ffffff")
        for key in keys:
            nodes, facets = data[key]["section"]
            if facets:
                panel.add_collection(PolyCollection(np.asarray(nodes)[np.asarray(facets)],
                                                     facecolors=COLORS[key], edgecolors="face",
                                                     linewidths=0.15))
        panel.axvline(0, color="#536e85", ls=(0, (3, 4)), lw=0.8, zorder=3)
        panel.set_aspect("equal")
        panel.set_xlabel("X (mm)")
        panel.set_ylabel("Z (mm)")
    ax.autoscale_view()
    ax.set_title("Cụm lắp · mặt cắt X–Z", loc="left", fontsize=12, weight="bold")
    tube_wall = (p["TubeOd"] + p["TubeFitId"])/4
    label_box = {"facecolor": "white", "edgecolor": "none", "pad": 2}
    ax.annotate("PVC từ đầu nghe", xy=(tube_wall, p["BarbBottom"]-p["TubeShownLength"]+0.3),
                xytext=(p["TubeOd"]*1.5, p["BarbBottom"]-p["TubeShownLength"]+0.9),
                arrowprops={"arrowstyle": "->", "color": "#1d3040"}, fontsize=9, bbox=label_box)
    detail.set_xlim(-p["PocketDia"]*0.96, p["PocketDia"]*1.31)
    detail.set_ylim(-p["BaseT"]*0.8, p["BoardTop"]+p["ChipH"]+1.05)
    detail.set_title("Chi tiết  ·  hốc, gioăng và lỗ PCB", loc="left", fontsize=12, weight="bold")
    detail.annotate(f"Ø {p['BoreDia']:g} mm", xy=(p["BoreDia"]/2, -p["BaseT"]*0.55),
                    xytext=(p["PocketDia"]*0.48, -p["BaseT"]*0.56),
                    arrowprops={"arrowstyle": "->", "color": "white"},
                    fontsize=9, ha="left", bbox=label_box)
    detail.annotate(f"PCB Ø {p['PCBPort']:g} mm", xy=(0, p["BoardGap"]+p["PCBT"]/2),
                    xytext=(-p["PocketDia"]*0.76, p["BoardTop"]+p["ChipH"]+0.34),
                    arrowprops={"arrowstyle": "->", "color": "#253847"}, fontsize=9)
    handles = [Patch(facecolor=COLORS[k], label=DISPLAY_NAMES[k])
               for k in ("Body", "Gasket", "Board", "PortChip", "Tube")]
    handles.insert(1, Patch(facecolor=COLORS["ClampLeft"], label="Kẹp mép PCB"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.034), ncol=3,
               frameon=False, fontsize=9)
    fig.savefig(run/"cross_section.png", dpi=220)
    plt.close(fig)

    rows = [
        ("wall_min", "CAD", geometry["min_checked_wall_mm"], "mm", f">= {p['MinWall']:g}", "PASS"),
        ("path_connected", "CAD", geometry["connected_probe_solids"], "solid", "1", "PASS"),
        ("gasket_compression", "CAD", geometry["gasket_compression_pct"], "%", "0 < x < 100", "PROVISIONAL"),
        ("front_air", "CAD", geometry["front_volume_mm3"], "mm3", "", "PROVISIONAL"),
        ("adapter_air", "CAD", geometry["adapter_air_mm3"], "mm3", "", "PROVISIONAL"),
        ("helmholtz", "screening", models["helmholtz_hz"], "Hz", "", "PROVISIONAL"),
    ]
    rows.extend(("quarter_wave", f"L{case['length_free_mm']:g}", case["quarter_wave_hz"],
                 "Hz", "", "PROVISIONAL") for case in models["cases"])
    with (run/"metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("metric", "case", "value", "unit", "limit", "status", "source_file"))
        writer.writerows((*row, "results.json") for row in rows)

    metadata = json.loads((run/"build_metadata.json").read_text(encoding="utf-8"))
    if file_record(SOURCE)["sha256"] != metadata["source"]["sha256"]:
        raise ValueError("Build and render must use the same source revision")
    write_json(run/"manifest.json", {
        "run_id": run.name, "test_id": "ADAPTERV1", "evidence_level": "TOOL_CHECK / DERIVED",
        "started_utc": metadata["started_utc"],
        "command": {"cad": metadata["command"], "render": [sys.executable, *sys.argv]},
        "tool": {"FreeCAD": result["freecad_version"], "Python CAD": metadata["python"],
                 "Python render": platform.python_version(), "Matplotlib": matplotlib.__version__},
        "source": metadata["source"], "inputs": metadata["inputs"],
        "parameters": p, "units": {"dimensions": "mm", "SoundSpeed": "mm/s"},
        "assumptions": {"fit": "PROVISIONAL", "overrides": metadata["parameter_overrides"],
                        "acoustics": "Rigid nominal geometry, no losses, distributed coupling omitted"},
        "outputs": [file_record(path) for path in sorted(run.iterdir()) if path.name != "manifest.json"],
        "outcome": {"CAD": "PASS", "fit": "PROVISIONAL", "bench": "BLOCKED"},
        "limitations": ["No tube/HS1271V sample measurements", "No print or phantom validation"],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run", type=Path, help="Thư mục run mới cho bước FreeCAD headless")
    modes.add_argument("--render", type=Path, help="Run có hình học FreeCAD để render bằng Matplotlib")
    parser.add_argument("--reference-root", type=Path,
                        default=Path("E:/PROJECTS/ong_nghe_dien_tu/references"))
    parser.add_argument("--set", dest="overrides", action="append", default=[], help="Alias=giá trị có đơn vị")
    args = parser.parse_args()
    if args.render:
        render(args.render.resolve())
    else:
        writable = {key for key, _, _ in INPUTS[8:]}
        overrides = {}
        for item in args.overrides:
            key, sep, value = item.partition("=")
            if not sep or key not in writable or not value:
                parser.error(f"Sai alias hoặc giá trị: {item}")
            overrides[key] = value
        run_build(args.run.resolve(), args.reference_root.resolve(), overrides)


if __name__ == "__main__":
    main()
