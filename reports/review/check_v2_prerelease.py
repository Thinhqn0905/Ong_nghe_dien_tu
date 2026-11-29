"""Đối chiếu netlist, BOM và nguồn quyết định cho review V2."""

import argparse
import csv
import hashlib
import json
import platform
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path("E:/PROJECTS/ong_nghe_dien_tu/runs")
MAIN = ROOT / "hardware/schematic/main"
ANALOG = ROOT / "hardware/schematic/cartridge_a1"
sys.path.insert(0, str(MAIN))
from check_netlist import components, read_netlist

DECISIONS = [
    "hardware/handoff/02_architecture.md",
    "hardware/handoff/08_pin_map_icd.md",
    "docs/design/fw/capture_contract.md",
    "docs/design/sourcing/procurement_decision.md",
    "docs/design/afe/design.md",
    "docs/design/power/power_tree.md",
    "mechanical/measurement_checklist.md",
    "simulation/ltspice/analog/evidence/manifest.json",
    "firmware/capture_i2s/sdkconfig.defaults.pcm1808",
    "docs/design/power/power_tree.md",
    "reports/handoff/v2_w2-fw-adc.md",
    "reports/handoff/v2_w2-main-v2.md",
    "reports/handoff/v2_w4-review-sch.md",
    "reports/handoff/v2_w2-main-v2.md",
    "hardware/breadboard/fixture_two_rail.md",
    "reports/handoff/v2_w2-f1-select.md",
    "reports/handoff/v2_w4-fw-bench-bypass.md",
    "hardware/schematic/main/08_Cartridge_V2.kicad_sch",
    "reports/handoff/v2_w5-readmes.md",
    "reports/handoff/v2_w4-series-r.md",
    "docs/design/afe/cap_selection.md",
]
RUN_EVIDENCE = {
    6: "20261128T181439Z_HW_SCH_rc_reset/manifest.json",
    7: "20261128T171550Z_W1E-CAD_release/manifest.json",
    8: "20261128T173812Z_ANA_SIM_release2/manifest.json",
    10: "20261128T174954Z_PWR_BUDGET01_baseline/manifest.json",
    11: "20261128T175908Z_W2_FW_ADC_release2/manifest.json",
    12: "20261128T183750Z_HW_SCH_v2_main/manifest.json",
    15: "20261128T220247Z_V2_W5_FIXTURE_netlist/manifest.json",
    16: "20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json",
    17: "20261128T192848Z_V2_W4_FW_BYPASS_gate_d_a/manifest.json",
    20: "20261128T202357Z_V2-W4-SERIES-R_netdiff_final/manifest.json",
    21: "20261128T200020Z_V2-W2-CAP-MPN_selection/manifest.json",
}


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main_field(block, pattern):
    match = re.search(pattern, block)
    return match[1] if match else ""


def bom_audit(main_net, analog_net, combined, local):
    xml = ET.parse(analog_net)
    main_parts = {
        "MAIN." + ref: (main_field(block, r'\(footprint "([^"]+)"'),
                        main_field(block, r'\(field\s+\(name "MPN"\)\s+"([^"]+)"'))
        for ref, block in components(main_net).items()
    }
    analog_parts = {
        "A1." + node.get("ref"): (node.findtext("footprint"), node.findtext("fields/field[@name='MPN']"))
        for node in xml.findall("./components/comp")
    }
    parts = main_parts | analog_parts
    matching_footprints = {
        "Castellated 40 pad + EPAD": "RF_Module:ESP32-S3-WROOM-1",
        "THT 8 chân 2,50 mm": "Connector_JST:JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical",
        "THT 2 chân 2,50 mm": "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
        "SOT-23": "Package_TO_SOT_SMD:SOT-23",
        "Pad 1.5 mm": "TestPoint:TestPoint_Pad_D1.5mm",
        "LGA_CAV-4 bottom-port": "AnalogV2:ICS-40730_DS000139",
        "SOIC-8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        "TSSOP-14": "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
        "0603": "Resistor_SMD:R_0603_1608Metric",
    }
    seen = Counter()
    rows = []
    combined_rows = csv_rows(combined)
    for row in combined_rows:
        refs = [ref if "." in ref else "MAIN." + ref for ref in row["reference"].split("/") if ref]
        refs = [ref for ref in refs if re.fullmatch(r"(?:MAIN|A1)\.(?:TP|SW|[A-Z])\d+", ref)]
        expected_qty = len(refs)
        if row["unit"] == "chân" and refs:
            expected_qty = {"J2": 6, "J4": 3, "J5": 2}[row["id"]]
        if row["mpn"] == "N/A":
            expected_qty = 0
        for ref in refs:
            if ref.startswith("A1.C"):
                continue
            seen[ref] += 1
            footprint, mpn = parts.get(ref, ("", ""))
            footprint_ok = bool(footprint) and (
                footprint in row["notes"]
                or footprint == matching_footprints.get(row["package"])
            )
            rows.append({
                "ref": ref, "id": row["id"], "cad_mpn": mpn or "", "bom_mpn": row["mpn"],
                "mpn_status": ("PASS" if mpn == row["mpn"] else "FAIL") if mpn else
                ("PAD" if ref.split(".")[1].startswith("TP") else
                 "PENDING_PROCUREMENT" if row["mpn"] == "PENDING_PROCUREMENT" else "BOM_ONLY"),
                "cad_footprint": footprint, "bom_package": row["package"],
                "footprint_status": "PASS" if footprint_ok else "FAIL",
                "qty": row["qty_per_set"], "expected_qty": expected_qty, "unit": row["unit"],
                "qty_status": "PASS" if int(row["qty_per_set"]) == expected_qty else "FAIL",
            })
    a1_bom = {f"A1.{row['ref']}": row for row in csv_rows(local) if not row["ref"].startswith("C")}
    local_diff = {
        ref: a1_bom.get(ref, {}) for ref, (fp, mpn) in analog_parts.items()
        if not ref.startswith("A1.C") and
        (a1_bom.get(ref, {}).get("footprint") != fp or (mpn and a1_bom[ref]["mpn"] != mpn))
    }
    quantities = {row["id"]: int(row["qty_per_set"]) for row in combined_rows}
    return rows, {
        "netlist_counts": {"main": len(main_parts), "a1": len(analog_parts)},
        "a1_capacitors_out_of_scope": sorted(ref for ref in analog_parts if ref.startswith("A1.C")),
        "missing_refs": sorted(ref for ref in parts if ref not in seen and not ref.startswith("A1.C")),
        "duplicate_refs": sorted(ref for ref, count in seen.items() if count > 1),
        "unknown_refs": sorted(set(seen) - parts.keys()),
        "a1_local_bom_diff": local_diff,
        "a1_local_bom_ref_count": len(a1_bom),
        "harness_qty_header_housing_terminal": {
            "digital": [quantities[key] for key in ("J_CART", "J_CART_HOUSING", "J_CART_TERM_D")],
            "analog_direct": [quantities[key] for key in ("J_CART", "J_CART_HOUSING", "J_CART_TERM_A")],
            "analog_detachable": [
                quantities[main_id] + quantities[a1_id]
                for main_id, a1_id in (("J_CART", "J_CART_A1"), ("J_CART_HOUSING", "J_CART_A1_HOUSING"),
                                       ("J_CART_TERM_A", "J_CART_A1_TERM"))
            ],
        },
    }


def trace(main_net, analog_net):
    main, unused = read_netlist(main_net)
    analog = {
        net.get("name").rsplit("/", 1)[-1]: {f"{n.get('ref')}:{n.get('pin')}" for n in net}
        for net in ET.parse(analog_net).findall("./nets/net")
    }
    expected = {
        "main": (main, "J7", ["3V3_MIC", "GND", "I2S_SCK", "I2S_WS", "GND", "I2S_SD", "MCLK", "5V_ANA"]),
        "a1": (analog, "J1", ["3V3_CART", "GND", "BCLK", "WS", "GND", "ADC_DOUT", "MCLK", "5V_ANA"]),
    }
    connectors = {
        board: [{"pin": pin, "net": net, "ok": f"{ref}:{pin}" in nets.get(net, set())}
                for pin, net in enumerate(names, 1)]
        for board, (nets, ref, names) in expected.items()
    }
    pins = {
        "main": {name: sorted(main[name]) for name in
                 ("I2S_SCK_MCU", "I2S_WS_MCU", "I2S_SD", "MCLK_MCU", "MCLK",
                  "VBAT", "VBAT_ADC", "EN", "5V_LAB_RAW", "5V_LAB_FUSED", "5V_ANA")},
        "a1": {name: sorted(nodes) for name, nodes in analog.items() if name in
               {"ADC_DOUT_SRC", "ADC_DOUT", "MCLK", "5V_ANA", "3V3_CART", "BCLK", "WS"} or
               nodes.intersection({"U3:10", "U3:11", "U3:12"})},
    }
    return {"connectors": connectors, "endpoints": pins, "main_nc_count": len(unused)}


def evidence(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("a", "b"))
    parser.add_argument("main_run", type=Path)
    parser.add_argument("a1_run", type=Path)
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    output = RUNS / f"{started:%Y%m%dT%H%M%SZ}_V2_W5_PRERELEASE_{args.case}"
    output.mkdir()
    main_net = args.main_run / "stethoscope_v1.net"
    analog_net = args.a1_run / "analog_v2.net"
    combined = ROOT / "hardware/handoff/07_bom.csv"
    local = ANALOG / "bom_analog.csv"
    register = ROOT / "decisions/DECISIONS.md"
    ids = set(re.findall(r"^\| (D-V2-\d+) \|", register.read_text(encoding="utf-8"), re.M))
    decisions = []
    for index, path in enumerate(DECISIONS, 1):
        key = f"D-V2-{index:02d}"
        run = RUN_EVIDENCE.get(index)
        decisions.append({"id": key, "in_register": key in ids, "evidence": path,
                          "exists": (ROOT / path).is_file(), "run_evidence": run,
                          "run_exists": (RUNS / run).is_file() if run else None})
    rows, coverage = bom_audit(main_net, analog_net, combined, local)
    if rows:
        with (output / "bom.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    result = {"bom_coverage": coverage, "trace": trace(main_net, analog_net), "decisions": decisions}
    (output / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "run_id": output.name, "test_id": "V2_W5_PRERELEASE",
        "started_utc": started.isoformat(), "evidence_level": "DESIGN_ASSUMPTION",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=ROOT).strip(),
        "command": [sys.executable, *sys.argv], "tool": {"python": platform.python_version()},
        "inputs": [evidence(p) for p in dict.fromkeys([
            Path(__file__), MAIN / "check_netlist.py", MAIN / "generate.py", main_net, analog_net, combined,
            local, register, args.main_run / "manifest.json", args.a1_run / "manifest.json",
            *(ROOT / p for p in DECISIONS if (ROOT / p).is_file()),
            *(RUNS / p for p in RUN_EVIDENCE.values() if (RUNS / p).is_file()),
        ])],
        "parameters": {"main": "v2_main", "cartridge": "A1"},
        "assumptions": ["Qty header thanh đếm chân, test pad không có MPN mua."],
        "outputs": [evidence(output / f) for f in ("bom.csv", "results.json")],
        "outcome": "CONDITIONAL",
        "limitations": ["Kết quả cần review tài liệu và chưa có phép đo.",
                        "Tụ A1 để gói D-V2-21 xử lý. Package tương đương tra theo ánh xạ trong script."],
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
