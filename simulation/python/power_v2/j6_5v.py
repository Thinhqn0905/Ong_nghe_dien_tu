"""Mô phỏng J6/F1/Q2 V2; mỗi lần chạy giữ riêng mọi case và manifest."""
import argparse
import csv
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
NET = ROOT / "simulation/ltspice/power_v2"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "simulation/ltspice/tools"))
from run import EXE, MAIN, csv_write, read_measures, read_raw, sha
sys.path.insert(0, str(ROOT / "hardware/schematic/stethoscope_v1"))
from check_netlist import components, read_netlist

XCHECK = ROOT / "simulation/python/xcheck_5v/run.py"
spec = importlib.util.spec_from_file_location("xcheck_5v_independent", XCHECK)
xcheck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xcheck)
TESTS = tuple(f"PWR_SIM05V_0{i}" for i in range(1, 5))

SOURCES = [
    ("Bourns_MF-NSMF_v2-w2-f1-select.pdf", "Rev AF 09/26, tr. 1 R1max, tr. 3 derating Ihold",
     "https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf",
     "1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb"),
    ("AO3401A.pdf", "Rev 3.1, 2023-12, tr. 1–3",
     "https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf",
     "0d8e3261ae280e007b5837fff60c55142f2d92af71edc4d02aee6f7a760a785c"),
    ("PCM1808_SLES177B.pdf", "SLES177B, tr. 4 §6.3, tr. 6 §6.5, tr. 19 Hình 26",
     "https://www.ti.com/lit/ds/symlink/pcm1808.pdf",
     "4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547"),
    ("MCP6022_DS20001685F.pdf", "DS20001685F, tr. 3 §1",
     "https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf",
     "628caaef3fbc5d8a00edb0cccbd612ca2a24b15a27b2446b78fc7906cd061738"),
]
LIMITATIONS = [
    "F1 MF-NSMF020X-2: R1max 3,3 Ω @23 °C; ≤3,5/≤5 Ω @25/60 °C chờ đo. R cố định, không nhiệt/trip.",
    "Q2 behavioral: 60 mΩ ở -5 V dùng max tại -4,5 V/25 °C; không mô phỏng SOA/nhiệt.",
    "Ciss/Coss/Crss là typ ở -15 V/1 MHz; diode và chuyển tiếp conductance là giả định.",
    "Nguồn áp lý tưởng và R dây cố định; bỏ qua current limit/ESL/contact bounce/ESR; inrush chỉ là độ nhạy.",
    "R vòng dây 1 Ω theo tiêu chí D-V2-16, chia đều trước/sau F1/Q2.",
    "Tải 14,2→20 mA là phân bổ power tree, chưa có trace A1/16 kHz slave.",
    "Đảo cực cả tụ hết điện và còn gần 5 V; nạp 5 V/ngắt 20 µs/cắm ngược, tiếp điểm 1 mΩ, nguồn giữ áp âm lý tưởng.",
    "Chưa có clamp IC, backfeed 3V3/I²S, động học CC hoặc nhiệt/trip PTC; cần trace bench.",
]


def dc(vin, resistance, ron, step=0, wire=0):
    # R4+R5 lấy dòng theo rail thay vì cố định 0,25 mA.
    total_r = resistance + ron + wire
    voltage = (vin - total_r * (0.01395 + step)) / (1 + total_r / 20000)
    return voltage, (vin - voltage) / total_r


def inputs():
    main = ROOT / "hardware/schematic/stethoscope_v1/stethoscope_v1.net"
    analog = ROOT / "hardware/schematic/analog_v2/analog_v2.net"
    nets, _ = read_netlist(main)
    for name, pins in {
        "5V_LAB_RAW": "J6:1 F1:1", "5V_LAB_FUSED": "F1:2 Q2:3",
        "5V_ANA": "Q2:2 J7:8 TP9:1", "Q2_GATE": "Q2:1 R26:1",
    }.items():
        assert nets[name] == set(pins.split()), name
    assert {"J6:2", "R26:2"} <= nets["GND"]
    parts = components(main)
    for ref, value in {"Q2": "AO3401A", "R26": "10k", "F1": "MF-NSMF020X-2"}.items():
        assert f'(value "{value}")' in parts[ref]
    tree = ET.parse(analog)
    values = {c.attrib["ref"]: c.findtext("value") for c in tree.findall("./components/comp")}
    rail = {n.attrib["ref"] + ":" + n.attrib["pin"] for n in
            tree.findall("./nets/net[@name='/5V_ANA']/node")}
    assert rail == set("J1:8 U2:8 R4:1 C4:1 C5:1 U3:3 C9:1 C10:1 TP8:1".split())
    ground = {n.attrib["ref"] + ":" + n.attrib["pin"] for n in
              tree.findall("./nets/net[@name='/GND']/node")}
    assert set("C4:2 C5:2 C9:2 C10:2 C3:2 R5:2 U2:4 U3:2".split()) <= ground
    for ref, value in {"C4": "100nF", "C5": "1uF 10V", "C9": "100nF",
                       "C10": "10uF 10V", "C3": "47uF 10V", "R4": "10k 1%",
                       "R5": "10k 1%"}.items():
        assert values[ref] == value, (ref, values[ref])
    for name, pins in {"VMID": "R4:2 R5:1 C3:1 U2:5 TP13:1"}.items():
        actual = {n.attrib["ref"] + ":" + n.attrib["pin"] for n in
                  tree.findall(f"./nets/net[@name='/{name}']/node")}
        assert actual == set(pins.split()), name
    with (ROOT / "hardware/handoff/07_bom.csv").open(encoding="utf-8-sig") as handle:
        fuse = next(row for row in csv.DictReader(handle) if "MAIN.F1" in row.values())
    assert fuse["mpn"] == "MF-NSMF020X-2", "F1 đổi MPN: cập nhật mô hình"
    paths = [Path(__file__), NET / "j6_5v_behavioral.inc", main, analog,
             ROOT / "hardware/handoff/07_bom.csv", ROOT / "docs/v2/power/power_tree.md",
             ROOT / "decisions/DECISIONS.md", ROOT / "docs/02_output_contract.md",
             ROOT / "simulation/ltspice/tools/run.py",
             ROOT / "hardware/schematic/stethoscope_v1/check_netlist.py",
             ROOT / "hardware/schematic/stethoscope_v1/generate.py", EXE, XCHECK,
             ROOT / "docs/v2/power/f1_selection.md",
             ROOT / "reports/handoff/v2_w2-xcheck-5v.md"]
    records = [sha(path) for path in paths]
    for name, revision, url, digest in SOURCES:
        path = MAIN / "references/datasheets" / name
        record = sha(path)
        assert path.read_bytes().startswith(b"%PDF-") and record["sha256"] == digest
        records.append({**record, "url": url, "revision_pages": revision,
                        "accessed_utc": datetime.now(timezone.utc).isoformat(), "reuse": "PDF local"})
    return records


def cases(test):
    base = dict(VIN=5, RFUSE=1, RON=0.06, RWIRE=1, CSCALE=1, ISTEP=0.0058, TRISE=10e-6, PWIDTH=1e-3)
    rows = []
    if test == "PWR_SIM05V_01":
        for vin in (4.75, 5, 5.25):
            for resistance in (1, 2, 3, 4, 5):
                rows.append((f"v{vin}_r{resistance}", base | dict(VIN=vin, RFUSE=resistance)))
        rows += [("ron120m", base | dict(VIN=4.75, RFUSE=5, RON=0.12)),
                 ("c50pct", base | dict(VIN=4.75, RFUSE=5, CSCALE=0.5)),
                 ("fuse20ohm_stress", base | dict(VIN=4.75, RFUSE=20))]
        for vin in (4.75, 5, 5.25):
            for resistance, ron in ((3.3, 0.06), (3.5, 0.06), (5, 0.12), (15, 0.06)):
                rows.append((f"wire1_v{vin}_r{resistance}", base | dict(VIN=vin, RFUSE=resistance, RON=ron, RWIRE=1)))
        rows += [("wire1_hot_100us", base | dict(VIN=4.75, RFUSE=5, RON=0.12, RWIRE=1, PWIDTH=100e-6)),
                 ("wire1_legacy_100us", base | dict(VIN=4.75, RFUSE=15, RWIRE=1, PWIDTH=100e-6))]
    elif test == "PWR_SIM05V_02":
        for resistance in (0.6, 1, 3.3, 3.5, 5, 15):
            for rise in (1e-6, 10e-6, 1e-3):
                rows.append((f"r{resistance}_rise{rise:g}", base | dict(VIN=5.25, RFUSE=resistance, TRISE=rise)))
        rows += [("c50pct", base | dict(VIN=5.25, CSCALE=0.5)),
                 ("c120pct", base | dict(VIN=5.25, CSCALE=1.2)),
                 ("timestep_half", base | dict(VIN=5.25))]
    elif test.endswith("03"):
        for vin in (4.75, 5, 5.25):
            for resistance in (1, 5):
                rows.append((f"v{vin}_r{resistance}", base | dict(VIN=vin, RFUSE=resistance)))
        rows += [("diode_reversed_control", base), ("channel_on_control", base)]
    else:
        for vin in (4.75, 5, 5.25):
            for resistance in (3.3, 3.5, 5, 15):
                rows.append((f"charged_v{vin}_r{resistance}", base | dict(VIN=vin, RFUSE=resistance, RWIRE=1)))
        rows += [("channel_off_control", base | dict(VIN=5.25, RFUSE=5, RWIRE=1)),
                 ("timestep_half", base | dict(VIN=5.25, RFUSE=5, RWIRE=1))]
    return rows


def self_check():
    v, current = dc(5, 5, 0.06)
    assert abs(v + current * 5.06 - 5) < 1e-12
    assert abs(current - (0.01395 + v / 20000)) < 1e-12
    assert 4.5 < dc(4.75, 5, 0.06, 0.0058)[0] < 4.75
    assert dc(4.75, 20, 0.06, 0.0058)[0] < 4.5
    assert dc(5, 1, 0.06)[0] > dc(5, 5, 0.06)[0]
    assert dc(4.75, 15, 0.06, 0.0058, 1)[0] < 4.5
    assert dc(4.75, 5, 0.12, 0.0058, 1)[0] > 4.6
    assert len({name for name, _ in cases(TESTS[3])}) == 14


def simulate(out, test, name, params):
    folder = out / name
    folder.mkdir()
    model = (NET / "j6_5v_behavioral.inc").read_text(encoding="utf-8")
    if name == "diode_reversed_control":
        model = model.replace("DBODY fused source", "DBODY source fused")
    if name == "channel_on_control":
        model = model.replace("limit((V(source,gate)-0.5)/2,0,1)", "1")
    if name == "channel_off_control":
        model = model.replace("limit((V(source,gate)-0.5)/2,0,1)",
                              "if(time<90u,limit((V(source,gate)-0.5)/2,0,1),0)")
    (folder / "j6_5v_behavioral.inc").write_text(model, encoding="utf-8")
    title, rest = (NET / (test + ".cir")).read_text(encoding="utf-8").split("\n", 1)
    if name == "timestep_half":
        rest = rest.replace(".tran 0 5m 0 2u", ".tran 0 5m 0 1u")
    circuit = title + "\n.param " + " ".join(f"{k}={v:.12g}" for k, v in params.items()) + "\n" + rest
    (folder / (test + ".cir")).write_text(circuit, encoding="utf-8")
    command = [str(EXE), "-b", "-ascii", test + ".cir"]
    result = subprocess.run(command, cwd=folder, capture_output=True, timeout=180)
    (folder / "console.log").write_bytes(result.stdout + result.stderr)
    result.check_returncode()
    expected = {"PWR_SIM05V_01": ["static_min", "static_max", "pulse_min", "rail_max", "drop_f1", "drop_q2", "pulse_drop_f1", "pulse_drop_q2"],
                "PWR_SIM05V_02": ["input_peak", "capacitor_peak", "input_charge", "rail_min", "rail_max"],
                "PWR_SIM05V_03": ["reverse_dc", "reverse_peak", "rail_min", "rail_max", "vgs_min", "vgs_max"],
                "PWR_SIM05V_04": ["reverse_dc", "reverse_peak", "rail_min", "rail_max", "vgs_min", "vgs_max"]}[test]
    measures = read_measures(folder / (test + ".log"), expected)
    names, data = read_raw(folder / (test + ".raw"))
    assert names[0] == "time"
    signals = {key.lower(): data[:, i] for i, key in enumerate(names)}
    csv_write(folder / "waveform.csv", names, data)
    return measures, signals, command


def execute(test, tag, records, version):
    started = datetime.now(timezone.utc)
    out = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{test}_{tag}"
    out.mkdir(exist_ok=False)
    manifest = dict(run_id=out.name, test_id=test, evidence_level="MODEL_SIM", started_utc=started.isoformat(),
                    command=[sys.executable, *sys.argv],
                    tool=dict(python=platform.python_version(), numpy=np.__version__, matplotlib=matplotlib.__version__, ltspice=version),
                    baseline_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    inputs=records + [sha(NET / (test + ".cir"))],
                    parameters={"cases": dict(cases(test)), "units": {"VIN": "V", "RFUSE": "ohm", "RON": "ohm", "RWIRE": "ohm", "CSCALE": "ratio", "ISTEP": "A", "TRISE": "s", "PWIDTH": "s"}},
                    assumptions=LIMITATIONS, limitations=LIMITATIONS, outcome="BLOCKED", ltspice_commands=[])
    metrics, summary, waves, comparisons = [], [], {}, []
    shutil.copy2(__file__, out / "runner_snapshot.py")
    try:
        for name, p in cases(test):
            m, s, command = simulate(out, test, name, p)
            manifest["ltspice_commands"].append({"cwd": name, "argv": command})
            waves[name] = s
            t, rail = s["time"], s["v(ana)"]
            source = f"{name}/{test}.raw"

            def metric(key, value, unit, limit, status):
                metrics.append((key, name, value, unit, limit, status, source))

            if test.endswith("01"):
                expected, current = dc(p["VIN"], p["RFUSE"], p["RON"], wire=p["RWIRE"])
                pulse_expected, _ = dc(p["VIN"], p["RFUSE"], p["RON"], p["ISTEP"], p["RWIRE"])
                checks = [(m["static_min"], expected), (m["drop_f1"], current * p["RFUSE"]),
                          (m["drop_q2"], current * p["RON"])]
                error = max(abs(a - b) for a, b in checks)
                assert error < 10e-6, (name, checks)
                total_r = p["RFUSE"] + p["RON"] + p["RWIRE"]
                held = (p["VIN"] - total_r * (0.01395 + p["ISTEP"] - expected / 20000)) / (1 + total_r / 10000)
                # Xung chỉ 1 ms: thêm dư lượng RC, nhất là ca stress F1=20 Ω.
                upper = held + (expected - held) * np.exp(-(p["PWIDTH"] - 1e-6) / (total_r * 11.2e-6 * p["CSCALE"]))
                assert min(held, pulse_expected) - 100e-6 <= m["pulse_min"] <= upper + 100e-6
                m.update(python_static_v=expected, python_static_current_a=current,
                         python_pulse_equilibrium_v=pulse_expected, python_pulse_upper_v=upper)
                assert abs(np.min(rail[(t >= 5e-3) & (t <= 6e-3)]) - m["pulse_min"]) < 10e-6
                metric("dc_analytic_max_error", error, "V", "<=10e-6", "PASS")
                metric("static_min", m["static_min"], "V", "4.5..5.5 PCM1808", "PASS" if 4.5 <= m["static_min"] <= m["rail_max"] <= 5.5 else "FAIL")
                metric("pulse_min", m["pulse_min"], "V", "4.5..5.5 PCM1808", "PASS" if 4.5 <= m["pulse_min"] <= m["rail_max"] <= 5.5 else "FAIL")
                metric("mcp6022_min", m["pulse_min"], "V", "2.5..5.5", "PASS" if 2.5 <= m["pulse_min"] <= m["rail_max"] <= 5.5 else "FAIL")
                if name.startswith("wire1_"):
                    for key, load, width in (("static_min", 0.0142, None), ("pulse_min", 0.020, p["PWIDTH"] - 1e-6)):
                        independent = xcheck.load_case(p["VIN"], p["RFUSE"], p["RWIRE"],
                            11.2e-6 * p["CSCALE"], load, width, p["RON"] == 0.12,
                            baseline_a=0.0142)
                        delta = m[key] - independent["ic_min_v"]
                        assert abs(delta) < 0.002, (name, key, delta)
                        comparisons.append((name, key, independent["ic_min_v"], m[key], delta,
                            "V", "<=2mV; LTspice divider/VMID, Python constant load", source))
                        metric("xcheck_" + key + "_delta", delta, "V", "abs<=0.002; khác tải divider", "PASS")
            elif test.endswith("02"):
                cap = sum(s[f"i(c{c})"] for c in (4, 5, 9, 10))
                charge = np.trapezoid(cap, t)
                expected_charge = 11.2e-6 * p["CSCALE"] * (rail[-1] - rail[0])
                assert abs(charge - expected_charge) < 0.005 * expected_charge
                assert np.isclose(max(cap), m["capacitor_peak"], rtol=1e-5, atol=1e-8)
                m["didt_abs_peak"] = float(max(abs(np.diff(-s["i(vj6)"]) / np.diff(t))))
                m["capacitor_charge"] = float(charge)
                metric("capacitor_charge_balance_error", abs(charge - expected_charge), "C", "<=0.5% C*dV", "PASS")
                metric("inrush_fuse_qualification", m["input_peak"], "A", "thermal/trip/current limit unmodeled", "CONDITIONAL")
                metric("settled_rail_min", m["rail_min"], "V", "4.5..5.5 at 4..5ms", "PASS" if 4.5 <= m["rail_min"] <= m["rail_max"] <= 5.5 else "FAIL")
                if name == "timestep_half":
                    reference = next(row for row in summary if row["case"] == "r1_rise1e-05")
                    delta = abs(m["input_peak"] / reference["input_peak"] - 1)
                    assert delta < 0.01
                    metric("timestep_peak_relative_error", delta, "ratio", "<=0.01", "PASS")
            else:
                metric("reverse_dc", m["reverse_dc"], "A", "<=2e-6 DESIGN_ASSUMPTION", "PASS" if m["reverse_dc"] <= 2e-6 else "FAIL")
                metric("reverse_rail_min", m["rail_min"], "V", ">=-0.3 PCM1808 absolute max", "PASS" if m["rail_min"] >= -0.3 else "FAIL")
                metric("q2_vgs_abs_max", max(abs(m["vgs_min"]), abs(m["vgs_max"])), "V", "<=12", "PASS" if max(abs(m["vgs_min"]), abs(m["vgs_max"])) <= 12 else "FAIL")
                window = t >= (110e-6 if test.endswith("04") else 0)
                m["channel_reverse_peak"] = float(max(-s["i(bq2)"][window]))
                m["body_reverse_peak"] = float(max(-s["i(dbody)"][window]))
                if test.endswith("04"):
                    m["precharge_v"] = float(np.interp(110e-6, t, rail))
                    assert 4.6 < m["precharge_v"] < 5.1
                    if name != "channel_off_control":
                        assert m["channel_reverse_peak"] > 0.05
                        assert m["body_reverse_peak"] < 1e-6
                        metric("charged_reverse_blocking", m["channel_reverse_peak"], "A", "<=2e-6", "FAIL")
                        expected_peak = (p["VIN"] + m["precharge_v"]) / (p["RFUSE"] + p["RWIRE"] + p["RON"] + 0.001)
                        assert abs(m["channel_reverse_peak"] / expected_peak - 1) < 0.02
                        comparisons.append((name, "channel_reverse_peak", expected_peak,
                            m["channel_reverse_peak"], m["channel_reverse_peak"] - expected_peak,
                            "A", "<=2% proxy ohmic at precharge, ideal source", source))
                    else:
                        assert m["channel_reverse_peak"] < 3e-6
                    if name == "timestep_half":
                        ref = next(r for r in summary if r["case"] == "charged_v5.25_r5")
                        delta = abs(m["channel_reverse_peak"] / ref["channel_reverse_peak"] - 1)
                        assert delta < 0.01
                        metric("timestep_peak_relative_error", delta, "ratio", "<=0.01", "PASS")
            summary.append(dict(case=name, **p, **m))
            print(test, name, flush=True)
        if test.endswith("01"):
            assert any(row[1] == "fuse20ohm_stress" and row[5] == "FAIL" for row in metrics)
        if test.endswith("03"):
            for control in ("diode_reversed_control", "channel_on_control"):
                assert any(row[1] == control and row[5] == "FAIL" for row in metrics)
        csv_write(out / "metrics.csv", ("metric", "case", "value", "unit", "limit", "status", "source_file"), metrics)
        csv_write(out / "summary.csv", summary[0].keys(), (row.values() for row in summary))
        if comparisons:
            csv_write(out / "xcheck.csv", ("case", "metric", "python", "ltspice", "delta", "unit", "conclusion", "source_file"), comparisons)
        plot(out, test, summary, waves)
        manifest["outcome"] = "CONDITIONAL"
        manifest["results"] = {"cases": len(summary), "fail_metrics": sum(row[5] == "FAIL" for row in metrics),
                               "self_checks": "PASS; giữ FAIL F1 cũ, lỗi cố ý và đảo cực khi tụ tích điện"}
        (out / "run.log").write_text(json.dumps(manifest["results"], ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        (out / "run.log").write_text(f"BLOCKED: {type(exc).__name__}: {exc}", encoding="utf-8")
        raise
    finally:
        manifest["outputs"] = [sha(path) for path in sorted(out.rglob("*")) if path.is_file() and path.name != "manifest.json"]
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(out, manifest["outcome"], flush=True)


def plot(out, test, summary, waves):
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), layout="constrained")
    fig.suptitle(test + " · MODEL_SIM / giả định, chưa đo phần cứng")
    if test.endswith("01"):
        for vin in (4.75, 5, 5.25):
            rows = [r for r in summary if r["case"].startswith(f"v{vin}_")]
            axes[0].plot([r["RFUSE"] for r in rows], [r["static_min"] for r in rows], "o--", label=f"{vin} V DC")
            axes[0].plot([r["RFUSE"] for r in rows], [r["pulse_min"] for r in rows], "x-", label=f"{vin} V xung")
        axes[0].axhline(4.5, color="red", ls=":", label="PCM1808 min 4,5 V")
        axes[0].set(xlabel="Điện trở F1 (Ω), dây vòng 1 Ω", ylabel="5V_ANA min (V)")
        for name in ("wire1_v4.75_r3.5", "wire1_v4.75_r5", "wire1_v4.75_r15", "fuse20ohm_stress"):
            s = waves[name]
            axes[1].plot(s["time"] * 1e3, s["v(ana)"], label=name)
        axes[1].axhline(4.5, color="red", ls=":", label="PCM1808 min · stress 20 Ω FAIL")
        axes[1].set(xlabel="Thời gian (ms)", ylabel="5V_ANA (V)")
    elif test.endswith("02"):
        for r in (3.5, 5):
            for rise in (1e-6, 10e-6, 1e-3):
                s = waves[f"r{r}_rise{rise:g}"]
                label = f"{r} Ω / ramp {rise * 1e6:g} µs"
                axes[0].plot(s["time"] * 1e3, s["v(ana)"], label=label)
                axes[1].plot(s["time"] * 1e3, -s["i(vj6)"] * 1e3, label=label)
        axes[0].set(xlabel="Thời gian (ms)", ylabel="5V_ANA (V)", xlim=(0.08, 1.3))
        axes[1].set(xlabel="Thời gian (ms)", ylabel="Dòng J6 (mA)", xlim=(0.08, 1.3))
    elif test.endswith("03"):
        for name in ("v5.25_r1", "diode_reversed_control", "channel_on_control"):
            s = waves[name]
            axes[0].plot(s["time"] * 1e3, s["v(ana)"], label=name)
            axes[1].plot(s["time"] * 1e3, abs(s["i(vj6)"]) * 1e6, label=name)
        axes[0].axhline(-0.3, color="red", ls=":", label="PCM1808 abs min −0,3 V")
        axes[0].set(xlabel="Thời gian (ms)", ylabel="5V_ANA (V)")
        axes[1].set(xlabel="Thời gian (ms)", ylabel="|Dòng J6| (µA)", yscale="log", ylim=(1e-3, None))
    else:
        for name in ("charged_v5.25_r3.5", "charged_v5.25_r5", "charged_v5.25_r15", "channel_off_control"):
            s = waves[name]
            axes[0].plot(s["time"] * 1e3, s["v(ana)"], label=name)
            axes[1].plot(s["time"] * 1e3, -s["i(bq2)"] * 1e3, label=name)
        axes[0].axhline(-0.3, color="red", ls=":", label="PCM1808 abs min −0,3 V")
        axes[0].set(xlabel="Thời gian (ms)", ylabel="5V_ANA (V)", xlim=(0.08, 5))
        axes[1].set(xlabel="Thời gian (ms)", ylabel="Dòng ngược kênh Q2 (mA)", xlim=(0.08, 0.4))
    for ax in axes:
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, ncols=2)
    fig.savefig(out / "result.png", dpi=300, bbox_inches="tight", pad_inches=0.15)
    fig.savefig(out / "result.pdf", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("baseline", "replay"), required=True)
    parser.add_argument("--test", choices=TESTS)
    args = parser.parse_args()
    self_check()
    records = inputs()
    version = subprocess.check_output(["powershell", "-NoProfile", "-Command", f"(Get-Item '{EXE}').VersionInfo.FileVersion"], text=True).strip()
    for test in ((args.test,) if args.test else TESTS):
        execute(test, args.case, records, version)
