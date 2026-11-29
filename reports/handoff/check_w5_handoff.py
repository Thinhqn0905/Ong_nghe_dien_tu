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
from xml.etree import ElementTree

from check_wave3_docs_links import FENCE, LINK


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "hardware/handoff"
REPORTS = [
    ROOT / "reports/handoff/v2_w5-handoff.md",
    ROOT / "reports/handoff/v2_w5-handoff-fill.md",
]
BREADBOARD = ROOT / "hardware/breadboard"
IDF_POWER = Path("E:/Espressif/esp-idf-v6.1.1/components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power")
OBSOLETE_CONNECTOR = re.compile(r"dây chuyển|khác J_CART|PENDING_SCH|ong_nghe_wt", re.IGNORECASE)
RUNS = Path("E:/PROJECTS/ong_nghe_dien_tu/runs")
HISTORY = {"max809t_model_params.md", "reset_alt_model_params.md", "reset_alt_selection.md"}
STALE = re.compile(
    r"120\s*k(?:Ω)?\s*/\s*47\s*k|3[.,]9\s*V|MAX809T|TL431|(?:≥\s*)?20\s*ms",
    re.IGNORECASE,
)
STALE_ANALOG = re.compile(r"PENDING_(?:C1|SOURCING|FW)\b|GPIO7.{0,20}MCLK|MCLK.{0,20}GPIO7|\b1[.,]0\s*Vrms", re.IGNORECASE)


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
    documents = sorted(PACKAGE.glob("*.md")) + REPORTS
    inputs = documents + sorted(PACKAGE.glob("*.csv"))
    issues = []
    links = 0
    for path in documents + sorted(BREADBOARD.glob("*.md")):
        source = path.read_text(encoding="utf-8-sig")
        for number, href in relative_links(source):
            target = (path.parent / href).resolve()
            links += 1
            if not target.is_relative_to(ROOT) or not target.exists():
                issues.append(f"{path.name}:{number} đích thiếu hoặc ngoài repo: {href}")
        if path.name in HISTORY:
            if not source.startswith("# HISTORY"):
                issues.append(f"{path.name}: thiếu nhãn HISTORY")
        elif path.parent == PACKAGE:
            header = source.splitlines()[2]
            if not all(field in header for field in ("Phiên bản", "Owner", "Đầu vào", "Điểm mở", "Ngày")):
                issues.append(f"{path.name}: thiếu metadata")
            for number, line in enumerate(source.splitlines(), 1):
                visible = LINK.sub(lambda match: match[0].split("](", 1)[0], line)
                if STALE.search(visible) or STALE_ANALOG.search(visible):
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

    combined_path = PACKAGE / "07_bom.csv"
    with combined_path.open(encoding="utf-8-sig", newline="") as handle:
        combined = list(csv.DictReader(handle))
    combined_by_id = {row["id"]: row for row in combined}
    if len(combined_by_id) != len(combined) or any(None in row or None in row.values() for row in combined):
        issues.append("07_bom: ID trùng hoặc sai cấu trúc cột")
    if {row["branch"] for row in combined} != {"COMMON", "DIGITAL_INMP441", "ANALOG_ICS40730"}:
        issues.append("07_bom: thiếu nhóm dùng chung hoặc một nhánh")
    expected_parts = {
        "MIC_HS1271V": "HS1271V",
        "ANA_MIC": "ICS-40730",
        "ANA_AFE": "MCP6022-I/SN",
        "ANA_ADC": "PCM1808PWR",
        "ANA_ADC_FALLBACK": "PCM1861DBT",
        "R27": "0603WAF0000T5E",
        "ANA_R28": "0603WAF0000T5E",
    }
    for row_id, mpn in expected_parts.items():
        if combined_by_id.get(row_id, {}).get("mpn") != mpn:
            issues.append(f"07_bom: sai MPN {row_id}")
    analog_counts = {"C": 0, "R": 0}
    expected_refs = {f"A1.C{n}" for n in range(1, 15)} | {f"A1.R{n}" for n in range(1, 10)} | {"A1.R28"}
    actual_refs = []
    for row in combined:
        for source in row["source"].split("; "):
            if not (PACKAGE / source).is_file():
                issues.append(f"07_bom: thiếu nguồn {row['id']}: {source}")
        if row["reference"].startswith(("A1.C", "A1.R")):
            refs = row["reference"].split("/")
            actual_refs.extend(refs)
            analog_counts[refs[0][3]] += int(row["qty_per_set"])
            if int(row["qty_per_set"]) != len(refs):
                issues.append(f"07_bom: sai số lượng {row['id']}")
    if set(actual_refs) != expected_refs or len(actual_refs) != len(expected_refs):
        issues.append("07_bom: ref tụ/điện trở A1 thiếu hoặc trùng")
    for path in (bom_path, combined_path):
        if STALE_ANALOG.search(path.read_text(encoding="utf-8-sig")):
            issues.append(f"{path.name}: thông số hoặc placeholder analog cũ")

    for name, phrase in (
        ("06_simulation_summary.md", "**FAIL** ramp 50 ms"),
        ("05_calculations.md", "1,060660 Vrms sine"),
        ("06_simulation_summary.md", "2 ca G20/G40"),
        ("08_pin_map_icd.md", "D-V2-09 chốt GPIO8"),
        ("09_power_budget.md", "160 kΩ/51 kΩ + 100 nF, chờ 30 ms"),
        ("09_power_budget.md", "dừng dưới 4,0 V"),
        ("09_power_budget.md", "brownout danh định 2,98 V"),
        ("09_power_budget.md", "18,786 mVpp"),
        ("09_power_budget.md", "4,05 V"),
        ("09_power_budget.md", "4,25 V"),
        ("reference_circuits.md", "**Cartridge A1 · CONDITIONAL.**"),
        ("15_release_checklist.md", "**Trạng thái hiện tại HANDOFF_DRAFT.**"),
    ):
        if phrase not in (PACKAGE / name).read_text(encoding="utf-8"):
            issues.append(f"{name}: thiếu dấu vết quyết định hoặc trạng thái {phrase}")

    simulation = (PACKAGE / "06_simulation_summary.md").read_text(encoding="utf-8")
    for run_id in dict.fromkeys(re.findall(r"`(\d{8}T\d{6}Z_[^\s`]+)`", simulation)):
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

    breadboard_docs = sorted(BREADBOARD.glob("*.md"))
    inputs.extend(breadboard_docs)
    for path in inputs:
        if path.parent in {PACKAGE, BREADBOARD} and OBSOLETE_CONNECTOR.search(path.read_text(encoding="utf-8-sig")):
            issues.append(f"{path.name}: hướng dẫn dây hoặc trạng thái schematic cũ")

    return inputs, {
        "documents": len(documents) + len(breadboard_docs),
        "relative_links": links,
        "bom_rows": len(combined),
        "analog_passives": analog_counts,
        "c07_4v_30ms": c07_result,
        "issues": issues,
    }


def audit_doc_fixes(inputs, results):
    icd = PACKAGE / "08_pin_map_icd.md"
    wiring = BREADBOARD / "wiring.md"
    reference = ROOT / "docs/design/afe/reference_netlist.md"
    schematic = ROOT / "hardware/schematic/cartridge_a1"
    netlist, verification = schematic / "analog_v2.net", schematic / "verification.json"
    defaults = ROOT / "firmware/capture_i2s/sdkconfig.defaults"
    handoff = ROOT / "reports/handoff/v2_w5-doc-fixes.md"
    netlist_checker = schematic / "check_netlist.py"
    inputs.extend([reference, netlist, verification, netlist_checker, defaults, IDF_POWER, handoff])

    def pins(path, heading):
        section = path.read_text(encoding="utf-8").partition(heading)[2].partition("\n## ")[0]
        return re.findall(r"^\|\s*[1-8]\s*\|\s*`?(\w+)", section, re.M)

    expected = "3V3_CART GND_PWR BCLK WS GND_IO DIN MCLK 5V_ANA".split()
    nets = ElementTree.parse(netlist).findall("./nets/net")
    connections = {(node.attrib["ref"], node.attrib["pin"]): net.attrib["name"].lstrip("/")
                   for net in nets for node in net.findall("node")}
    pins_j1 = [connections.get(("J1", str(n))) for n in range(1, 9)]
    checks = {
        "pinout": pins(icd, "## J_CART") == pins(wiring, "### J_CART")
        == pins(reference, "## Giao diện J1") == expected
        and pins_j1 == "3V3_CART GND BCLK WS GND ADC_DOUT MCLK 5V_ANA".split(),
        "canh_bao": all(
            all(token in path.read_text(encoding="utf-8") for token in
                ("> **CẢNH BÁO CẤP ĐIỆN", "5 V chỉ ở chân 8", "Chân 3 là BCLK", "continuity cả 8", "đo từng hốc"))
            for path in (icd, wiring)
        ),
        "cuc_tu_bypass": all(
            connections.get((ref, "1")) == rail and connections.get((ref, "2")) == "GND"
            for ref, rail in (("C10", "5V_ANA"), ("C12", "3V3_CART"), ("C14", "ADC_VREF"))
        ),
        "brownout": bool(re.search(r'config ESP_BROWNOUT_DET_LVL_SEL_3\s+bool "2\.98V"',
                                   IDF_POWER.read_text(encoding="utf-8")))
        and {"CONFIG_ESP_BROWNOUT_DET=y", "CONFIG_ESP_BROWNOUT_DET_LVL_SEL_3=y"}
        <= set(defaults.read_text(encoding="utf-8").splitlines()),
    }
    with (PACKAGE / "07_bom.csv").open(encoding="utf-8", newline="") as handle:
        bom = {row["id"]: row for row in csv.DictReader(handle)}
    checks["bom_tu"] = all(token in bom["ANA_C2"]["notes"] for token in
                           ("2,2 µF", "X7R/C0G", "không phân cực", "≥10 V", "≥1,1 µF", "DC bias")) and all(
        token in bom["ANA_C10"]["notes"] for token in ("10 µF", "điện phân hoặc tantalum", "≥10 V", "cực âm về GND")
    ) and bom["ANA_C6"]["package"] == "0603" and "10 nF C0G" in bom["ANA_C6"]["notes"]
    for suffix, ids in {
        "han_truc_tiep": ("J_CART", "J_CART_HOUSING", "J_CART_TERM_A"),
        "them_dau_a1": ("J_CART_A1", "J_CART_A1_HOUSING", "J_CART_A1_TERM"),
    }.items():
        checks[suffix] = [(bom[key]["mpn"], bom[key]["qty_per_set"]) for key in ids] == [
            ("B8B-XH-A(LF)(SN)", "1"), ("XHP-8", "1"), ("SXH-001T-P0.6", "8"),
        ]
    metrics = {row["metric"]: row["value"] for row in json.loads(verification.read_text(encoding="utf-8"))["metrics"]}
    checker = runpy.run_path(str(netlist_checker))
    actual_nets, unused = checker["read_netlist"](netlist)
    expected_nets = {name: set(pins.split()) for name, pins in checker["EXPECTED"].items()}
    checks["a1_erc_va_netlist"] = (
        [metrics[key] for key in ("erc_errors", "erc_warnings", "nets")] == ["0", "0", str(len(expected_nets))]
        and actual_nets == expected_nets and unused == checker["NC"]
    )

    for number, href in relative_links(handoff.read_text(encoding="utf-8")):
        target = (handoff.parent / href).resolve()
        results["relative_links"] += 1
        if not target.is_relative_to(ROOT) or not target.exists():
            results["issues"].append(f"{handoff.name}:{number}: đích thiếu hoặc ngoài repo: {href}")
    results["documents"] += 1
    results["doc_fixes"] = checks
    results["issues"].extend(key for key, ok in checks.items() if not ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("initial", "replay", "fill", "fill_replay", "doc_fixes", "doc_fixes_replay"))
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    run = RUNS / f"{started:%Y%m%dT%H%M%SZ}_W5_HANDOFF_{args.case}"
    run.mkdir()

    inputs, results = audit()
    if args.case.startswith("doc_fixes"):
        audit_doc_fixes(inputs, results)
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
