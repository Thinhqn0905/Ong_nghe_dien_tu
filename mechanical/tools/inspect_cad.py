"""Đo CAD tham chiếu cục bộ bằng FreeCAD headless và NumPy."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from shutil import copyfile
from zipfile import ZipFile


MODELS = {
    "M01-body-step": "Stethogram/Inline Mic Capped v4.step",
    "M01-body-stl": "Stethogram/Inline Mic Capped v4.stl",
    "M01-insert-step": "Stethogram/Mic Insert v3.step",
    "M01-insert-stl": "Stethogram/Mic Insert v3.stl",
    "M02-case": "Fioscope_3d_print_v1/Microphone_case.stl",
    "M02-lid": "Fioscope_3d_print_v1/Microphone_lid.stl",
    "M03-tpu": "Digital-Stethoscope/3d_models/TPU_Stethoscope_Connection.stl",
}
ARCHIVES = ("Stethogram/Inline Mic Capped v4.f3d", "Stethogram/Mic Insert v3.f3d")
SOURCE_COMMITS = {
    "Stethogram": "a13cefb8d09e1cca9bb6cc5093f7140df04ecf08",
    "Fioscope_3d_print_v1": "6ac14b0f8c82d904bbc8e4d8c52574d4be721dfe",
    "Digital-Stethoscope": "87e166cad1448f33b31070ce16ef5e1ef4e85d4f",
}

# Trục ống, tâm theo hai trục còn lại, vị trí đo và đoạn tích phân.
PROFILES = {
    "M01-body-stl": (1, (-0.00351, 20), (-20, 0, 3, 9, 14), (-22.6206455, 2.2663546, 15.2663546)),
    "M01-insert-step": (1, (0, 0), (0.1, 5, 10.2, 11, 18, 35), (0, 10.3, 36)),
    "M01-insert-stl": (1, (0, 0), (0.1, 5, 10.2, 11, 18, 35), (0, 10.3, 36)),
    "M02-case": (2, (-18.5, -20), (5, 18, 20, 22, 23, 25), (0, 19, 22.25, 26.3)),
    "M02-lid": (2, (-9, 0), (1, 3.3), (0, 2.9, 3.7)),
    "M03-tpu": (2, (0, -47), (-26, -21.2, -18, -15, -10, -7), (-27, -21, -16, -6)),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_models(root, deflection):
    import FreeCAD
    import Mesh
    import Part

    result = {"freecad": FreeCAD.Version(), "models": {}, "archives": {}}
    for name, relative in MODELS.items():
        path = root / relative
        record = {"path": relative, "sha256": sha256(path)}
        if path.suffix == ".step":
            shape = Part.read(str(path))
            if shape.isNull():
                result["models"][name] = dict(record, status="BLOCKED", reason="STEP trả về shape rỗng")
                continue
            vertices, faces = shape.tessellate(deflection)
            record.update(
                valid=shape.isValid(),
                solids=len(shape.Solids),
                solid_volume_mm3=shape.Volume,
                analytic_cylinders=[
                    {"diameter": 2 * face.Surface.Radius,
                     "axis": tuple(face.Surface.Axis),
                     "center": tuple(face.Surface.Center),
                     "bounds": [getattr(face.BoundBox, key) for key in
                                ("XMin", "YMin", "ZMin", "XMax", "YMax", "ZMax")]}
                    for face in shape.Faces if isinstance(face.Surface, Part.Cylinder)
                ],
                axial_circles=[
                    {"diameter_mm": 2 * edge.Curve.Radius,
                     "center_mm": tuple(edge.Curve.Center)}
                    for edge in shape.Edges if isinstance(edge.Curve, Part.Circle)
                ],
            )
        else:
            mesh = Mesh.Mesh(str(path))
            vertices, faces = mesh.Topology
            record.update(closed=mesh.isSolid(),
                          solid_volume_mm3=mesh.Volume if mesh.isSolid() else None)
        box = shape.BoundBox if path.suffix == ".step" else mesh.BoundBox
        record["bounds_mm"] = [
            [getattr(box, axis + limit) for axis in "XYZ"]
            for limit in ("Min", "Max")
        ]
        record["vertices"] = [tuple(point) for point in vertices]
        record["faces"] = faces
        result["models"][name] = record
    for relative in ARCHIVES:
        path = root / relative
        with ZipFile(path) as archive:
            result["archives"][relative] = {
                "sha256": sha256(path), "zip_integrity": archive.testzip() is None,
                "members": archive.namelist(),
            }
    return result


def cut_segments(triangles, axis, position):
    import numpy as np

    plane_distance = triangles[:, :, axis] - position
    crossing = (plane_distance.min(axis=1) <= 0) & (plane_distance.max(axis=1) > 0)
    points = triangles[crossing]
    distances = plane_distance[crossing]
    following = np.roll(distances, -1, axis=1)
    rows, edges = np.nonzero((distances > 0) != (following > 0))
    start = points[rows, edges]
    end = points[rows, (edges + 1) % 3]
    fraction = distances[rows, edges] / (distances - following)[rows, edges]
    intersections = start + (end - start) * fraction[:, None]
    segments = np.delete(intersections.reshape(-1, 2, 3), axis, axis=2)
    return segments[np.linalg.norm(segments[:, 1] - segments[:, 0], axis=1) > 1e-12]


def radial_section(triangles, axis, position, center, rays):
    import numpy as np

    section = cut_segments(triangles, axis, position) - center
    angles = 2 * np.pi * (np.arange(rays) + 0.37) / rays
    bearing = np.array([np.cos(angles), np.sin(angles)]).T
    starts = section[:, 0]
    edges = section[:, 1] - starts
    def cross(a, b):
        return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    with np.errstate(divide="ignore", invalid="ignore"):
        denominator = cross(bearing[:, None], edges)
        distance = cross(starts, edges) / denominator
        fraction = cross(starts, bearing[:, None]) / denominator
    valid = (distance > 0) & (fraction >= 0) & (fraction < 1)
    if not np.all(valid.sum(axis=1) == 2):
        raise ValueError(f"Tiết diện tại {position:g} mm thiếu cặp thành trong/ngoài")
    radii = np.sort(distance[valid].reshape(rays, 2), axis=1)
    inner, outer = radii.T
    opposite = rays // 2
    diameters = inner + np.roll(inner, opposite)
    outer_diameters = outer + np.roll(outer, opposite)
    return {
        "inner_diameter_range_mm": [float(diameters.min()), float(diameters.max())],
        "outer_diameter_range_mm": [float(outer_diameters.min()), float(outer_diameters.max())],
        "radial_wall_range_mm": [float((outer - inner).min()), float((outer - inner).max())],
        "open_area_mm2": float(np.pi * np.mean(inner**2)),
    }


def measure_profile(name, triangles):
    import numpy as np

    axis, center, stations, boundaries = PROFILES[name]
    samples = {str(z): radial_section(triangles, axis, z + 1e-6, center, 144)
               for z in stations}
    if name.endswith("-step"):
        return {"axis": "XYZ"[axis], "center_mm": center, "stations": samples}
    volumes = []
    for start, end in zip(boundaries, boundaries[1:]):
        estimates = []
        for max_step, rays in [(0.2, 72), (0.1, 144)]:
            count = int(np.ceil((end - start) / max_step))
            step = (end - start) / count
            areas = [radial_section(triangles, axis, start + (index + 0.5) * step,
                                    center, rays)["open_area_mm2"] for index in range(count)]
            estimates.append(sum(areas) * step)
        volumes.append({"axial_range_mm": [start, end], "empty_mm3": estimates[1],
                        "coarse_mm3": estimates[0], "delta_mm3": estimates[1] - estimates[0]})
    return {"axis": "XYZ"[axis], "center_mm": center, "stations": samples,
            "empty_segments": volumes, "empty_total_mm3": sum(v["empty_mm3"] for v in volumes)}


def render(name, triangles, bounds, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    figure, panels = plt.subplots(1, 3, figsize=(11, 4.6), layout="constrained")
    figure.suptitle(f"{name} · mặt cắt qua gần giữa hộp bao")
    for axis, panel in enumerate(panels):
        position = bounds[:, axis].mean() + 1e-5
        section = cut_segments(triangles, axis, position)
        panel.add_collection(LineCollection(section, colors="#145275", linewidths=1.1))
        panel.set_aspect("equal")
        panel.autoscale()
        axes = "XYZ"[:axis] + "XYZ"[axis + 1:]
        panel.set(xlabel=f"{axes[0]} (mm)", ylabel=f"{axes[1]} (mm)",
                  title=f"{'XYZ'[axis]} = {position:.4f} mm")
        panel.grid(alpha=0.22)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def reference_volumes(models):
    def frustum(start_d, end_d, length):
        return math.pi * length * (start_d**2 + start_d * end_d + end_d**2) / 12

    insert = models["M01-insert-step"]
    circles = insert["axial_circles"]
    bore = min(item["diameter_mm"] for item in circles if item["center_mm"][1] == 36)
    mouth = min(item["diameter_mm"] for item in circles if item["center_mm"][1] == 0)
    throat, step_y = min((item["diameter_mm"], item["center_mm"][1]) for item in circles)
    insert_exact = frustum(mouth, throat, step_y) + frustum(bore, bore, 36 - step_y)
    tpu_nominal = frustum(9.5, 9.5, 6) + frustum(9.5, 6, 5) + frustum(6, 6, 10)
    return {"M01-insert-step": {"empty_mm3": insert_exact,
                               "method": "Mép tròn STEP; côn cụt + trụ",
                               "stl_minus_exact_mm3": models["M01-insert-stl"]["section_profile"][
                                   "empty_total_mm3"] - insert_exact},
            "M03-tpu": {"empty_mm3": tpu_nominal,
                        "method": "Hai trụ và một côn cụt lý tưởng; chưa trừ sai lệch lưới STL",
                        "stl_minus_nominal_mm3": models["M03-tpu"]["section_profile"][
                            "empty_total_mm3"] - tpu_nominal}}


def render_m01_measurements(models, path):
    import matplotlib.pyplot as plt

    tube = models["M01-body-stl"]["section_profile"]["stations"]["-20"]
    diameters = [
        4,
        max(tube["inner_diameter_range_mm"]),
        max(tube["outer_diameter_range_mm"]),
        6.7,
        8.2,
    ]
    labels = ["FT-801 · ID Y-tube", "Thân STL · ID ống", "Thân STL · OD ống",
              "Insert STEP · ID họng côn", "Insert STEP · ID đoạn trụ"]
    figure, panel = plt.subplots(figsize=(8, 3.7), layout="constrained")
    bars = panel.barh(labels, diameters, color=["#cb7b2b", "#145275", "#145275", "#327965", "#327965"])
    panel.bar_label(bars, fmt="%.2f", padding=5)
    panel.invert_yaxis()
    panel.set(xlim=(0, 9.6), xlabel="Đường kính (mm)", title="M01 · đường kính tham chiếu")
    panel.set_axisbelow(True)
    panel.grid(axis="x", alpha=0.23)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def run(args):
    import matplotlib
    import numpy as np

    started = datetime.now(timezone.utc)
    run_dir = args.run.resolve()
    run_dir.mkdir(parents=True, exist_ok=False)
    copyfile(__file__, run_dir / "inspect_cad.py")
    freecad_python = args.freecad_python.resolve()
    local_dir = Path(__file__).resolve().parents[1] / "derived_local" / run_dir.name
    local_dir.mkdir(parents=True, exist_ok=False)
    command = [str(freecad_python), str(run_dir / "inspect_cad.py"), "--worker",
               str(args.upstream.resolve()), "--deflection", str(args.deflection)]
    env = os.environ.copy()
    env["PATH"] = str(freecad_python.parent) + os.pathsep + env["PATH"]
    completed = subprocess.run(command, cwd=run_dir, env=env, capture_output=True,
                               encoding="utf-8", errors="replace")
    (run_dir / "freecad.log").write_text(completed.stderr, encoding="utf-8")
    completed.check_returncode()
    log, payload = completed.stdout.rsplit("\nCAD_JSON=", 1)
    with (run_dir / "freecad.log").open("a", encoding="utf-8") as output:
        output.write(log)
    data = json.loads(payload)
    data.update(command=command, unit_step="mm", unit_stl_assumed="mm",
                deflection_mm=args.deflection, script_sha256=sha256(Path(__file__)),
                numpy=np.__version__, matplotlib=matplotlib.__version__, python=sys.version,
                acoustic_volume="Đường rỗng chi tiết rời, chưa lắp ống, mic, gioăng hoặc nắp.")
    for relative in ARCHIVES:
        with ZipFile(args.upstream / relative) as archive:
            preview = next(member for member in archive.namelist() if member.endswith("/small.png"))
            path = local_dir / (Path(relative).stem + "-f3d-preview.png")
            path.write_bytes(archive.read(preview))
            data["archives"][relative]["preview_sha256"] = sha256(path)
    for name, record in data["models"].items():
        if record.get("status") == "BLOCKED":
            continue
        vertices = np.asarray(record.pop("vertices"))
        faces = np.asarray(record.pop("faces"))
        triangles = vertices[faces]
        bounds = np.asarray(record["bounds_mm"])
        record["size_xyz_mm"] = (bounds[1] - bounds[0]).tolist()
        record["triangles"] = len(faces)
        record["section_profile"] = measure_profile(name, triangles)
        image_dir = local_dir if name.startswith("M01") else run_dir
        figure = image_dir / f"{name}.png"
        render(name, triangles, bounds, figure)
        record["figure_sha256"] = sha256(figure)
    summary_figure = run_dir / "M01-diameters.png"
    render_m01_measurements(data["models"], summary_figure)
    data["m01_measurement_figure_sha256"] = sha256(summary_figure)
    data["reference_volumes"] = reference_volumes(data["models"])
    (run_dir / "results.json").write_text(json.dumps(data, indent=2, ensure_ascii=False),
                                        encoding="utf-8")
    inputs = {record["path"]: record["sha256"] for record in data["models"].values()}
    inputs.update({path: record["sha256"] for path, record in data["archives"].items()})
    outputs = sorted(path for folder in (run_dir, local_dir) for path in folder.iterdir())
    manifest = {
        "run_id": run_dir.name,
        "test_id": "CAD_REUSE",
        "started_utc": started.isoformat(),
        "command": [sys.executable, *sys.argv],
        "evidence_level": ["TOOL_CHECK", "DERIVED"],
        "tool_versions": {key: data[key] for key in ("python", "freecad", "numpy", "matplotlib")},
        "reference_commits": SOURCE_COMMITS,
        "script_sha256": data["script_sha256"],
        "input_root": str(args.upstream.resolve()),
        "inputs_sha256": inputs,
        "parameters": {"step_deflection_mm": args.deflection, "section_profiles": PROFILES,
                       "integration_max_step_mm": [0.2, 0.1], "integration_rays": [72, 144]},
        "assumptions": {"unit_step": data["unit_step"], "unit_stl_assumed": data["unit_stl_assumed"]},
        "outputs_sha256": {str(path): sha256(path) for path in outputs},
        "outcome": {name: record.get("status", "MEASURED") for name, record in data["models"].items()},
        "limitations": [data["acoustic_volume"], "F3D chỉ kiểm ZIP và preview."],
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                         encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--upstream", type=Path)
    parser.add_argument("--freecad-python", type=Path)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--deflection", type=float, default=0.025)
    args = parser.parse_args()
    if args.worker:
        print("\nCAD_JSON=" + json.dumps(read_models(args.worker, args.deflection)))
    elif args.upstream and args.freecad_python and args.run and args.deflection > 0:
        run(args)
    else:
        parser.error("Cần --upstream, --freecad-python, --run và deflection dương.")


if __name__ == "__main__":
    main()
