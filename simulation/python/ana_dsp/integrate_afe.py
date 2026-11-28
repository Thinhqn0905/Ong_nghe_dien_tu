"""ANA_DSP03: nạp AFE/ADC complex và noise band từ run đã bàn giao của C."""

import csv
import hashlib
import json
import math
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PROFILE = Path(__file__).with_name("afe_profile.json")
REPO = PROFILE.resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
TONES = (20, 30, 40, 60, 100, 500, 1000, 2000)
BANDS = ((20, 60), (20, 500), (50, 2000))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def exact_row(rows, hz):
    matches = [r for r in rows if math.isclose(float(r["frequency_hz"]), hz, rel_tol=0, abs_tol=1e-8)]
    if len(matches) != 1:
        raise ValueError(f"C transfer thiếu hoặc trùng tone {hz} Hz")
    return matches[0]


def main():
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    source = REPO / profile["source_evidence_dir"]
    inputs = {"manifest.json": "source_manifest_sha256", "transfer.csv": "source_transfer_sha256",
              "noise_budget.csv": "source_noise_budget_sha256",
              "budget_summary.json": "source_budget_summary_sha256"}
    for filename, key in inputs.items():
        if digest(source / filename) != profile[key]:
            raise ValueError(f"SHA256 C không khớp: {filename}")
    handoff = REPO / profile["source_handoff"]
    handoff_lf = handoff.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(handoff_lf).hexdigest() != profile["source_handoff_lf_sha256"]:
        raise ValueError("SHA256 handoff C không khớp")
    summary = json.loads((source / "budget_summary.json").read_text(encoding="utf-8"))
    if not math.isclose(summary["adc_fullscale_vrms"], profile["adc_full_scale_vrms"], abs_tol=1e-12):
        raise ValueError("Thang ADC khác C")
    if not math.isclose(profile["adc_full_scale_vpeak"], summary["adc_fullscale_vrms"]*math.sqrt(2),
                        rel_tol=0, abs_tol=1e-12):
        raise ValueError("Full scale RMS/peak không nhất quán")
    for key, value in zip(("input_pole_hz", "adc_coupling_pole_hz_approx"), profile["coupling_poles_hz"]):
        if not math.isclose(summary[key], value, abs_tol=1e-12):
            raise ValueError(f"Coupling khác C: {key}")
    if not math.isclose(summary["adc_internal_hpf_hz"], profile["adc_hpf_hz"], abs_tol=1e-12):
        raise ValueError("ADC HPF khác C")
    rows = read_csv(source / "transfer.csv")
    checkpoints = []
    for hz in TONES:
        r = exact_row(rows, hz)
        afe = complex(float(r["afe_real_v_v"]), float(r["afe_imag_v_v"]))
        adc = complex(float(r["adc_hpf_real"]), float(r["adc_hpf_imag"]))
        mic = 1j*hz / (profile["mic_fc_hz_assumed"] + 1j*hz)
        expected_adc = 1j*hz / (profile["adc_hpf_hz"] + 1j*hz)
        if abs(adc - expected_adc) > 1e-12:
            raise ValueError(f"ADC HPF complex khác mô hình C tại {hz} Hz")
        if not math.isclose(20*math.log10(abs(mic)), float(r["mic_hpf_db_assumed"]), abs_tol=1e-9):
            raise ValueError(f"Mic HPF khác giả định C tại {hz} Hz")
        electrical_db = 20*math.log10(abs(afe*adc))
        if not math.isclose(electrical_db, float(r["electrical_db"]), abs_tol=1e-9):
            raise ValueError(f"Gain complex khác CSV C tại {hz} Hz")
        checkpoints.append((hz, afe.real, afe.imag, adc.real, adc.imag, electrical_db,
                            20*math.log10(abs(afe*adc*mic))))
    gains = {r[0]: r[5] for r in checkpoints}
    # Ngưỡng sanity-check model gồm suy hao tải tại 100 Hz.
    if abs(gains[100] - 20*math.log10(profile["gain_v_per_v"])) > 0.05:
        raise ValueError("Gain tại 100 Hz khác gain danh định A1")
    if not math.isclose(gains[20]-gains[100], summary["lf20_relative100_db"], abs_tol=1e-9):
        raise ValueError("LF AFE/ADC khác budget C")
    noise = read_csv(source / "noise_budget.csv")
    band_rows = []
    for lo, hi in BANDS:
        matched = [r for r in noise if float(r["gain"]) == profile["gain_v_per_v"] and r["flicker_knee_hz_assumed"] == "0"
                   and r["adc_noise_factor_assumed"] == "1" and r["band_lo_hz"] == str(lo)
                   and r["band_hi_hz"] == str(hi) and r["contributor"] == "total_electronics"]
        if len(matched) != 1 or matched[0]["status"] != "DESIGN_ASSUMPTION":
            raise ValueError(f"Noise budget C thiếu band {lo}-{hi}")
        uv = float(matched[0]["output_uvrms_or_ratio"])
        psd = (uv*1e-6/profile["adc_full_scale_vrms"])**2/(hi-lo)
        peak_fs_psd = (uv*1e-6/profile["adc_full_scale_vpeak"])**2/(hi-lo)
        band_rows.append((lo, hi, uv, psd, peak_fs_psd))
    if not math.isclose(band_rows[1][3], profile["noise_psd_fs2_per_hz"], rel_tol=1e-12):
        raise ValueError("Noise PSD hook khác C")
    started = datetime.now(timezone.utc)
    run = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_ANA_DSP03_afe"
    run.mkdir(parents=True, exist_ok=False)
    for filename, header, records in (
        ("checkpoints.csv", ("frequency_hz", "afe_real_v_v", "afe_imag_v_v", "adc_hpf_real",
                             "adc_hpf_imag", "electrical_db", "with_mic_once_db"), checkpoints),
        ("noise_band_average.csv", ("lo_hz", "hi_hz", "electronics_output_uvrms_C",
                                    "equivalent_flat_psd_sine_rms_fs2_per_hz",
                                    "equivalent_flat_psd_peak_fs2_per_hz"), band_rows)):
        with (run / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(records)
    outcome = {"status": "PASS", "checkpoints": len(checkpoints),
               "electrical_20_relative_100_db": gains[20]-gains[100], "noise_bands": len(band_rows)}
    (run / "run.log").write_text(json.dumps(outcome)+"\n", encoding="utf-8")
    manifest = {"run_id": run.name, "test_id": "ANA_DSP03", "started_utc": started.isoformat(),
                "evidence_level": "MODEL_SIM", "command": "py -3.10 simulation/python/ana_dsp/integrate_afe.py",
                "tool": {"python": platform.python_version(), "numpy": np.__version__},
                "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
                "inputs": [{"path": str(p), "sha256": digest(p)} for p in
                           (PROFILE, Path(__file__), handoff, *(source / name for name in inputs))],
                "parameters": profile, "outputs": [{"path": p.name, "sha256": digest(p)} for p in run.iterdir()],
                "outcome": outcome,
                "limitations": ["Complex AFE/ADC của C, mic HPF giả định nhân một lần.",
                                "Coupling poles trong JSON chỉ cho regression hook; không cascade với complex transfer.",
                                "PSD tương đương phẳng từ tích phân band; không phải phổ noise đo hoặc PSD LF hãng.",
                                "Không có bench/phantom hay hiệu chuẩn áp suất."]}
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(run, manifest["outcome"])


if __name__ == "__main__":
    main()
