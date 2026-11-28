"""Chạy DSP01, lưu kết quả độc lập rồi mới đối chiếu CSV."""

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from scipy.signal import freqs

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import NullFormatter, ScalarFormatter


REPO = Path(__file__).resolve().parents[3]
MAIN_REPO = Path("E:/PROJECTS/ong_nghe_dien_tu")
MATLAB_SOURCE = REPO / "simulation/matlab/dsp01/dsp01.m"
DATASHEET = MAIN_REPO / "references/datasheets/INMP441.pdf"
PYTHON_METHODS = ("python_magnitude", "scipy_freqs")
MATLAB_METHODS = ("matlab_magnitude", "matlab_freqs")
RESPONSE_FIELDS = ("frequency_hz", "cutoff_hz", "gain_db", "relative_to_100hz_db", "implementation")
METRIC_FIELDS = ("metric", "case", "value", "unit", "limit", "status", "source_file")
FORMULA_LIMIT_DB = 1e-10


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def git_revision(ref):
    return subprocess.check_output(["git", "rev-parse", ref], cwd=REPO, text=True).strip()


def frequency_grid(dsp):
    low, high = dsp["sweep_min_hz"], dsp["sweep_max_hz"]
    grid = np.round(np.geomspace(low, high, 601), 9)
    grid[[0, -1]] = [low, high]
    return np.unique(np.r_[grid, dsp["checkpoint_hz"], dsp["relative_reference_hz"]])


def response_rows(frequency, cutoffs, curves):
    for index, hz in enumerate(frequency):
        for cutoff in cutoffs:
            for method, gain in curves[cutoff].items():
                yield (hz, cutoff, *gain[index], method)


def compute_python(dsp, output):
    frequency = frequency_grid(dsp)
    cutoffs = sorted(dsp["model_cutoffs_hz"])
    reference = np.searchsorted(frequency, dsp["relative_reference_hz"])
    curves = {}
    for cutoff in cutoffs:
        magnitude_db = 20 * np.log10(frequency / np.hypot(frequency, cutoff))
        _, transfer = freqs([1, 0], [1, 2 * np.pi * cutoff], 2 * np.pi * frequency)
        curves[cutoff] = {}
        for method, gain in zip(PYTHON_METHODS, (magnitude_db, 20 * np.log10(abs(transfer))), strict=True):
            curves[cutoff][method] = np.column_stack([gain, gain - gain[reference]])
    write_csv(output, RESPONSE_FIELDS, response_rows(frequency, cutoffs, curves))


def read_response(path, methods, frequency, cutoffs, exact_points):
    rows = np.genfromtxt(path, delimiter=",", names=True, dtype=None, encoding="utf-8")
    if rows.dtype.names != RESPONSE_FIELDS or rows.size != frequency.size * len(cutoffs) * len(methods):
        raise ValueError(f"Sai cấu trúc hoặc số dòng: {path.name}")
    curves = {}
    for cutoff in cutoffs:
        curves[cutoff] = {}
        for method in methods:
            series = rows[(rows["cutoff_hz"] == cutoff) & (rows["implementation"] == method)]
            series_hz = series["frequency_hz"]
            if (len(series) != len(frequency) or not np.all(np.diff(series_hz) > 0)
                    or not np.allclose(series_hz, frequency, rtol=0, atol=2e-9)
                    or not np.all(np.isin(exact_points, series_hz))):
                raise ValueError(f"Sai lưới tần số: {path.name}, {cutoff} Hz, {method}")
            values = np.column_stack([series["gain_db"], series["relative_to_100hz_db"]])
            if not np.all(np.isfinite(values)):
                raise ValueError(f"Gain không hữu hạn: {path.name}, {cutoff} Hz, {method}")
            curves[cutoff][method] = values
    return curves


def derived_gain(frequency, cutoff):
    return -10 * math.log1p((cutoff / frequency) ** 2) / math.log(10)


def matlab_path(path):
    return path.as_posix().replace("'", "''")


def compare(run, dsp, metrics):
    frequency = frequency_grid(dsp)
    cutoffs = sorted(dsp["model_cutoffs_hz"])
    checkpoints = sorted(dsp["checkpoint_hz"])
    reference = dsp["relative_reference_hz"]
    ref_index = np.searchsorted(frequency, reference)
    points = [*checkpoints, reference]
    python = read_response(run / "response_python.csv", PYTHON_METHODS, frequency, cutoffs, points)
    matlab = read_response(run / "response_matlab.csv", MATLAB_METHODS, frequency, cutoffs, points)
    curves = {cutoff: python[cutoff] | matlab[cutoff] for cutoff in cutoffs}
    write_csv(run / "response.csv", RESPONSE_FIELDS, response_rows(frequency, cutoffs, curves))

    cross_limit = dsp["cross_tool_tolerance_db"]
    for cutoff, curve in curves.items():
        py_gain, scipy_gain, matlab_gain, freqs_gain = (value[:, 0] for value in curve.values())
        for case, error, limit in (
            ("python", abs(py_gain - scipy_gain), FORMULA_LIMIT_DB),
            ("matlab", abs(matlab_gain - freqs_gain), FORMULA_LIMIT_DB),
            ("cross_tool", np.maximum(abs(py_gain - matlab_gain), abs(scipy_gain - freqs_gain)), cross_limit),
        ):
            value = float(error.max())
            metrics.append(("max_gain_delta", f"{case}_{cutoff}Hz", value, "dB", f"<= {limit:g}",
                            "PASS" if value <= limit else "FAIL", "response.csv"))
        for method, values in curve.items():
            gain, relative = values.T
            min_step = float(np.diff(gain).min())
            normalization_error = float(np.max(abs(relative - (gain - gain[ref_index]))))
            case = f"{method}_{cutoff}Hz"
            metrics.append(("min_gain_step", case, min_step, "dB", "> 0",
                            "PASS" if min_step > 0 else "FAIL", "response.csv"))
            metrics.append(("max_normalization_error", case, normalization_error, "dB", f"<= {FORMULA_LIMIT_DB:g}",
                            "PASS" if normalization_error <= FORMULA_LIMIT_DB else "FAIL", "response.csv"))

    nominal = dsp["mic_nominal_cutoff_hz"]
    rounded_spec = {20: -10.000, 40: -5.119, 60: -3.010, 100: -1.335}
    check_rows = []
    checkpoint_errors = []
    for hz in checkpoints:
        index = np.searchsorted(frequency, hz)
        expected = derived_gain(hz, nominal)
        actual = [values[index, 0] for values in curves[nominal].values()]
        max_error = max(abs(value - expected) for value in actual)
        checkpoint_errors.append(max_error)
        cross_error = max(abs(actual[0] - actual[2]), abs(actual[1] - actual[3]))
        target = rounded_spec.get(hz) if nominal == 60 else None
        passed = (max_error <= FORMULA_LIMIT_DB and cross_error <= cross_limit
                  and (target is None or round(expected, 3) == target))
        check_rows.append((hz, nominal, "DERIVED", expected, target, *actual, max_error, FORMULA_LIMIT_DB,
                           cross_error, cross_limit, expected - derived_gain(reference, nominal),
                           curves[nominal]["python_magnitude"][index, 1], "PASS" if passed else "FAIL"))
    write_csv(run / "checkpoints.csv",
              ("frequency_hz", "cutoff_hz", "expected_evidence_level", "expected_gain_db", "spec_rounded_gain_db",
               *[f"{method}_gain_db" for method in PYTHON_METHODS + MATLAB_METHODS],
               "max_expected_delta_db", "expected_tolerance_db", "max_python_matlab_delta_db",
               "cross_tool_tolerance_db", "expected_relative_to_100hz_db", "relative_to_100hz_db", "status"),
              check_rows)
    metrics.append(("max_checkpoint_error", f"nominal_{nominal}Hz", max(checkpoint_errors), "dB", f"<= {FORMULA_LIMIT_DB:g}",
                    "PASS" if all(row[-1] == "PASS" for row in check_rows) else "FAIL", "checkpoints.csv"))
    return frequency, curves


def fig5_overlay(path, frequency, model_relative, reference, run, metrics):
    rows = np.genfromtxt(path, delimiter=",", names=True, dtype=float, encoding="utf-8-sig")
    if rows.dtype.names is None or not {"frequency_hz", "source_gain_db"}.issubset(rows.dtype.names):
        raise ValueError("Fig. 5 cần cột frequency_hz và source_gain_db.")
    rows = np.sort(np.atleast_1d(rows), order="frequency_hz")
    hz, gain = rows["frequency_hz"], rows["source_gain_db"]
    if (len(hz) < 2 or not np.all(np.isfinite(hz)) or not np.all(np.isfinite(gain))
            or hz[0] <= 0 or not np.all(np.diff(hz) > 0) or not hz[0] <= reference <= hz[-1]):
        raise ValueError("Fig. 5 cần tần số dương, duy nhất, gain hữu hạn và bao phủ điểm chuẩn 100 Hz.")
    source_ref = float(np.interp(np.log(reference), np.log(hz), gain))
    overlap = (hz >= frequency[0]) & (hz <= frequency[-1])
    if not np.any(overlap):
        raise ValueError("Không có điểm Fig. 5 trong lưới mô hình.")
    overlap_hz = hz[overlap]
    source_relative = gain[overlap] - source_ref
    model_at_source = np.interp(np.log(overlap_hz), np.log(frequency), model_relative)
    delta = model_at_source - source_relative
    filename = "fig5_comparison.csv"
    write_csv(run / filename,
              ("frequency_hz", "source_gain_db", "source_relative_to_100hz_db",
               "model_relative_to_100hz_db", "model_minus_source_db"),
              zip(overlap_hz, gain[overlap], source_relative, model_at_source, delta, strict=True))
    for metric, value, unit in (
        ("fig5_points_compared", int(overlap.sum()), "points"),
        ("fig5_max_absolute_delta", float(abs(delta).max()), "dB"),
        ("fig5_rmse", float(np.sqrt(np.mean(delta ** 2))), "dB"),
    ):
        metrics.append((metric, "digitized_overlap", value, unit, "", "REPORTED", filename))
    coverage = [float(hz[0]), float(hz[-1])]
    return hz, gain - source_ref, {"status": "REPORTED", "source_coverage_hz": coverage,
                                   "compared_range_hz": [float(overlap_hz[0]), float(overlap_hz[-1])],
                                   "source_gain_at_reference_db": source_ref,
                                   "interpolation": "Tuyến tính theo log(Hz), chỉ trong miền dữ liệu.",
                                   "evidence_level": "MODEL_SIM"}


def plot_response(run, frequency, curves, dsp, overlay):
    nominal = dsp["mic_nominal_cutoff_hz"]
    reference = dsp["relative_reference_hz"]
    plt.rcParams["pdf.fonttype"] = 42
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained", width_ratios=[1.6, 1])
    fig.suptitle(f"DSP01 · Đáp tuyến mô hình INMP441 quy chiếu {reference} Hz", fontsize=14, weight="bold")
    for ax, bounds, ticks in zip(
        axes, [(frequency[0], frequency[-1]), (20, 60)], [None, [20, 30, 40, 60]], strict=True
    ):
        ax.set_xscale("log")
        for cutoff, color in zip(sorted(curves), ("#a66a05", "#1b4b7a", "#287558"), strict=True):
            ax.plot(frequency, curves[cutoff]["python_magnitude"][:, 1], color=color,
                    lw=2 if cutoff == nominal else 1.4, ls="-" if cutoff == nominal else "--",
                    label=f"Mô hình {cutoff} Hz")
        if overlay is not None:
            hz, relative, _ = overlay
            ax.plot(hz, relative, ".-", color="#8c2964", ms=2, lw=1.2, label="Fig. 5 số hóa")
            for left, right in ((bounds[0], min(hz[0], bounds[1])), (max(hz[-1], bounds[0]), bounds[1])):
                if left < right:
                    ax.axvspan(left, right, color="#999999", alpha=0.14)
        ax.set(xlim=bounds, xlabel="Tần số (Hz)", ylabel="Gain tương đối (dB)")
        ax.grid(True, which="major", alpha=0.27)
        if ticks:
            ax.set_xticks(ticks, labels=[str(tick) for tick in ticks])
            ax.xaxis.set_minor_formatter(NullFormatter())
            zoom_gain = np.concatenate([curve["python_magnitude"][(frequency >= 20) & (frequency <= 60), 1]
                                        for curve in curves.values()])
            if overlay is not None:
                zoom_gain = np.r_[zoom_gain, relative[(hz >= 20) & (hz <= 60)]]
            ax.set_ylim(bottom=zoom_gain.min() - 0.7, top=max(0, zoom_gain.max()) + 0.3)
        else:
            ax.xaxis.set_major_formatter(ScalarFormatter())
            ax.legend(loc="lower right", frameon=False)
    axes[0].set_title("Toàn dải 10–5000 Hz")
    zoom_note = "Vùng xám: ngoại suy mô hình ngoài dải Fig. 5" if overlay else "Chưa đối chiếu với dữ liệu Fig. 5"
    axes[1].set_title(f"Phóng to 20–60 Hz\n{zoom_note}", fontsize=10)
    fig.savefig(run / "frequency_response.png", dpi=300)
    fig.savefig(run / "frequency_response.pdf")
    plt.close(fig)


def run_dsp01(args):
    started = datetime.now(timezone.utc)
    run_id = f"{started:%Y%m%dT%H%M%SZ}_DSP01_{args.case}"
    run = args.run_root.resolve() / run_id
    run.mkdir(parents=True, exist_ok=False)
    snapshot = run / "inputs"
    snapshot.mkdir()
    inputs = []
    metrics = []
    implementation = "BLOCKED"
    fig5 = {"status": "NOT_RUN", "reason": "Chưa cung cấp CSV số hóa Fig. 5."}
    command = {"python": subprocess.list2cmdline([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]])}
    tool = {"Python": sys.version.split()[0], "NumPy": np.__version__, "SciPy": scipy.__version__,
            "Matplotlib": matplotlib.__version__, "MATLAB": "Chưa xác định"}
    parameters = {"log_grid_points_before_merge": 601, "log_grid_rounding_decimals": 9,
                  "formula_tolerance_db": FORMULA_LIMIT_DB}
    limitations = [
        "Mô hình bậc một cho đáp tuyến tự nhiên của MEMS. Bên dưới vùng có dữ liệu hãng chỉ là ngoại suy mô hình.",
        "Digital filter nội bộ được ghi riêng, không ghép vào H(s).",
        "Thiếu đáp tuyến đầu nghe, adapter, phantom và sai khác mẫu. T04–T06 và G2 cần dữ liệu bench.",
        "Chênh lệch với Fig. 5, nếu có, là kết quả mô tả vì chưa đặt ngưỡng nghiệm thu.",
    ]
    manifest = {"run_id": run_id, "test_id": "DSP01", "evidence_level": "MODEL_SIM",
                "started_utc": started.isoformat(), "command": command, "tool": tool,
                "baseline_git_commit": git_revision("HEAD"), "parameters": parameters, "inputs": inputs,
                "assumptions": [
                    "H(s) = s / (s + 2*pi*fc), gain tiệm cận 0 dB. Cutoff 40/60/80 Hz là sweep khảo sát.",
                    "Checkpoint DERIVED dùng -10*log10(1 + (fc/f)^2). Gain tương đối trừ gain tại điểm chuẩn.",
                    "DS-INMP441-00 Rev.1.1 trang 9 Fig. 5 là đáp tuyến điển hình đo được, caption không nêu Fs.",
                    "Trang 13 Table 7: HPF số -3 dB ở 3.7 Hz tại Fs danh định 48 kHz, tỉ lệ theo Fs.",
                    "Trang 13: LPF số có mép passband 0.423*Fs, ripple 0.04 dB và điểm -6 dB tại 0.5*Fs.",
                ], "limitations": limitations}
    outcome = "BLOCKED"
    detail = ""
    try:
        for source in (args.config.resolve(), Path(__file__).resolve(), MATLAB_SOURCE):
            copy = snapshot / source.name
            shutil.copyfile(source, copy)
            inputs.append({"source": str(source), "path": copy.relative_to(run).as_posix(), "sha256": sha256(copy)})
        if DATASHEET.is_file():
            inputs.append({"path": str(DATASHEET), "sha256": sha256(DATASHEET), "pages": [9, 13],
                           "evidence_level": "SOURCE_REPORTED"})
        else:
            limitations.append(f"Không tìm thấy datasheet cục bộ tại {DATASHEET}.")
        config_path = snapshot / args.config.name
        config = json.loads(config_path.read_text(encoding="utf-8"))
        dsp = config["dsp"]
        sample_rate = config["acquisition"]["sample_rate_hz"]
        parameters.update(dsp, sensor=config["sensor"]["primary"], sample_rate_hz=sample_rate,
                          digital_filter_derived_hz={"hpf_minus_3db": 3.7 * sample_rate / 48000,
                                                     "lpf_passband_edge": 0.423 * sample_rate,
                                                     "lpf_minus_6db": 0.5 * sample_rate})
        batch = (f"addpath('{matlab_path(snapshot)}'); "
                 f"dsp01('{matlab_path(config_path)}','{matlab_path(run)}');")
        matlab_command = [str(args.matlab.resolve()), "-batch", batch]
        command["matlab"] = subprocess.list2cmdline(matlab_command)
        with (run / "matlab.log").open("wb") as matlab_log:
            process = subprocess.run(matlab_command, cwd=run, stdout=matlab_log, stderr=subprocess.STDOUT, timeout=240)
        version_file = run / "matlab_version.json"
        if version_file.is_file():
            tool.update(json.loads(version_file.read_text(encoding="utf-8")))
        if process.returncode != 0:
            implementation = "FAIL" if (run / "response_matlab.csv").is_file() else "BLOCKED"
            raise RuntimeError(f"MATLAB thoát mã {process.returncode}; xem matlab.log.")

        compute_python(dsp, run / "response_python.csv")
        implementation = "FAIL"
        frequency, curves = compare(run, dsp, metrics)
        implementation = "FAIL" if any(row[-2] == "FAIL" for row in metrics) else "PASS"
        overlay = None
        if args.fig5_csv:
            fig5_path = args.fig5_csv.resolve()
            try:
                copy = snapshot / "datasheet_fig5_points.csv"
                shutil.copyfile(fig5_path, copy)
                csv_hash = sha256(copy)
                inputs.append({"source": str(fig5_path), "path": copy.relative_to(run).as_posix(), "sha256": csv_hash})
                for name in ("datasheet_fig5_metadata.json", "manifest.json"):
                    source = fig5_path.with_name(name)
                    if not source.is_file():
                        continue
                    destination = snapshot / name
                    shutil.copyfile(source, destination)
                    inputs.append({"source": str(source), "path": destination.relative_to(run).as_posix(),
                                   "sha256": sha256(destination)})
                metadata_path = snapshot / "datasheet_fig5_metadata.json"
                provenance = {}
                if metadata_path.is_file():
                    metadata = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
                    if metadata.get("csv_sha256") != csv_hash:
                        raise ValueError("SHA256 của CSV Fig. 5 sai so với metadata.")
                    if DATASHEET.is_file() and metadata.get("source", {}).get("sha256") != sha256(DATASHEET):
                        raise ValueError("SHA256 của PDF INMP441 sai so với metadata Fig. 5.")
                    provenance = {key: metadata[key] for key in ("run_id", "read_uncertainty", "measurement_conditions")
                                  if key in metadata}
                    provenance["metadata_path"] = metadata_path.relative_to(run).as_posix()
                else:
                    limitations.append("CSV Fig. 5 thiếu metadata bên cạnh để đối chiếu phương pháp và sai số đọc.")
                nominal = dsp["mic_nominal_cutoff_hz"]
                overlay = fig5_overlay(copy, frequency, curves[nominal]["python_magnitude"][:, 1],
                                       dsp["relative_reference_hz"], run, metrics)
                fig5 = overlay[2]
                fig5["digitization_provenance"] = provenance
            except (OSError, ValueError) as exc:
                fig5 = {"status": "BLOCKED", "reason": str(exc), "requested_csv": str(fig5_path)}
        if overlay is None:
            metrics.append(("fig5_comparison", "digitized_overlap", "", "", "", fig5["status"],
                            "inputs/datasheet_fig5_points.csv" if (snapshot / "datasheet_fig5_points.csv").is_file() else ""))
        plot_response(run, frequency, curves, dsp, overlay)
        outcome = "BLOCKED" if implementation == "PASS" and fig5["status"] == "BLOCKED" else implementation
        detail = f"Đối chiếu hiện thực: {implementation}. Đối chiếu Fig. 5: {fig5['status']}."
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        detail = str(exc)
        outcome = "BLOCKED" if implementation == "BLOCKED" else "FAIL"
    finally:
        write_csv(run / "metrics.csv", METRIC_FIELDS, metrics)
        (run / "dsp01.log").write_text(detail + "\n", encoding="utf-8")
        manifest.update(outcome=outcome, outcome_detail=detail, implementation_comparison=implementation,
                        datasheet_fig5_comparison=fig5,
                        outputs=[{"path": path.relative_to(run).as_posix(), "sha256": sha256(path)}
                                 for path in sorted(run.iterdir()) if path.is_file()])
        write_json(run / "manifest.json", manifest)
    print(f"{run}\n{outcome}: {detail}")
    return 0 if outcome == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=REPO / "configs/phase1.json")
    parser.add_argument("--matlab", type=Path, default=Path("E:/Programer/bin/matlab.exe"))
    parser.add_argument("--run-root", type=Path, default=MAIN_REPO / "runs")
    parser.add_argument("--case", default="default")
    parser.add_argument("--fig5-csv", type=Path, help="Đường dẫn CSV số hóa từ gói fig5.")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.case):
        parser.error("--case chỉ nhận chữ, số, dấu gạch ngang và gạch dưới.")
    return run_dsp01(args)


if __name__ == "__main__":
    raise SystemExit(main())
