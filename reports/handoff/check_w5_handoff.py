"""Kiểm chỉ mục, liên kết và baseline của gói bàn giao V2."""

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from check_wave3_docs_links import FENCE, LINK


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "hardware/handoff"
REPORT = ROOT / "reports/handoff/v2_w5-handoff.md"
RUNS = Path("E:/PROJECTS/ong_nghe_dien_tu/runs")
HISTORY = {"max809t_model_params.md", "reset_alt_model_params.md", "reset_alt_selection.md"}
STALE = re.compile(
    r"120\s*k(?:Ω)?\s*/\s*47\s*k|3[.,]9\s*V|MAX809T|TL431|(?:≥\s*)?20\s*ms",
    re.IGNORECASE,
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def relative_links(source):
    fenced = False
    for line_number, line in enumerate(source.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            for match in LINK.finditer(line):
                href = urlsplit(match[1].strip("<>"))
                if not href.scheme and not href.netloc and href.path:
                    yield line_number, unquote(href.path)


def audit():
    documents = sorted(PACKAGE.glob("*.md")) + [REPORT]
    inputs = documents + sorted(PACKAGE.glob("*.csv"))
    issues = []
    links = 0
    for path in documents:
        source = path.read_text(encoding="utf-8-sig")
        for number, href in relative_links(source):
            target = (path.parent / href).resolve()
            links += 1
            if not target.is_relative_to(ROOT) or not target.exists():
                issues.append(f"{path.name}:{number} đích thiếu hoặc ngoài repo: {href}")
        if path.name in HISTORY:
            if not source.startswith("# HISTORY"):
                issues.append(f"{path.name}: thiếu nhãn HISTORY")
        elif path != REPORT:
            header = source.splitlines()[2]
            if not all(field in header for field in ("Phiên bản", "Owner", "Đầu vào", "Điểm mở", "Ngày")):
                issues.append(f"{path.name}: thiếu metadata")
            for number, line in enumerate(source.splitlines(), 1):
                visible = LINK.sub(lambda match: match[0].split("](", 1)[0], line)
                if STALE.search(visible):
                    issues.append(f"{path.name}:{number}: thông số hoặc linh kiện cũ")

    index = (PACKAGE / "README.md").read_text(encoding="utf-8")
    numbers = re.findall(r"^\| (\d{2})_[^|]+\|", index, re.MULTILINE)
    if numbers != [f"{number:02d}" for number in range(1, 16)] or "| README.md |" not in index:
        issues.append("README: phải có README và 15 mục §13 theo thứ tự")

    bom_path = PACKAGE / "bom_candidates.csv"
    with bom_path.open(encoding="utf-8-sig", newline="") as handle:
        bom = list(csv.DictReader(handle))
    ids = {row["id"] for row in bom}
    if len(ids) != len(bom) or any(None in row or None in row.values() for row in bom):
        issues.append("BOM: ID trùng hoặc sai cấu trúc cột")
    if not {"MIC_HS1271V", "ANA_MIC", "ANA_CARRIER", "ANA_AFE", "ANA_ADC"} <= ids:
        issues.append("BOM: thiếu dòng cảm biến/carrier/AFE/ADC")
    if STALE.search(bom_path.read_text(encoding="utf-8-sig")):
        issues.append("BOM: phát hiện linh kiện hoặc thông số cũ")

    for name, phrase in (
        ("06_simulation_summary.md", "**FAIL** ramp 50 ms"),
        ("09_power_budget.md", "160 kΩ/51 kΩ + 100 nF, chờ 30 ms"),
        ("09_power_budget.md", "dừng dưới 4,0 V"),
        ("09_power_budget.md", "brownout danh định 2,98 V"),
        ("15_release_checklist.md", "**Trạng thái hiện tại HANDOFF_DRAFT.**"),
    ):
        if phrase not in (PACKAGE / name).read_text(encoding="utf-8"):
            issues.append(f"{name}: thiếu dấu vết quyết định hoặc trạng thái {phrase}")

    simulation = (PACKAGE / "06_simulation_summary.md").read_text(encoding="utf-8")
    for run_id in dict.fromkeys(re.findall(r"`(\d{8}T\d{6}Z_SIM[^\s`]+)`", simulation)):
        manifest = RUNS / run_id / "manifest.json"
        if manifest.is_file():
            inputs.append(manifest)
        else:
            issues.append(f"Thiếu manifest mô phỏng {run_id}")

    c07 = ROOT / "hardware/schematic/reset_power_notes/c07_budget_d32.py"
    inputs.append(c07)
    budget = runpy.run_path(str(c07))["budget"]
    budget.__globals__["T_WAIT"] = 0.030
    c07_result = budget(4.0)
    if round(c07_result["static_over"], 1) != 110.4 or round(c07_result["bound"], 1) != 117.1:
        issues.append("C07: ngân sách tại VIN 4,0 V / 30 ms lệch D36")

    return inputs, {
        "documents": len(documents),
        "relative_links": links,
        "bom_rows": len(bom),
        "c07_4v_30ms": c07_result,
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("initial", "replay"))
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    run = RUNS / f"{started:%Y%m%dT%H%M%SZ}_W5_HANDOFF_{args.case}"
    run.mkdir()

    inputs, results = audit()
    checks = run / "checks.json"
    checks.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {
        "run_id": run.name,
        "test_id": "W5_HANDOFF",
        "evidence_level": "TOOL_CHECK",
        "started_utc": started.isoformat(),
        "command": f"py -3.10 reports/handoff/check_w5_handoff.py {args.case}",
        "tool": {"name": "Python", "version": sys.version.split()[0]},
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "parameters": {"case": args.case},
        "inputs": {str(path): digest(path) for path in inputs + [Path(__file__)]},
        "outputs": {checks.name: digest(checks)},
        "outcome": "FAIL" if results["issues"] else "PASS",
        "limitations": "Kiểm cấu trúc, nguồn tham chiếu và giá trị khóa; không đo phần cứng.",
    }
    (run / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(run)
    print(json.dumps(results, ensure_ascii=False))
    return bool(results["issues"])


if __name__ == "__main__":
    sys.exit(main())
