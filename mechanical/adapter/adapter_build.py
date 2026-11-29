"""Dựng CAD preview FT-801 V3 từ parameters.csv."""

import argparse
import csv
from datetime import datetime, timezone
import itertools
import math
from pathlib import Path
import subprocess
import sys

SOURCE = Path(__file__).resolve()
ROOT = SOURCE.parents[2]
BASELINE = SOURCE.with_name("cad_common.py")
sys.path.insert(0, str(SOURCE.parent))
from cad_common import record, require, write_json
from preview_checks import verify_assemblies, verify_exports, verify_sweep, verify_tolerance_limits, write_matrix
from preview_drawings import render

TABLE = SOURCE.with_name("parameters.csv")
import os
# Datasheet tham chiếu chỉ để ghi hash vào manifest; máy khác đặt STETHO_DATASHEETS hoặc bỏ qua.
REFERENCES = Path(os.environ.get("STETHO_DATASHEETS", "E:/PROJECTS/ong_nghe_dien_tu/references/datasheets"))
INPUTS = (
    SOURCE, TABLE, BASELINE, SOURCE.with_name("preview_checks.py"),
    SOURCE.with_name("preview_drawings.py"), ROOT / "docs/design/MASTER_PROMPT_MECH_V3.md",
    ROOT / "decisions/DECISIONS.md",
    ROOT / "docs/design/electrical/dual_icd.md",
    *(REFERENCES / name for name in (
        "FT-801_Matsuyoshi_att_00115788.pdf", "INMP441.pdf",
        "ICS-40730_DS-000139_Rev1.1.pdf", "JST_XH_eXH.pdf")),
)
PREVIEW = "PROVISIONAL_PREVIEW"


def load_parameters(overrides):
    with TABLE.open(encoding="utf-8", newline="") as stream:
        rows = {row["name"]: row for row in csv.DictReader(stream)}
    values = {key: float(row["value"]) for key, row in rows.items() if row["value"] != "NA"}
    for item in overrides:
        key, separator, raw = item.partition("=")
        require(separator and key in values and rows[key]["type"] == "PROVISIONAL",
                f"Chỉ nhận --set tên=giá_trị cho tham số PROVISIONAL: {item}")
        value = float(raw)
        require(math.isfinite(value), f"{key}: giá trị hữu hạn")
        values[key] = value
    for key, value in values.items():
        row = rows[key]
        require(float(row["min"]) <= value <= float(row["max"]), f"{key} ngoài biên CSV")
    return rows, values


def check(p):
    def compression(height):
        return 100 * (1 - height / p["GasketFree"])

    wall = (min(p["BarbTip"], p["BarbRoot"]) - p["Bore"]) / 2
    require(wall >= 2 * p["LineWidth"], "Thành barb dưới hai đường đùn")
    require(p["BarbPeak"] > max(p["BarbTip"], p["BarbRoot"]), "Mất đỉnh barb")
    for height in (p["BoardGap"] + p["SeatDepth"], p["FaceSealDepth"]):
        require(p["CompressionMin"] <= compression(height) <= p["CompressionMax"],
                "Nén gioăng ngoài biên coupon")
    require(p["GasketOD"] < p["SeatDia"], "Gioăng không lọt hốc")
    gland_edge = p["FaceSealID"]/2-p["FaceSealClear"]
    active_edge = max(p["SingleBore"], p["B2Width"], p["B2Inlet"],
                      p["BranchBore_D"], p["BranchBore_A"])/2
    require(gland_edge-active_edge >= 2*p["LineWidth"], "Thành cạnh rãnh kín A/B2 quá mỏng")
    require(gland_edge-p["PlenumW"]/2 >= p["LineWidth"], "Thành cạnh rãnh kín B1 quá mỏng")
    require(p["FaceSealDepth"] + p["PilotDepth"] < p["TopT"], "Lỗ pilot xuyên đáy kín")
    require(p["ClampY"] - p["PilotDia"]/2 - max(p["PlenumW"], p["B2Width"])/2
            >= 2*p["LineWidth"], "Thành pilot tới rãnh âm quá mỏng")
    require(p["TopT"] - max(p["PlenumH"], p["B2Depth"]) - p["SeatDepth"]
            >= 2*p["LineWidth"], "Mất thành theo Z ngoài lỗ đứng B")
    require(p["TopT"] - p["PilotDepth"] >= 2*p["LineWidth"], "Đáy lỗ pilot quá mỏng")
    require(p["PlenumW"] >= max(p["BranchBore_D"], p["BranchBore_A"]),
            "Rãnh hẹp hơn cửa nhánh")
    require(p["PortSpacing"] > 2 * p["ClampX"] + p["ClampFootW"], "Hai kẹp chạm nhau")
    require(p["PortSpacing"]/2 + p["ClampX"] + p["ClampFootW"]/2 < p["DeckW"]/2,
            "Kẹp vượt thân top")
    require(min(p["ClampL"]/2 - p["ClampY"] - p["ClampHole"]/2,
                (p["ClampFootW"]-p["ClampHole"])/2) >= 2*p["LineWidth"],
            "Thành lỗ vít của kẹp quá mỏng")
    require(min(p["DeckL"]/2 - p["InterfaceY"], p["DeckW"]/2 - p["InterfaceX"])
            > p["InterfaceWasherOD"]/2, "Vòng đệm vượt mép đế")
    require(p["InterfaceY"] - p["InterfaceWasherOD"]/2 > p["ClampL"]/2,
            "Vòng đệm vít ghép cấn kẹp")
    require(p["InterfaceY"] - p["InterfaceHole"]/2 > p["FaceSealOD"]/2 + p["FaceSealClear"],
            "Vít ghép chạm rãnh gioăng")
    require(p["InterfaceHole"] > p["InterfaceScrew"]
            and min(p["SingleBore"], p["PlenumW"], p["B2Inlet"]) >= p["Bore"] + 2*p["AlignMargin"],
            "Không đủ biên lệch inlet/top")
    pad_outer = p["SupportX"] + p["SupportW"]/2
    require(math.hypot(pad_outer, p["SupportL"]/2) < p["CarrierD"]/2
            and pad_outer < p["CarrierX_A"]/2, "Cữ lọt ra ngoài PCB")
    for key, bore, width in (("D", p["CarrierD"], p["WireD"]), ("A", p["CarrierX_A"], p["WireA"])):
        require(p["ClampX"] - p["ClampFootW"]/2 >= bore/2+p["AlignMargin"], "Tai cấn vào PCB")
        require(p["TieX"] - p["TieHole"]/2 > width/2, "Lỗ dây rút cấn bó dây")
        drift = (p["SeatDia"]-p["GasketOD"])/2
        require((p["GasketID"]-p[f"CarrierHole_{key}"])/2 > p["AlignMargin"] + drift,
                "Gioăng che lỗ PCB ở biên lệch")
        require((min(p[f"BranchBore_{key}"], p["SingleBore"])-p[f"CarrierHole_{key}"])/2
                >= p["AlignMargin"]-1e-10, "Bore che lỗ PCB ở biên lệch")
        require(p[f"CarrierHole_{key}"] >= p[f"MicPort_{key}"] + 2 * p["AlignMargin"],
                "Lỗ PCB che port package ở biên lệch")
    return {"barb_wall_mm": wall,
            "face_land_A_B2_mm": gland_edge-active_edge,
            "face_land_B1_mm": gland_edge-p["PlenumW"]/2,
            "mic_compression_pct": compression(p["BoardGap"] + p["SeatDepth"]),
            "interface_compression_pct": compression(p["FaceSealDepth"])}


def model(app, part, p):
    vector = app.Vector

    def cylinder(d, h, x=0, y=0, z=0, axis=None):
        return part.makeCylinder(d/2, h, vector(x, y, z), axis or vector(0, 0, 1))

    def box(w, l, h, x, y, z):
        return part.makeBox(w, l, h, vector(x-w/2, y-l/2, z))

    def fuse(first, *rest):
        return first.multiFuse(list(rest)).removeSplitter()

    def capsule(d, h, z):
        return fuse(box(p["PortSpacing"], d, h, 0, 0, z),
                    *(cylinder(d, h, x, z=z) for x in centers.values()))

    def ring(od, inner, height, z, x=0):
        return cylinder(od, height, x, z=z).cut(cylinder(inner, height, x, z=z))

    def cut_holes(stock, holes):
        return stock.cut(tuple(holes)).removeSplitter()

    def moved(shape, x=0, z=0):
        result = shape.copy()
        result.translate(vector(x, 0, z))
        return result

    centers = {"D": -p["PortSpacing"]/2, "A": p["PortSpacing"]/2}
    top = p["TopT"]
    base = p["BaseT"]
    ramp = p["BarbRamp"]
    heel = p["BarbHeel"]
    tip = -base - ramp - heel
    board_z = top + p["BoardGap"]
    seat_z = top - p["SeatDepth"]
    seal_h = board_z - seat_z
    deck_w, deck_l = p["DeckW"], p["DeckL"]
    bolts = [(-p["InterfaceX"], -p["InterfaceY"]), (p["InterfaceX"], -p["InterfaceY"]),
             (-p["InterfaceX"], p["InterfaceY"])]
    ramp_shape = part.makeCone(p["BarbTip"]/2, p["BarbPeak"]/2, ramp, vector(0, 0, tip))
    heel_shape = part.makeCone(p["BarbPeak"]/2, p["BarbRoot"]/2, heel, vector(0, 0, -base-heel))
    stock = fuse(box(deck_w, deck_l, base, 0, 0, -base), ramp_shape, heel_shape)
    air_inlet = cylinder(p["Bore"], -tip, z=tip)
    parts = {"common_inlet": cut_holes(stock, [
        air_inlet, *(cylinder(p["InterfaceHole"], base, x, y, -base) for x, y in bolts)])}

    plenum = capsule(p["PlenumW"], p["PlenumH"], 0)
    face_height = p["FaceSealDepth"]
    face_seal = capsule(p["FaceSealOD"], face_height, 0).cut(capsule(p["FaceSealID"], face_height, 0))
    groove = capsule(p["FaceSealOD"] + 2*p["FaceSealClear"], face_height, 0).cut(
        capsule(p["FaceSealID"] - 2*p["FaceSealClear"], face_height, 0))
    parts["seal_template"] = ring(p["GasketOD"], p["GasketID"], p["GasketFree"], 0)
    parts["face_seal_template"] = capsule(p["FaceSealOD"], p["GasketFree"], 0).cut(
        capsule(p["FaceSealID"], p["GasketFree"], 0))
    single_seal = ring(p["FaceSealOD"], p["FaceSealID"], face_height, 0)
    single_groove = ring(p["FaceSealOD"] + 2*p["FaceSealClear"],
                         p["FaceSealID"] - 2*p["FaceSealClear"], face_height, 0)
    parts["single_face_seal_template"] = ring(p["FaceSealOD"], p["FaceSealID"], p["GasketFree"], 0)

    b2_depth = p["B2Depth"]
    channel_b2 = fuse(
        box(p["PortSpacing"], p["B2Width"], b2_depth, 0, 0, 0),
        cylinder(p["B2Inlet"], b2_depth),
        *(cylinder(p[f"BranchBore_{key}"], b2_depth, x) for key, x in centers.items()))

    def clamp_axes(x):
        return [(x - p["ClampX"], -p["ClampY"]), (x + p["ClampX"], p["ClampY"])]

    def branch(bore, low, x):
        return cylinder(bore, seat_z-low, x, z=low)

    def manifold(ports, lower_air, lower_depth):
        stock = box(deck_w, deck_l, top, 0, 0, 0)
        tools = [groove if lower_air is not None else single_groove,
                 *(cylinder(p["InterfaceHole"], top, x, y) for x, y in bolts)]
        if lower_air is not None:
            tools.append(lower_air)
        additions = []
        for key, x in ports.items():
            bore = p[f"BranchBore_{key}"] if lower_air is not None else p["SingleBore"]
            tools.extend((branch(bore, lower_depth, x),
                          cylinder(p["SeatDia"], p["SeatDepth"], x, z=seat_z)))
            for px, py in clamp_axes(x):
                tools.append(cylinder(p["PilotDia"], p["PilotDepth"], px, py, top-p["PilotDepth"]))
            for sign in (-1, 1):
                additions.append(box(p["SupportW"], p["SupportL"], p["BoardGap"],
                                     x+sign*p["SupportX"], 0, top))
            directions = (1, -1) if lower_air is None else ((1,) if key == "D" else (-1,))
            for sign in directions:
                y = sign*(deck_l+p["TabReach"])/2
                additions.append(box(p["TabW"], p["TabReach"], top, x, y, 0))
                tools.extend(cylinder(p["TieHole"], top, x+offset, y) for offset in (-p["TieX"], p["TieX"]))
        return cut_holes(fuse(stock, *additions), tools)

    parts["single_top"] = manifold({"D": 0}, None, 0)
    parts["dual_manifold_B1"] = manifold(centers, plenum, p["PlenumH"])
    parts["dual_manifold_B2"] = manifold(centers, channel_b2, b2_depth)

    def clamp(key, blank=False):
        height = p["BoardGap"] + p[f"CarrierT_{key}"]
        if blank:
            height = p["BoardGap"]
        pieces = []
        for sign in (-1, 1):
            foot = box(p["ClampFootW"], p["ClampL"], height+p["ClampLipT"],
                       sign*p["ClampX"], 0, top)
            inner = p["SupportX"] - p["SupportW"]/2
            outer = p["ClampX"]
            lip = box(outer-inner, p["SupportL"], p["ClampLipT"],
                      sign*(outer+inner)/2, 0, top+height)
            pieces.append(fuse(foot, lip))
        stock = part.makeCompound(pieces)
        if blank:
            stock = fuse(pieces[0], box(2*p["ClampX"], p["SupportL"], p["ClampLipT"],
                                        0, 0, board_z), pieces[1],
                         cylinder(p["SeatDia"], p["ClampLipT"], z=board_z))
        return cut_holes(stock, [cylinder(p["ClampHole"], height+p["ClampLipT"], x, y, top)
                                 for x, y in clamp_axes(0)])

    parts["digital_mount"] = clamp("D")
    parts["analog_mount"] = clamp("A")
    parts["blank_insert"] = clamp("A", blank=True)
    for case, bore in (("v3", p["Bore"]), ("v2", p["LegacyCouponBore"])):
        grip = box(p["TabW"], p["TabW"], base, 0, 0, -base)
        parts[f"coupon_barb_{case}"] = fuse(grip, ramp_shape, heel_shape).cut(
            cylinder(bore, -tip, z=tip))
    parts["coupon_seat_clamp"] = cut_holes(
        fuse(box(p["PortSpacing"], deck_l, top, 0, 0, 0),
             *(box(p["SupportW"], p["SupportL"], p["BoardGap"], sign*p["SupportX"], 0, top)
               for sign in (-1, 1))),
        [cylinder(p["SingleBore"], top), cylinder(p["SeatDia"], p["SeatDepth"], z=seat_z),
         *(cylinder(p["PilotDia"], p["PilotDepth"], x, y, top-p["PilotDepth"])
           for x, y in clamp_axes(0))])
    parts["coupon_B2_channel"] = cut_holes(
        box(p["PortSpacing"] + p["FaceSealOD"] + 4*p["LineWidth"], 2*p["FaceSealOD"], top, 0, 0, 0),
        [channel_b2, groove, *(branch(p[f"BranchBore_{key}"], b2_depth, x)
                              for key, x in centers.items())])

    refs = {"seal_interface": face_seal, "seal_interface_single": single_seal}
    air = {}
    outlets = {}
    for key, x in centers.items():
        board_t = p[f"CarrierT_{key}"]
        mic_z = board_z + board_t
        carrier_hole = cylinder(p[f"CarrierHole_{key}"], board_t, x, z=board_z)
        entry = cylinder(p[f"MicPort_{key}"], p["PortEntry"], x, z=mic_z)
        seal_hole = cylinder(p["GasketID"], seal_h, x, z=seat_z)
        outlets[key] = {"seal": seal_hole, "carrier": carrier_hole, "package_entry_proxy": entry}
        path = fuse(*outlets[key].values())
        air[f"single_{key}"] = fuse(air_inlet, branch(p["SingleBore"], 0, 0), moved(path, -x))
        pcb = (cylinder(p["CarrierD"], board_t, x, z=board_z) if key == "D"
               else box(p["CarrierX_A"], p["CarrierY_A"], board_t, x, 0, board_z))
        offset = p[f"PortFromLeft_{key}"]
        package = box(p["PackageX"], p["PackageY"], p[f"PackageT_{key}"],
                      x+p["PackageX"]/2-offset, 0, mic_z)
        refs[f"carrier_{key}"] = pcb.cut(carrier_hole)
        refs[f"package_{key}"] = package.cut(entry)
        refs[f"seal_{key}"] = ring(p["GasketOD"], p["GasketID"], seal_h, seat_z, x)
    refs["A1_allocation_TBD"] = box(p["A1RefX"], p["A1RefY"], p["A1RefZ"], centers["A"],
                                   -(deck_l/2+p["TabReach"]+p["WireBend"]+p["HousingDepth"]
                                     +p["FingerClear"]+p["A1Clear"]+p["A1RefY"]/2), top)

    def segment(name, solid, length=None):
        length = solid.BoundBox.ZLength if length is None else length
        return {"name": name, "length_mm": length, "volume_mm3": solid.Volume,
                "area_mm2": solid.Volume/length}

    def band(shape, left, right, depth):
        return shape.common(box(right-left, deck_l, depth, (left+right)/2, 0, 0))

    base_segment = segment("inlet", air_inlet)
    metrics = {}
    for key in centers:
        metrics[f"A-{key}"] = {
            "shared_segments": [base_segment],
            "branches": {key: [segment("single_bore", branch(p["SingleBore"], 0, 0)),
                               *(segment(name, solid) for name, solid in outlets[key].items())]},
        }
    channels = {}
    for name, lower, depth, feed_d in (
        ("B1", plenum, p["PlenumH"], p["Bore"]),
        ("B2", channel_b2, b2_depth, p["B2Inlet"]),
    ):
        straight_up = {key: branch(p[f"BranchBore_{key}"], depth, x) for key, x in centers.items()}
        channels[name] = fuse(lower, *straight_up.values())
        air[name] = fuse(air_inlet, channels[name], *(solid for path in outlets.values() for solid in path.values()))
        central = feed_d/2
        branches = {}
        for key, x in centers.items():
            elbow = p[f"BranchBore_{key}"]/2
            sign = 1 if x > 0 else -1
            start, end = sorted((sign*central, x-sign*elbow))
            elbow_start, elbow_end = sorted((x-sign*elbow, sign*deck_w/2))
            branches[key] = [
                segment("lateral", band(lower, start, end, depth), end-start),
                segment("elbow", band(lower, elbow_start, elbow_end, depth), elbow + depth/2),
                segment("vertical", straight_up[key]),
                *(segment(label, solid) for label, solid in outlets[key].items()),
            ]
        metrics[name] = {
            "shared_segments": [base_segment, segment("junction", band(lower, -central, central, depth))],
            "branches": branches,
            "manifold_volume_mm3": channels[name].Volume,
            "lower_channel_volume_mm3": lower.Volume,
        }
    for label, data in metrics.items():
        air_name = label if label.startswith("B") else f"single_{label[-1]}"
        segments = data["shared_segments"] + list(itertools.chain.from_iterable(data["branches"].values()))
        total = sum(item["volume_mm3"] for item in segments)
        require(abs(total-air[air_name].Volume) < p["ModelTolerance"], f"L/A/V không khép kín: {label}")
        data["air_volume_mm3"] = air[air_name].Volume
        data["segment_sum_mm3"] = total
    derived = {"PlenumVolume": plenum.Volume, "BranchL_D": seat_z-b2_depth, "BranchL_A": seat_z-b2_depth}
    return parts, refs, air, metrics, derived, channels, centers


def shape_metrics(shape, solid_count):
    require(shape.isValid() and len(shape.Solids) == solid_count and shape.Volume > 0,
            f"B-rep lỗi hoặc sai số solid: cần {solid_count}")
    b = shape.BoundBox
    return {"solids": solid_count, "volume_mm3": shape.Volume,
            "bounds_mm": [b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax]}


def compare_geometry(expected, actual, tolerance, name):
    require(abs(actual["volume_mm3"] - expected["volume_mm3"]) <= tolerance
            and max(abs(a-b) for a, b in zip(actual["bounds_mm"], expected["bounds_mm"])) <= tolerance,
            f"{name}: hình học sai khác sau lưu hoặc STEP: {expected} / {actual}")


def tessellation(shape):
    vertices, faces = shape.tessellate(0.08)
    return [[list(v) for v in vertices], faces]


def build(run, overrides, nominal_only=False):
    import FreeCAD as app
    import Mesh
    import MeshPart
    import Part

    run.mkdir(parents=True, exist_ok=False)
    manifest = {
        "run_id": run.name, "test_id": "M3_CAD_FIX", "evidence_level": "TOOL_CHECK",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "command": [sys.executable, *sys.argv],
        "freecad_version": app.Version(), "python_version": sys.version,
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "inputs": [record(path) if path.exists() else {"path": str(path), "sha256": None, "status": "MISSING_REFERENCE"} for path in INPUTS],
        "overrides": overrides, "nominal_only": nominal_only,
        "limitations": ["G0 và coupon đang chờ", "Spreadsheet là snapshot của CSV",
                        "Outline main/A1, vật liệu và lực cơ khí chờ mẫu thật"],
    }
    doc = None
    try:
        for path in INPUTS:
            if path.suffix == ".pdf" and path.exists():
                with path.open("rb") as stream:
                    require(stream.read(4) == b"%PDF", f"Chữ ký PDF sai: {path.name}")
        rows, p = load_parameters(overrides)
        checks = check(p)
        parts, refs, air, metrics, derived, channels, centers = model(app, Part, p)
        tolerance = p["ModelTolerance"]
        nominal, assemblies = verify_assemblies(app, Part, p, parts, refs, air, centers)

        def evaluate(values, offsets, fault):
            part_set, ref_set, volumes, _, _, _, xy = model(app, Part, values)
            cases, _ = verify_assemblies(app, Part, values, part_set, ref_set, volumes, xy, offsets, fault)
            return cases

        sweep = verify_sweep(rows, p, check, evaluate, nominal_only)
        limits = verify_tolerance_limits(rows)
        matrix = [{"case": "nominal", **item} for item in nominal]
        matrix.extend(limits)
        for trial in sweep:
            matrix.extend({"case": trial["case"], **item} for item in trial.get("checks", ()))
            if "detected" in trial or trial["outcome"] == "FAIL":
                matrix.append({"case": trial["case"], "configuration": "B", "id": "case_summary",
                               "expected": trial.get("expected_guard", "Xem guard và ca chi tiết"),
                               "actual": trial.get("actual", trial.get("detected", trial["outcome"])),
                               "outcome": trial["outcome"], "evidence": "TOOL_CHECK"})
        matrix.extend([
            {"case": "G0", "id": "outline_main_A1", "expected": "Outline và tọa độ thật",
             "actual": "Chờ main/A1", "outcome": "BLOCKED", "evidence": "PENDING_HARDWARE"},
            {"case": "G0", "id": "gasket_print_fit", "expected": "Fit, nén và kín thực",
             "actual": "Chờ G0, slicer và coupon", "outcome": "PENDING_COUPON", "evidence": "PENDING_COUPON"},
        ])

        manifest["parameters"] = {name: {"value": (p | derived)[name], "unit": row["unit"],
                                         "type": row["type"]} for name, row in rows.items()}
        doc = app.newDocument("AdapterV3")
        sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
        sheet.Label = "Thông số từ parameters.csv"
        columns = ("name", "value", "unit", "min", "max", "type", "source", "guard")
        for col, key, width in zip("ABCDEFGH", columns, (170, 100, 80, 75, 75, 145, 460, 290)):
            sheet.set(col+"1", key)
            sheet.setColumnWidth(col, width)
        sheet.setStyle("A1:H1", "bold", "add")
        for index, (name, row) in enumerate(rows.items(), 2):
            for col, key in zip("ABCDEFGH", columns):
                value = f"{(p | derived)[name]:.12g}" if key == "value" else row[key]
                if value:
                    sheet.set(f"{col}{index}", value)
            sheet.setAlias(f"B{index}", name)
        results = {}

        def add_shape(group, name, shape, count):
            results[name] = shape_metrics(shape, count)
            feature = doc.addObject("Part::Feature", name)
            feature.Label = name
            feature.Shape = shape
            group.addObject(feature)
            feature.Visibility = False
            return feature

        for group_name, shapes in (("Parts", parts), ("References", refs), ("AirDomains", air)):
            group = doc.addObject("App::DocumentObjectGroup", group_name)
            for name, shape in shapes.items():
                count = 2 if name in ("digital_mount", "analog_mount") else 1
                add_shape(group, name, shape, count)

        assembly_root = doc.addObject("App::DocumentObjectGroup", "Configurations")
        assembly_index = {}
        drawing_input = {}
        for case, assembly in assemblies.items():
            code = case.replace("-", "_")
            group = doc.addObject("App::DocumentObjectGroup", f"Assembly_{code}")
            label = "B2" if case == "B" else case
            group.Label = f"{label} · cấu hình thay thế" if case != "B1" else "B1 · đối chứng"
            assembly_root.addObject(group)
            assembly_index[case] = {}
            for name, (shape, origin, xyz) in assembly["items"].items():
                link = doc.addObject("App::Link", f"{code}_{name}")
                link.setLink(doc.getObject(origin))
                link.LinkTransform = True
                link.LinkPlacement = app.Placement(app.Vector(*xyz), app.Rotation())
                link.Label = name
                group.addObject(link)
                link.Visibility = True
                results[link.Name] = shape_metrics(shape, 2 if name.startswith("mount_") else 1)
                assembly_index[case][name] = {"reference": origin, "translation_mm": xyz}
            auxiliary = doc.addObject("App::DocumentObjectGroup", f"{code}_keepouts")
            auxiliary.Label = "Bao dây và tháo phích PROVISIONAL"
            group.addObject(auxiliary)
            for name, shape in assembly["hardware"].items():
                add_shape(group, f"{code}_{name}", shape, 1).Visibility = True
            for key, route in assembly["routes"].items():
                for name, shape in route.items():
                    add_shape(auxiliary, f"{code}_{key}_{name}", shape, 1)
            group.Visibility = case == "B"

            if case != "B1":
                slab = Part.makeBox(4*p["DeckW"], tolerance, 4*p["DeckW"],
                                    app.Vector(-2*p["DeckW"], 0, -2*p["DeckW"]))
                items = {name: shape for name, (shape, _, _) in assembly["items"].items()}
                items["air"] = air["B2" if case == "B" else f"single_{case[-1]}"]
                drawing_input[case] = {
                    "mesh": {name: tessellation(shape) for name, shape in
                             (items | assembly["hardware"]).items()},
                    "section": {name: tessellation(shape.common(slab)) for name, shape in items.items()
                                if not name.startswith("mount")},
                }

        doc.recompute()
        fcstd = run / "adapter.FCStd"
        doc.saveAs(str(fcstd))
        app.closeDocument(doc.Name)
        doc = app.openDocument(str(fcstd))
        for name, expected in results.items():
            feature = doc.getObject(name)
            compare_geometry(expected, shape_metrics(feature.Shape, expected["solids"]), tolerance, name)
            if name in parts or name in air:
                folder = run / ("coupons" if name.startswith("coupon_") else "exports/preview")
                folder.mkdir(parents=True, exist_ok=True)
                stepfile = folder / f"{name}_{PREVIEW}.step"
                Part.export([feature], str(stepfile))
                imported = Part.read(str(stepfile))
                compare_geometry(expected, shape_metrics(imported, expected["solids"]), tolerance, stepfile.name)
                expected["step_reimport"] = "PASS"
                expected["mesh"] = verify_exports(imported, stepfile.with_suffix(".stl"),
                                                  expected, Mesh, MeshPart)
                matrix.extend((
                    {"case": "export", "configuration": name, "id": "STEP",
                     "expected": "Solid, bbox và thể tích khớp B-rep", "actual": expected["solids"],
                     "outcome": "PASS", "evidence": "TOOL_CHECK"},
                    {"case": "export", "configuration": name, "id": "STL",
                     "expected": "Kín và manifold, không tự giao; bbox ≤ 0,02 mm, ΔV < 1%",
                     "actual": expected["mesh"]["relative_volume_error"]*100, "unit": "%",
                     "outcome": expected["mesh"]["result"], "evidence": "TOOL_CHECK"},
                ))
        write_matrix(run / "verification_matrix.csv", matrix)
        write_json(run / "render_data.json", {
            "assemblies": drawing_input, "channels": {name: tessellation(shape) for name, shape in channels.items()},
            "air_B1": tessellation(air["B1"]),
            "centers": centers, "dimensions": p, "parts": {
                name: tessellation(shape) for name, shape in parts.items()
                if name.startswith(("coupon_", "dual_manifold_"))
            },
        })
        write_json(run / "results.json", {"schema": "ft801.v3.cad/2", "parameters": manifest["parameters"],
                                          "checks": checks, "acoustic_geometry": metrics,
                                          "geometry": results, "assemblies": assembly_index,
                                          "tolerance_limits": limits, "sweep": sweep})
        passed = (all(item["outcome"] == "PASS" for item in nominal)
                  and all(item["outcome"] == "PASS" for item in limits)
                  and all(trial.get("detected", trial["outcome"] == "PASS") for trial in sweep)
                  and all(item.get("mesh", {}).get("result", "PASS") == "PASS" for item in results.values()))
        manifest["outcome"] = "PASS" if passed else "FAIL"
        manifest["MG2_geometry"] = "TOOL_CHECK" if passed and not nominal_only else "CONDITIONAL"
    except Exception as error:
        manifest.update(outcome="FAIL", error=str(error))
        raise
    finally:
        if doc is not None:
            app.closeDocument(doc.Name)
        manifest["outputs"] = [record(path) for path in sorted(run.rglob("*"))
                               if path.is_file() and path.name != "manifest.json"]
        write_json(run / "manifest.json", manifest)
    require(passed, f"CAD có ca ngoài dự kiến, xem {run / 'verification_matrix.csv'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run", type=Path)
    modes.add_argument("--render", type=Path)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--nominal-only", action="store_true", help="Bỏ sweep B-rep khi lặp thiết kế")
    args = parser.parse_args()
    if args.render:
        if args.set or args.nominal_only:
            parser.error("--set và --nominal-only cần --run")
        render(args.render.resolve())
    else:
        build(args.run.resolve(), args.set, args.nominal_only)


if __name__ == "__main__":
    main()
