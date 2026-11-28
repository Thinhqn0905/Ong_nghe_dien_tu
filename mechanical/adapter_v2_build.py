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
    "datasheets/ICS-40730_DS-000139_Rev1.1.pdf",
    "datasheets/JST_XH_eXH.pdf",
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
    ("TieX", "5 mm", "PROVISIONAL", "V2 · tâm hai lỗ dây rút ±X, chừa chỗ bó 8 sợi"),
    ("TieY", "16 mm", "PROVISIONAL", "V2 · đường dây ra phía +Y"),
    ("TieHole", "3 mm", "PROVISIONAL", "V2 · đo dây rút thật"),
    ("TabW", "15 mm", "PROVISIONAL", "V2 · tai giữ dây chung, chừa mép quanh lỗ"),
    ("TabReach", "9 mm", "PROVISIONAL", "V2 · chiều dài tai ngoài thân"),
    ("ClampT", "3.2 mm", "PROVISIONAL", "V2 · cao kẹp ngoài vùng khoét"),
    ("WindowW", "10.6 mm", "PROVISIONAL", "V2 · cửa mở phía trên giữa hai mép kẹp"),
    ("WindowL", "16.8 mm", "PROVISIONAL", "V2 · cửa mở theo Y"),
    ("ConnectorW", "7 mm", "PROVISIONAL", "ICD 11 · bề rộng khe cho bó dây"),
    ("ConnectorSill", "1.2 mm", "PROVISIONAL", "V2 · cầu vật liệu dưới khe dây hai đầu"),
    ("XHPWidth", "22.3 mm", "PROVISIONAL", "JST XH tr. 4 · XHP-8, B danh nghĩa"),
    ("XHPDepth", "5.7 mm", "PROVISIONAL", "JST XH tr. 4 · kích thước ngang thân"),
    ("XHPLength", "=7.5 mm + 0.25 mm", "PROVISIONAL", "JST XH tr. 4 · bao dọc ghép gồm phần nhô 0,25"),
    ("XHPKeyDepth", "0.55 mm", "PROVISIONAL", "Gờ ma sát minh họa theo JST XH tr. 4, chờ đo"),
    ("XHPKeyReach", "0.8 mm", "PROVISIONAL", "Bề dày gờ minh họa, chờ đo"),
    ("XHHeaderWidth", "22.4 mm", "PROVISIONAL", "JST XH tr. 5 · B8B-XH-A, B danh nghĩa"),
    ("XHHeaderDepth", "5.75 mm", "PROVISIONAL", "JST XH tr. 5 · chiều ngang header"),
    ("XHHeaderHeight", "7 mm", "PROVISIONAL", "JST XH tr. 5 · chiều cao thân header top entry"),
    ("XHMatedHeight", "9.8 mm", "PROVISIONAL", "JST XH tr. 1–2 · chiều cao lắp danh nghĩa trên main"),
    ("XHPitch", "2.5 mm", "PROVISIONAL", "JST XH tr. 4–5 · bước danh nghĩa, A = 7 × bước"),
    ("MainY", "41 mm", "PROVISIONAL", "Mặt lắp main tham chiếu; pháp tuyến cắm/rút dọc Y"),
    ("UnplugTravel", "8 mm", "PROVISIONAL", "Hành trình khảo sát, chờ đo phích thật và vùng thao tác"),
    ("DigitalCableStart", "5.5 mm", "PROVISIONAL", "Mốc đầu bao dây trên HS1271V, chờ đo pad/chân"),
    ("AnalogCableStart", "6.5 mm", "PROVISIONAL", "Mốc đầu bao dây trên carrier, chờ kỹ sư xác nhận"),
    ("WireOD", "1.5 mm", "PROVISIONAL", "Giả định đường kính dây đơn; kiểm tr. 3 JST và mẫu"),
    ("DigitalBundleW", "=3*WireOD", "PROVISIONAL", "Bao gom 6 sợi, bố trí 3 × 2"),
    ("AnalogBundleW", "=4*WireOD", "PROVISIONAL", "Bao gom 8 sợi, bố trí 4 × 2"),
    ("BundleH", "=2*WireOD", "PROVISIONAL", "Cao 2 lớp, đo lại nếu có bọc/co nhiệt"),
    ("CableLift", "0.4 mm", "PROVISIONAL", "Khe hở đáy bao dây trên PCB danh nghĩa"),
    ("TieFlatHalf", "1 mm", "PROVISIONAL", "Nửa chiều dài đoạn dây tỳ tai ở vị trí dây rút"),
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

    def cable_profile(name, width, y, z):
        obj = primitive("Plane", name, dict(Length=width, Width="BundleH"), (f"-({width})/2", y, z))
        placement = obj.Placement
        placement.Rotation = app.Rotation(app.Vector(1, 0, 0), 90)
        obj.Placement = placement
        return obj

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

    # Main tham chiếu dựng đứng; chiều rút phích hướng -Y.
    housing_rear = "MainY-XHMatedHeight"
    housing_bottom = "(BundleH-XHPDepth)/2"
    housing = box("XHPEnvelope", "XHPWidth", "XHPLength", "XHPDepth",
                  "-XHPWidth/2", housing_rear, housing_bottom)
    header = box("XHHeader", "XHHeaderWidth", "XHHeaderHeight", "XHHeaderDepth",
                 "-XHHeaderWidth/2", "MainY-XHHeaderHeight", "(BundleH-XHHeaderDepth)/2")
    exposed = cut("XHPVisible", housing, header,
                  box("XHPKeyRelief", "XHPWidth", "XHPLength-XHPKeyReach", "XHPKeyDepth",
                      "-XHPWidth/2", housing_rear+"+XHPKeyReach",
                      "(BundleH+XHPDepth)/2-XHPKeyDepth"))
    connector = doc.addObject("App::DocumentObjectGroup", "JCart")
    connector.Label = "J_CART ngoài gá · bao tham chiếu PROVISIONAL"
    connector.Group = [header, exposed, housing]
    housing.Label = "XHP-8 · bao đầy đủ dùng để kiểm va chạm"
    exposed.Label = "XHP-8 · phần lộ và gờ minh họa"
    header.Label = "B8B-XH-A · bao thân trên main"

    visible = [floor, gasket, pvc, header, exposed, connector]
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
        width = prefix+"BundleW"
        fan_width = "7*XHPitch+WireOD"
        stations = (
            (width, prefix+"CableStart", top+"+CableLift"),
            (width, "DeckL/2", top+"+CableLift"),
            (width, "TieY-TieFlatHalf", 0),
            (width, "TieY+TieFlatHalf", 0),
            (fan_width, housing_rear, 0),
        )
        cable = doc.addObject("Part::Loft", prefix+"Cable")
        cable.Sections = [cable_profile(prefix+f"CableSection{i}", *station)
                          for i, station in enumerate(stations, 1)]
        cable.Solid, cable.Ruled = True, True
        cable.Label = "Bao bó dây +Y · PROVISIONAL"
        group = doc.addObject("App::DocumentObjectGroup", prefix+"Cartridge")
        group.Label = name + " · lắp luân phiên"
        group.Group = [mount, pcb, chip, cable]
        visible.extend((mount, pcb, chip, cable))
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
            obj.Visibility = obj.Name in ("DigitalCartridge", "JCart")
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

    base, gasket, pvc, housing, header, exposed = (
        shape(name) for name in (PARTS[0], "Gasket", "PVC", "XHPEnvelope", "XHHeader", "XHPVisible")
    )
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
    require(0 < p["PortEntry"] < min(p["DigitalChipZ"], p["AnalogChipZ"]),
            "Đầu dò cổng phải kết thúc bên trong bao mic")
    require(base.common(pvc).Volume < 1e-6 and base.common(gasket).Volume < 1e-6, "Vật thể tham chiếu xuyên base")
    tolerance = 1e-6
    tab_end = p["DeckL"]/2+p["TabReach"]
    require(p["DeckL"]/2 < p["TieY"]-p["TieFlatHalf"] < p["TieY"]+p["TieFlatHalf"] < tab_end,
            "Đoạn giữ dây phải nằm trên tai")
    require(p["TieX"]+p["TieHole"]/2 < p["TabW"]/2 and
            p["DeckL"]/2+p["TieHole"]/2 < p["TieY"] < tab_end-p["TieHole"]/2,
            "Lỗ dây rút thủng mép tai")
    require(0 < p["ConnectorSill"] < p["ClampT"], "Khe dây mất tiết diện mở")
    require(p["UnplugTravel"] > 0, "Hành trình rút phải dương")
    require(housing.BoundBox.YMin > tab_end and header.BoundBox.YMin > tab_end,
            "Đầu nối phải nằm ngoài tai và gá âm")
    require(math.isclose(header.BoundBox.YMax-housing.BoundBox.YMin, p["XHMatedHeight"], abs_tol=tolerance),
            "Bao ghép sai chiều cao theo JST")
    require(housing.BoundBox.YMin < header.BoundBox.YMin < housing.BoundBox.YMax < header.BoundBox.YMax,
            "Hai bao đầu nối sai vị trí ghép")
    require(7*p["XHPitch"]+p["WireOD"] <= p["XHPWidth"], "Tán dây rộng hơn housing")
    withdrawal = part.makeBox(p["XHPWidth"], p["XHPLength"]+p["UnplugTravel"], p["XHPDepth"],
                              app.Vector(housing.BoundBox.XMin, housing.BoundBox.YMin-p["UnplugTravel"],
                                         housing.BoundBox.ZMin))
    require(housing.BoundBox.YMax-p["UnplugTravel"] <= header.BoundBox.YMin,
            "Hành trình rút chưa tách hết hai bao JST")

    corners = ((-100, -100), (100, -100), (100, 100), (-100, 100), (-100, -100))
    planes = {
        "section": part.Face(part.makePolygon([app.Vector(x, 0, z) for x, z in corners])),
        "route": part.Face(part.makePolygon([app.Vector(0, y, z) for y, z in corners])),
    }
    figures = {}
    results = {}
    for key, (mount_name, _) in BRANCHES.items():
        prefix = "Analog" if key == "ics40730" else "Digital"
        names = (PARTS[0], "Gasket", "PVC", mount_name, prefix+"PCB", prefix+"Chip", prefix+"Cable")
        model = dict(zip(("base", "gasket", "pvc", "clamp", "pcb", "chip", "cable"), map(shape, names)))
        overlaps = {}
        for index, (first_name, first) in enumerate(model.items()):
            others = list(model.items())[index+1:]+[("housing", housing), ("header", header)]
            for second_name, second in others:
                overlap = first.common(second).Volume
                overlaps[f"{first_name}/{second_name}"] = round(overlap, 8)
                require(overlap < tolerance, f"Chi tiết xuyên nhau: {key}, {first_name}/{second_name} = {overlap:.6f} mm³")
        solids = [*model.values(), housing, header]
        # Kiểm tiếp xúc qua dịch chuyển nhỏ hai phía mặt danh nghĩa.
        contact_areas = []
        for stationary, sign in ((base, -1), (model["clamp"], 1)):
            moved = model["pcb"].copy()
            moved.translate(app.Vector(0, 0, sign*0.001))
            contact_areas.append(stationary.common(moved).Volume / 0.001)
        require(min(contact_areas) > 1, f"Mép PCB thiếu mặt đỡ hoặc mặt kẹp: {key}")
        top = p["BoardGap"] + p["AnalogBoardT" if key == "ics40730" else "BoardT"]
        spans = (
            (min(p["TubeNominalID"], p["Bore"]), barb_bottom-p["PVCExtension"], barb_bottom),
            (p["Bore"], barb_bottom, -p["SeatDepth"]),
            (p["GasketID"], -p["SeatDepth"], p["BoardGap"]),
            (p[prefix+"Hole"], p["BoardGap"], top),
            (p[prefix+"Port"], top, top+p["PortEntry"]/2),
        )
        pieces = [part.makeCylinder(d/2-0.01, high-low, app.Vector(0, 0, low)) for d, low, high in spans]
        probe = pieces[0].multiFuse(pieces[1:]).removeSplitter()
        require(probe.isValid() and len(probe.Solids) == 1, f"Đầu dò âm bị đứt: {key}")
        acoustic_overlap = max(s.common(probe).Volume for s in solids)
        require(acoustic_overlap < tolerance, f"Chuỗi cổng âm bị nghẽn: {key}")
        for solid, low, high in ((base, -p["SeatDepth"]-0.05, -p["SeatDepth"]),
                                 (model["pcb"], p["BoardGap"], p["BoardGap"]+0.05)):
            ring = part.makeCylinder(p["GasketOD"]/2, high-low, app.Vector(0, 0, low))
            hole = part.makeCylinder(p["GasketID"]/2, high-low, app.Vector(0, 0, low))
            require(ring.cut(hole).cut(solid).Volume < tolerance, f"Mất mặt tỳ gioăng 360°: {key}")
        for x, y in ((-p["BoltX"], 0), (p["BoltX"], p["BoltKeyY"])):
            fastener = part.makeCylinder(1.5, p["DeckT"]+p["ClampT"], app.Vector(x, y, -p["DeckT"]))
            require(all(s.common(fastener).Volume < tolerance for s in solids), f"Lỗ vít cản vít M3: {key}")
        cable = model["cable"]
        side_gap = (p["ConnectorW"]-p[prefix+"BundleW"])/2
        require(side_gap > 0, f"Bó dây rộng hơn hoặc bằng khe: {key}")
        require(p["ConnectorSill"] < top+p["CableLift"] < p["ClampT"],
                f"Bó dây nằm ngoài chiều cao làm việc của khe: {key}")
        tie_gap = p["TieX"]-p["TieHole"]/2-p[prefix+"BundleW"]/2
        require(tie_gap > 0, f"Bó dây lấn vùng luồn dây rút: {key}")
        for x in (-p["TieX"], p["TieX"]):
            tie_probe = part.makeCylinder(p["TieHole"]/2-0.01, p["DeckT"]+p["BundleH"],
                                          app.Vector(x, p["TieY"], -p["DeckT"]))
            require(all(s.common(tie_probe).Volume < tolerance for s in solids), f"Lỗ dây rút bị chặn: {key}")
        bearing = cable.copy()
        bearing.translate(app.Vector(0, 0, -0.001))
        tie_contact = bearing.common(base).Volume/0.001
        require(tie_contact+0.01 >= 2*p["TieFlatHalf"]*p[prefix+"BundleW"], f"Bó dây thiếu mặt tỳ trên tai: {key}")
        withdrawal_clearance = min(withdrawal.distToShape(s)[0] for name, s in model.items() if name != "cable")
        require(withdrawal_clearance > 0, f"Hành trình rút phích chạm gá: {key}")
        results[key] = {
            "max_overlap_mm3": max(overlaps.values()),
            "pair_overlap_mm3": overlaps,
            "board_support_mm2": round(contact_areas[0], 4),
            "board_clamp_mm2": round(contact_areas[1], 4),
            "mount_volume_mm3": round(model["clamp"].Volume, 6),
            "acoustic_probe_solids": len(probe.Solids),
            "acoustic_probe_overlap_mm3": round(acoustic_overlap, 8),
            "slot_side_gap_mm": round(side_gap, 4),
            "cable_sill_gap_mm": round(top+p["CableLift"]-p["ConnectorSill"], 4),
            "tie_hole_gap_mm": round(tie_gap, 4),
            "tie_contact_mm2": round(tie_contact, 4),
            "housing_distance_to_deck_edge_y_mm": round(housing.BoundBox.YMin-p["DeckL"]/2, 4),
            "unplug_clearance_to_adapter_mm": round(withdrawal_clearance, 4),
        }
        figures[key] = {}
        model.update(housing=exposed, header=header)
        for feature, solid in model.items():
            vertices, faces = solid.tessellate(0.045)
            data = {"mesh": [[list(v) for v in vertices], faces]}
            for view, plane in planes.items():
                section_vertices, section_faces = solid.common(plane).tessellate(0.035)
                data[view] = [[[v.x if view == "section" else v.y, v.z] for v in section_vertices], section_faces]
            figures[key][feature] = data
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
              ROOT/"decisions/DECISIONS.md", ROOT/"hardware/handoff/08_pin_map_icd.md",
              ROOT/"hardware/handoff/11_connector_mechanical.md", *(REFERENCE_ROOT/path for path in REFERENCES)]
    manifest = {
        "run_id": run.name, "test_id": "W2-CAD", "evidence_level": "DESIGN_ASSUMPTION",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "command": [sys.executable, *sys.argv], "tool": {"FreeCAD": ".".join(app.Version()[:3]), "Python": sys.version},
        "baseline": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "inputs": [record(path) for path in inputs], "overrides": overrides,
        "parameters_unit": "mm, trừ tỷ lệ nén %", "assumptions": "Kích thước giao diện là PROVISIONAL.",
        "limitations": "Kiểm CAD danh nghĩa. G0, dung sai, độ uốn, lực giữ và đo bench/phantom chờ mẫu.",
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
    from matplotlib import patheffects
    import numpy as np

    colors = {"base": "#418899", "gasket": "#eb9634", "pvc": "#a3aebd",
              "clamp": "#3d516a", "pcb": "#6aab59", "chip": "#233d32",
              "cable": "#9057be", "housing": "#d37f36", "header": "#bfab87"}
    labels = {"base": "Thân và tai giữ dây", "gasket": "Gioăng", "pvc": "PVC",
              "clamp": "Kẹp tháo lắp", "pcb": "Bao PCB có lỗ âm", "chip": "Bao mic bottom-port",
              "cable": "Bao bó dây", "housing": "XHP-8 (phần lộ)", "header": "Bao B8B-XH-A"}
    offsets = {"base": 0, "gasket": 9, "pvc": -15, "clamp": 35, "pcb": 18, "chip": 18,
               "cable": 18, "housing": 18, "header": 18}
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
        fig.text(0.5, 0.125, "Dây ra +Y qua tai giữ dây. J_CART nằm trên main ngoài gá.", ha="center", fontsize=10)
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.023), ncols=3, frameon=False)
        fig.subplots_adjust(top=0.89, bottom=0.15)
        fig.savefig(run/f"adapter_v2_{key}_exploded.png", dpi=170)
        plt.close(fig)

        fig = plt.figure(figsize=(12, 9.6), facecolor="#f5f8fa")
        grid = fig.add_gridspec(2, 2, height_ratios=(1.25, 1))
        ax = fig.add_subplot(grid[0, 0])
        detail = fig.add_subplot(grid[0, 1])
        route = fig.add_subplot(grid[1, :])
        fig.suptitle(title, weight="bold", fontsize=20)
        for panel, view in ((ax, "section"), (detail, "section"), (route, "route")):
            for name, data in figures[key].items():
                vertices, faces = data[view]
                if faces:
                    panel.add_collection(PolyCollection(np.asarray(vertices)[np.asarray(faces)],
                                                        facecolor=colors[name], edgecolor="face", linewidths=0.25))
            panel.axvline(0, color="#758694", ls="--", lw=0.8)
            panel.set_aspect("equal")
            panel.set(xlabel="X (mm)" if view == "section" else "Y (mm)", ylabel="Z (mm)")
        ax.autoscale()
        ax.set_title("Mặt cắt X–Z qua Y = 0 · PROVISIONAL")
        prefix = "Analog" if key == "ics40730" else "Digital"
        board_t = parameters["AnalogBoardT" if key == "ics40730" else "BoardT"]
        gap = parameters["BoardGap"]
        top = gap + board_t
        detail.set(xlim=(-4.2, 4.2), ylim=(-1.6, top+parameters[prefix+"ChipZ"]+0.85))
        detail.set_title("Chi tiết đường âm · PROVISIONAL")
        gasket_mid = (parameters["GasketID"]+parameters["GasketOD"])/4
        callouts = [
            ("Cổng âm mic", (0, top+parameters["PortEntry"]/2), (4, top+0.85)),
            ("Lỗ PCB", (0, gap+board_t/2), (4, gap+board_t/2)),
            ("Gioăng nén", (gasket_mid, gap/2), (4, -0.85)),
        ]
        for label, target, position in callouts:
            note = detail.annotate(label, xy=target, xytext=position, ha="right", va="center", fontsize=9,
                                   bbox={"facecolor": "white", "edgecolor": "#80939c", "pad": 2},
                                   arrowprops={"arrowstyle": "->", "color": "#172b36"})
            note.arrow_patch.set_path_effects([patheffects.withStroke(linewidth=2.6, foreground="white")])
        route.set_title("Mặt cắt Y–Z qua X = 0 · Tuyến dây và J_CART")
        rear = parameters["MainY"]-parameters["XHMatedHeight"]
        edge = parameters["DeckL"]/2
        slot = parameters["ConnectorW"]
        route.set(xlim=(-edge-1, parameters["MainY"]+2), ylim=(-parameters["DeckT"]-1, top+11))
        route.annotate(f"Khe mở {slot:g} mm theo X", xy=(edge-0.5, top+parameters["CableLift"]),
                       xytext=(edge-10, top+7), arrowprops={"arrowstyle": "->"}, fontsize=9)
        route.annotate("Dây rút tại tai", xy=(parameters["TieY"], parameters["BundleH"]),
                       xytext=(parameters["TieY"]-2, top+9.5), arrowprops={"arrowstyle": "->"}, fontsize=9)
        route.annotate("Gờ XHP-8 minh họa", xy=(rear+parameters["XHPKeyReach"]/2,
                       (parameters["BundleH"]+parameters["XHPDepth"])/2),
                       xytext=(rear-5, top+6), arrowprops={"arrowstyle": "->"}, fontsize=9)
        route.axvline(parameters["MainY"], color="#758694", ls="--", lw=0.8)
        route.annotate("Mặt lắp main", xy=(parameters["MainY"], 4), xytext=(parameters["MainY"]-4.5, top+9.5),
                       arrowprops={"arrowstyle": "->"}, fontsize=9)
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.02), ncols=3, frameon=False)
        fig.subplots_adjust(left=0.075, right=0.97, top=0.89, bottom=0.15, wspace=0.24, hspace=0.45)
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
