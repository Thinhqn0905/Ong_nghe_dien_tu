"""Kiểm lắp, sweep hình học và đọc lại file preview."""

import csv
from itertools import combinations
import math


def verify_assemblies(app, part, p, parts, refs, air, centers, offsets=None, fault=None):
    offsets = offsets or ((0, 0), (0, 0))
    tol = p["ModelTolerance"]
    top = p["TopT"]
    board_z = top + p["BoardGap"]
    seat_z = top - p["SeatDepth"]
    ends = {
        "A-D": ("single_top", "single_D", ("D",)),
        "A-A": ("single_top", "single_A", ("A",)),
        "B": ("dual_manifold_B2", "B2", ("D", "A")),
        "B1": ("dual_manifold_B1", "B1", ("D", "A")),
    }
    if fault:
        ends = {"B": ends["B"]}
    elif any(offsets[0]) or any(offsets[1]):
        del ends["B1"]
    vector = app.Vector

    def box(w, l, h, x, y, z):
        return part.makeBox(w, l, h, vector(x-w/2, y-l/2, z))

    def cyl(d, h, x, y, z):
        return part.makeCylinder(d/2, h, vector(x, y, z))

    def moved(shape, xyz):
        copy = shape.copy()
        copy.translate(vector(*xyz))
        return copy

    def overlap(a, b):
        if not a.BoundBox.intersect(b.BoundBox):
            return 0.0
        return a.common(b).Volume

    def row(identifier, case, expected, actual, passed, unit="", scope="TOOL_CHECK"):
        return {"id": identifier, "configuration": case, "expected": expected, "actual": actual,
                "unit": unit, "outcome": "PASS" if passed else "FAIL", "evidence": scope}

    checks = []
    assemblies = {}
    for case, (top_name, air_name, keys) in ends.items():
        dual = len(keys) == 2
        items = {}

        def place(name, origin, x=0, y=0, z=0):
            xyz = (x, y, z)
            source = parts[origin] if origin in parts else refs[origin]
            items[name] = (moved(source, xyz), origin, xyz)

        place("base", "common_inlet", *offsets[0])
        place("top", top_name)
        place("face_seal", "seal_interface" if dual else "seal_interface_single")
        solid_items = {name: item[0] for name, item in items.items()}
        hardware = {}
        routes = {}
        aperture_path = None
        alignment = []
        gasket = []
        contact = []
        pad_areas = []
        hardware_fit = []
        clearance = []
        stub_z = air[air_name].BoundBox.ZMin
        inlet_offset = offsets[0]
        tol_edge = p["AlignMargin"] if any(offsets[0]) or any(offsets[1]) else 0
        for key in keys:
            x = centers[key] if dual else 0
            region = centers[key]
            board_t = p[f"CarrierT_{key}"]
            dx, dy = offsets[1]
            package_dx, package_dy = dx, dy
            if fault == "port_offset" and key == "A":
                package_dx += 2*p["AlignMargin"] + 0.10
            drift = (p["SeatDia"]-p["GasketOD"])/2 if tol_edge else 0
            shift = math.hypot(dx, dy)
            drift_x, drift_y = (-drift*dx/shift, -drift*dy/shift) if shift else (0, 0)
            gasket_d = 1.8 if fault == "gasket_obstruction" and key == "A" else p["GasketID"]
            place(f"mount_{key}", "digital_mount" if key == "D" else "analog_mount", x)
            place(f"carrier_{key}", f"carrier_{key}", x-region+dx, dy)
            place(f"package_{key}", f"package_{key}", x-region+dx+package_dx, dy+package_dy)
            place(f"seal_{key}", f"seal_{key}", x-region+drift_x, drift_y)
            if gasket_d != p["GasketID"]:
                gasket_outer = cyl(p["GasketOD"], board_z-seat_z, x+drift_x, drift_y, seat_z)
                reduced = gasket_outer.cut(cyl(gasket_d, board_z-seat_z, x+drift_x, drift_y, seat_z))
                items[f"seal_{key}"] = (reduced, None, (0, 0, 0))
            hole = p[f"CarrierHole_{key}"]
            mic = p[f"MicPort_{key}"]
            bore = p[f"BranchBore_{key}"] if dual else p["SingleBore"]
            port_margin = (hole-mic)/2-math.hypot(package_dx, package_dy)
            gasket_margin = (gasket_d-hole)/2-math.hypot(dx-drift_x, dy-drift_y)
            bore_margin = (bore-hole)/2-math.hypot(dx, dy)
            alignment.append(min(port_margin, bore_margin))
            gasket.append(gasket_margin)
            seal_shape = items[f"seal_{key}"][0]
            plane = part.makePlane(p["DeckW"]*2, p["DeckL"]*2,
                                   vector(-p["DeckW"], -p["DeckL"], seat_z+tol))
            seat_land = seal_shape.section(plane)
            land = min((p["GasketOD"]-gasket_d)/2,
                       (p["GasketOD"]-bore)/2-math.hypot(drift_x, drift_y),
                       (min(p["CarrierD"], p["CarrierX_A"], p["CarrierY_A"])-p["GasketOD"])/2
                       - math.hypot(dx-drift_x, dy-drift_y))
            contact.append(land if len(seat_land.Edges) == 2 else -1)
            carrier_shape = items[f"carrier_{key}"][0]
            for side in (-1, 1):
                px = x + side*p["SupportX"]
                for z in (board_z, board_z+board_t-tol):
                    pad = box(p["SupportW"], p["SupportL"], tol, px, 0, z)
                    pad_areas.append(overlap(pad, carrier_shape)/tol)

            if aperture_path is None:
                low_clip = box(2*p["DeckW"], 2*p["DeckL"], seat_z-stub_z, 0, 0, stub_z)
                top_clip = box(2*p["DeckW"], 2*p["DeckL"], seat_z, 0, 0, 0)
                core = air[air_name].common(top_clip)
                inlet = cyl(p["Bore"], -stub_z, *inlet_offset, stub_z)
                aperture_path = [inlet, core.common(low_clip)]
            aperture_path.extend([
                cyl(gasket_d, board_z-seat_z, x+drift_x, drift_y, seat_z),
                cyl(hole, board_t, x+dx, dy, board_z),
                cyl(mic, p["PortEntry"], x+dx+package_dx, dy+package_dy, board_z+board_t),
            ])

            sign = 1 if key == "D" or fault == "harness_collision" else -1
            route_x = 0 if fault == "harness_collision" else x
            ear_end = p["DeckL"]/2+p["TabReach"]
            tied = p[f"Wire{key}"]
            wire_z = board_z + board_t
            bend = p["WireBend"]
            housing_y = sign*(ear_end+bend+p["HousingDepth"]/2)
            wire_start = p["WireStart"]
            wire = box(tied, ear_end+bend-wire_start, p["WireH"], route_x,
                       sign*(wire_start+ear_end+bend)/2, wire_z)
            housing_w = p["XHP6Width" if key == "D" else "XHP8Width"]
            header_w = p["XH6Width" if key == "D" else "XH8Width"]
            header = box(header_w, p["XHDepth"], p["XHHeight"], route_x, housing_y, 0)
            plug_bottom = p["XHMated"] - p["HousingHeight"]
            housing = box(housing_w, p["HousingDepth"], p["HousingHeight"], route_x, housing_y, plug_bottom)
            stroke_h = p["HousingHeight"] + p["UnplugTravel"]
            stroke = box(housing_w+2*p["FingerClear"], p["HousingDepth"]+2*p["FingerClear"],
                         stroke_h, route_x, housing_y, plug_bottom)
            bend_zone = box(tied, bend, bend+p["WireH"], route_x, sign*(ear_end+bend/2), wire_z)
            routes[key] = {"wire": wire, "housing": housing, "header": header,
                           "extraction": stroke, "bend": bend_zone}
            if key == "A":
                routes[key]["A1_proxy"] = moved(refs["A1_allocation_TBD"], (x-region, 0, 0))
            clearance.append(p["TieX"]-p["TieHole"]/2-tied/2)

            for sign_x in (-1, 1):
                sx, sy = x+sign_x*p["ClampX"], sign_x*p["ClampY"]
                shaft = cyl(2.5, p["PilotDepth"]+p["BoardGap"]+board_t+p["ClampLipT"],
                            sx, sy, top-p["PilotDepth"])
                head = cyl(p["ClampHeadOD"], p["ClampHeadH"], sx, sy, wire_z+p["ClampLipT"])
                side = "left" if sign_x < 0 else "right"
                hardware[f"clamp_screw_{key}_{side}"] = shaft.fuse(head)
                thread = math.pi/4*(2.5**2-p["PilotDia"]**2)*p["PilotDepth"]
                hardware_fit.append(abs(overlap(shaft, solid_items["top"])-thread))

        for i, (x, y) in enumerate(((-p["InterfaceX"], -p["InterfaceY"]),
                                    (p["InterfaceX"], -p["InterfaceY"]),
                                    (-p["InterfaceX"], p["InterfaceY"]))):
            z = -p["BaseT"]
            base_x, base_y = x+offsets[0][0], y+offsets[0][1]
            off = math.hypot(*offsets[0])
            # Trục vít nằm giữa hai lỗ lệch tâm.
            shaft = cyl(p["InterfaceScrew"], top-z, (x+base_x)/2, (y+base_y)/2, z)
            washer = cyl(p["InterfaceWasherOD"], p["WasherH"], x, y, top)
            nut = cyl(p["NutOD"], p["NutH"], base_x, base_y, z-p["NutH"])
            hardware[f"interface_screw_{i}"] = shaft.multiFuse([washer, nut]).removeSplitter()
            hardware_fit.append(max(0, (off+p["InterfaceScrew"]-p["InterfaceHole"])/2))

        solid_items = {name: item[0] for name, item in items.items()}
        collisions = [(a, b, overlap(solid_items[a], solid_items[b]))
                      for a, b in combinations(solid_items, 2)]
        hardware_collisions = []
        for label, shape in hardware.items():
            for target, target_shape in solid_items.items():
                if label.startswith("clamp_screw") and target == "top":
                    continue
                hardware_collisions.append(overlap(shape, target_shape))
        hardware_collisions.extend(overlap(a, b) for a, b in combinations(hardware.values(), 2))
        max_col = max([item[2] for item in collisions] + hardware_collisions)
        hit = [f"{a}/{b}: {v:.5f}" for a, b, v in collisions if v > tol]
        checks.append(row("collision", case, f"≤ {tol} ngoài vùng ren pilot",
                          f"{max_col:.9g}" + (f" ({', '.join(hit)})" if hit else ""), max_col <= tol, "mm³"))
        checks.append(row("fasteners", case, "≤ tol; ren M2.5 intentional; M3 hở",
                          max(hardware_fit), max(hardware_fit) <= tol))
        checks.append(row("port_alignment", case, "Dư bán kính ≥ 0", min(alignment),
                          min(alignment) >= -1e-10, "mm"))
        checks.append(row("gasket_open", case, "Dư bán kính > 0", min(gasket), min(gasket) > 0, "mm"))
        lower_width = (p["PlenumW"] if case == "B1" else
                       max(p["B2Inlet"], p["B2Width"], p["BranchBore_D"], p["BranchBore_A"])
                       if dual else p["SingleBore"])
        face_land = (p["FaceSealID"]-lower_width)/2-p["FaceSealClear"]
        checks.append(row("seal_land_360", case, "Vòng tỳ liên tục; bề rộng > 0",
                          min(face_land, *contact), min(face_land, *contact) > 0, "mm"))
        checks.append(row("pcb_pad_contact", case, f"≥ {p['SupportContactMin']} trên từng cữ và gờ",
                          min(pad_areas), min(pad_areas) >= p["SupportContactMin"], "mm²"))

        probe = aperture_path[0].multiFuse(aperture_path[1:]).removeSplitter()
        blockers = list(solid_items.values())
        if fault == "blocked_branch" and case == "B":
            blockers.append(cyl(p["BranchBore_A"], 0.4, centers["A"], 0, seat_z-0.8))
        free = probe.cut(tuple(blockers)).removeSplitter()
        inlet_sample = cyl(p["Bore"]/2, 0.1, *inlet_offset, stub_z)
        connected = [s for s in free.Solids if overlap(s, inlet_sample) > tol]
        checks.append(row("air_domain", case, "Một solid nối inlet", len(free.Solids),
                          free.isValid() and len(free.Solids) == len(connected) == 1))
        for i, key in enumerate(keys):
            terminal = aperture_path[4+3*i]
            reach = max((overlap(s, terminal)/terminal.Volume for s in connected), default=0)
            checks.append(row(f"inlet_to_{key}", case, "1 solid tới port; toàn thể tích cửa proxy", reach,
                              len(connected) == 1 and reach > 1-1e-6))

        harness_hits = []
        extraction_hits = []
        for key, route in routes.items():
            other = [shape for other_key, path in routes.items() if other_key != key
                     for kind, shape in path.items() if kind != "extraction"]
            obstacles = list(solid_items.values()) + list(hardware.values()) + other
            if "A1_proxy" in route:
                obstacles.append(route["A1_proxy"])
            harness_hits.extend(overlap(route[kind], s) for kind in ("wire", "bend", "housing", "header")
                                for s in obstacles)
            if fault == "unplug_blocked" and key == "D":
                b = route["extraction"].BoundBox
                obstacles.append(box(b.XLength, b.YLength, 1, b.Center.x, b.Center.y, b.ZMax-2))
            extraction_hits.extend(overlap(route["extraction"], s) for s in obstacles)
        checks.append(row("harness", case, f"Giao ≤ {tol}; hở tai > 0", max(harness_hits),
                          max(harness_hits) <= tol and min(clearance) > 0, "mm³"))
        checks.append(row("unplug", case, f"Giao hành trình ≤ {tol}", max(extraction_hits),
                          max(extraction_hits) <= tol, "mm³"))
        assemblies[case] = {"items": items, "hardware": hardware, "routes": routes, "air": free}

    for key, x in centers.items():
        plug = moved(parts["blank_insert"], (x, 0, 0))
        passage = cyl(p["GasketID"], p["ClampLipT"], x, 0, board_z)
        if fault == "plug_leak":
            plug = plug.cut(cyl(1, p["ClampLipT"], x, 0, board_z))
        leak = passage.cut(plug).Volume
        seal_contact = min(p["SeatDia"], p["GasketOD"])-p["GasketID"]
        opposite = "D" if key == "A" else "A"
        nominal = assemblies["B"]
        collisions = max(overlap(plug, nominal["items"][name][0])
                         for name in ("base", "top", f"seal_{key}", f"carrier_{opposite}",
                                      f"mount_{opposite}", f"package_{opposite}"))
        stub = air["B2"].common(cyl(p["BranchBore_"+key], seat_z-p["B2Depth"], x, 0, p["B2Depth"])).Volume
        stub += math.pi/4*p["GasketID"]**2*(board_z-seat_z)
        checks.append(row(f"blank_{key}", "B", "Rò hình học và giao ≤ tol; vòng phủ > 0",
                          leak, max(leak, collisions) <= tol and seal_contact > 0, "mm³"))
        checks.append(row(f"blank_stub_{key}", "B", "Thể tích đứng + gioăng > 0", stub, stub > 0, "mm³"))
    return checks, assemblies


def verify_exports(step, stl, expected, mesh_module, mesher):
    linear, angular = 0.005, 0.20
    mesh = mesher.meshFromShape(Shape=step, LinearDeflection=linear,
                                AngularDeflection=angular, Relative=False)
    mesh.write(str(stl))
    imported = mesh_module.Mesh(str(stl))
    b = imported.BoundBox
    bounds = [b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax]
    bbox_error = max(abs(a-b) for a, b in zip(bounds, expected["bounds_mm"]))
    error = abs(imported.Volume-step.Volume)/step.Volume
    self_intersection = imported.hasSelfIntersections()
    nonmanifold = imported.hasNonManifolds()
    components = imported.countComponents()
    watertight = imported.isSolid()
    return {
        "facets": imported.CountFacets, "components": components, "watertight": watertight,
        "linear_deflection_mm": linear, "angular_deflection_rad": angular,
        "nonmanifold": nonmanifold, "self_intersections": self_intersection,
        "bounds_mm": bounds, "bbox_error_mm": bbox_error, "volume_mm3": imported.Volume,
        "relative_volume_error": error, "result": "PASS" if (
            not self_intersection and not nonmanifold and watertight
            and components == expected["solids"] and bbox_error <= 0.02 and error < 0.01) else "FAIL",
    }


def verify_tolerance_limits(rows):
    def bound(name, edge):
        return float(rows[name][edge])

    def result(configurations, name, expected, actual, unit, passed):
        return {"case": "csv_extrema", "configuration": configurations, "id": name,
                "expected": expected, "actual": round(actual, 9), "unit": unit,
                "outcome": "PASS" if passed else "FAIL", "evidence": "DERIVED"}

    drift = bound("AlignMargin", "max")
    checks = []
    for key in ("D", "A"):
        margin = (bound(f"CarrierHole_{key}", "min") - bound(f"MicPort_{key}", "max"))/2 - drift
        checks.append(result(f"A-{key}/B2", f"package_to_carrier_{key}", "≥ 0", margin, "mm",
                             margin >= -1e-10))
    for seal, names in (("mic", ("SeatDepth", "BoardGap")), ("interface", ("FaceSealDepth",))):
        for edge, gap_edge in (("min", "max"), ("max", "min")):
            gap = sum(bound(name, gap_edge) for name in names)
            compression = 100 * (1 - gap/bound("GasketFree", edge))
            low, high = bound("CompressionMin", "min"), bound("CompressionMax", "max")
            checks.append(result("A-D/A-A/B2", f"{seal}_compression_{edge}", f"{low:g}–{high:g}",
                                 compression, "%", low <= compression <= high))
    return checks


def verify_sweep(rows, p, check, evaluate, nominal_only=False):
    bundles = {
        "acoustics_min": ("Bore-", "BarbTip-", "BranchBore_A-", "BranchBore_D-", "B2Width-",
                          "B2Depth-", "B2Inlet-", "SingleBore-", "CarrierHole_A-", "CarrierHole_D-",
                          "MicPort_A+", "MicPort_D+", "PortEntry-", "AlignMargin+"),
        "acoustics_max": ("Bore+", "BarbTip-", "BranchBore_A+", "BranchBore_D+", "B2Width+",
                          "B2Depth+", "B2Inlet+", "SingleBore+", "CarrierHole_A+", "CarrierHole_D+",
                          "MicPort_A-", "MicPort_D-", "PortEntry+", "AlignMargin+", "FaceSealID-",
                          "FaceSealClear+", "GasketID-", "GasketOD-", "SeatDia+"),
        "registration_tight": ("Bore+", "B2Inlet-", "SingleBore-", "BranchBore_A-", "BranchBore_D-",
                               "CarrierHole_A+", "CarrierHole_D+", "GasketID-", "GasketOD-", "SeatDia+",
                               "AlignMargin+", "InterfaceHole-"),
        "compression_min": ("GasketFree-", "SeatDepth+", "BoardGap+", "FaceSealDepth+"),
        "compression_max": ("GasketFree+", "SeatDepth-", "BoardGap-", "FaceSealDepth-"),
        "packaging_min_clearance": ("PortSpacing-", "DeckW-", "DeckL-", "ClampX+", "ClampL+",
                                   "ClampFootW+", "ClampHole-", "SupportX+", "SupportL+",
                                   "CarrierD-", "CarrierX_A-", "InterfaceX+", "InterfaceY-",
                                   "InterfaceHole-", "WireD+", "WireA+", "WireH+", "WireBend+",
                                   "UnplugTravel+", "TieX-", "TieHole+", "TabReach-",
                                   "PackageX+", "PackageY+", "PackageT_D+", "PackageT_A+"),
        "packaging_structure": ("PortSpacing+", "DeckW-", "DeckL-", "InterfaceY+", "ClampX-",
                                "ClampL-", "ClampY+", "ClampFootW-", "ClampHole+", "CarrierD+",
                                "CarrierX_A+", "CarrierY_A+", "CarrierT_D+", "CarrierT_A-",
                                "TopT-", "PilotDepth+", "PilotDia+", "BaseT-"),
    }
    negative = {
        "W1_port_A": ({"CarrierHole_A": 1.9, "MicPort_A": 1.55, "AlignMargin": 0.2}, "Lỗ PCB che"),
        "W1_port_A_datasheet": ({"CarrierHole_A": 1.9, "MicPort_A": 1.6, "AlignMargin": 0.2}, "Lỗ PCB che"),
        "W1_low_compression": ({"GasketFree": 1.2, "BoardGap": 0.85, "SeatDepth": 0.25}, "Nén gioăng"),
        "gasket_overcompression": ({"GasketFree": 1.4}, "Nén gioăng"),
        "thin_wall": ({"Bore": 2.6}, "Thành barb"),
    }
    output = []
    for name, (patch, trigger) in negative.items():
        try:
            check(p | patch)
            actual = "Không phát hiện"
        except ValueError as error:
            actual = str(error)
        output.append({"case": name, "overrides": patch, "actual": actual,
                       "outcome": "FAIL" if trigger in actual else "PASS", "detected": trigger in actual})
    if nominal_only:
        return output
    for name, terms in bundles.items():
        patch = {term[:-1]: float(rows[term[:-1]]["min" if term[-1] == "-" else "max"])
                 for term in terms}
        values = p | patch
        try:
            scalar = check(values)
        except ValueError as error:
            output.append({"case": name, "overrides": patch, "outcome": "FAIL", "actual": str(error)})
            continue
        d = values["AlignMargin"]
        offset = (d, 0) if name.endswith("_min") else (d/math.sqrt(2), d/math.sqrt(2))
        cases = evaluate(values, (offset, offset), None)
        output.append({"case": name, "overrides": patch, "offset_mm": offset, "checks": cases,
                       "scalar": scalar, "outcome": "PASS" if all(c["outcome"] == "PASS" for c in cases) else "FAIL"})
    for fault, target in (("port_offset", "port_alignment"), ("gasket_obstruction", "gasket_open"),
                          ("harness_collision", "harness"), ("blocked_branch", "inlet_to_A"),
                          ("plug_leak", "blank_A"), ("unplug_blocked", "unplug")):
        cases = evaluate(p, None, fault)
        detected = any(c["id"] == target and c["outcome"] == "FAIL" and c["configuration"] == "B"
                       for c in cases)
        output.append({"case": fault, "checks": cases, "expected_guard": target,
                       "outcome": "FAIL" if detected else "PASS", "detected": detected})
    return output


def write_matrix(path, checks):
    columns = ("case", "configuration", "id", "expected", "actual", "unit", "outcome", "evidence")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        writer.writerows(checks)
