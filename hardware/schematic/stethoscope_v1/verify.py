"""Tạo run KiCad sạch, giữ artefact và đối chiếu hai lần chạy."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from check_netlist import DNP, EXPECTED, NC, components, read_netlist
from generate import STANDARD, standard_library_path

HERE = Path(__file__).resolve().parent
WORKTREE = HERE.parents[2]
KICAD = Path("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe")
MAIN_REPO = Path("E:/PROJECTS/ong_nghe_dien_tu")
DATASHEETS = ("AP2112.pdf", "ESP32-S3-WROOM-1.pdf", "INMP441.pdf", "GCT_USB4105.pdf",
              "TL431_TI.pdf", "LM393_TI.pdf", "BAT54S_Diodes.pdf")
DPI = 150


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(directory: Path) -> dict[str, str]:
    return {p.relative_to(directory).as_posix(): sha256(p)
            for p in sorted(directory.rglob("*")) if p.is_file() and not p.name.startswith("~")}


def run(kicad: Path, main_repo: Path, repeat_of: Path | None, case: str) -> Path:
    started = datetime.now(timezone.utc)
    run_dir = main_repo / "runs" / f"{started:%Y%m%dT%H%M%SZ}_HW_SCH_{case}"
    run_dir.mkdir(parents=True)
    print(run_dir, flush=True)
    source = run_dir / "source"
    schematic = source / "stethoscope_v1.kicad_sch"
    netlist = run_dir / "stethoscope_v1.net"
    pdf = run_dir / "stethoscope_v1.pdf"
    commands: list[list[str]] = []
    tools = {}
    inputs = {}
    results: list[tuple] = []
    manifest = {
        "run_id": run_dir.name, "test_id": "HW_SCH", "case": case,
        "evidence_level": "TOOL_CHECK", "started_utc": started.isoformat(),
        "command": commands, "tools": tools, "inputs": inputs,
        "parameters": {"grid_mil": 50, "pdf_paper": "A3", "render_dpi": DPI},
        "assumptions": ["Giá trị reset rời PROVISIONAL", "J2 pin order tạm",
                        "Đo VBAT tại VIN sau bộ chọn nguồn"],
        "limitations": ["ERC và netlist chỉ kiểm source CAD", "Chưa thử trên mẫu thật",
                        "ESD và backfeed PROVISIONAL", "Kiểm mắt PNG ghi trong handoff"],
        "outcome": "FAIL",
    }

    def command(log: str, *args: object) -> str:
        argv = list(map(str, args))
        commands.append(argv)
        result = subprocess.run(argv, check=False, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, cwd=run_dir, timeout=180)
        (run_dir / log).write_bytes(result.stdout)
        result.check_returncode()
        return result.stdout.decode("utf-8", errors="replace").strip()

    try:
        tools["Python"] = sys.version.split()[0]
        tools["KiCad"] = command("kicad-version.log", kicad, "version")
        tools["pdftoppm"] = command("poppler-version.log", "pdftoppm", "-v").splitlines()[0]
        manifest["baseline_commit"] = command("baseline.log", "git", "-C", WORKTREE, "rev-parse", "HEAD")
        input_dir = run_dir / "inputs"
        input_dir.mkdir()
        for name in ("generate.py", "check_netlist.py", "verify.py", "fp-lib-table", "stethoscope_v1.kicad_pro"):
            shutil.copy2(HERE / name, input_dir / name)
        other = [
            main_repo / f"flow/wave3/sch-{case}.md", WORKTREE / "decisions/DECISIONS.md",
            WORKTREE / "hardware/handoff/reset_alt_model_params.md",
            WORKTREE / "firmware/capture_i2s/main/Kconfig.projbuild",
            *(main_repo / "references/datasheets" / name for name in DATASHEETS),
            kicad, *(standard_library_path(name).resolve() for name in STANDARD),
        ]
        inputs.update({str(p): sha256(p) for p in other})
        inputs.update({str(p.relative_to(run_dir)): sha256(p) for p in sorted(input_dir.iterdir())})

        command("generate.log", sys.executable, input_dir / "generate.py", "--output-dir", source)
        flags = ("sch", "erc", "--exit-code-violations", schematic, "-o", run_dir / "erc.rpt")
        command("erc.log", kicad, *flags)
        summary = (run_dir / "erc.rpt").read_text(encoding="utf-8")
        if not re.search(r"Errors\s+0\s+Warnings\s+0", summary):
            raise ValueError("ERC cần đúng 0 lỗi và 0 cảnh báo")
        results.extend([("erc_errors", case, 0, "lỗi", 0, "PASS", "erc.rpt"),
                        ("erc_warnings", case, 0, "cảnh báo", 0, "PASS", "erc.rpt")])
        command("netlist-export.log", kicad, "sch", "export", "netlist", schematic, "-o", netlist)
        command("netlist-check.log", sys.executable, input_dir / "check_netlist.py", netlist)
        nets, unused = read_netlist(netlist)
        dnp_count = sum('(name "dnp")' in part for part in components(netlist).values())
        results.extend([("nets_checked", case, len(nets), "net", len(EXPECTED), "PASS", netlist.name),
                        ("no_connects", case, len(unused), "chân", len(NC), "PASS", netlist.name),
                        ("dnp_parts", case, dnp_count, "linh kiện", len(DNP), "PASS", netlist.name)])
        command("pdf-export.log", kicad, "sch", "export", "pdf", schematic, "-o", pdf)
        command("render.log", "pdftoppm", "-r", DPI, "-png", pdf, run_dir / "page")
        pages = sorted(run_dir.glob("page-*.png"))
        if len(pages) != 8:
            raise ValueError(f"PDF có {len(pages)} trang, kỳ vọng 8")
        results.append(("pdf_pages", case, len(pages), "trang", 8, "PASS", pdf.name))
        if repeat_of:
            manifest["repeat_of"] = str(repeat_of.resolve())
            previous = repeat_of / netlist.name
            if (source_hashes(source) != source_hashes(repeat_of / "source")
                    or (nets, unused) != read_netlist(previous)
                    or components(netlist) != components(previous)
                    or any(sha256(p) != sha256(repeat_of / p.name) for p in pages)):
                raise ValueError("Source, netlist hoặc PNG khác lần chạy trước")
            results.append(("repeat_png_match", case, len(pages), "trang", 8, "PASS", "page-*.png"))
        manifest["outcome"] = "PASS"
    except Exception as exc:
        manifest["error"] = str(exc)
        raise
    finally:
        with (run_dir / "metrics.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("metric", "case", "value", "unit", "limit", "status", "source_file"))
            writer.writerows(results)
        manifest["outputs"] = {name: digest for name, digest in source_hashes(run_dir).items()
                               if not name.startswith("inputs/")}
        (run_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return run_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad", type=Path, default=KICAD)
    parser.add_argument("--main-repo", type=Path, default=MAIN_REPO)
    parser.add_argument("--repeat-of", type=Path)
    parser.add_argument("--case", choices=("supervisor", "divider"), default="supervisor")
    options = parser.parse_args()
    run(options.kicad.resolve(), options.main_repo.resolve(), options.repeat_of, options.case)
