"""Tính độc lập đường nguồn J6, F1, Q2 và cartridge analog."""

import argparse
import csv
import hashlib
import json
import math
import platform
import re
import subprocess
import sys
import traceback
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
TEST_ID = "V2_W2_XCHECK_5V"
MAIN_NET = ROOT / "hardware/schematic/stethoscope_v1/stethoscope_v1.net"
ANA_NET = ROOT / "hardware/schematic/analog_v2/analog_v2.net"
BOM = ROOT / "hardware/handoff/07_bom.csv"
PDF_DIR = MAIN / "references/datasheets"
SOURCES = {
    "AO3401A.pdf": (
        "0d8e3261ae280e007b5837fff60c55142f2d92af71edc4d02aee6f7a760a785c",
        "https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf",
        "Rev. 3.1, tr. 1–4",
    ),
    "PCM1808_SLES177B.pdf": (
        "4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547",
        "https://www.ti.com/lit/ds/symlink/pcm1808.pdf",
        "SLES177B, tr. 4 §6.3, tr. 6 §6.5",
    ),
    "MCP6022_DS20001685F.pdf": (
        "628caaef3fbc5d8a00edb0cccbd612ca2a24b15a27b2446b78fc7906cd061738",
        "https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf",
        "DS20001685F, tr. 3 §1",
    ),
}
VIN = (4.75, 5.0, 5.25)
FUSE_OHM = (0.5, 2.0, 5.0, 10.0, 15.0, 20.0)
WIRE_OHM = (0.1, 0.5, 1.0)
CAP_SCALE = (0.5, 1.0, 1.2)
CURRENT_LIMIT_A = (None, 0.05, 0.10)
DC_A = 0.014
PULSE_A = 0.020
PULSE_S = (10e-6, 100e-6, 1e-3, 10e-3)
R45 = 0.060
R25 = 0.085
R_HOT_ASSUMED = 0.120
ADC_RANGE = (4.5, 5.5)
OPAMP_RANGE = (2.5, 5.5)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def circuit():
    with BOM.open(encoding="utf-8-sig", newline="") as handle:
        fuse, = (row for row in csv.DictReader(handle) if row["id"] == "MAIN_F1")
    require(fuse["mpn"] == "PENDING_PROCUREMENT", "F1 đã đổi MPN, cần cập nhật model.")

    main = MAIN_NET.read_text(encoding="utf-8")
    main_nets = {}
    for block in re.split(r"\(net\s+\(code ", main)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', block).group(1)
        main_nets[name] = set(re.findall(r'\(node\s+\(ref "([^"]*)"\)\s+\(pin "([^"]*)"\)', block))
    sheet = "/08_Cartridge_V2/"
    expected = {
        sheet + "5V_LAB_RAW": {("J6", "1"), ("F1", "1")},
        sheet + "5V_LAB_FUSED": {("F1", "2"), ("Q2", "3")},
        sheet + "5V_ANA": {("Q2", "2"), ("J_CART", "8"), ("TP9", "1")},
        sheet + "Q2_GATE": {("Q2", "1"), ("R26", "1")},
    }
    for name, pins in expected.items():
        require(main_nets[name] == pins, f"Net main đã đổi: {name}")
    require({("J6", "2"), ("R26", "2"), ("J_CART", "2"), ("J_CART", "5")}
            <= main_nets["/GND"], "Đường GND main đã đổi.")
    for ref, value in (("F1", "100mA"), ("Q2", "AO3401A"), ("R26", "10k")):
        require(re.search(rf'\(comp\s+\(ref "{ref}"\)\s+\(value "{value}"\)', main),
                f"Linh kiện {ref} đã đổi.")

    analog = ET.parse(ANA_NET)
    values = {comp.get("ref"): comp.findtext("value") for comp in analog.findall("./components/comp")}
    nets = {
        net.get("name"): {(node.get("ref"), node.get("pin")) for node in net.findall("node")}
        for net in analog.findall("./nets/net")
    }
    rail, ground = nets["/5V_ANA"], nets["/GND"]
    require({("J1", "8"), ("U2", "8"), ("U3", "3"), ("R4", "1")} <= rail,
            "Cartridge đã đổi đường cấp 5 V.")
    require({("J1", "2"), ("J1", "5"), ("U2", "4"), ("U3", "2")} <= ground,
            "Cartridge đã đổi đường hồi GND.")
    cap_pattern = re.compile(r"(\d+(?:\.\d+)?)([unp])F(?: |$)")
    copies = {}
    for ref, value in values.items():
        if ref.startswith("C") and any(pin[0] == ref for pin in rail):
            require((ref, "1") in rail and (ref, "2") in ground,
                    f"Kiểm lại kết nối tụ {ref}.")
            number, prefix = cap_pattern.match(value).groups()
            copies[ref] = float(number) * {"u": 1e-6, "n": 1e-9, "p": 1e-12}[prefix]
    require(set(copies) == {"C4", "C5", "C9", "C10"}, "Danh sách tụ 5V_ANA đã đổi.")
    require(any({("R4", "2"), ("R5", "1"), ("C3", "1")} <= pins for pins in nets.values())
            and {("R5", "2"), ("C3", "2")} <= ground
            and values["R4"] == values["R5"] == "10k 1%" and values["C3"] == "47uF 10V",
            "Mạng VMID đã đổi.")
    return {"fuse_mpn": fuse["mpn"], "direct_caps_f": dict(sorted(copies.items())),
            "c_total_f": math.fsum(copies.values()), "bias_initial_a_at_5v": 5 / 10_000,
            "bias_steady_a_at_5v": 5 / 20_000, "bias_tau_s": 5_000 * 47e-6}


def load_case(vin, rf, rw, cap, load, duration=None, hot=False, *, baseline_a=DC_A):
    # Dây vòng chia đều hai đoạn để phân biệt J6, TP9 và chân IC.
    rq = R_HOT_ASSUMED if hot else R45
    if not hot and vin - load * (rf + rw / 2 + rq) < 4.5:
        rq = R25
    total_r = rf + rq + rw
    if duration is None:
        feed = load
    else:
        feed = baseline_a + (load - baseline_a) * -math.expm1(-duration / (total_r * cap))
    vj6 = vin - feed * rw / 2
    tp9 = vj6 - feed * (rf + rq)
    at_ic = vin - feed * total_r
    return {
        "vin_v": vin, "rf_ohm": rf, "rw_loop_ohm": rw, "cap_f": cap,
        "load_a": load, "pulse_s": duration, "rds_sensitivity": "hot_assumed" if hot else "AOS_25C",
        "rq_ohm": rq, "feed_end_a": feed, "j6_end_v": vj6, "tp9_end_v": tp9,
        "ic_min_v": at_ic, "vgs_end_v": -tp9, "f1_drop_v": feed * rf, "q2_drop_v": feed * rq,
        "f1_peak_w": feed ** 2 * rf, "q2_peak_w": feed ** 2 * rq,
        "adc_headroom_v": at_ic - ADC_RANGE[0],
        "pcm1808": "PASS" if ADC_RANGE[0] <= at_ic <= ADC_RANGE[1] else "FAIL",
        "mcp6022": "PASS" if OPAMP_RANGE[0] <= at_ic <= OPAMP_RANGE[1] else "FAIL",
        "evidence_level": "MODEL_SIM",
    }


def inrush(vin, rf, rw, cap, limit, mode):
    # Hai kịch bản tách biệt, diode cố định hoặc kênh đóng tức thời.
    vf = 0.7 if mode == "diode_only" else 0.0
    rq = 0.0 if vf else R45
    total_r = rf + rw + rq
    available_v = vin - vf
    peak = available_v / total_r
    clamp = min(peak, limit) if limit is not None else peak
    transition_v = available_v - clamp * total_r
    cc_s = cap * transition_v / clamp
    tau_s = total_r * cap

    def crossing(target):
        if target <= transition_v:
            return cap * target / clamp
        if target < available_v:
            return cc_s + tau_s * math.log((available_v - transition_v) / (available_v - target))
        return None

    i2t = clamp ** 2 * (cc_s + tau_s / 2)
    return {
        "vin_v": vin, "rf_ohm": rf, "rw_loop_ohm": rw, "cap_f": cap,
        "limit_a": limit, "mode": mode, "diode_drop_v": vf, "rq_ohm": rq,
        "peak_a": clamp, "f1_peak_w": rf * clamp ** 2,
        "q2_peak_w": rq * clamp ** 2 + vf * clamp,
        "i2t_a2s": i2t, "f1_energy_j": rf * i2t,
        "q2_energy_j": rq * i2t + vf * cap * available_v,
        "cc_s": cc_s, "tau_s": tau_s, "transition_v": transition_v,
        "asymptote_v": available_v, "t_95_s": crossing(0.95 * available_v),
        "t_4p5_s": crossing(4.5), "evidence_level": "MODEL_SIM",
    }


def reverse_rows():
    rows = []
    for vin, (precharge_v, leak_a) in product(VIN, ((0.0, 1e-6), (0.0, 5e-6), (5.0, None))):
        cold = precharge_v == 0.0
        # R4+R5 là đường hồi duy nhất trong ca nguội tối giản.
        vs = -leak_a * 20_000 if cold else precharge_v
        vd = -vin + (leak_a * 5.25 if cold else 0)
        rows.append({
            "vin_reversed_v": -vin, "initial_precharge_v": precharge_v,
            "vs_body_v": vs, "vg_v": 0.0, "vd_v": vd,
            "vgs_v": -vs, "vgd_v": -vd, "vds_v": vd - vs,
            "body_diode_anode_minus_cathode_v": vd - vs,
            "state": "off_leakage_proxy" if cold else "channel_can_conduct",
            "reverse_current_abs_proxy_a": leak_a,
            "precharge_ohmic_a_assumed": None if cold else (vin + precharge_v) / (5.0 + 0.5 + R45),
            "evidence_level": "MODEL_SIM",
        })
    return rows


def audit(parts, dc, pulses, start, reverse):
    def near(actual, expected, tol=1e-12):
        require(math.isclose(actual, expected, rel_tol=1e-10, abs_tol=tol),
                f"Tự kiểm sai: {actual} ≠ {expected}")

    cap = parts["c_total_f"]
    near(cap, 11.2e-6)
    require("C3" not in parts["direct_caps_f"], "VMID bị cộng nhầm vào bypass.")
    base = dc[4.75, 5.0, 0.5, False, DC_A]
    near(base["ic_min_v"], 4.67216)
    near(base["f1_drop_v"], 0.070)
    near(base["q2_drop_v"], 0.00084)
    near(base["vgs_end_v"], -4.67566)
    require(dc[4.75, 15.0, 1.0, False, DC_A]["pcm1808"] == "PASS"
            and dc[4.75, 15.0, 1.0, False, PULSE_A]["pcm1808"] == "FAIL",
            "Ca phần biên phải tách tải DC và tải đỉnh.")
    short = pulses[4.75, 5.0, 0.5, 1.0, 10e-6]
    long = pulses[4.75, 5.0, 0.5, 1.0, 10e-3]
    require(base["ic_min_v"] > short["ic_min_v"] > long["ic_min_v"], "Sai thứ tự pulse.")
    near(long["ic_min_v"], 4.6388)
    free = start[5.0, 0.5, 0.1, 1.0, None, "channel_on"]
    limited = start[5.0, 0.5, 0.1, 1.0, 0.1, "channel_on"]
    near(free["peak_a"], 5 / 0.66)
    near(free["i2t_a2s"] * 0.66, 0.5 * cap * 5.0 ** 2)
    near(limited["peak_a"], 0.1)
    require(limited["t_4p5_s"] > free["t_4p5_s"], "Sai tác động của CC.")
    require(all(row["vds_v"] < 0 and row["body_diode_anode_minus_cathode_v"] < 0 for row in reverse)
            and all((row["vgs_v"] > 0) == (row["initial_precharge_v"] == 0) for row in reverse),
            "Sai hướng diode hoặc dấu VGS đảo cực.")
    return {
        "cap_node_membership": "PASS · kiểm các ref/chân và loại VMID/VREF khỏi C trực tiếp",
        "dc_kvl_and_threshold": "PASS · mốc tính tay, VGS lấy tại TP9, góc 15 Ω đổi trạng thái",
        "pulse_time_and_total_load": "PASS · 14→20 mA, mốc ngắn/dài và giới hạn DC",
        "inrush_energy_and_limit": "PASS · bảo toàn ½CV² cho ca RC, kiểm đỉnh và thời gian có CC",
        "reverse_polarity_and_precharge": "PASS · diode D→S, kiểm dấu VGS theo trạng thái tụ",
    }


def summary_metrics(c, dc, pulses, start, reverse):
    base = dc[4.75, 5.0, 0.5, False, DC_A]
    peak_load = pulses[4.75, 15.0, 1.0, 1.0, 100e-6]
    free = start[5.0, 5.0, 0.5, 1.0, None, "channel_on"]
    limited = start[5.0, 5.0, 0.5, 1.0, 0.1, "channel_on"]
    cold = next(row for row in reverse if row["vin_reversed_v"] == -5
                and row["reverse_current_abs_proxy_a"] == 1e-6)
    columns = ("metric", "case", "value", "unit", "limit", "status", "source_file")
    records = [
        ("direct_cap", "A1_nominal", c, "F", "", "MODEL_SIM", "netlist_inputs.json"),
        ("ic_min", "4.75V_5ohm_0.5ohm_14mA", base["ic_min_v"], "V", "4.50..5.50",
         base["pcm1808"], "dc.csv"),
        ("ic_min", "4.75V_15ohm_1ohm_100us", peak_load["ic_min_v"], "V", "4.50..5.50",
         peak_load["pcm1808"], "pulse.csv"),
        ("inrush_peak", "5V_5ohm_0.5ohm_channel", free["peak_a"], "A", "",
         "CONDITIONAL", "inrush.csv"),
        ("inrush_i2t", "5V_5ohm_0.5ohm_channel_CC100", limited["i2t_a2s"], "A^2*s", "",
         "CONDITIONAL", "inrush.csv"),
        ("reverse_leak_proxy", "-5V_cold_25C_proxy", cold["reverse_current_abs_proxy_a"], "A", "",
         "CONDITIONAL", "reverse.csv"),
    ]
    return [dict(zip(columns, record)) for record in records]


def plot(run, dc, pulses, start, ctotal):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.6), layout="constrained")
    fig.suptitle("Đối chứng 5V_ANA từ J6 đến cartridge | MODEL_SIM", fontsize=15, weight="bold")
    ax = axes[0, 0]
    for load, label in ((DC_A, "DC 14 mA"), (PULSE_A, "20 mA xác lập")):
        ax.plot(FUSE_OHM, [dc[4.75, rf, 1.0, False, load]["ic_min_v"] for rf in FUSE_OHM],
                "o-", label=label)
    ax.axhline(4.5, ls="--", color="firebrick", label="PCM1808: 4,50 V")
    ax.set(title="Nguồn 4,75 V, dây vòng 1 Ω", xlabel="R F1 giả định (Ω)", ylabel="Tại chân IC (V)")
    ax.legend()

    ax = axes[0, 1]
    for rf in (5.0, 15.0, 20.0):
        ax.semilogx([t * 1e6 for t in PULSE_S],
                    [pulses[4.75, rf, 1.0, 1.0, t]["ic_min_v"] for t in PULSE_S],
                    "o-", label=f"F1 {rf:g} Ω")
    ax.axhline(4.5, ls="--", color="firebrick", label="PCM1808: 4,50 V")
    ax.set(title="Xung 14 → 20 mA, nguồn 4,75 V, dây 1 Ω",
           xlabel="Độ rộng xung (µs)", ylabel="Tại chân IC cuối xung (V)")
    ax.legend()

    ax = axes[1, 0]
    for rw in WIRE_OHM:
        ax.semilogy(FUSE_OHM, [start[5.0, rf, rw, 1.0, None, "channel_on"]["peak_a"] for rf in FUSE_OHM],
                    "o-", label=f"Dây vòng {rw:g} Ω")
    ax.axhline(0.1, color="gray", ls="--", label="Ví dụ giới hạn nguồn 100 mA")
    ax.set(title="Nạp ban đầu, kênh dẫn ngay, nguồn 5,00 V", xlabel="R F1 giả định (Ω)",
           ylabel="Đỉnh dòng (A)")
    ax.legend()

    ax = axes[1, 1]
    for limit, label in ((None, "Nguồn áp lý tưởng"), (0.1, "CC lý tưởng 100 mA"), (0.05, "CC lý tưởng 50 mA")):
        row = start[5.0, 5.0, 0.5, 1.0, limit, "channel_on"]
        times = [n * 1.5e-3 / 600 for n in range(601)]
        volts = [row["peak_a"] * t / ctotal if t <= row["cc_s"] else
                 5.0 - (5.0 - row["transition_v"]) * math.exp(-(t - row["cc_s"]) / row["tau_s"])
                 for t in times]
        ax.plot([t * 1e3 for t in times], volts, label=label)
    ax.axhline(4.5, ls="--", color="firebrick", label="PCM1808: 4,50 V")
    cap_label = f"{ctotal * 1e6:.1f}".replace(".", ",")
    ax.set(title=f"Tụ {cap_label} µF, F1 5 Ω, dây 0,5 Ω", xlabel="Thời gian (ms)",
           ylabel="Điện áp trên tụ (V)")
    ax.legend(loc="lower right")
    for ax in axes.flat:
        ax.grid(True, alpha=0.28)
    fig.savefig(run / "xcheck_5v.png", dpi=300)
    fig.savefig(run / "xcheck_5v.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=("a", "b"))
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    run = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{TEST_ID}_{args.case}"
    run.mkdir()
    print(run, flush=True)

    manifest = {
        "run_id": run.name, "test_id": TEST_ID, "evidence_level": "MODEL_SIM",
        "started_utc": started.isoformat(), "command": subprocess.list2cmdline([sys.executable, *sys.argv]),
        "cwd": str(Path.cwd()), "tools": {"python": platform.python_version(), "matplotlib": matplotlib.__version__},
        "branch": git("branch", "--show-current"), "baseline_commit": git("rev-parse", "HEAD"),
        "assumptions": {
            "vin_before_leads_v": VIN, "fuse_ohm": FUSE_OHM, "lead_loop_ohm": WIRE_OHM,
            "lead_allocation": "50% trước J6, 50% sau TP9; gộp cả dây hồi",
            "cap_ratio": CAP_SCALE, "load_dc_a": DC_A, "load_peak_a": PULSE_A, "pulse_width_s": PULSE_S,
            "inrush_source_limits_a": CURRENT_LIMIT_A, "rds_hot_sensitivity_ohm": R_HOT_ASSUMED,
            "scope": "Nạp tụ không tải IC; điểm VGS lấy tại source Q2 ~ −VIN sau khi lên áp.",
        },
        "limitations": [
            "F1 thiếu MPN/R/I²t, điện trở và các ca nóng chỉ khảo sát.",
            "Không mô hình ESL/ESR, bounce, động học Q2/CC, nguồn 3V3, clamp hay backfeed IC.",
            "IDSS là proxy ở điểm test datasheet, chưa có đường rò tại VIN đảo thực tế.",
        ],
    }
    try:
        paths = [Path(__file__).resolve(), MAIN_NET, ANA_NET, BOM, ROOT / "decisions/DECISIONS.md",
                 ROOT / "hardware/handoff/09_power_budget.md"]
        manifest["inputs"] = [{"path": str(path), "sha256": sha(path)} for path in paths]
        for name, (digest, url, pages) in SOURCES.items():
            path = PDF_DIR / name
            require(path.read_bytes().startswith(b"%PDF") and sha(path) == digest,
                    f"PDF hoặc SHA256 không khớp: {name}")
            manifest["inputs"].append({"path": str(path), "sha256": digest, "url": url,
                                       "locations": pages, "local_checked_utc": started.date().isoformat()})
        parts = circuit()
        ctotal = parts["c_total_f"]
        write_json(run / "netlist_inputs.json", parts)
        dc = {
            (v, f, w, hot, load): load_case(v, f, w, ctotal, load, hot=hot)
            for v, f, w, hot, load in product(VIN, FUSE_OHM, WIRE_OHM, (False, True), (DC_A, 0.0142, PULSE_A))
        }
        pulses = {
            (v, f, w, c, t): load_case(v, f, w, ctotal * c, PULSE_A, t)
            for v, f, w, c, t in product(VIN, FUSE_OHM, WIRE_OHM, CAP_SCALE, PULSE_S)
        }
        start = {
            (v, f, w, c, limit, mode): inrush(v, f, w, ctotal * c, limit, mode)
            for v, f, w, c, limit, mode in product(
                VIN, FUSE_OHM, WIRE_OHM, CAP_SCALE, CURRENT_LIMIT_A, ("channel_on", "diode_only"))
        }
        reverse = reverse_rows()
        for name, rows in (("dc", dc.values()), ("pulse", pulses.values()),
                           ("inrush", start.values()), ("reverse", reverse)):
            write_csv(run / f"{name}.csv", list(rows))
        checks = audit(parts, dc, pulses, start, reverse)
        write_json(run / "checks.json", checks)
        write_csv(run / "metrics.csv", summary_metrics(ctotal, dc, pulses, start, reverse))
        plot(run, dc, pulses, start, ctotal)
        summary = (f"PASS tự kiểm {len(checks)}/{len(checks)}. "
                   f"{len(dc)} DC, {len(pulses)} xung, {len(start)} inrush, {len(reverse)} đảo cực.\n"
                   "CONDITIONAL · MODEL_SIM; F1 và bench còn mở.\n")
        manifest["outcome"] = "CONDITIONAL"
        print(summary, end="")
        (run / "run.log").write_text(summary, encoding="utf-8")
    except Exception:
        manifest["outcome"] = "BLOCKED"
        (run / "run.log").write_text(traceback.format_exc(), encoding="utf-8")
        raise
    finally:
        manifest["outputs"] = [{"path": path.name, "sha256": sha(path)} for path in sorted(run.iterdir())]
        write_json(run / "manifest.json", manifest)


if __name__ == "__main__":
    main()
