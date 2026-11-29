"""Chạy đối chứng A1 với dữ liệu Gate C1 đã đóng gói."""

import argparse
import csv
from datetime import datetime, timezone
import json
import platform
from pathlib import Path
import sys

import numpy as np
import scipy

import c1_model as a1
import model
from run import git, sha256, write_csv


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "simulation/ltspice/analog/evidence"
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
TOLERANCE_PCT = 1


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare(main, out, manifest):
    def record(path, expected=None):
        actual = sha256(path)
        require(expected is None or actual == expected, f"SHA256 sai: {path}")
        manifest["inputs"].append({"path": str(path), "sha256": actual})

    for path in (Path(__file__), Path(model.__file__), Path(a1.__file__),
                 Path(__file__).with_name("run.py"), ROOT / "docs/design/afe/design.md",
                 ROOT / "docs/design/afe/reference_netlist.md", ROOT / "decisions/DECISIONS.md",
                 ROOT / "simulation/ltspice/analog/a1.cir",
                 ROOT / "simulation/ltspice/analog/opamp_assumed.lib"):
        record(path.resolve())
    sources = ROOT / "docs/design/afe/sources.json"
    record(sources)
    for item in read_json(sources):
        if item["path"].endswith(".pdf") and any(part in item["revision"] for part in
                                                ("DS-000139", "SLES177B", "DS20001685F")):
            path = main / "references" / item["path"]
            with path.open("rb") as stream:
                require(stream.read(4) == b"%PDF", f"Không có chữ ký PDF: {path}")
            record(path, item["sha256"])
    package = EVIDENCE / "package_manifest.json"
    record(package)
    files = ("headroom.csv", "noise_budget.csv", "coupling_corners.csv",
             "budget_summary.json", "metrics.csv", "manifest.json")
    packaged = {Path(item["path"]).name: item["sha256"] for item in read_json(package)["outputs"]}
    for filename in files:
        record(EVIDENCE / filename, packaged[filename])
    gate_run = main / "runs" / read_json(EVIDENCE / "manifest.json")["run_id"]
    timing = gate_run / "ANA_SIM07_071_timing.json"
    gate_outputs = {Path(row["path"]).name: row["sha256"]
                    for row in read_json(EVIDENCE / "manifest.json")["outputs"]}
    record(timing, gate_outputs[timing.name])
    clocks = read_json(timing)
    budget = read_json(EVIDENCE / "budget_summary.json")

    rows = []

    def add(name, case, ours, reference, unit, source):
        require(np.isfinite(ours) and np.isfinite(reference), f"Số không hữu hạn: {name}, {case}")
        delta = ours - reference
        pct = (100 * abs(np.expm1(np.log(10) * delta / 20)) if unit == "dB"
               else 100 * abs(delta / reference) if reference else None)
        passed = (ours == reference) if pct is None else (pct <= TOLERANCE_PCT)
        rows.append(dict(metric=name, case=case, xcheck=ours, gate_c1=reference, unit=unit,
                         delta=delta, amplitude_or_linear_delta_pct=pct,
                         status="PASS" if passed else "FAIL", source_file=source))

    add("adc_full_scale", "VCC=5V", model.ADC_FULL_SCALE_VRMS,
        budget["adc_fullscale_vrms"], "Vrms", "budget_summary.json")
    clock = next(row for row in model.clock_rows() if row["lrck_hz"] == a1.FS)
    for freq, readout in (("lrck_hz", "fs_hz"), ("bclk_hz", "bclk_hz"), ("mclk_hz", "mclk_hz")):
        add(freq, "Fs=16000", clock[freq], clocks[readout], "Hz", timing.name)
    add("adc_internal_hpf", "Fs=16000", a1.FS * model.ADC_HPF_RATIO,
        budget["adc_internal_hpf_hz"], "Hz", "budget_summary.json")
    add("electrical_20_over_100", "nominal", a1.loss_20_100(),
        budget["lf20_relative100_db"], "dB", "budget_summary.json")
    corner_rows = read_csv(EVIDENCE / "coupling_corners.csv")
    corners = {tuple(float(row[k]) for k in ("effective_c_factor", "r_factor",
               "adc_r_factor_assumed", "aa_c_factor")): row for row in corner_rows}
    require(len(corners) == len(corner_rows) == 36, "Thiếu hoặc trùng corner C1")
    for key, ours in a1.corners():
        row = corners[key]
        add("electrical_20_over_100", "/".join(map(str, key)), ours,
            float(row["db20_relative100"]), "dB", "coupling_corners.csv")
        require(ours >= -1 and row["status"] == "PASS", f"Corner không đạt: {key}")

    head = read_csv(EVIDENCE / "headroom.csv")
    freqs = sorted({int(row["frequency_hz"]) for row in head})
    h = {}
    for gain in model.GAINS:
        h.update({(gain, f): abs(value) for f, value in
                  zip(freqs, a1.solve(freqs, gain)["signal"])})
    seen = set()
    clips = 0
    for row in head:
        spl, f, sens, gain = (int(row[key]) for key in
                              ("spl_db_assumed", "frequency_hz", "se_sensitivity_dbv_pa", "gain"))
        key = (spl, f, sens, gain)
        require(key not in seen, f"Trùng headroom: {key}")
        seen.add(key)
        case = f"{spl}dB_SPL/{f}Hz/{sens}dBVPa/G{gain}"
        p = model.pressure_pa(spl)
        sensitivity = model.sensitivity_v_pa("SE") * 10**((sens + 38) / 20)
        mic_hp = abs(a1.highpass(f, a1.MIC_CORNER_HZ))
        mic = p * sensitivity * mic_hp
        adc = mic * h[gain, f]
        c_mic, c_adc = float(row["mic_vrms"]), float(row["adc_vrms"])
        c_head = float(row["headroom_db"])
        clip = adc > model.ADC_FULL_SCALE_VRMS
        clips += clip
        add("pressure", case, p, float(row["pressure_pa_rms"]), "Pa", "headroom.csv")
        if spl == 95 and f == 1000 and gain == 10:
            add("sensitivity_se", str(sens), sensitivity * 1000,
                1000 * c_mic / (float(row["pressure_pa_rms"]) * mic_hp), "mV/Pa", "headroom.csv")
        add("mic", case, mic * 1000, c_mic * 1000, "mVrms", "headroom.csv")
        add("adc", case, adc, c_adc, "Vrms", "headroom.csv")
        add("headroom", case, 20 * np.log10(model.ADC_FULL_SCALE_VRMS / adc),
            c_head, "dB", "headroom.csv")
        add("clip", case, int(clip), int(row["adc_fullscale_status"] == "FAIL"), "flag", "headroom.csv")
        if spl == 110 and f == 1000:
            threshold = 20 * np.log10(model.ADC_FULL_SCALE_VRMS /
                                      (model.PRESSURE_REF_PA * sensitivity * mic_hp * h[gain, f]))
            add("clip_threshold", case, threshold, spl + c_head, "dB", "headroom.csv")
    require(len(seen) == 1632 and len(freqs) == 8, "Lưới headroom C1 đổi")
    add("clip_count", "30–110 dB SPL", clips, budget["clipping_rows"], "count", "budget_summary.json")
    spice = {row["case"]: row for row in read_csv(EVIDENCE / "metrics.csv")
             if row["metric"] == "clipped_fraction"}
    for gain, case in zip(model.GAINS, range(43, 47)):
        source = spice[f"ANA_SIM04_{case:03d}"]
        voltage = (model.pressure_pa(110) * 10**(-36 / 20) * h[gain, 1000])
        add("handling_clip", f"G{gain}/110dB_SPL/+2dB", int(voltage > model.ADC_FULL_SCALE_VRMS),
            int(float(source["value"]) > 0), "flag", "metrics.csv")

    noise_rows = read_csv(EVIDENCE / "noise_budget.csv")
    gate_noise = {(int(r["band_lo_hz"]), int(r["band_hi_hz"]), int(r["flicker_knee_hz_assumed"]),
                   int(r["adc_noise_factor_assumed"]), r["contributor"]): float(r["input_uvrms_or_ratio"])
                  for r in noise_rows if r["gain"] == "10"}
    require(len(gate_noise) == 297, "Lưới noise G10 C1 đổi")
    for lo, hi in model.BANDS_HZ:
        for knee in (0, 100, 1000):
            for factor in (1, 3, 10):
                ours = a1.noise(lo, hi, knee, factor)
                key = (lo, hi, knee, factor)
                c_afe = np.sqrt(sum(gate_noise[(*key, name)]**2 for name in ours
                                    if name not in ("afe_without_adc", "total_electronics", "adc_proxy")))
                for name, value in ours.items():
                    add(name, f"{lo}–{hi}Hz/fk={knee}/ADC×{factor}", value,
                        c_afe if name == "afe_without_adc" else gate_noise[(*key, name)],
                        "uVrms", "noise_budget.csv")
    write_csv(out / "comparison.csv", rows)
    manifest["rows"] = len(rows)
    manifest["mismatches"] = sum(row["status"] == "FAIL" for row in rows)
    return not manifest["mismatches"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=MAIN)
    parser.add_argument("--case", required=True, choices=("a", "b", "replay"))
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc)
    out = args.project_root.resolve() / "runs" / f"{stamp:%Y%m%dT%H%M%SZ}_V2_W2_C1_{args.case}"
    out.mkdir()
    manifest = {
        "run_id": out.name, "test_id": "V2_W2_C1", "evidence_level": "MODEL_SIM",
        "started_utc": stamp.isoformat(), "command": [sys.executable, *sys.argv],
        "branch": git("branch", "--show-current"), "baseline_commit": git("rev-parse", "HEAD"),
        "tool": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "inputs": [], "parameters": {"fs_hz": a1.FS, "gain_nominal": 10, "limit_pct": TOLERANCE_PCT,
                                      "cin_f": a1.CIN_F, "cout_f": a1.COUT_F},
        "assumptions": ["HPF bậc 1, op-amp một cực, VBIAS lý tưởng, PSD mic/ADC thực chưa đo."],
        "limitations": ["Ngưỡng clip từ tín hiệu sin tuyến tính; tần số là cấu hình danh định.",
                        "Noise ADC chỉ là kịch bản Gate C1 dựa trên SNR A-weighted tại 48 kHz."],
        "outcome": "FAIL",
    }
    print(out, flush=True)
    try:
        manifest["outcome"] = "PASS" if compare(args.project_root.resolve(), out, manifest) else "FAIL"
    except (OSError, ValueError, KeyError) as error:
        manifest["outcome"] = "BLOCKED" if isinstance(error, OSError) else "FAIL"
        manifest["error"] = str(error)
        print(error, file=sys.stderr)
    finally:
        message = f"{manifest['outcome']}: {manifest.get('mismatches', '?')} sai lệch / {manifest.get('rows', '?')} dòng"
        print(message)
        (out / "run.log").write_text(message + "\n", encoding="utf-8")
        manifest["outputs"] = [{"path": p.name, "sha256": sha256(p)} for p in sorted(out.iterdir())]
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    return 0 if manifest["outcome"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
