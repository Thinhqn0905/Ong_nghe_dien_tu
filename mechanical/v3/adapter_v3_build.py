"""Dựng CAD preview FT-801 V3 từ parameters.csv."""

import argparse
import csv
from datetime import datetime, timezone
import math
from pathlib import Path
import subprocess
import sys

SOURCE = Path(__file__).resolve()
ROOT = SOURCE.parents[2]
BASELINE = SOURCE.parents[1] / "adapter_v2_build.py"
sys.path.insert(0, str(BASELINE.parent))
from adapter_v2_build import record, require, write_json

TABLE = SOURCE.with_name("parameters.csv")
REFERENCES = Path("E:/PROJECTS/ong_nghe_dien_tu/references/datasheets")
INPUTS = (
    SOURCE, TABLE, BASELINE, ROOT / "docs/v3m/MASTER_PROMPT_MECH_V3.md",
    ROOT / "mechanical/v3/design_decisions.md", ROOT / "decisions/DECISIONS.md",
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
    require(p["FaceSealID"] - 2 * p["FaceSealClear"] > max(p["PlenumW"], p["SingleBore"]),
            "Rãnh ghép chạm vùng khí")
    require(p["FaceSealDepth"] + p["PilotDepth"] < p["TopT"], "Lỗ pilot xuyên đáy kín")
    require(p["ClampY"] - p["PilotDia"]/2 > p["PlenumW"]/2, "Pilot chạm plenum")
    require(p["TopT"] > p["PlenumH"] + p["SeatDepth"], "Mất đoạn đứng B")
    require(p["PlenumW"] >= max(p["BranchBore_D"], p["BranchBore_A"]),
            "Rãnh hẹp hơn cửa nhánh")
    require(p["PortSpacing"] > 2 * p["ClampX"] + p["ClampFootW"], "Hai kẹp chạm nhau")
    require(p["PortSpacing"]/2 + p["ClampX"] + p["ClampFootW"]/2 < p["DeckW"]/2,
            "Kẹp vượt thân top")
    require(p["ClampL"]/2 - p["ClampY"] > p["ClampHole"]/2, "Vít sát mép kẹp")
    require(p["ClampFootW"] > p["ClampHole"], "Vít rộng hơn tai kẹp")
    require(min(p["DeckL"]/2 - p["InterfaceY"], p["DeckW"]/2 - p["InterfaceX"])
            > p["InterfaceWasherOD"]/2, "Vòng đệm vượt mép đế")
    require(p["InterfaceY"] - p["InterfaceWasherOD"]/2 > p["ClampL"]/2,
            "Vòng đệm vít ghép cấn kẹp")
    require(p["InterfaceY"] - p["InterfaceHole"]/2 > p["FaceSealOD"]/2 + p["FaceSealClear"],
            "Vít ghép chạm rãnh gioăng")
    require(p["InterfaceHole"] > p["InterfaceScrew"]
            and min(p["SingleBore"], p["PlenumW"]) >= p["Bore"] + 2*p["AlignMargin"],
            "Không đủ biên lệch inlet/top")
    pad_outer = p["SupportX"] + p["SupportW"]/2
    require(math.hypot(pad_outer, p["SupportL"]/2) < p["CarrierD"]/2
            and pad_outer < p["CarrierX_A"]/2, "Cữ lọt ra ngoài PCB")
    for key, bore, width in (("D", p["CarrierD"], p["WireD"]), ("A", p["CarrierX_A"], p["WireA"])):
        require(p["ClampX"] - p["ClampFootW"]/2 >= bore/2, "Tai cấn vào PCB")
        require(p["TieX"] - p["TieHole"]/2 > width/2, "Lỗ dây rút cấn bó dây")
        require(min(p["GasketID"], p[f"BranchBore_{key}"], p["SingleBore"])
                >= p[f"CarrierHole_{key}"] + 2 * p["AlignMargin"], "Che lỗ PCB ở biên lệch")
        require(p[f"CarrierHole_{key}"] >= p[f"MicPort_{key}"] + 2 * p["AlignMargin"],
                "Lỗ PCB che port package ở biên lệch")
    return {"barb_wall_mm": wall,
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
    seal = ring(p["GasketOD"], p["GasketID"], seal_h, seat_z)
    parts["seal_template"] = ring(p["GasketOD"], p["GasketID"], p["GasketFree"], 0)
    parts["face_seal_template"] = capsule(p["FaceSealOD"], p["GasketFree"], 0).cut(
        capsule(p["FaceSealID"], p["GasketFree"], 0))

    def clamp_axes(x):
        return [(x - p["ClampX"], -p["ClampY"]), (x + p["ClampX"], p["ClampY"])]

    def branch(bore, low, x):
        return cylinder(bore, seat_z-low, x, z=low)

    def manifold(ports, lower_air):
        stock = box(deck_w, deck_l, top, 0, 0, 0)
        tools = [groove, *(cylinder(p["InterfaceHole"], top, x, y) for x, y in bolts)]
        if lower_air is not None:
            tools.append(lower_air)
        additions = []
        for key, x in ports.items():
            bore = p[f"BranchBore_{key}"] if lower_air is not None else p["SingleBore"]
            tools.extend((branch(bore, p["PlenumH"] if lower_air is not None else 0, x),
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

    parts["single_top"] = manifold({"D": 0}, None)
    parts["dual_manifold"] = manifold(centers, plenum)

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

    refs = {"seal_interface": face_seal}
    air = {}
    lengths = {}
    segments = {}
    for key, x in centers.items():
        board_t = p[f"CarrierT_{key}"]
        mic_z = board_z + board_t
        carrier_hole = cylinder(p[f"CarrierHole_{key}"], board_t, x, z=board_z)
        entry = cylinder(p[f"MicPort_{key}"], p["PortEntry"], x, z=mic_z)
        seal_hole = cylinder(p["GasketID"], seal_h, x, z=seat_z)
        branch_air = branch(p[f"BranchBore_{key}"], p["PlenumH"], x)
        lengths[key] = branch_air.BoundBox.ZLength
        segments[key] = {
            "plenum_center_to_port_x_mm": abs(x),
            "branch_with_seal_pcb_entry_mm": lengths[key] + seal_h + board_t + p["PortEntry"],
            "segments": [{"name": label, "length_mm": solid.BoundBox.ZLength,
                          "volume_mm3": solid.Volume, "area_mm2": solid.Volume/solid.BoundBox.ZLength}
                         for label, solid in (("branch", branch_air), ("seal", seal_hole),
                                              ("carrier", carrier_hole), ("package_entry_proxy", entry))],
        }
        path = fuse(seal_hole, carrier_hole, entry)
        air[f"single_{key}"] = fuse(air_inlet, branch(p["SingleBore"], 0, 0), moved(path, -x))
        air[f"outlet_{key}"] = fuse(branch_air, path)
        pcb = (cylinder(p["CarrierD"], board_t, x, z=board_z) if key == "D"
               else box(p["CarrierX_A"], p["CarrierY_A"], board_t, x, 0, board_z))
        offset = p[f"PortFromLeft_{key}"]
        package = box(p["PackageX"], p["PackageY"], p[f"PackageT_{key}"],
                      x+p["PackageX"]/2-offset, 0, mic_z)
        refs[f"carrier_{key}"] = pcb.cut(carrier_hole)
        refs[f"package_{key}"] = package.cut(entry)
        refs[f"seal_{key}"] = moved(seal, x)
        refs[f"mount_{key}"] = moved(parts["digital_mount" if key == "D" else "analog_mount"], x)
    air["dual"] = fuse(air_inlet, plenum, *(air[f"outlet_{k}"] for k in centers))
    air["dual_blank_A"] = fuse(air_inlet, plenum, air["outlet_D"],
                               branch(p["BranchBore_A"], p["PlenumH"], centers["A"]),
                               cylinder(p["GasketID"], seal_h, centers["A"], z=seat_z))
    refs["A1_allocation_TBD"] = box(p["A1RefX"], p["A1RefY"], p["A1RefZ"], centers["A"],
                                   -deck_l/2-p["TabReach"]-p["A1RefY"]/2-p["WireBend"], top)
    b2 = cylinder(p["B2Bore"], p["PortSpacing"], centers["D"], 0, p["PlenumH"],
                  vector(1, 0, 0))
    b2 = fuse(b2, cylinder(p["B2Bore"], p["PlenumH"]), *(
        cylinder(p["B2Bore"], seat_z-p["PlenumH"], x, z=p["PlenumH"]) for x in centers.values()))
    metrics = {
        "plenum_volume_mm3": plenum.Volume, "plenum_area_mm2": p["PlenumW"]*p["PlenumH"],
        "b2_sketch_channel_volume_mm3": b2.Volume,
        "inlet_length_mm": -tip, "inlet_area_mm2": air_inlet.Volume / -tip,
        "single_branch_length_mm": seat_z, "branches": segments,
        "blank_stub_mm3": air["dual_blank_A"].Volume - fuse(air_inlet, plenum, air["outlet_D"]).Volume,
    }
    b1 = fuse(plenum, *(branch(p[f"BranchBore_{key}"], p["PlenumH"], x) for key, x in centers.items()))
    metrics["b1_channel_volume_mm3"] = b1.Volume
    derived = {"PlenumVolume": plenum.Volume, "BranchL_D": lengths["D"], "BranchL_A": lengths["A"]}
    return parts, refs, air, metrics, derived, b1, b2, centers


def shape_metrics(shape, solid_count):
    require(shape.isValid() and len(shape.Solids) == solid_count and shape.Volume > 0,
            f"B-rep lỗi hoặc sai số solid: cần {solid_count}")
    b = shape.BoundBox
    return {"solids": solid_count, "volume_mm3": shape.Volume,
            "bounds_mm": [b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax]}


def compare_geometry(expected, actual, tolerance):
    require(abs(actual["volume_mm3"] - expected["volume_mm3"]) <= tolerance
            and max(abs(a-b) for a, b in zip(actual["bounds_mm"], expected["bounds_mm"])) <= tolerance,
            "Hình học sai khác sau lưu hoặc STEP")


def tessellation(shape):
    vertices, faces = shape.tessellate(0.08)
    return [[list(v) for v in vertices], faces]


def build(run, overrides):
    import FreeCAD as app
    import Part

    run.mkdir(parents=True, exist_ok=False)
    manifest = {
        "run_id": run.name, "test_id": "M1_CONCEPT", "evidence_level": "TOOL_CHECK",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "command": [sys.executable, *sys.argv],
        "freecad_version": app.Version(), "python_version": sys.version,
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "inputs": [record(path) for path in INPUTS],
        "overrides": overrides,
        "limitations": ["CAD nominal theo proxy; G0 và coupon pending", "Spreadsheet là snapshot của CSV",
                        "Kiểm lắp đầy đủ, mesh và biên dung sai giao M-W2"],
    }
    doc = None
    try:
        rows, p = load_parameters(overrides)
        checks = check(p)
        parts, refs, air, metrics, derived, b1, b2, centers = model(app, Part, p)
        tolerance = p["ModelTolerance"]
        for name in ("dual", "single_D", "single_A", "dual_blank_A"):
            shape_metrics(air[name], 1)
        for name, solid in (("common_inlet", parts["common_inlet"]), ("dual_manifold", parts["dual_manifold"])):
            overlap = air["dual"].common(solid).Volume
            require(overlap <= tolerance, f"Đường âm B giao {name}")
            checks[f"dual_overlap_{name}_mm3"] = overlap
        for key in centers:
            require(air["dual"].common(air[f"outlet_{key}"]).Volume >= air[f"outlet_{key}"].Volume-tolerance,
                    f"Đường B không nối tới package {key}")
            require(air[f"single_{key}"].common(parts["single_top"]).Volume <= tolerance,
                    f"Đường A-{key} giao top")
        blank = parts["blank_insert"].copy()
        blank.translate(app.Vector(centers["A"], 0, 0))
        require(air["dual_blank_A"].common(blank).Volume <= tolerance
                and air["dual"].common(blank).Volume > tolerance, "Blank không chặn đầu nhánh A")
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
        for group_name, shapes in (("Parts", parts), ("References", refs), ("AirDomains", air)):
            group = doc.addObject("App::DocumentObjectGroup", group_name)
            for name, shape in shapes.items():
                count = 2 if name in ("digital_mount", "analog_mount", "mount_D", "mount_A") else 1
                results[name] = shape_metrics(shape, count)
                feature = doc.addObject("Part::Feature", name)
                feature.Label = name
                feature.Shape = shape
                group.addObject(feature)
                feature.Visibility = name in ("common_inlet", "dual_manifold")
        doc.recompute()
        fcstd = run / "adapter_v3.FCStd"
        doc.saveAs(str(fcstd))
        app.closeDocument(doc.Name)
        doc = app.openDocument(str(fcstd))
        for name, expected in results.items():
            feature = doc.getObject(name)
            compare_geometry(expected, shape_metrics(feature.Shape, expected["solids"]), tolerance)
            if name in parts or name in ("single_D", "single_A", "dual", "dual_blank_A"):
                stepfile = run / f"{name}_{PREVIEW}.step"
                Part.export([feature], str(stepfile))
                imported = Part.read(str(stepfile))
                compare_geometry(expected, shape_metrics(imported, expected["solids"]), tolerance)
                expected["step_reimport"] = "PASS"
        figure_shapes = {"Đế chung": parts["common_inlet"], "Top A": parts["single_top"],
                         "Top B1": parts["dual_manifold"], "Rãnh B1": b1,
                         "Rãnh B2": b2, "Khí B": air["dual"], "Gioăng ghép": refs["seal_interface"]}
        for key in centers:
            for label, prefix in (("PCB", "carrier"), ("Mic", "package"), ("Gioăng", "seal"), ("Kẹp", "mount")):
                figure_shapes[f"{label} {key}"] = refs[f"{prefix}_{key}"]
        # Lấy mặt cắt tại Y=0 trực tiếp từ B-rep.
        slab = Part.makeBox(4*p["DeckW"], tolerance, 4*p["DeckW"],
                            app.Vector(-2*p["DeckW"], 0, -2*p["DeckW"]))
        names = ("Đế chung", "Top B1", "Khí B", "Gioăng ghép", "Gioăng D", "Gioăng A", "PCB D",
                 "PCB A", "Mic D", "Mic A")
        write_json(run / "render_data.json", {
            "mesh": {name: tessellation(shape) for name, shape in figure_shapes.items()},
            "section": {name: tessellation(figure_shapes[name].common(slab))
                        for name in names},
            "centers": centers,
        })
        write_json(run / "results.json", {"parameters": manifest["parameters"], "checks": checks,
                                          "acoustic_geometry": metrics, "geometry": results})
        manifest["outcome"] = "PASS"
    except Exception as error:
        manifest.update(outcome="FAIL", error=str(error))
        raise
    finally:
        if doc is not None:
            app.closeDocument(doc.Name)
        manifest["outputs"] = [record(path) for path in sorted(run.iterdir())
                               if path.is_file() and path.name != "manifest.json"]
        write_json(run / "manifest.json", manifest)


def render(run):
    import json

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Patch
    import numpy as np

    saved = json.loads((run / "render_data.json").read_text(encoding="utf-8"))
    colors = {"Đế chung": "#327787", "Top A": "#60949e", "Top B1": "#60949e",
              "Khí B": "#57bce5", "Rãnh B1": "#0899a1", "Rãnh B2": "#926aab",
              "Gioăng": "#e68b29", "PCB": "#5d9b5e", "Mic": "#343a4e", "Kẹp": "#a0abb3"}

    def color(name):
        return colors.get(name, colors.get(name.split()[0], "#e68b29"))

    def axon(ax, items, meshes=saved["mesh"], view=(0.5, -1, 1.15)):
        eye = np.asarray(view, dtype=float)
        eye /= np.linalg.norm(eye)
        right = np.cross([0, 0, 1], eye)
        right /= np.linalg.norm(right)
        up = np.cross(eye, right)
        triangles = []
        for name, dz in items:
            vertices, faces = meshes[name]
            xyz = np.asarray(vertices) + [0, 0, dz]
            for indexes in faces:
                triangle = xyz[list(indexes)]
                normal = np.cross(triangle[1]-triangle[0], triangle[2]-triangle[0])
                norm = np.linalg.norm(normal)
                if norm and normal @ eye >= -1e-10:
                    light = 0.62 + 0.38*abs(normal @ eye/norm)
                    shade = np.array(matplotlib.colors.to_rgb(color(name)))*light
                    triangles.append((triangle.mean(axis=0) @ eye,
                                      np.column_stack((triangle @ right, triangle @ up)), shade))
        triangles.sort(key=lambda row: row[0])
        ax.add_collection(PolyCollection([row[1] for row in triangles],
                                         facecolors=[row[2] for row in triangles],
                                         edgecolors="face", linewidths=0.4))
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")

    fig, axes = plt.subplots(1, 2, figsize=(13, 6.4), facecolor="#f5f8fa")
    fig.suptitle("FT-801 · Đế chung và top thay thế", fontsize=19, fontweight="bold")
    axon(axes[0], [("Đế chung", 0), ("Top A", 13)])
    axes[0].set_title("A · top một cổng", loc="left")
    items = [("Đế chung", 0), ("Gioăng ghép", 5), ("Top B1", 12)]
    for key in ("D", "A"):
        items.extend((f"{label} {key}", dz) for label, dz in (
            ("Gioăng", 15), ("PCB", 20), ("Mic", 20), ("Kẹp", 27)))
    axon(axes[1], items)
    axes[1].set_title("B1 · plenum và hai gá", loc="left")
    fig.legend(handles=[Patch(color=color(name), label=label) for name, label in (
        ("Đế chung", "Đế"), ("Top B1", "Top"), ("Gioăng D", "Gioăng"),
        ("PCB D", "PCB tham chiếu"), ("Mic D", "Mic"), ("Kẹp D", "Kẹp"))],
        loc="lower center", ncols=6, frameon=False, bbox_to_anchor=(0.5, 0.055))
    fig.text(0.5, 0.03, "PROVISIONAL · Hình tách chi tiết; khoảng cách theo Z được tăng để dễ quan sát.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0.025, 0.10, 0.975, 0.92))
    fig.savefig(run / "modular_preview.png", dpi=160)
    plt.close(fig)

    fig = plt.figure(figsize=(12.8, 7.2), facecolor="#f5f8fa")
    grid = fig.add_gridspec(2, 2, height_ratios=(1.55, 1))
    ax = fig.add_subplot(grid[0, :])
    for name, (vertices, faces) in saved["section"].items():
        xyz = np.asarray(vertices)
        triangles = xyz[np.asarray(faces)]
        cut_faces = triangles[np.max(np.abs(triangles[:, :, 1]), axis=1) < 1e-7]
        ax.add_collection(PolyCollection(cut_faces[:, :, [0, 2]], facecolors=color(name),
                                         edgecolors="face", linewidths=0.15))
    ax.autoscale()
    ax.set_aspect("equal")
    ax.set_title("Mặt cắt B1 qua hai port (Y = 0)", loc="left")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Z (mm)")
    low, high = ax.get_ylim()
    ax.set_ylim(low, high + 2)
    for key, x in saved["centers"].items():
        ax.text(x, high, "INMP441" if key == "D" else "ICS-40730", ha="center", va="bottom")
    ax.legend(handles=[Patch(color=color("Khí B"), label="Miền khí"),
                       Patch(color=color("Gioăng D"), label="Gioăng")],
              loc="lower right", frameon=False)
    for i, (name, title) in enumerate((("Rãnh B1", "B1 · rãnh mở và hai lỗ đứng"),
                                      ("Rãnh B2", "B2 · phác đường T tròn"))):
        ax = fig.add_subplot(grid[1, i])
        axon(ax, [(name, 0)], view=(0.4, -1, 0.85))
        span = max(abs(x) for x in saved["centers"].values())
        ax.set_xlim(-1.35*span, 1.35*span)
        ax.set_ylim(-0.53*span, 0.70*span)
        ax.set_title(title, loc="left")
    fig.text(0.5, 0.02, "PROVISIONAL · Hai hình dưới hiện miền khí từ mặt ghép đến đáy hốc gioăng.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0.03, 0.045, 0.97, 0.98))
    fig.savefig(run / "plenum_section.png", dpi=160)
    plt.close(fig)

    manifest_path = run / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["render"] = {"command": [sys.executable, *sys.argv], "python": sys.version,
                          "matplotlib": matplotlib.__version__,
                          "outputs": [record(run / name) for name in ("modular_preview.png", "plenum_section.png")]}
    write_json(manifest_path, manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run", type=Path)
    modes.add_argument("--render", type=Path)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    args = parser.parse_args()
    if args.render:
        if args.set:
            parser.error("--set cần --run")
        render(args.render.resolve())
    else:
        build(args.run.resolve(), args.set)


if __name__ == "__main__":
    main()
