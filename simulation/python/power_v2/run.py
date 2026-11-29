"""Tái lập ngân sách nguồn và kiểm bộ lọc PCM1808 bằng LTspice."""
import argparse
import json
import math
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from scipy.optimize import brentq

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "simulation/ltspice/tools"))
from run import EXE, MAIN, csv_write, read_measures, read_raw, read_text, sha

sys.path.insert(0, str(ROOT / "hardware/schematic/reset_power_notes"))
import c07_budget_d32 as c07


NETLISTS = ROOT / "simulation/ltspice/power_v2"
SOURCES = ROOT / "docs/design/power/sources.json"
CHANNELS = ("direct", "undamped", "damped")
LABELS = ("Cấp trực tiếp", "LC", "LC + nhánh RC")


def provenance():
    verified = []
    for source in json.loads(SOURCES.read_text(encoding="utf-8")):
        path = MAIN / "references/datasheets" / source["file"]
        digest = sha(path)
        with path.open("rb") as pdf:
            if pdf.read(5) != b"%PDF-" or digest["sha256"] != source["sha256"]:
                raise ValueError(f"PDF hoặc SHA256 sai: {path}")
        verified.append({**source, **digest})
    return verified


def voltage_at_load(ocv, resistance, i_3v3, input_power):
    # Nghiệm điện áp cao của nguồn Thévenin và tải dòng + công suất cố định.
    b = ocv - resistance * i_3v3
    discriminant = b**2 - 4 * resistance * input_power
    if b <= 0 or discriminant < 0:
        raise ValueError("Không có điểm làm việc điện áp cao trong mô hình")
    return (b + math.sqrt(discriminant)) / 2


def battery_budget(out):
    i_q = 80e-6
    digital_aux = (2 + 2.5) / 1000
    analog_aux = (2 + 0.6 + 11) / 1000
    load_5v_avg = (11 + 2.7 + 0.5) / 1000
    load_5v_step = 0.020
    cap_w = 0.8 * (125 - 45) / 184
    rows = []
    for mode, aux in (("digital", digital_aux), ("analog", analog_aux)):
        for vin in (4.95, 5.0, 5.25):
            limit = (cap_w - vin * i_q) / (vin - 3.135)
            avg = 0.100 + aux
            tj = 45 + 184 * ((vin - 3.135) * avg + vin * i_q)
            rows.append((mode, vin, avg * 1000, (0.187 + aux) * 1000,
                         (0.344 + aux) * 1000, (0.500 + aux) * 1000,
                         limit * 1000, (limit - avg) * 1000, tj))
    csv_write(out / "thermal.csv", (
        "mode", "vin_v", "avg_stress_ma", "ble_0dbm_scenario_ma", "ble_20dbm_scenario_ma",
        "source_step_scenario_ma", "continuous_limit_ma", "remaining_at_avg_ma", "tj_avg_c"
    ), rows)

    conversion = []
    for topology, boost_v in (("lc", 5.0), ("post_ldo", 5.65)):
        for vin in (4.95, 4.0, 3.85, 3.8):
            for eta in (0.60, 0.75, 0.90):
                ids = [boost_v * load / (eta * vin) for load in (load_5v_avg, load_5v_step)]
                conversion.append((topology, boost_v, vin, eta, ids[0] * 1000, ids[1] * 1000,
                                   (0.100 + analog_aux + i_q + ids[0]) * 1000,
                                   (0.344 + analog_aux + i_q + ids[1]) * 1000))
    csv_write(out / "boost_current.csv", (
        "topology", "boost_v", "vin_tp_v", "boost_eta", "boost_avg_in_ma", "boost_stress_in_ma",
        "pack_avg_ma", "pack_ble_high_scenario_ma"
    ), conversion)

    d36_error = c07.budget(4.0)["bound"] / 1000
    if not (abs(d36_error - 0.1171) < 0.0001 and abs(rows[0][6] - 191.42) < 0.1):
        raise ValueError("Không tái lập được mốc D25/D36")
    battery = []
    topology_cases = (
        ("digital", 3.80, digital_aux, 0, 0),
        ("analog_lc", 3.85, analog_aux, 5 * load_5v_avg / 0.60, 5 * load_5v_step / 0.60),
        ("analog_post_ldo", 3.85, analog_aux, 5.65 * load_5v_avg / 0.60, 5.65 * load_5v_step / 0.60),
    )
    for mode, floor, aux, power_avg, power_peak in topology_cases:
        for peak_name, i_mcu in (("step_150", 0.150), ("ble_20dbm", 0.344), ("step_500", 0.500)):
            for resistance in (0.5, 1.0, 1.5, 2.0):
                i_peak = i_mcu + aux + i_q
                ocv = floor + resistance * (i_peak + power_peak / floor)
                v_sample = voltage_at_load(ocv, resistance, 0.100 + aux + i_q, power_avg)
                # Đối chứng KVL và nhánh nghiệm tại đáy VIN.
                v_floor = voltage_at_load(ocv, resistance, i_peak, power_peak)
                residual = v_sample + resistance * (0.100 + aux + i_q + power_avg / v_sample) - ocv
                if abs(v_floor - floor) > 1e-10 or abs(residual) > 1e-10 or v_sample < floor:
                    raise ValueError("Sai nhánh nghiệm hoặc cân bằng điện áp")
                stop = brentq(lambda s: s - c07.budget(s)["bound"] / 1000 - v_sample, v_sample, 6)
                step = math.ceil(stop * 20) / 20
                battery.append((mode, peak_name, resistance, floor, ocv, v_sample, v_sample - floor,
                                stop, step, 4 - d36_error - v_sample,
                                "CÓ BIÊN" if 4 - d36_error >= v_sample else "FAIL"))
    csv_write(out / "battery.csv", (
        "mode", "peak_scenario", "r_common_ohm", "vin_floor_v", "ocv_at_floor_v",
        "vin_during_read_v", "between_read_and_peak_sag_v", "min_stop_read_v",
        "stop_ceil_50mv_v", "d31_margin_v", "d31_model_result"
    ), battery)
    (out / "summary.json").write_text(json.dumps({
        "d36_bound_4v_mv": d36_error * 1000,
        "d25_limit_ma": rows[0][6],
        "analyzed_scenarios": len(battery),
        "d31_fail_scenarios": sum(row[-1] == "FAIL" for row in battery),
    }, indent=2), encoding="utf-8")
    return "CONDITIONAL"


def transfer(f, damped):
    # Đối chứng giải tích độc lập cho mạch RLC trong netlist.
    jw = 2j * np.pi * f
    y = 1 / (0.04 + 1 / (jw * 10e-6))
    if damped:
        y += 1 / (1 + 1 / (jw * 47e-6))
    return 1 / (1 + y * (0.4 + jw * 10e-6))


def filter_case(out, test_id):
    for name in ("filter_5v.inc", test_id + ".cir"):
        shutil.copy2(NETLISTS / name, out)
    command = [str(EXE), "-b", "-ascii", test_id + ".cir"]
    result = subprocess.run(command, cwd=out, capture_output=True, timeout=45)
    (out / "ltspice_console.txt").write_bytes(result.stdout + result.stderr)
    result.check_returncode()
    log = out / (test_id + ".log")
    if any(message in read_text(log).lower() for message in ("error", "fatal", "failed")):
        raise ValueError(f"Kiểm tra log LTspice {log}")
    raw = out / (test_id + ".raw")
    names, data = read_raw(raw)
    x = data[:, 0].real
    waveforms = [data[:, names.index(f"V({name})")] for name in CHANNELS]
    high = test_id == "PWR_SIM01"
    if high:
        figure, (ax, filtered_ax) = plt.subplots(2, sharex=True, figsize=(9.0, 6.0), layout="constrained")
    else:
        figure, ax = plt.subplots(figsize=(9.0, 4.8), layout="constrained")
    rows = []
    if test_id == "PWR_SIM03":
        for index, (name, label, waveform) in enumerate(zip(CHANNELS, LABELS, waveforms)):
            expected = np.ones(x.size) if index == 0 else transfer(x, damped=index == 2)
            if not np.allclose(waveform, expected, rtol=0.001, atol=1e-8):
                raise ValueError(f"AC và mạch giải tích lệch tại {name}")
            gain_db = 20 * np.log10(abs(waveform))
            peak_index = np.argmax(gain_db)
            value = gain_db[peak_index]
            rows.append(("peak_ac_gain", name, value, "dB", 3, "FAIL" if value > 3 else "PASS",
                         raw.name, x[peak_index] if index else ""))
            ax.semilogx(x, gain_db, label=label)
        ax.axhline(3, color="grey", linestyle="--", linewidth=1, label="Mốc sàng lọc +3 dB")
        ax.set(xlabel="Tần số (Hz)", ylabel="Biên độ truyền (dB)", title="PWR_SIM03 · Cộng hưởng của bộ lọc 5 V")
    else:
        frequency, input_pp, start, end = (1.2e6, 0.100, 490e-6, 500e-6) if high else (2000, 0.020, 8.5e-3, 0.010)
        window = (x >= start) & (x <= end)
        measured = read_measures(log, [name + "_pp" for name in CHANNELS])
        x_scale = 1e6 if high else 1e3
        for index, (name, label, waveform) in enumerate(zip(CHANNELS, LABELS, waveforms)):
            value = measured[name + "_pp"]
            expected = input_pp * (1 if index == 0 else abs(transfer(frequency, damped=index == 2)))
            if not (math.isclose(value, expected, rel_tol=0.02) and
                    math.isclose(value, np.ptp(waveform[window]), rel_tol=0.02)):
                raise ValueError(f".meas, RAW hoặc mạch giải tích lệch tại {name}")
            rows.append(("ripple_pp", name, value * 1000, "mVpp", 1, "FAIL" if value > 0.001 else "PASS",
                         raw.name, frequency))
            segment = waveform[window]
            target_ax = filtered_ax if high and index else ax
            target_ax.plot((x[window] - start) * x_scale, (segment - segment.mean()) * 1000,
                           label=f"{label} ({value * 1000:.3f} mVpp)" if high else label,
                           color=f"C{index}", linestyle="--" if index == 2 else "-")
        ax.set(ylabel="So với trung bình (mV)",
               title=f"{test_id} · Ripple giả định tại {'1,2 MHz' if high else '2 kHz'}")
        if high:
            filtered_ax.set(xlabel="Thời gian trong cửa sổ (µs)", ylabel="So với trung bình (mV)")
        else:
            ax.set_xlabel("Thời gian trong cửa sổ (ms)")
    for axes in figure.axes:
        axes.margins(x=0.02, y=0.25 if high else 0.10)
        axes.grid(True, alpha=0.25)
        axes.legend(loc="upper right" if high else "best")
    figure.savefig(out / "response.png", dpi=300)
    figure.savefig(out / "response.pdf")
    plt.close(figure)
    csv_write(out / "metrics.csv", (
        "metric", "case", "value", "unit", "limit", "status", "source_file", "frequency_hz"
    ), rows)
    return "FAIL" if any(row[5] == "FAIL" for row in rows) else "PASS"


def execute(test_id, tag, sources):
    started = datetime.now(timezone.utc)
    case = tag if test_id == "PWR_BUDGET01" else "filter_" + tag
    out = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{test_id}_{case}"
    out.mkdir()
    local_inputs = [Path(__file__), SOURCES, Path(c07.__file__), ROOT / "decisions/DECISIONS.md",
                    ROOT / "simulation/ltspice/tools/run.py"]
    if test_id != "PWR_BUDGET01":
        local_inputs += [NETLISTS / "filter_5v.inc", NETLISTS / (test_id + ".cir")]
    runner = out / "run_snapshot.py"
    shutil.copy2(__file__, runner)
    manifest = {
        "run_id": out.name, "test_id": test_id, "evidence_level": "MODEL_SIM",
        "started_utc": started.isoformat(), "command": [
            "py", "-3.10", "simulation/python/power_v2/run.py", "--case", tag
        ],
        "environment": {"PYTHONIOENCODING": "utf-8"},
        "tool": {"python": platform.python_version(), "numpy": np.__version__,
                 "scipy": scipy.__version__, "matplotlib": matplotlib.__version__},
        "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "inputs": [sha(path) for path in local_inputs] + sources,
        "interface_sources": [
            "4913e8dd785e4ee7e91859708929162910fe8af7:docs/design/afe/reference_netlist.md",
            "dbb20f2169741b72cf1fdf65699bd0c54e022fbb:hardware/handoff/08_pin_map_icd.md",
        ],
    }
    if test_id == "PWR_BUDGET01":
        manifest["parameters"] = {"v3v3_min_v": 3.135, "ta_c": 45, "theta_ja_c_per_w": 184,
                                  "adc_settle_ms": 30, "efficiency_cases": [0.60, 0.75, 0.90],
                                  "r_common_ohm": [0.5, 1, 1.5, 2], "boost_load_mA": [14.2, 20],
                                  "vin_floor_v": {"digital": 3.80, "analog": 3.85}}
        manifest["assumptions"] = "Pack Thévenin, tải 3V3 dòng cố định, boost công suất cố định theo mỗi ca."
        manifest["limitations"] = "Tải và sag là kịch bản; thiếu dòng/hiệu suất/ADC thực đo."
    else:
        manifest["tool"]["ltspice"] = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", f"(Get-Item '{EXE}').VersionInfo.FileVersion"],
            text=True).strip()
        manifest["ltspice_command"] = [str(EXE), "-b", "-ascii", test_id + ".cir"]
        manifest["parameters"] = {"effective_filter_c_uF": 10, "l_uH": 10, "load_mA": 14.2,
                                  "damper_c_uF": 47, "damper_r_ohm": 1,
                                  "max_ripple_mVpp": 1, "max_ac_gain_dB": 3,
                                  "stimulus": {"PWR_SIM01": "100 mVpp, 1.2 MHz", "PWR_SIM02": "20 mVpp, 2 kHz",
                                               "PWR_SIM03": "1 V AC, 100 Hz–3 MHz"}[test_id]}
        manifest["assumptions"] = "Kích sin/sweep lý tưởng tại đầu ra boost, tải VCC + MCP6022 cố định 14,2 mA."
        manifest["limitations"] = "Nguồn kích lý tưởng; bỏ qua vòng boost, ESL, tải động, EMI và PSRR ADC."
    try:
        outcome = battery_budget(out) if test_id == "PWR_BUDGET01" else filter_case(out, test_id)
        manifest["outcome"] = outcome
        (out / "run.log").write_text(f"{test_id} {outcome}\n", encoding="utf-8")
    except Exception as exc:
        manifest["outcome"] = "BLOCKED"
        (out / "run.log").write_text(f"{type(exc).__name__}: {exc}\n", encoding="utf-8")
        raise
    finally:
        manifest["outputs"] = [sha(path) for path in sorted(out.iterdir()) if path.is_file()]
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{out.name} {outcome}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("baseline", "replay"), required=True)
    args = parser.parse_args()
    os.chdir(ROOT)
    sources = provenance()
    for test in ("PWR_BUDGET01", "PWR_SIM01", "PWR_SIM02", "PWR_SIM03"):
        execute(test, args.case, sources)
