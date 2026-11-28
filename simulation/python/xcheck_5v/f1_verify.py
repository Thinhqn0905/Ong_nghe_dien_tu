"""Đối chứng độc lập F1 bằng mô hình nối tiếp R và tải bước RC."""

import argparse
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from hashlib import sha256
from math import exp, log
from pathlib import Path


def rail(r_f1, r_q2):
    resistance = 1.0 + r_f1 + r_q2
    dc = 4.75 - 0.0142 * resistance
    steady = 4.75 - 0.020 * resistance
    return {
        "r_f1_ohm": r_f1, "r_q2_ohm": r_q2, "dc_v": dc,
        "pulse_100us_v": steady + (dc - steady) * exp(-100e-6 / (resistance * 11.2e-6)),
        "steady_peak_v": steady, "steady_minus_reserve_v": steady - 0.025,
    }


def inrush(r_f1, limit=None):
    resistance = r_f1 + 0.5 + 0.06
    cap = 11.2e-6
    tau = resistance * cap
    peak = min(5.0 / resistance, limit) if limit is not None else 5.0 / resistance
    cc_s = cap * max(0.0, 5.0 - resistance * peak) / peak
    return {
        "r_f1_ohm": r_f1, "limit_a": limit, "peak_a": peak,
        "cc_s": cc_s, "tau_s": tau,
        "above_23c_itrip_s": cc_s + tau * log(peak / 0.4) if peak > 0.4 else 0.0,
        "i2t_a2s": peak**2 * (cc_s + tau / 2),
    }


def evidence(path, **metadata):
    data = path.read_bytes()
    if path.suffix == ".pdf" and not data.startswith(b"%PDF-"):
        raise ValueError(f"Chữ ký PDF sai: {path}")
    return {"path": str(path), "sha256": sha256(data).hexdigest(), **metadata}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=("a", "b"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    main_repo = root.parent.parent / "ong_nghe_dien_tu"
    datasheets = main_repo / "references" / "datasheets"
    started = datetime.now(timezone.utc)
    test_id = "V2_W2_F1_VERIFY"
    run = main_repo / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{test_id}_{args.case}"
    run.mkdir()

    bourns = evidence(
        datasheets / "Bourns_MF-NSMF_v2-w2-f1-select.pdf", revision="AF 09/26",
        url="https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf",
        pages=[1, 2, 3, 6, 7, 12], checked_ict="2026-11-29",
    )
    if bourns["sha256"] != "1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb":
        raise ValueError("SHA256 không khớp bản Bourns đã đối chiếu")

    results = {
        "rail": {"r1_23c": rail(3.3, 0.06), "screen_25c": rail(3.5, 0.06),
                 "screen_60c": rail(5.0, 0.12)},
        "inrush": {"legacy_cc_100ma": inrush(5.0, 0.1), "legacy_cv": inrush(5.0),
                   "r1_cv": inrush(3.3), "rmin_cv": inrush(0.6),
                   "fixture_cc_30ma": inrush(0.6, 0.03)},
    }
    report = run / "results.json"
    report.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    message = f"{run.name} | CONDITIONAL | MODEL_SIM | {report.name}"
    log_path = run / "run.log"
    log_path.write_text(message + "\n", encoding="utf-8")

    manifest = {
        "run_id": run.name, "test_id": test_id, "started_utc": started.isoformat(),
        "command": subprocess.list2cmdline([sys.executable, *sys.argv]), "cwd": str(Path.cwd()),
        "branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip(),
        "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
        "tools": {"python": platform.python_version()},
        "evidence_level": "MODEL_SIM", "outcome": "CONDITIONAL",
        "parameters": {
            "rail": {"lab_v": 4.75, "loop_ohm": 1.0, "dc_a": 0.0142, "peak_a": 0.02,
                     "reserve_v": 0.025, "pulse_s": 100e-6, "cap_f": 11.2e-6},
            "inrush": {"lab_v": 5.0, "loop_ohm": 0.5, "r_q2_ohm": 0.06, "cap_f": 11.2e-6,
                       "itrip_23c_a": 0.4},
        },
        "assumptions": ["R và C cố định; Q2 dẫn ngay; bỏ tải IC trong ca nạp tụ.",
                        "CC đáp ứng tức thời trong ca giới hạn dòng."],
        "limitations": ["Thiếu R ở 25/60 °C trên mẫu và dữ liệu R sau trip.",
                        "Thiếu thời gian trip tối thiểu ở 60 °C và trace khởi động."],
        "inputs": [bourns, evidence(Path(__file__).resolve()),
                   evidence(datasheets / "AO3401A.pdf", revision="3.1", pages=[2, 3]),
                   evidence(datasheets / "PCM1808_SLES177B.pdf", revision="SLES177B", pages=[4]),
                   *[evidence(root / name) for name in (
                       "decisions/DECISIONS.md", "hardware/breadboard/fixture_two_rail.md",
                       "hardware/schematic/analog_v2/analog_v2.net",
                       "hardware/schematic/stethoscope_v1/stethoscope_v1.net",
                   )]],
        "outputs": [evidence(report), evidence(log_path)],
    }
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(message)


if __name__ == "__main__":
    main()
