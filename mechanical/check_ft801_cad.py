import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys


def artifact(path):
    return {"file": path.name, "sha256": sha256(path.read_bytes()).hexdigest()}


def mesh_stats(path):
    with path.open() as mesh:
        signature, *counts = mesh.readline().split()
        if signature != "OFF":
            raise ValueError("Sai chữ ký OFF")
        vertices, faces, _ = map(int, counts or mesh.readline().split())
        for _ in range(vertices):
            next(mesh)
        edges = Counter()
        for _ in range(faces):
            count, *indices = map(int, next(mesh).split())
            if count < 3 or count != len(indices) or not all(0 <= i < vertices for i in indices):
                raise ValueError("Mặt OFF không hợp lệ")
            edges.update(tuple(sorted(edge)) for edge in zip(indices, indices[1:] + indices[:1]))
    if not edges or any(uses != 2 for uses in edges.values()):
        raise ValueError("Lưới rỗng hoặc có cạnh không thuộc đúng hai mặt")
    return {"vertices": vertices, "faces": faces, "edge_incidence": 2}


def main():
    parser = argparse.ArgumentParser(description="Kiểm tra CAD chế thử FT-801 bằng OpenSCAD")
    parser.add_argument("--openscad", required=True, type=Path)
    parser.add_argument("--runs", required=True, type=Path)
    args = parser.parse_args()

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ_TOOL_CHECK_ft801_cad")
    run = args.runs.resolve() / run_id
    run.mkdir(parents=True)
    print(run, flush=True)

    script = Path(__file__).resolve()
    source = script.with_name("ft801_inmp441.scad")
    cad = Path(shutil.copy2(source, run))
    runner = Path(shutil.copy2(script, run))
    openscad = str(args.openscad.resolve())
    version = subprocess.run(
        [openscad, "--version"], check=True, capture_output=True,
        text=True, encoding="utf-8", errors="replace"
    )

    tests = [
        ("body_L15", "body", 15, 29),
        ("body_L30", "body", 30, 44),
        ("body_L60", "body", 60, 74),
        ("clamp", "clamp", 30, 44),
        ("gasket", "gasket", 30, 44),
        ("plug_closed", "plug_closed", 30, 44),
        ("plug_open", "plug_open", 30, 44),
        ("barb_coupon", "barb_coupon", 30, 44),
        ("assembly", "assembly", 30, 44),
    ]
    optional_defines = {
        "body_offset": ["port_x=9", "port_y=7"],
        "invalid_port": ["port_x=0"],
    }
    tests.extend([("body_offset", "body", 30, 44), ("invalid_port", "body", 30, 44)])
    cases = []
    for name, part, free_length, expected_cut in tests:
        extension = "csg" if part == "assembly" else "off"
        output = run / f"{name}.{extension}"
        log = run / f"{name}.log"
        definitions = [f'part="{part}"', f"free_tube_mm={free_length}"]
        definitions.extend(optional_defines.get(name, []))
        command = [openscad, "-o", str(output)]
        for definition in definitions:
            command.extend(["-D", definition])
        result = subprocess.run(
            [*command, str(cad)], capture_output=True, text=True,
            encoding="utf-8", errors="replace"
        )
        output_log = result.stdout + result.stderr
        log.write_text(output_log, encoding="utf-8")
        case = {
            "case": name, "command": [*command, str(cad)], "exit_code": result.returncode,
            "expected_cut_mm": expected_cut, "outputs": [artifact(log)]
        }
        if output.exists():
            case["outputs"].append(artifact(output))
        try:
            if name == "invalid_port":
                if "ERROR: Assertion" not in output_log or output.exists():
                    raise ValueError("CAD phải từ chối lỗ âm nằm ngoài vùng gioăng")
            else:
                expected = f"free_tube_mm = {free_length}, cut_tube_mm = {expected_cut}"
                if (result.returncode or "ERROR:" in output_log or "WARNING:" in output_log
                        or expected not in output_log or not output.exists() or not output.stat().st_size):
                    raise ValueError("Sai kết quả xuất CAD hoặc chiều dài cắt")
                if extension == "off":
                    case["mesh"] = mesh_stats(output)
        except (OSError, ValueError, StopIteration) as error:
            case.update(status="FAIL", reason=str(error))
        else:
            case["status"] = "PASS"
        cases.append(case)
        print(f"{name}: {case['status']}", flush=True)

    passed = all(case["status"] == "PASS" for case in cases)
    manifest = {
        "run_id": run_id,
        "test_id": "TOOL_CHECK",
        "evidence_level": "TOOL_CHECK",
        "started_utc": started.isoformat(),
        "command": [sys.executable, *sys.argv],
        "tool": {"python": sys.version, "openscad": (version.stdout + version.stderr).strip()},
        "inputs": [artifact(cad), artifact(runner)],
        "parameters": {"length_unit": "mm", "fixture_dimensions": "PROVISIONAL"},
        "reference": "mechanical/ft801_inmp441.md",
        "outcome": "PASS" if passed else "FAIL",
        "limitations": "Kiem tra xuat hinh hoc; chua xac minh mau that, do kin hay am hoc.",
        "outputs": [output for case in cases for output in case["outputs"]],
        "cases": cases,
    }
    (run / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
