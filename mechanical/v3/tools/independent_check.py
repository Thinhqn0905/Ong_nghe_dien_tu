"""Kiểm độc lập STEP/STL của adapter V3 bằng Python đi kèm FreeCAD."""

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Mesh
import Part


EPS = 1e-6
REL_LIMIT = 0.01
BBOX_LIMIT = 0.02
SUFFIX = "_PROVISIONAL_PREVIEW"
TOPS = {"single_D": "single_top", "single_A": "single_top", "dual": "dual_manifold",
        "B1": "dual_manifold_B1", "B2": "dual_manifold_B2"}
BLANKS = ("dual_blank_A", "dual_blank_D")
SEGMENTS = ("branch", "seal", "carrier", "package_entry_proxy")


def fingerprint(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def bounds(box):
    return [box.XMin, box.YMin, box.ZMin, box.XMax, box.YMax, box.ZMax]


def xyz(vector):
    return [vector.x, vector.y, vector.z]


def cylinder_faces(shape):
    return [face for face in shape.Faces if isinstance(face.Surface, Part.Cylinder)]


def vertical(face):
    return abs(abs(face.Surface.Axis.z) - 1) < EPS


def same_xy(first, second):
    return math.hypot(first.x - second.x, first.y - second.y) < EPS


def slab(shape, lo, hi):
    b = shape.BoundBox
    box = Part.makeBox(b.XLength + 2, b.YLength + 2, hi - lo,
                       App.Vector(b.XMin - 1, b.YMin - 1, lo))
    return shape.common(box)


def segment(face):
    surface = face.Surface
    _, _, v_lo, v_hi = face.ParameterRange
    length = v_hi - v_lo
    area = math.pi * surface.Radius**2
    full = abs(face.Area - 2 * area * length / surface.Radius) < EPS
    return {
        "axis": xyz(surface.Axis),
        "axis_endpoints_mm": [
            xyz(surface.Center + surface.Axis * v) for v in (v_lo, v_hi)
        ],
        "z_range_mm": [face.BoundBox.ZMin, face.BoundBox.ZMax],
        "bore_mm": 2 * surface.Radius,
        "length_mm": length,
        "area_mm2": area,
        "volume_mm3": area * length if full else None,
        "cylinder_envelope_mm3": area * length,
    }


def barb(shape):
    cones = [f for f in shape.Faces if isinstance(f.Surface, Part.Cone)]
    if not cones:
        raise ValueError("Thiếu mặt côn barb")
    center = cones[0].Surface.Center
    lo, hi = min(f.BoundBox.ZMin for f in cones), max(f.BoundBox.ZMax for f in cones)
    holes = [f for f in cylinder_faces(shape) if vertical(f)
             and same_xy(f.Surface.Center, center)
             and f.BoundBox.ZMin <= lo + EPS and f.BoundBox.ZMax >= hi - EPS]
    if len(holes) != 1 or any(not vertical(f) or not same_xy(f.Surface.Center, center)
                              for f in cones):
        raise ValueError("Barb cần một bore trụ và các mặt côn đồng trục Z")
    ends = []
    for face in cones:
        rings = [e.Curve for e in face.Edges if isinstance(e.Curve, Part.Circle)]
        if len(rings) != 2:
            raise ValueError("Mặt côn không có hai biên tròn")
        ends.extend([ring.Center.z, ring.Radius] for ring in rings)
    z, radius = min(ends, key=lambda end: end[1])
    return {**segment(holes[0]), "wall_min_mm": radius - holes[0].Surface.Radius,
            "wall_min_z_mm": z, "cone_ends_z_radius_mm": sorted(ends)}


class Check:
    def __init__(self):
        self.rows = []

    def compare(self, name, actual, expected, *, absolute=EPS, relative=REL_LIMIT):
        if expected is None or actual is None:
            self.block(name, "Thiếu actual hoặc expected", actual=actual, expected=expected)
            return
        delta = abs(actual - expected)
        limit = max(absolute, relative * abs(expected))
        self.rows.append({"id": name, "actual": actual, "expected": expected,
                          "delta": delta, "relative_delta": delta / abs(expected) if expected else None,
                          "limit": limit, "status": "PASS" if delta <= limit else "FAIL"})

    def block(self, name, reason, **details):
        self.rows.append({"id": name, "status": "BLOCKED", "reason": reason, **details})


def compare_bounds(check, name, actual, expected, absolute):
    for axis, measured, reported in zip(("xmin", "ymin", "zmin", "xmax", "ymax", "zmax"),
                                        actual, expected, strict=True):
        check.compare(f"{name}.{axis}_mm", measured, reported,
                      absolute=absolute, relative=0)


def inventory(source, report, check):
    shapes, metrics, meshes = {}, {}, {}
    for path in sorted(source.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".step", ".stp", ".stl"):
            continue
        name = path.stem.removesuffix(SUFFIX)
        target = meshes if path.suffix.lower() == ".stl" else shapes
        if name in target:
            check.block(name, f"Tên export trùng, cần run chỉ có một export mỗi loại: {path}")
            continue
        try:
            geometry = Mesh.Mesh(str(path)) if target is meshes else Part.read(str(path))
            target[name] = geometry
            if target is meshes:
                if geometry.CountFacets == 0:
                    check.rows.append({"id": f"STL.{name}.closed", "actual": False,
                                       "status": "FAIL", "reason": "STL rỗng hoặc không đọc được"})
                    continue
                crossings = geometry.getSelfIntersections()
                volume = geometry.Volume
                row = {"facets": geometry.CountFacets, "closed": geometry.isSolid() and volume > EPS,
                       "non_manifold": geometry.hasNonManifolds(),
                       "self_intersections": len(crossings),
                       "intersection_samples": [
                           {"facets": [left, right], "segment_mm": [xyz(p1), xyz(p2)]}
                           for left, right, p1, p2 in crossings[:8]
                       ],
                       "volume_mm3": volume, "bounds_mm": bounds(geometry.BoundBox)}
                check.compare(f"STL.{name}.closed", int(row["closed"]), 1, relative=0)
                check.compare(f"STL.{name}.non_manifold", int(row["non_manifold"]), 0, relative=0)
                check.compare(f"STL.{name}.self_intersections", len(crossings), 0, relative=0)
            else:
                row = {"valid": geometry.isValid(), "solids": len(geometry.Solids),
                       "volume_mm3": geometry.Volume, "bounds_mm": bounds(geometry.BoundBox)}
                check.compare(f"STEP.{name}.valid", int(row["valid"]), 1, relative=0)
            metrics.setdefault(name, {})["stl" if target is meshes else "step"] = row
        except (RuntimeError, ValueError, OSError) as error:
            check.rows.append({"id": str(path), "status": "FAIL", "reason": str(error)})

    for name, entry in metrics.items():
        step, stl = entry.get("step"), entry.get("stl")
        expected = report.get("geometry", {}).get(name, {})
        if step and "bounds_mm" in expected:
            compare_bounds(check, f"report.{name}.bbox", step["bounds_mm"], expected["bounds_mm"], EPS)
            for key in ("volume_mm3", "solids"):
                check.compare(f"report.{name}.{key}", step[key], expected.get(key),
                              relative=REL_LIMIT if key == "volume_mm3" else 0)
        if step and stl:
            compare_bounds(check, f"STL.{name}.bbox", stl["bounds_mm"], step["bounds_mm"], BBOX_LIMIT)
            check.compare(f"STL.{name}.volume_mm3", stl["volume_mm3"], step["volume_mm3"])
        elif stl or (step and meshes):
            check.block(f"pair.{name}", "Thiếu STEP hoặc STL cùng tên để đối chiếu")
    if not shapes:
        check.block("STEP", "Thiếu STEP, không đo được mặt giải tích")
    if not meshes:
        check.block("STL", "Run chưa có STL")
    for name, entry in report.get("geometry", {}).items():
        if entry.get("step_reimport") == "PASS" and name not in shapes:
            check.block(f"STEP.{name}", "results.json nêu đã xuất nhưng thiếu STEP cùng tên")
    return shapes, metrics


def port_measurements(shape, top, gasket, check, name):
    walls = [face for face in cylinder_faces(shape) if vertical(face)]
    exits = sorted((f for f in walls if abs(f.BoundBox.ZMax - shape.BoundBox.ZMax) < EPS),
                   key=lambda f: f.Surface.Center.x)
    rings = [f.Surface.Radius for f in cylinder_faces(gasket) if vertical(f)] if gasket else []
    is_dual = not name.startswith("single_")
    if len(exits) != (2 if is_dual else 1):
        check.rows.append({"id": f"{name}.ports", "status": "FAIL",
                           "reason": "Sai số cửa ra tại cao độ package", "actual": len(exits)})
        return {}
    labels = ("D", "A") if is_dual else (name[-1],)
    ports = {}
    for key, exit_face in zip(labels, exits, strict=True):
        center = exit_face.Surface.Center
        stack = sorted((f for f in walls if same_xy(f.Surface.Center, center)
                        and f.BoundBox.ZMax > EPS), key=lambda f: f.BoundBox.ZMax)
        if len(stack) < 4:
            check.block(f"{name}.{key}.stack", "Không nhận diện được bốn đoạn đứng cuối")
            continue
        stack = stack[-4:]
        segments = {label: segment(f) for label, f in zip(SEGMENTS, stack, strict=True)}
        branch, seal, carrier, package = stack
        seat_z = seal.BoundBox.ZMin
        port = {
            "center_at_seat_mm": [center.x, center.y, seat_z],
            "center_at_package_exit_mm": [center.x, center.y, package.BoundBox.ZMax],
            "segments": segments,
        }
        if rings:
            for label, face in (("branch", branch), ("carrier", carrier), ("package", package)):
                offset = math.hypot(face.Surface.Center.x - seal.Surface.Center.x,
                                    face.Surface.Center.y - seal.Surface.Center.y)
                port[f"gasket_inner_edge_clearance_to_{label}_mm"] = (
                    min(rings) - face.Surface.Radius - offset
                )
            port["gasket_center_to_inner_edge_mm"] = min(rings)
            port["gasket_center_to_outer_edge_mm"] = max(rings)
            check.compare(f"{name}.{key}.gasket_aperture_mm", segments["seal"]["bore_mm"],
                          2 * min(rings))
        else:
            check.block(f"{name}.{key}.gasket_template", "Thiếu STEP vòng gioăng mic")
        if top:
            seats = [f for f in cylinder_faces(top) if vertical(f)
                     and abs(f.BoundBox.ZMin - seat_z) < EPS and same_xy(f.Surface.Center, center)]
            if len(seats) == 1 and rings:
                port["gasket_outer_edge_to_seat_wall_mm"] = seats[0].Surface.Radius - max(rings)
            material_bores = [f for f in cylinder_faces(top) if vertical(f)
                              and abs(f.BoundBox.ZMax - seat_z) < EPS
                              and same_xy(f.Surface.Center, center)]
            if len(material_bores) == 1:
                check.compare(f"{name}.{key}.bore_STEP_vs_air_mm",
                              2 * material_bores[0].Surface.Radius, segments["branch"]["bore_mm"])
            else:
                check.block(f"{name}.{key}.bore", "Thiếu mặt trụ đồng tâm ở đáy seat")
        ports[key] = port
    return ports


def acoustics(shapes, expected, barbs, check):
    result = {"domains": {}}
    required = ("single_D", "single_A", "B1", "B2") if "B2" in expected or "B2" in shapes else (
        "single_D", "single_A", "dual"
    )
    for name in (*TOPS, *BLANKS):
        shape = shapes.get(name)
        if shape is None:
            if name in required:
                check.block(f"air.{name}", "Thiếu STEP miền khí mang tên quy ước")
            continue
        check.compare(f"air.{name}.connected_solids", len(shape.Solids), 1, relative=0)
        top = shapes.get(TOPS.get(name, "dual_manifold_B2" if "B2" in required else "dual_manifold"))
        row = {"volume_mm3": shape.Volume,
               "cylinders": [segment(face) for face in cylinder_faces(shape)]}
        for part_name, part in (("top", top), ("common_inlet", shapes.get("common_inlet"))):
            if part:
                overlap = shape.common(part).Volume
                row[f"overlap_{part_name}_mm3"] = overlap
                check.compare(f"air.{name}.overlap_{part_name}_mm3", overlap, 0)
        if "blank" not in name:
            row["ports"] = port_measurements(shape, top, shapes.get("seal_template"), check, name)
            face_gasket = (shapes.get("single_face_seal_template") if name.startswith("single_")
                           else shapes.get("face_seal_template"))
            if top and face_gasket:
                row["face_interface"] = face_clearance(shape, top, face_gasket, name, check)
        result["domains"][name] = row

    inlet = barbs.get("common_inlet")
    if inlet:
        for key in ("length_mm", "area_mm2"):
            if f"inlet_{key}" in expected:
                check.compare(f"inlet.{key}", inlet[key], expected[f"inlet_{key}"])
    for label, name in (("A-D", "single_D"), ("A-A", "single_A"), ("B1", "B1"), ("B2", "B2")):
        if name in result["domains"]:
            compare_modular(result["domains"][name], shapes[name], expected.get(label), inlet,
                            label, check)
    if "single_branch_length_mm" in expected:
        for name in ("single_D", "single_A"):
            port = result["domains"].get(name, {}).get("ports", {}).get(name[-1])
            if port:
                check.compare(f"{name}.branch.length_mm", port["segments"]["branch"]["length_mm"],
                              expected["single_branch_length_mm"])
    dual = result["domains"].get("dual", {})
    ports = dual.get("ports", {})
    if len(ports) != 2:
        return result
    for key, port in ports.items():
        reference = expected.get("branches", {}).get(key, {})
        for row in reference.get("segments", []):
            actual = port["segments"].get(row["name"], {})
            for metric in ("length_mm", "area_mm2", "volume_mm3"):
                check.compare(f"dual.{key}.{row['name']}.{metric}", actual.get(metric), row.get(metric))
        reported_length = reference.get("branch_with_seal_pcb_entry_mm")
        if reported_length is not None:
            axial_length = sum(item["length_mm"] for item in port["segments"].values())
            check.compare(f"dual.{key}.stack_length_mm", axial_length, reported_length)
        reported_x = reference.get("plenum_center_to_port_x_mm")
        if reported_x is not None:
            check.compare(f"dual.{key}.center_to_X_origin_mm", abs(port["center_at_seat_mm"][0]),
                          reported_x)

    seat_z = min(port["center_at_seat_mm"][2] for port in ports.values())
    source = shapes["dual"]
    channel = slab(source, 0, seat_z)
    result["dual_channel_to_seats_mm3"] = channel.Volume
    if "b1_channel_volume_mm3" in expected:
        check.compare("B1.channel_volume_mm3", channel.Volume, expected["b1_channel_volume_mm3"])
        b1_plenum(result, source, ports, expected, check)
    for key in ("b2_channel_volume_mm3", "b2_sketch_channel_volume_mm3"):
        if key not in expected:
            continue
        if key.startswith("b2_sketch"):
            sketch = shapes.get("b2_sketch")
            actual = sketch.Volume if sketch else None
        else:
            actual = channel.Volume if "b1_channel_volume_mm3" not in expected else None
        check.compare(f"B2.{key}", actual, expected[key])

    for closed_key in ("A", "D"):
        name = f"dual_blank_{closed_key}"
        blank = shapes.get(name)
        if blank:
            cut_face = ports[closed_key]["segments"]["carrier"]["z_range_mm"][0]
            # Phần bịt chỉ giữ nhánh đứng và lỗ trong gioăng.
            stack = ports[closed_key]["segments"]
            stub = stack["branch"]["volume_mm3"] + stack["seal"]["volume_mm3"]
            remaining = blank.Volume - source.Volume
            removed = stack["carrier"]["volume_mm3"] + stack["package_entry_proxy"]["volume_mm3"]
            result[name] = {"axial_stub_mm3": stub, "carrier_plane_z_mm": cut_face,
                            "blank_minus_dual_mm3": remaining}
            check.compare(f"{name}.removed_tail_mm3", -remaining, removed)
            if closed_key == "A" and "blank_stub_mm3" in expected:
                check.compare(f"{name}.axial_stub_mm3", stub, expected["blank_stub_mm3"])
    return result


def face_clearance(air, top, gasket, name, check):
    b = top.BoundBox
    # Mặt cắt ở nửa chiều dày mẫu gioăng; độ dày tự do không dùng để suy độ nén.
    z = gasket.BoundBox.Center.z
    plane = Part.makePlane(b.XLength + 2, b.YLength + 2, App.Vector(b.XMin - 1, b.YMin - 1, z))
    air_section = air.common(plane)
    seal_section = gasket.common(plane)
    recess = plane.cut(top.common(plane))
    grooves = [face for face in recess.Faces if face.common(seal_section).Area > EPS]
    if air_section.Area <= EPS or seal_section.Area <= EPS or len(grooves) != 1:
        check.block(f"{name}.face_clearance", "Không tách được đường âm và rãnh gioăng trên mặt cắt")
        return {}
    clearance = air_section.distToShape(seal_section)[0]
    land = air_section.distToShape(grooves[0])[0]
    if land <= EPS:
        check.rows.append({"id": f"{name}.face_land", "actual": land, "unit": "mm",
                           "status": "FAIL", "reason": "Rãnh giao trực tiếp đường âm trên mặt cắt"})
    return {"section_z_mm": z, "air_to_face_gasket_mm": clearance,
            "wall_between_air_and_groove_mm": land}


def compare_modular(domain, shape, expected, inlet, label, check):
    if expected is None or not domain.get("ports"):
        return
    check.compare(f"{label}.air_volume_mm3", shape.Volume, expected.get("air_volume_mm3"))
    shared = {"inlet": inlet or {}}
    branches = {}
    for key, port in domain["ports"].items():
        stack = port["segments"]
        branches[key] = {**stack, "vertical": stack["branch"], "single_bore": stack["branch"]}
    if label in ("B1", "B2"):
        split_manifold(domain, shape, shared, branches, label, check)
        for field in ("manifold_volume_mm3", "lower_channel_volume_mm3"):
            check.compare(f"{label}.{field}", domain.get(field), expected.get(field))
    for name, actual, rows in (
        ("shared", shared, expected.get("shared_segments", [])),
        *((key, branch, expected.get("branches", {}).get(key, [])) for key, branch in branches.items()),
    ):
        for row in rows:
            for metric in ("length_mm", "area_mm2", "volume_mm3"):
                check.compare(f"{label}.{name}.{row['name']}.{metric}",
                              actual.get(row["name"], {}).get(metric), row.get(metric))


def split_manifold(domain, shape, shared, branches, label, check):
    ports = domain["ports"]
    seat = min(port["center_at_seat_mm"][2] for port in ports.values())
    spacing = abs(ports["A"]["center_at_seat_mm"][0] - ports["D"]["center_at_seat_mm"][0])
    roofs = [f.BoundBox.ZMax for f in shape.Faces
             if isinstance(f.Surface, Part.Plane) and vertical(f)
             and EPS < f.BoundBox.ZMax < seat - EPS and f.BoundBox.XLength > spacing / 2]
    if not roofs:
        check.block(f"{label}.channel_depth", "Thiếu trần rãnh nằm ngang giữa hai port")
        return
    depth = max(roofs)
    lower = slab(shape, 0, depth)
    b = lower.BoundBox
    domain["lower_channel_depth_mm"] = depth
    domain["manifold_volume_mm3"] = slab(shape, 0, seat).Volume
    domain["lower_channel_volume_mm3"] = lower.Volume
    feed_radius = shared["inlet"].get("bore_mm", 0) / 2
    if label == "B2":
        feeds = [f.Surface.Radius for f in cylinder_faces(lower) if vertical(f)
                 and same_xy(f.Surface.Center, App.Vector(0, 0, 0))]
        if len(set(feeds)) == 1:
            feed_radius = feeds[0]
        else:
            check.block("B2.junction", "Không nhận diện được mặt trụ giao ở gốc XY")
            return
    if feed_radius <= EPS:
        check.block(f"{label}.junction", "Không có đường kính để lấy biên vùng giao")
        return

    def split(left, right, length):
        lo, hi = sorted((left, right))
        clip = Part.makeBox(hi - lo, b.YLength + 2, depth,
                            App.Vector(lo, b.YMin - 1, 0))
        volume = lower.common(clip).Volume
        return {"length_mm": length, "area_mm2": volume / length, "volume_mm3": volume}

    shared["junction"] = split(-feed_radius, feed_radius, depth)
    total = shared["junction"]["volume_mm3"]
    for key, port in ports.items():
        x = port["center_at_seat_mm"][0]
        r = port["segments"]["branch"]["bore_mm"] / 2
        start = math.copysign(feed_radius, x)
        elbow = x - math.copysign(r, x)
        outer = (b.XMin if x < 0 else b.XMax) + math.copysign(1, x)
        branches[key]["lateral"] = split(start, elbow, abs(elbow - start))
        branches[key]["elbow"] = split(elbow, outer, r + depth / 2)
        vertical_length = port["center_at_seat_mm"][2] - depth
        vertical_area = math.pi * r**2
        # B-rep có thể gộp thành trụ từ khuỷu lên seat; mặt trần tách hai đoạn.
        branches[key]["vertical"] = {"length_mm": vertical_length, "area_mm2": vertical_area,
                                     "volume_mm3": vertical_length * vertical_area}
        total += branches[key]["lateral"]["volume_mm3"] + branches[key]["elbow"]["volume_mm3"]
    domain["shared_segments"] = shared
    domain["branches"] = branches
    check.compare(f"{label}.lower_channel_volume_partition_mm3", total, lower.Volume)


def b1_plenum(result, source, ports, expected, check):
    height = min(p["segments"]["branch"]["z_range_mm"][0] for p in ports.values())
    plenum = slab(source, 0, height)
    b = plenum.BoundBox
    plane = Part.makePlane(b.YLength + 2, b.ZLength + 2,
                           App.Vector(0, b.YMin - 1, b.ZMin - 1),
                           App.Vector(1, 0, 0), App.Vector(0, 1, 0))
    section = plenum.common(plane)
    result["B1_plenum"] = {"volume_mm3": plenum.Volume, "mid_section_area_mm2": section.Area,
                          "extent_x_mm": b.XLength, "depth_mm": b.ZLength}
    for actual, reference in (("volume_mm3", "plenum_volume_mm3"),
                              ("mid_section_area_mm2", "plenum_area_mm2")):
        check.compare(f"B1.{reference}", result["B1_plenum"][actual], expected.get(reference))


def check_port_datums(air, report, check):
    settings = report.get("parameters", {})
    spacing = settings.get("PortSpacing", {}).get("value")
    top = settings.get("TopT", {}).get("value")
    depth = settings.get("SeatDepth", {}).get("value")
    for name, domain in air.get("domains", {}).items():
        for key, port in domain.get("ports", {}).items():
            x, y, z = port["center_at_seat_mm"]
            x_ref = 0 if name.startswith("single_") else (
                spacing * (-0.5 if key == "D" else 0.5) if spacing is not None else None
            )
            if x_ref is not None:
                check.compare(f"{name}.{key}.center_X_mm", x, x_ref, relative=0)
            check.compare(f"{name}.{key}.center_Y_mm", y, 0, relative=0)
            if top is not None and depth is not None:
                check.compare(f"{name}.{key}.seat_Z_mm", z, top - depth, relative=0)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True,
                               allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path, help="Run CAD nguồn, chỉ đọc")
    parser.add_argument("--out", type=Path, help="Run mới, mặc định cạnh run nguồn")
    args = parser.parse_args()
    source = args.run.resolve()
    if not source.is_dir():
        parser.error(f"Không tìm thấy run nguồn: {source}")
    started = datetime.now(timezone.utc)
    out = (args.out or source.parent / (started.strftime("%Y%m%dT%H%M%SZ")
                                        + "_M2_PRINT_PREP_independent")).resolve()
    if out == source or source in out.parents:
        parser.error("Run đầu ra phải nằm ngoài run nguồn")
    out.mkdir(exist_ok=False)
    inputs = [fingerprint(path) for path in sorted(source.rglob("*")) if path.is_file()
              and (path.name in ("results.json", "manifest.json")
                   or path.suffix.lower() in (".stp", ".step", ".stl"))]
    checker = Path(__file__).resolve()
    repo = checker.parents[3]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    check = Check()
    results_file = source / "results.json"
    report = {}
    if results_file.is_file():
        try:
            report = json.loads(results_file.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError) as error:
            check.block("results.json", str(error))
    else:
        check.block("results.json", "Thiếu báo cáo của CAD để đối chiếu")
    shapes, metrics = inventory(source, report, check)
    barbs = {}
    for name in ("common_inlet", "coupon_barb_v3", "coupon_barb_v2"):
        if name in shapes:
            try:
                barbs[name] = barb(shapes[name])
            except (ValueError, RuntimeError) as error:
                check.block(f"{name}.wall", str(error))
    for name, parameter in {
        "common_inlet": "Bore", "coupon_barb_v3": "Bore", "coupon_barb_v2": "LegacyCouponBore",
    }.items():
        if name in barbs:
            expected = report.get("parameters", {}).get(parameter, {}).get("value")
            if expected is not None:
                check.compare(f"{name}.bore_mm", barbs[name]["bore_mm"], expected)
    if "common_inlet" in barbs and "barb_wall_mm" in report.get("checks", {}):
        check.compare("common_inlet.wall_min_mm", barbs["common_inlet"]["wall_min_mm"],
                      report["checks"]["barb_wall_mm"])
    try:
        air = acoustics(shapes, report.get("acoustic_geometry", {}), barbs, check)
        check_port_datums(air, report, check)
    except (ValueError, RuntimeError) as error:
        check.block("air.geometry", str(error))
        air = {}
    counts = {status: sum(row["status"] == status for row in check.rows)
              for status in ("PASS", "FAIL", "BLOCKED")}
    outcome = "FAIL" if counts["FAIL"] else ("CONDITIONAL" if counts["BLOCKED"] else "PASS")
    results = out / "results.json"
    write_json(results, {"outcome": outcome, "counts": counts, "geometry": metrics,
                         "barbs": barbs, "air": air, "comparisons": check.rows})
    write_json(out / "manifest.json", {
        "run_id": out.name, "test_id": "M2_PRINT_PREP", "evidence_level": "TOOL_CHECK",
        "started_utc": started.isoformat(), "command": [sys.executable, *sys.argv],
        "version": {"FreeCAD": App.Version(), "OCC": Part.OCC_VERSION, "Python": sys.version},
        "commit": commit, "checker": fingerprint(checker), "source_run": str(source),
        "inputs": inputs, "outputs": [fingerprint(results)], "outcome": outcome, "counts": counts,
        "parameters": {"relative_limit": REL_LIMIT, "step_abs_tol": EPS,
                       "stl_bbox_limit_mm": BBOX_LIMIT, "datum": "mm, Z=0 tại mặt ghép"},
        "limitations": [
            "STEP cần mặt giải tích; bốn đoạn cuối port đứng theo ICD M-W1.",
            "V của vùng giao lấy từ B-rep nguyên khối; V bao trụ cắt giao không cộng dồn.",
            "Wall min định lượng cho barb và dải cục bộ B1; chưa dò mọi bề mặt của part.",
            "Mesh.isSolid là kiểm kín topo; rò khí và fit cần coupon hoặc mẫu thật.",
        ],
    })
    print(f"{outcome} {counts} · {results}")
    return 2 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
