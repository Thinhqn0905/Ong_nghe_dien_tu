"""Đối chứng lựa chọn F1 cho nguồn lab FT-2R."""

import argparse
import math
import platform
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import run as xcheck
from matplotlib.lines import Line2D


TEST_ID = "V2_W2_F1_SELECT"
VIN = (4.75, 4.90, 5.00, 5.25)
WIRE = (0.5, 1.0)
DC = 0.0142
PEAK = 0.020
CC = 0.030
ADC_MIN = xcheck.ADC_RANGE[0]
TARGET = 4.60
RESERVE = 0.025
F1_25C = 3.5
F1_60C = 5.0
CASES = {
    "bourns_r1": (3.3, False, "MODEL_SIM"),
    "bourns_25c": (F1_25C, False, "DESIGN_ASSUMPTION"),
    "bourns_60c": (F1_60C, True, "DESIGN_ASSUMPTION"),
    "rxef050_r1": (1.17, False, "MODEL_SIM"),
    "rxef050_60c": (F1_60C, True, "DESIGN_ASSUMPTION"),
    "link_or_bead": (0.10, True, "DESIGN_ASSUMPTION"),
    "legacy_15ohm": (15.0, False, "DESIGN_ASSUMPTION"),
}
PARTS = {
    "MF-NSMF020X-2": {"ihold_room_a": 0.20, "room_c": 23, "ihold_60c_a": 0.14,
                      "ihold_85c_a": 0.10, "itrip_room_a": 0.40, "r1max_ohm": 3.3},
    "RXEF050": {"ihold_room_a": 0.50, "room_c": 20, "ihold_60c_a": 0.32,
                "ihold_85c_a": 0.20, "itrip_room_a": 1.0, "r1max_ohm": 1.17},
}
NEW_PDFS = {
    "Bourns_MF-NSMF_v2-w2-f1-select.pdf": (
        "1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb",
        "https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf",
        "Rev. AF 09/26, tr. 1–3, 6–8, 10", "2026-11-29",
    ),
    "Littelfuse_RXEF_v2-w2-f1-select.pdf": (
        "9eea7468226301ca836c4e9466c25ebc2686dc226928a40a626ae59a8e269962",
        "https://media.digikey.com/pdf/Data%20Sheets/Littelfuse%20PDFs/RXEF_Series_DS.pdf",
        "Littelfuse 10/22/18, tr. 2–3, 5, 7; bản hãng lưu tại DigiKey", "2026-11-29",
    ),
}


def voltage(vin, wire, cap, case, load, pulse=None, baseline=DC):
    rf, hot, basis = CASES[case]
    result = xcheck.load_case(vin, rf, wire, cap, load, pulse, hot, baseline_a=baseline)
    return {"case": case, "r_input_basis": basis, "baseline_a": baseline,
            "test": "pulse" if pulse else ("dc" if load == baseline else "peak_steady"),
            **result, "above_target_mv": (result["ic_min_v"] - TARGET) * 1000}


def input_records():
    paths = (Path(__file__).resolve(), Path(xcheck.__file__).resolve(), xcheck.MAIN_NET,
             xcheck.ANA_NET, xcheck.BOM, xcheck.ROOT / "decisions/DECISIONS.md",
             xcheck.ROOT / "hardware/breadboard/fixture_two_rail.md",
             xcheck.ROOT / "hardware/handoff/09_power_budget.md",
             xcheck.ROOT / "reports/handoff/v2_w2-xcheck-5v.md")
    records = [{"path": str(path), "sha256": xcheck.sha(path)} for path in paths]
    pdfs = {name: (*details, None) for name, details in xcheck.SOURCES.items()}
    pdfs.update(NEW_PDFS)
    for name, (digest, url, pages, accessed) in pdfs.items():
        path = xcheck.PDF_DIR / name
        xcheck.require(path.read_bytes().startswith(b"%PDF-") and xcheck.sha(path) == digest,
                       f"PDF hoặc SHA256 không khớp: {name}")
        records.append({"path": str(path), "sha256": digest, "url": url, "locations": pages,
                        "access_date_local": accessed})
    return records


def calculate_budget():
    series = max(WIRE) + xcheck.R_HOT_ASSUMED
    return {
        "source_floor_v": min(VIN), "target_v": TARGET, "additional_drop_reserve_v": RESERVE,
        "rf_max_zero_margin_ohm_at_25c": (min(VIN) - ADC_MIN) / PEAK - max(WIRE) - xcheck.R45,
        "rf_max_target_ohm_hot": (min(VIN) - TARGET) / PEAK - series,
        "rf_max_with_reserve_ohm_hot": (min(VIN) - TARGET - RESERVE) / PEAK - series,
        "rf_screen_ohm_25c": F1_25C, "rf_screen_ohm_60c": F1_60C,
        "required_vin_hot_v": TARGET + RESERVE + PEAK * (F1_60C + series),
        "required_ihold_a": PEAK * 1.5,
    }


def audit(cap, budget, fault):
    legacy = voltage(4.75, 1, cap, "legacy_15ohm", PEAK, 100e-6, xcheck.DC_A)
    cold = voltage(4.75, 1, cap, "bourns_25c", PEAK)
    hot = voltage(4.75, 1, cap, "bourns_60c", PEAK)
    hot_dc = voltage(4.75, 1, cap, "bourns_60c", DC)
    hot_pulses = [voltage(4.75, 1, cap * 0.5, "bourns_60c", PEAK, width)["ic_min_v"]
                  for width in xcheck.PULSE_S]
    largest_cap = voltage(4.75, 1, cap * 1.2, "bourns_60c", PEAK, 10e-6)["ic_min_v"]
    at_limit = xcheck.load_case(4.75, 5.13, 1.0, cap, PEAK, hot=True)["ic_min_v"]
    close = math.isclose
    checks = {
        "historical_100us": close(legacy["ic_min_v"], 4.48370, abs_tol=0.000005)
        and legacy["pcm1808"] == "FAIL",
        "voltage_hand_calculation": close(cold["ic_min_v"], 4.6588)
        and close(hot["ic_min_v"], 4.6276) and close(hot_dc["ic_min_v"], 4.663096),
        "pulse_bounds_and_cap": hot_dc["ic_min_v"] >= largest_cap > hot_pulses[0]
        and hot_pulses == sorted(hot_pulses, reverse=True)
        and all(v >= hot["ic_min_v"] for v in hot_pulses),
        "margin_bound": close(budget["rf_max_with_reserve_ohm_hot"], 5.13)
        and close(at_limit, TARGET + RESERVE) and budget["required_vin_hot_v"] < min(VIN),
        "cc_below_hold_at_85c": all(row["cc_a"] < row["ihold_85c_a"]
                                    and row["cc_a"] < row["itrip_room_a"] for row in fault),
        "upper_cv_limit": max(VIN) < xcheck.ADC_RANGE[1],
    }
    return checks


def metrics(cap, budget):
    rows = []
    for case in CASES:
        baseline = xcheck.DC_A if case == "legacy_15ohm" else DC
        for metric, current, width, source in (
            ("vcc_dc_min", DC, None, "dc.csv"),
            ("vcc_pulse_100us_nominal_cap", PEAK, 100e-6, "pulse.csv"),
            ("vcc_peak_steady_min", PEAK, None, "dc.csv"),
        ):
            value = voltage(min(VIN), max(WIRE), cap, case, current, width, baseline)["ic_min_v"]
            rows.append({"metric": metric, "case": case, "value": value, "unit": "V",
                         "limit": ADC_MIN, "status": "PASS" if value >= ADC_MIN else "FAIL",
                         "source_file": source})
    value = voltage(min(VIN), max(WIRE), cap, "bourns_60c", PEAK)["ic_min_v"] - RESERVE
    rows.append({"metric": "vcc_after_reserve", "case": "bourns_60c", "value": value, "unit": "V",
                 "limit": budget["target_v"], "status": "PASS" if value >= TARGET else "FAIL",
                 "source_file": "dc.csv, budget.json"})
    return rows


def plot(run, cap):
    plt = xcheck.plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "axes.spines.top": False,
                         "axes.spines.right": False, "font.size": 10})
    fig, (left, right) = plt.subplots(1, 2, figsize=(13.2, 5.3), gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(left=0.19, right=0.974, top=0.80, bottom=0.24, wspace=0.32)
    fig.text(0.06, 0.94, "F1 trên đường 5V_ANA của FT-2R", fontsize=18, weight="bold")
    fig.text(0.06, 0.885, "MODEL_SIM · Nguồn 4,75 V trước dây · R vòng 1 Ω · VCC tại PCM1808")
    options = (
        ("bourns_25c", "Bourns · 25 °C", "#20679c"), ("bourns_60c", "Bourns · 60 °C", "#854eb4"),
        ("rxef050_r1", "RXEF050 · R1max", "#1b7757"), ("link_or_bead", "Jumper / ferrite", "#3b5269"),
        ("legacy_15ohm", "F1 cũ · 15 Ω", "#a63b31"),
    )
    widths = [10 ** (-5 + k / 20) for k in range(61)]
    for y, (case, label, color) in enumerate(options):
        dc = voltage(4.75, 1, cap, case, DC)["ic_min_v"]
        steady = voltage(4.75, 1, cap, case, PEAK)["ic_min_v"]
        left.plot([steady, dc], [y, y], color=color, alpha=0.6, linewidth=2)
        left.scatter(steady, y, color=color, marker="s", s=29, zorder=3)
        left.scatter(dc, y, color=color, marker="o", s=32, zorder=3)
        baseline = xcheck.DC_A if case == "legacy_15ohm" else DC
        trace = [voltage(4.75, 1, cap, case, PEAK, t, baseline)["ic_min_v"] for t in widths]
        right.semilogx([t * 1e6 for t in widths], trace, color=color, label=label, linewidth=1.8)
    left.set(yticks=range(len(options)), yticklabels=[opt[1] for opt in options],
             ylim=(len(options) - 0.45, -0.55), xlim=(4.41, 4.75),
             xlabel="VCC (V)", title="DC và tải đỉnh xác lập")
    right.set(xlabel="Độ rộng xung (µs)", ylabel="VCC thấp nhất (V)", ylim=(4.41, 4.75),
              title="Bước tải lên 20 mA · 11,2 µF")
    for level, color in ((ADC_MIN, "#bc3b32"), (TARGET, "#5f6875")):
        left.axvline(level, color=color, linestyle=":", linewidth=1.35)
        right.axhline(level, color=color, linestyle=":", linewidth=1.35)
    left.grid(axis="x", alpha=0.18)
    right.grid(alpha=0.18)
    fig.legend(handles=[
        Line2D([], [], marker="o", linestyle="", color="#293b4d", label="DC 14,2 mA"),
        Line2D([], [], marker="s", linestyle="", color="#293b4d", label="20 mA xác lập"),
        Line2D([], [], linestyle=":", color="#bc3b32", label="Đáy PCM1808 4,50 V"),
        Line2D([], [], linestyle=":", color="#5f6875", label="Mục tiêu 4,60 V"),
    ], loc="lower center", bbox_to_anchor=(0.54, 0.074), ncol=4, frameon=False)
    fig.text(0.06, 0.038, "Biên R_F1 Bourns giả định 3,5 Ω ở 25 °C và 5 Ω ở 60 °C. Xung F1 cũ giữ dòng nền 14 mA.",
             fontsize=9, color="#414b57")
    fig.savefig(run / "f1_selection.png", dpi=160)
    fig.savefig(run / "f1_selection.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("a", "b"), required=True)
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    run = xcheck.MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{TEST_ID}_{args.case}"
    run.mkdir()
    print(run, flush=True)
    manifest = {
        "run_id": run.name, "test_id": TEST_ID, "started_utc": started.isoformat(),
        "command": subprocess.list2cmdline([sys.executable, *sys.argv]), "cwd": str(Path.cwd()),
        "branch": xcheck.git("branch", "--show-current"), "baseline_commit": xcheck.git("rev-parse", "HEAD"),
        "tools": {"python": platform.python_version(), "matplotlib": xcheck.matplotlib.__version__},
        "evidence_level": "MODEL_SIM", "outcome": "BLOCKED",
        "assumptions": {"vin_before_leads_v": VIN, "lead_loop_ohm": WIRE, "dc_a": DC,
                        "peak_a": PEAK, "cc_ideal_a": CC, "pulse_s": xcheck.PULSE_S,
                        "cap_ratio": xcheck.CAP_SCALE, "rds_hot_ohm": xcheck.R_HOT_ASSUMED,
                        "case_rf_ohm_hot_basis": CASES},
        "limitations": ["R nóng là tiêu chí sàng lọc, cần đo.",
                        "Nguồn CC lý tưởng, nạp tụ với tải IC ngắt.",
                        "Ràng buộc trip theo datasheet, không mô hình nhiệt hay động học chập."],
    }
    try:
        manifest["inputs"] = input_records()
        parts = xcheck.circuit()
        cap = parts["c_total_f"]
        budget = calculate_budget()
        corners = list(product(VIN, WIRE, CASES))
        dc = [voltage(v, w, cap, case, load) for (v, w, case), load in product(corners, (DC, PEAK))]
        pulses = [voltage(v, w, cap * ratio, case, PEAK, t,
                          xcheck.DC_A if case == "legacy_15ohm" else DC)
                  for (v, w, case), ratio, t in product(corners, xcheck.CAP_SCALE, xcheck.PULSE_S)]
        inrush = [{"case": case, **xcheck.inrush(v, CASES[case][0], w, cap * ratio, CC, mode)}
                  for (v, w, case), ratio, mode in product(corners, xcheck.CAP_SCALE,
                                                          ("channel_on", "diode_only"))]
        fault = [{"mpn": mpn, **values, "cc_a": CC, "f1_w_at_hot_screen": CC ** 2 * F1_60C,
                  "cc_fraction_of_itrip_room": CC / values["itrip_room_a"]}
                 for mpn, values in PARTS.items()]
        checks = audit(cap, budget, fault)
        for filename, rows in (("dc.csv", dc), ("pulse.csv", pulses), ("inrush.csv", inrush),
                               ("fault_cc.csv", fault), ("metrics.csv", metrics(cap, budget))):
            xcheck.write_csv(run / filename, rows)
        xcheck.write_json(run / "budget.json", budget)
        xcheck.write_json(run / "netlist_inputs.json", parts)
        xcheck.write_json(run / "checks.json", checks)
        manifest["outcome"] = "FAIL"
        xcheck.require(all(checks.values()), f"Tự kiểm lỗi: {checks}")
        manifest["outcome"] = "BLOCKED"
        plot(run, cap)
        summary = (f"PASS {len(checks)}/{len(checks)} tự kiểm MODEL_SIM. "
                   f"{len(dc)} ca DC, {len(pulses)} ca xung, {len(inrush)} ca nạp tụ, {len(fault)} ca CC.\n"
                   "CONDITIONAL · PENDING_HARDWARE · PENDING_PROCUREMENT\n")
        (run / "run.log").write_text(summary, encoding="utf-8")
        manifest["outcome"] = "CONDITIONAL"
        print(summary, end="")
    except Exception:
        (run / "run.log").write_text(traceback.format_exc(), encoding="utf-8")
        raise
    finally:
        manifest["outputs"] = {path.name: xcheck.sha(path) for path in sorted(run.iterdir())}
        xcheck.write_json(run / "manifest.json", manifest)


if __name__ == "__main__":
    main()
