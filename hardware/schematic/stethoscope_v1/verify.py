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

from check_netlist import DNP, EXPECTED, NC, V2_EXPECTED, V2_NC, DUAL_EXPECTED, DUAL_NC, components, read_netlist
from generate import STANDARD, balanced, standard_library_path

HERE = Path(__file__).resolve().parent
WORKTREE = HERE.parents[2]
KICAD = Path("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe")
MAIN_REPO = Path("E:/PROJECTS/ong_nghe_dien_tu")
DATASHEETS = ("AP2112.pdf", "ESP32-S3-WROOM-1.pdf", "INMP441.pdf", "GCT_USB4105.pdf",
              "AO3401A.pdf", "USBLC6-2_ST.pdf")
DPI = 150


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(directory: Path) -> dict[str, str]:
    return {p.relative_to(directory).as_posix(): sha256(p)
            for p in sorted(directory.rglob("*")) if p.is_file() and not p.name.startswith("~")}


def run(kicad: Path, main_repo: Path, repeat_of: Path | None, case: str) -> Path:
    dual = case == "v3_dual"
    v2 = case in ("v2_main", "v3_dual")
    expected, wanted_nc = (DUAL_EXPECTED, DUAL_NC) if dual else (V2_EXPECTED, V2_NC) if v2 else (EXPECTED, NC)
    page_count = 9 if v2 else 8
    generation_case = case if v2 else "v1"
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
        "evidence_level": "DESIGN_ASSUMPTION", "started_utc": started.isoformat(),
        "command": commands, "tools": tools, "inputs": inputs,
        "parameters": {"grid_mil": 50, "pdf_paper": "A3", "render_dpi": DPI},
        "assumptions": ["D35: RC 10k/1µF, brownout 2,98 V", "J2 pin order tạm",
                        "Đo VBAT tại VIN sau bộ chọn nguồn"],
        "limitations": ["ERC và netlist chỉ kiểm source CAD", "Chưa thử trên mẫu thật",
                        "ESD và backfeed PROVISIONAL", "Kiểm mắt PNG ghi trong handoff"],
        "outcome": "FAIL",
    }
    if v2:
        manifest["assumptions"].append("D-V2-16: CH2 5,00 V / 30 mA, F1 MF-NSMF020X-2")
        manifest["assumptions"].append("D-V2-20: R27 0 Ω trên MCLK")
    if dual:
        manifest["assumptions"].append("D-V3M-06/07: GPIO9 PROVISIONAL, R28 0 Ω, J2 XH6P; hai DIN riêng")
        manifest["electrical_status"] = "CONDITIONAL_ELECTRICAL"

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
        manifest["source_status"] = command("status.log", "git", "-C", WORKTREE, "status", "--short")
        input_dir = run_dir / "inputs"
        input_dir.mkdir()
        for name in ("generate.py", "check_netlist.py", "check_root_wires.py", "verify.py", "fp-lib-table", "stethoscope_v1.kicad_pro"):
            shutil.copy2(HERE / name, input_dir / name)
        other = [
            WORKTREE / "docs/v2/MASTER_PROMPT_V2.md", WORKTREE / "decisions/DECISIONS.md",
            WORKTREE / "hardware/handoff/08_pin_map_icd.md",
            WORKTREE / "reports/review/v2_hw_review_by_D.md",
            WORKTREE / "hardware/handoff/reset_alt_model_params.md",
            WORKTREE / "firmware/capture_i2s/main/Kconfig.projbuild",
            *(main_repo / "references/datasheets" / name for name in DATASHEETS),
            kicad, *(standard_library_path(name).resolve() for name in STANDARD),
        ]
        if v2:
            other += [WORKTREE / "hardware/handoff/07_bom.csv",
                      WORKTREE / "docs/v2/power/f1_selection.md",
                      main_repo / "references/datasheets/Bourns_MF-NSMF_v2-w2-f1-select.pdf"]
        if dual:
            other += [WORKTREE / "docs/v3m/electrical/dual_reference.json",
                      WORKTREE / "docs/v3m/electrical/sources.json",
                      WORKTREE / "docs/v3m/fw/dual_capture_feasibility.md"]
        inputs.update({str(p): sha256(p) for p in other})
        inputs.update({str(p.relative_to(run_dir)): sha256(p) for p in sorted(input_dir.iterdir())})

        command("generate.log", sys.executable, input_dir / "generate.py", "--output-dir", source,
                "--case", generation_case)
        command("root-wires-check.log", sys.executable, input_dir / "check_root_wires.py", schematic)
        flags = ("sch", "erc", "--exit-code-violations", schematic, "-o", run_dir / "erc.rpt")
        command("erc.log", kicad, *flags)
        summary = (run_dir / "erc.rpt").read_text(encoding="utf-8")
        if not re.search(r"Errors\s+0\s+Warnings\s+0", summary):
            raise ValueError("ERC cần đúng 0 lỗi và 0 cảnh báo")
        results.extend([("erc_errors", case, 0, "lỗi", 0, "PASS", "erc.rpt"),
                        ("erc_warnings", case, 0, "cảnh báo", 0, "PASS", "erc.rpt")])
        command("netlist-export.log", kicad, "sch", "export", "netlist", schematic, "-o", netlist)
        command("netlist-check.log", sys.executable, input_dir / "check_netlist.py", netlist,
                "--case", generation_case)
        nets, unused = read_netlist(netlist)
        parts = components(netlist)
        dnp_count = sum('(name "dnp")' in part for part in parts.values())
        for ref, part in parts.items():
            footprint, = re.findall(r'\(footprint "([^"]+)"\)', part)
            lib, name = footprint.split(":")
            path = kicad.parents[1] / "share/kicad/footprints" / (lib + ".pretty") / (name + ".kicad_mod")
            inputs[str(path)] = sha256(path)
        results.append(("footprints_exist", case, len(parts), "linh kiện", len(parts), "PASS", netlist.name))
        results.extend([("nets_checked", case, len(nets), "net", len(expected), "PASS", netlist.name),
                        ("no_connects", case, len(unused), "chân", len(wanted_nc), "PASS", netlist.name),
                        ("dnp_parts", case, dnp_count, "linh kiện", len(DNP), "PASS", netlist.name)])
        command("pdf-export.log", kicad, "sch", "export", "pdf", schematic, "-o", pdf)
        command("render.log", "pdftoppm", "-r", DPI, "-png", pdf, run_dir / "page")
        pages = sorted(run_dir.glob("page-*.png"))
        if len(pages) != page_count:
            raise ValueError(f"PDF có {len(pages)} trang, kỳ vọng {page_count}")
        results.append(("pdf_pages", case, len(pages), "trang", page_count, "PASS", pdf.name))
        if v2:
            assert all(set(pins.split()) <= nets[name] for name, pins in EXPECTED.items())
            results.append(("v1_nets_preserved", case, len(EXPECTED), "net", 25, "PASS", netlist.name))
            # Giữ mọi net lỗi và log checker để kiểm guard.
            source_net = netlist.read_text(encoding="utf-8")
            negatives = {
                "mclk_gpio7": re.sub(r'(\(node\s+\(ref "U1"\)\s+\(pin )"12"', r'\g<1>"7"', source_net),
                "cart_5v_clock_swap": re.sub(r'(\(node\s+\(ref "J7"\)\s+\(pin )"8"', r'\g<1>"3"', source_net),
                "missing_protection": re.sub(r'(\(node\s+\(ref "Q2"\)\s+\(pin )"3"', r'\g<1>"2"', source_net),
            }
            if dual:
                ana = next(balanced(source_net, m.start()) for m in re.finditer(r'\(net\s+\(code', source_net)
                           if '(name "/DIN_ANA")' in balanced(source_net, m.start()))
                digital = next(balanced(source_net, m.start()) for m in re.finditer(r'\(net\s+\(code', source_net)
                               if '(name "/I2S_SD")' in balanced(source_net, m.start()))
                node = next(balanced(ana, m.start()) for m in re.finditer(r'\(node\s', ana)
                            if '(ref "J7")' in balanced(ana, m.start()))
                negatives.update({
                    "shared_din": source_net.replace(ana, ana.replace(node, "")).replace(digital, digital[:-1] + node + ")"),
                    "wrong_din_pad": re.sub(r'(\(node\s+\(ref "U1"\)\s+\(pin )"17"', r'\g<1>"18"', source_net),
                    "missing_din_tp": re.sub(r'(\(node\s+\(ref )"TP10"', r'\g<1>"TP7"', source_net),
                })
            for label, bad in negatives.items():
                assert bad != source_net, label
                target = run_dir / (label + ".net")
                target.write_text(bad, encoding="utf-8")
                argv = [sys.executable, str(input_dir / "check_netlist.py"), str(target), "--case", generation_case]
                commands.append(argv)
                result = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
                (run_dir / (label + ".log")).write_bytes(result.stdout)
                assert result.returncode != 0, label
            results.append(("negative_controls", case, len(negatives), "case", len(negatives), "PASS", "*.log"))
        if repeat_of:
            manifest["repeat_of"] = str(repeat_of.resolve())
            previous = repeat_of / netlist.name
            if (source_hashes(source) != source_hashes(repeat_of / "source")
                    or (nets, unused) != read_netlist(previous)
                    or components(netlist) != components(previous)
                    or any(sha256(p) != sha256(repeat_of / p.name) for p in pages)):
                raise ValueError("Source, netlist hoặc PNG khác lần chạy trước")
            results.append(("repeat_png_match", case, len(pages), "trang", page_count, "PASS", "page-*.png"))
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
    parser.add_argument("--case", choices=("supervisor", "divider", "rc_reset", "v2_main", "v3_dual"), default="v3_dual")
    options = parser.parse_args()
    run(options.kicad.resolve(), options.main_repo.resolve(), options.repeat_of, options.case)
