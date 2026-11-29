import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
import numpy as np
from scipy import __version__ as scipy_version
from scipy.integrate import quad

import model


HERE = Path(__file__).resolve().parent
WORKTREE = HERE.parents[2]
MATLAB_SOURCE = WORKTREE / "simulation/matlab/xcheck_afe"
TEST_ID = "ANA_XCHECK01"
COLORS = ("#0072B2", "#007D60", "#6F4DA0", "#C24221", "#715D15")
COUPLING_LABELS = {
    "fig26_rc": "RC Fig. 26",
    "multi_16k": "Nhiều cực, 16 kHz",
    "multi_16k_half_c": "Nhiều cực, 16 kHz, C × 0,5",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(WORKTREE), *args], text=True).strip()


def write_csv(path, rows):
    rows = list(rows)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def numerical_checks(values):
    checks = [
        ("prompt", "sensitivity_diff", 25.12, 0.005),
        ("prompt", "sensitivity_SE", 12.59, 0.005),
        ("prompt", "fig26_rc_output_hz", 2.65, 0.005),
        ("prompt", "mclk_hz_16000", 4096000, 0),
        ("§6.3", "bclk_hz_16000", 1024000, 0),
        ("§6.3", "mclk_hz_48000", 12288000, 0),
        ("§6.3", "bclk_hz_48000", 3072000, 0),
        ("RMS 3 Vpp", "adc_full_scale", 1.0606601717798212, 1e-12),
        ("p0 × 10^5.5", "pressure_110", 6.324555320336759, 1e-12),
        ("Johnson √4kTR, 25 °C", "thermal_1000", 4.057785107, 1e-8),
    ]
    for low, high in model.BANDS_HZ:
        for corner in model.FLICKER_CORNERS_HZ:
            integrated, _ = quad(lambda f: 8.7**2 * (1 + corner / f), low, high, epsabs=1e-9)
            checks.append(("SciPy quad PSD", f"opamp_{low}_{high}_{corner}", np.sqrt(integrated) / 1000, 1e-10))
    for reference, key, expected, tolerance in checks:
        actual, unit = values[key]
        assert abs(actual - expected) <= tolerance, (key, expected, actual, tolerance)
        yield dict(reference=reference, metric=key, expected=expected, actual=actual,
                   abs_delta=abs(actual - expected), abs_tolerance=tolerance, unit=unit, status="PASS")

    sweep = list(model.headroom_rows())
    assert len(sweep) == 656
    assert np.isclose(model.pressure_pa(50) / model.pressure_pa(30), 10)
    for mode in model.SENSITIVITY_DBV:
        for gain in model.GAINS:
            limit = model.clipping_spl_db(mode, gain)
            at_limit = model.pressure_pa(limit) * model.sensitivity_v_pa(mode) * gain
            assert np.isclose(at_limit, model.ADC_FULL_SCALE_VRMS)
    assert values["multi_16k_20_over_100"][0] >= -1 > values["multi_16k_half_c_20_over_100"][0]
    assert values["multi_16k_20_over_100"][0] < values["fig26_rc_20_over_100"][0] < 0


def matlab_check(exe, out, values, manifest):
    def matlab_string(path):
        return str(path).replace("'", "''")

    command = [str(exe), "-batch", f"addpath('{matlab_string(MATLAB_SOURCE)}'); "
               f"xcheck_afe_check('{matlab_string(out)}')"]
    manifest["commands"]["matlab"] = command
    with (out / "matlab.log").open("wb") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=180, check=True)
    manifest["tools"]["matlab"] = (out / "matlab_version.txt").read_text(encoding="utf-8").strip()
    with (out / "matlab_checkpoints.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    from_matlab = {row["metric"]: float(row["value"]) for row in rows}
    assert len(rows) == len(from_matlab) and from_matlab.keys() == values.keys()
    comparisons = []
    for key, (python, unit) in values.items():
        matlab = from_matlab[key]
        delta = abs(python - matlab)
        tolerance = max(1e-10, abs(python) * 1e-12)
        comparisons.append(dict(metric=key, python=python, matlab=matlab, abs_delta=delta,
                                abs_tolerance=tolerance, unit=unit,
                                status="PASS" if delta <= tolerance else "FAIL"))
    write_csv(out / "checkpoints.csv", comparisons)
    assert all(row["status"] == "PASS" for row in comparisons)
    return len(comparisons)


def save_plot(fig, out, name):
    fig.savefig(out / f"{name}.png", dpi=300)
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def plots(out, sweep, opamp, frequencies):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.45), layout="constrained", sharey=True)
    fig.suptitle("Biên độ tại ngõ vào PCM1808 · tín hiệu sin tương đương 1 kHz", fontweight="bold")
    for ax, mode in zip(axes, ("SE", "diff")):
        for color, gain in zip(COLORS, model.GAINS):
            rows = [row for row in sweep if row["mode"] == mode and row["gain"] == gain]
            ax.plot([r["spl_db"] for r in rows[:-1]], [r["headroom_db"] for r in rows[:-1]],
                    color=color, label=f"{gain}×")
            ax.plot(120, rows[-1]["headroom_db"], "o", mfc="white", color=color)
        ax.axhspan(-30, 0, color="#FBE7E4", zorder=0)
        ax.axhline(0, linewidth=1.0, color="#AC302A", linestyle="--")
        ax.set(title="OUT+ đơn cực" if mode == "SE" else "Vi sai sang đơn cực lý tưởng",
               xlabel="Mức áp suất âm tại cổng mic (dB SPL)", xlim=(28, 123), ylim=(-30, 110))
        ax.grid(alpha=0.24)
    axes[0].set_ylabel("Headroom so với 3 Vpp (dB)")
    axes[0].legend(title="Gain mô hình", loc="upper right", ncols=2, fontsize=9)
    axes[1].text(0.02, 0.06, "Vùng hồng: yêu cầu vượt full scale\nVòng rỗng: ca thao tác 120 dB SPL giả định",
                 transform=axes[1].transAxes, fontsize=8.5, va="bottom")
    save_plot(fig, out, "headroom")

    fig, ax = plt.subplots(figsize=(8.8, 4.8), layout="constrained")
    for color, (case, label) in zip((COLORS[0], COLORS[2], COLORS[3]), COUPLING_LABELS.items()):
        gain = model.coupling_gain_db(frequencies, case) - model.coupling_gain_db(100, case)
        ax.semilogx(frequencies, gain, label=label, color=color)
        at_20hz = model.coupling_gain_db(20, case) - model.coupling_gain_db(100, case)
        ax.plot(20, at_20hz, "o", ms=4, color=color)
    ax.axvspan(20, 60, color="#DDEEF1", alpha=0.75)
    ax.axhline(-1, color="#A33B35", linestyle="--", linewidth=1)
    ax.text(65, -0.97, "Mốc −1 dB tại 20 Hz", color="#8B3933", fontsize=9, va="bottom")
    ax.set(title="Đáp tuyến điện của chuỗi coupling và HPF", xlabel="Tần số (Hz)",
           ylabel="Biên độ so với 100 Hz (dB)", xlim=(15, 2000), ylim=(-2.9, 0.22))
    ax.set_xticks([20, 60, 100, 200, 500, 1000, 2000])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(alpha=0.24, which="both")
    save_plot(fig, out, "frequency_response")

    fig, ax = plt.subplots(figsize=(8.8, 4.7), layout="constrained")
    positions = np.arange(len(model.BANDS_HZ))
    for index, (color, corner) in enumerate(zip(COLORS, model.FLICKER_CORNERS_HZ)):
        noise = [row["input_uvrms"] for row in opamp if row["flicker_hz"] == corner]
        ax.bar(positions + (index - 1.5) * 0.19, noise, width=0.17, color=color,
               label=f"{corner} Hz" if corner else "0 Hz · nhiễu trắng")
    ax.set(title="MCP6022 · tích phân mật độ nhiễu điện áp đầu vào", ylabel="Nhiễu đầu vào (µVrms)",
           xticks=positions, xticklabels=[f"{lo}–{hi} Hz" for lo, hi in model.BANDS_HZ], ylim=(0, 0.75))
    ax.legend(title="Giả định góc 1/f", fontsize=9, loc="upper left")
    ax.grid(axis="y", alpha=0.24)
    ax.set_axisbelow(True)
    save_plot(fig, out, "opamp_noise")


def calculate(out, project, matlab, manifest):
    for source in json.loads((HERE / "sources.json").read_text(encoding="utf-8")):
        pdf = project / "references/datasheets" / source["filename"]
        with pdf.open("rb") as stream:
            if stream.read(4) != b"%PDF" or sha256(pdf) != source["sha256"]:
                raise ValueError(f"Sai chữ ký hoặc SHA256 của {pdf}")
        manifest["inputs"].append(dict(source, path=str(pdf)))

    values = model.checkpoints()
    write_csv(out / "self_checks.csv", numerical_checks(values))
    sweep = list(model.headroom_rows())
    write_csv(out / "headroom.csv", sweep)
    write_csv(out / "clipping_thresholds.csv", (
        dict(mode=mode, gain=gain, nominal_spl_db=model.clipping_spl_db(mode, gain),
             plus_2db_spl_db=model.clipping_spl_db(mode, gain) - 2)
        for mode in model.SENSITIVITY_DBV for gain in model.GAINS))

    frequencies = np.unique(np.r_[np.geomspace(1, 2000, 401), 20, 30, 40, 60, 100, 500, 1000, 2000])
    response = []
    coupling = []
    for case in model.COUPLING_CASES:
        gain = model.coupling_gain_db(frequencies, case)
        gain100 = float(model.coupling_gain_db(100, case))
        delta20 = values[f"{case}_20_over_100"][0]
        response.extend(dict(case=case, frequency_hz=f, relative_to_midband_db=db,
                             relative_to_100hz_db=db - gain100) for f, db in zip(frequencies, gain))
        sample_rate, cap_scale = model.COUPLING_CASES[case]
        coupling.append(dict(case=case, sample_rate_hz=sample_rate, cap_scale=cap_scale,
                             **model.coupling_components(case), relative_20_to_100_db=delta20,
                             variation_100_to_2000_db=float(model.coupling_gain_db(2000, case) - gain100),
                             lf_target="PASS" if delta20 >= -1 else "FAIL"))
    write_csv(out / "response.csv", response)
    write_csv(out / "coupling.csv", coupling)
    write_csv(out / "clocks.csv", model.clock_rows())
    write_csv(out / "thermal_noise.csv", (
        dict(resistance_ohm=r, low_hz=low, high_hz=high, temperature_k=model.TEMPERATURE_K,
             density_nv_sqrt_hz=model.thermal_density_v_sqrt_hz(r) * 1e9,
             open_circuit_uvrms=model.thermal_density_v_sqrt_hz(r) * np.sqrt(high - low) * 1e6)
        for r in model.THERMAL_OHM for low, high in model.BANDS_HZ))
    opamp = [dict(low_hz=low, high_hz=high, flicker_hz=corner,
                  input_uvrms=model.opamp_noise_vrms(low, high, corner) * 1e6)
             for low, high in model.BANDS_HZ for corner in model.FLICKER_CORNERS_HZ]
    write_csv(out / "opamp_noise.csv", opamp)

    checks = matlab_check(matlab, out, values, manifest) if matlab else 0
    metrics = [dict(metric="model_checkpoints_matlab", case="independent", value=checks,
                    unit="count", limit=len(values), status="PASS" if matlab else "PENDING",
                    source_file="checkpoints.csv" if matlab else "")]
    metrics.extend(dict(metric="relative_20_to_100", case=row["case"], value=row["relative_20_to_100_db"],
                        unit="dB", limit=-1, status=row["lf_target"], source_file="coupling.csv") for row in coupling)
    write_csv(out / "metrics.csv", metrics)
    plots(out, sweep, opamp, frequencies)
    return f"PASS assert Python và tích phân PSD SciPy. Mốc MATLAB đạt {checks}/{len(values)}."


def main():
    if not __debug__:
        raise RuntimeError("Chạy Python với assert được bật.")
    parser = argparse.ArgumentParser(description="Đối chứng AFE/ADC V2")
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--case", choices=("baseline", "replay"), default="baseline")
    parser.add_argument("--matlab", type=Path)
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    out = args.project_root.resolve() / "runs" / f"{started:%Y%m%dT%H%M%SZ}_{TEST_ID}_{args.case}"
    out.mkdir(parents=True)
    manifest = dict(run_id=out.name, test_id=TEST_ID, evidence_level="MODEL_SIM",
                    started_utc=started.isoformat(), command=[sys.executable, *sys.argv],
                    commands={}, working_directory=str(Path.cwd()),
                    branch=git("branch", "--show-current"), source_commit=git("rev-parse", "HEAD"),
                    tools=dict(python=sys.version, numpy=np.__version__, scipy=scipy_version,
                               matplotlib=matplotlib.__version__),
                    parameters={k: v for k, v in vars(model).items() if k.isupper()},
                    inputs=[], assumptions=["Sóng sin 1 kHz; SPL giả định tại cổng mic; H_mic(1 kHz)=1.",
                                            "Các tầng có bộ đệm lý tưởng; HPF ADC xấp xỉ một cực.",
                                            "Nền nhiễu trắng op-amp, góc 1/f giả định và nhiệt trở hở mạch."],
                    limitations=["Dạng sóng quá độ, PSD thực, clipping tầng AFE và SPL trong khoang chờ đo.",
                                 "Clock tính theo PCM1808; timing trên ESP32 và module chờ đo."],
                    outcome="FAIL")
    source_files = [HERE / "run.py", HERE / "model.py", HERE / "sources.json",
                    WORKTREE / "docs/design/MASTER_PROMPT_V2.md", WORKTREE / "decisions/DECISIONS.md"]
    if args.matlab:
        source_files.append(MATLAB_SOURCE / "xcheck_afe_check.m")
    manifest["source_files"] = {path.relative_to(WORKTREE).as_posix(): sha256(path) for path in source_files}

    try:
        summary = calculate(out, args.project_root.resolve(), args.matlab, manifest)
        manifest["outcome"] = "PASS"
    except Exception as error:
        manifest["error"] = repr(error)
        summary = f"FAIL {error!r}"
        raise
    finally:
        (out / "run.log").write_text(summary + "\n", encoding="utf-8")
        manifest["outputs"] = {path.name: sha256(path) for path in sorted(out.iterdir()) if path.is_file()}
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(out)
        print(summary)


if __name__ == "__main__":
    main()
