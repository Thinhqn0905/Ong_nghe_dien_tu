"""Chạy MATLAB độc lập, sau đó mới mở đầu ra Python để đối chiếu."""

import argparse
import csv
import json
import shutil
import subprocess
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile

REPO = Path(__file__).resolve().parents[2]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
MATLAB = Path("E:/Programer/bin/matlab.exe")
sys.path.insert(0, str(REPO))
from dsp.stetho_dsp.filters import bandpass_sos
from simulation.python.dsp04_05.common import csv_write, sha256, write_manifest

FILTERS = REPO / "dsp/stetho_dsp/filters.py"
SIGNAL_FILES = {
    "heart_a0001": ("physionet_2016/a0001.wav", 2000, 641, 900,
                    "54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0"),
    "kauh_DP102": ("kauh_lung_v3/Audio_Files/DP102_N,N,P L L,41,M.wav", 4000, 1601, 1900,
                   "ad319ead7b78384745dfa604d202ce601cce6fddf318b9a9941887828d2a7296"),
    "kauh_DP1": ("kauh_lung_v3/Audio_Files/DP1_Asthma,I E W,P L L,70,M.wav", 4000, 1601, 1900,
                 "4a1d265458c705575b8b7b331c3ddfa4e7e4dcc9c0bec8c0502c8c402fdb0934"),
}
CHECKPOINTS = [20, 30, 40, 60, 100, 500, 1000, 2000]
BANDS = [(20, 60), (50, 2000)]
MODES = ("heart", "lung")
VARIANTS = ("default", "matched")
LIMITS = {
    "gain_db": 1e-6, "phase_deg": 1e-5, "group_delay_ms": 1e-5,
    "sos": 1e-12, "sos_relative_gain": 1e-12, "fir": 1e-12, "parseval": 1e-12,
    "default_loss_pp": 0.25, "matched_loss_pp": 1e-4,
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def verified_file(folder, name, inputs):
    manifest = folder / "manifest.json"
    outputs = {entry["path"]: entry["sha256"] for entry in read_json(manifest)["outputs"]}
    path = folder / name
    if sha256(path) != outputs[name]:
        raise ValueError(f"SHA256 khác manifest: {path}")
    inputs.update((manifest, path))
    return path


def metric(metrics, name, case, error, unit, limit, source):
    status = "PASS" if abs(error) <= limit else "FAIL"
    metrics.append((name, case, error, unit, f"<= {limit:g} (|giá trị|)", status, source))
    return status


def compare_dsp04(run, baseline, config, inputs, metrics):
    ref = verified_file(baseline, "response.csv", inputs)
    manifest = read_json(baseline / "manifest.json")
    hashes = {Path(entry["path"]).name: entry["sha256"] for entry in manifest["inputs"]}
    for path, name in ((FILTERS, "filters.py"), (run / "source/phase1.json", "phase1.json")):
        if sha256(path) != hashes[name]:
            raise ValueError(f"Khác nguồn thiết kế DSP04 đã chạy: {name}")
    order = manifest["parameters"]["prototype_order"]
    fs = config["acquisition"]["sample_rate_hz"]
    bands = {mode: config["dsp"][f"{mode}_band_hz"] for mode in MODES}
    expected = {(row["mode"], float(row["frequency_hz"])): row for row in rows(ref)
                if float(row["frequency_hz"]) in CHECKPOINTS}
    measured = rows(run / "matlab_response.csv")
    keys = {(mode, f) for mode in MODES for f in CHECKPOINTS}
    if set(expected) != keys or len(measured) != len(keys):
        raise ValueError("Thiếu checkpoint DSP04.")
    comparisons = []
    for row in measured:
        key = row["mode"], float(row["frequency_hz"])
        reference = expected.pop(key)
        for name, unit in (("gain_db", "dB"), ("phase_deg", "deg"), ("group_delay_ms", "ms")):
            actual, py = float(row[name]), float(reference[name])
            delta = actual - py
            if name == "phase_deg":
                delta = (delta + 180) % 360 - 180
            status = metric(metrics, name, f"{key[0]}_{key[1]:g}Hz", delta, unit,
                            LIMITS[name], "checkpoints.csv")
            comparisons.append((*key, name, actual, py, delta, unit, LIMITS[name], status))
    csv_write(run / "checkpoints.csv",
              ["mode", "frequency_hz", "metric", "matlab", "python", "delta", "unit", "limit", "status"],
              comparisons)

    matlab_sections = rows(run / "matlab_sos.csv")
    coefficients = []
    for mode in MODES:
        selected = [r for r in matlab_sections if r["mode"] == mode]
        names = ("b0", "b1", "b2", "a0", "a1", "a2")
        matlab_sos = np.array([[float(r[col]) for col in names] for r in selected])
        python_sos = bandpass_sos(mode, fs, bands, order=order)
        csv_write(run / f"python_sos_{mode}.csv", names, python_sos)
        sections = []
        gains = []
        for sos in (matlab_sos, python_sos):
            gains.append(np.prod(sos[:, 0] / sos[:, 3]))
            numerator = sos[:, :3] / sos[:, [0]]
            denominator = sos[:, 3:] / sos[:, [3]]
            # Xếp theo mẫu số, giữ cặp zero–pole của từng section.
            normalized = np.column_stack((numerator, denominator))
            sections.append(sorted(normalized, key=lambda row: tuple(row[3:])))
        gains[0] *= float(selected[0]["gain"])
        for section, (m, p) in enumerate(zip(*sections, strict=True), start=1):
            for name, actual, py in zip(names, m, p, strict=True):
                delta = actual - py
                status = metric(metrics, "sos_coefficient", f"{mode}_{section}_{name}",
                                delta, "1", LIMITS["sos"], "sos_comparison.csv")
                coefficients.append((mode, section, name, actual, py, delta, LIMITS["sos"], status))
        delta = (gains[0] - gains[1]) / gains[1]
        status = metric(metrics, "sos_relative_gain", mode, delta, "1",
                        LIMITS["sos_relative_gain"], "sos_comparison.csv")
        coefficients.append((mode, 0, "cascade_gain_relative", *gains, delta,
                             LIMITS["sos_relative_gain"], status))
    csv_write(run / "sos_comparison.csv",
              ["mode", "section", "coefficient", "matlab", "python", "delta", "limit", "status"], coefficients)
    return comparisons


def pcg_full_band(path):
    fs, x = wavfile.read(path)
    if fs != 16000 or x.dtype != np.float32 or x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError(f"WAV Python sai định dạng: {path}")
    hz = np.fft.rfftfreq(x.size, 1 / fs)
    spectrum = np.fft.rfft(x.astype(float) / x.size)
    return tuple(2 * np.sum(abs(spectrum[(hz >= low) & (hz < high)]) ** 2)
                 for low, high in ((50, 2000), (1000, 2000)))


def compare_replay(run, records, inputs, metrics):
    if not records:
        return []
    root = MAIN / "runs"
    refs = {
        "pcg_replay": root / "20261128T122857Z_DSP02_default",
        "pcg_energy": root / "20261128T122911Z_DSP03_default",
        "kauh_replay": root / "20261128T130238Z_DSP02_kauh_v3",
        "kauh_energy": root / "20261128T130321Z_DSP03_kauh_v3",
    }
    ref_loss = {}
    pcg_rows = []
    ids = {record["id"] for record in records}
    if "heart_a0001" in ids:
        ref = verified_file(refs["pcg_energy"], "heart_energy_loss.csv", inputs)
        p0, p_above = pcg_full_band(verified_file(refs["pcg_replay"], "heart_a0001_before.wav", inputs))
        for row in rows(ref):
            fc = int(row["cutoff_hz"])
            p1, _ = pcg_full_band(verified_file(refs["pcg_replay"], f"heart_a0001_fc{fc}.wav", inputs))
            loss = 100 * (p0 - p1) / p0
            ref_loss["heart_a0001", fc, 20, 60] = float(row["loss_pct_of_before_20_60"])
            ref_loss["heart_a0001", fc, 50, 2000] = loss
            pcg_rows.append((fc, p0, p1, loss, 100 * p_above / p0))
        csv_write(run / "python_pcg_50_2000.csv",
                  ["cutoff_hz", "before_FS2", "after_FS2", "loss_pct", "before_above_native_nyquist_pct"],
                  pcg_rows)
    if ids - {"heart_a0001"}:
        ref = verified_file(refs["kauh_energy"], "lung_band_energy.csv", inputs)
        for row in rows(ref):
            band = int(row["band_low_hz"]), int(row["band_high_hz"])
            if row["signal"] in ids and row["cutoff_hz"] and band in BANDS:
                key = (row["signal"], int(row["cutoff_hz"]), *band)
                ref_loss[key] = float(row["loss_pct_of_before_band"])

    fir_rows = rows(run / "matlab_fir.csv")
    for record in records:
        ident = record["id"]
        folder, name = (("pcg_replay", "resample_fir.csv") if ident == "heart_a0001"
                        else ("kauh_replay", "kauh_resample_fir.csv"))
        py_taps = [float(r["coefficient"]) for r in rows(verified_file(refs[folder], name, inputs))]
        matlab_taps = [float(r["coefficient"]) for r in fir_rows
                       if r["signal"] == ident and r["variant"] == "matched"]
        delta = np.max(abs(np.asarray(matlab_taps) - py_taps))
        metric(metrics, "matched_fir_max_error", ident, delta, "1", LIMITS["fir"], "matlab_fir.csv")

    comparison = []
    energy = rows(run / "matlab_energy.csv")
    seen = set()
    for r in energy:
        key = r["signal"], int(r["cutoff_hz"]), int(r["band_low_hz"]), int(r["band_high_hz"])
        variant = r["variant"]
        if (*key, variant) in seen:
            raise ValueError(f"Dòng replay bị lặp: {key}, {variant}")
        seen.add((*key, variant))
        actual, reference = float(r["loss_pct"]), ref_loss[key]
        delta = actual - reference
        case = "_".join(map(str, (*key, variant)))
        limit = LIMITS[f"{variant}_loss_pp"]
        status = metric(metrics, "replay_loss", case, delta, "pp", limit, "replay_comparison.csv")
        metric(metrics, "parseval_error", case, float(r["parseval_error_FS2"]), "FS^2",
               LIMITS["parseval"], "matlab_energy.csv")
        comparison.append((*key, variant, actual, reference, delta, limit, status))
    if seen != {(*key, variant) for key in ref_loss for variant in VARIANTS}:
        raise ValueError("Thiếu tổ hợp MATLAB/Python trong đối chiếu replay.")
    csv_write(run / "replay_comparison.csv",
              ["signal", "cutoff_hz", "band_low_hz", "band_high_hz", "variant", "matlab_pct",
               "python_pct", "delta_pp", "limit_pp", "status"], comparison)
    return comparison


def plot_comparison(run, checkpoints, replay):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for ax, (name, label) in zip(axes.flat, (("gain_db", "Gain (dB)"), ("phase_deg", "Pha (độ)"),
                                           ("group_delay_ms", "Trễ nhóm (ms)"))):
        for mode in MODES:
            points = [r for r in checkpoints if r[0] == mode and r[2] == name]
            ax.semilogx([r[1] for r in points], [r[5] for r in points], "o-", label=mode)
        ax.set(xlabel="Tần số (Hz)", ylabel=f"MATLAB − Python · {label}")
        ax.legend()
    ax = axes[1, 1]
    for ident in dict.fromkeys(r[0] for r in replay):
        for low, high in BANDS:
            points = [r for r in replay if r[0] == ident and r[2:4] == (low, high)]
            native = [r for r in points if r[4] == "default"]
            controlled = {r[1]: r[7] for r in points if r[4] == "matched"}
            ax.plot([r[1] for r in native], [r[7] - controlled[r[1]] for r in native], "o-",
                    label=f"{ident.removeprefix('heart_').removeprefix('kauh_')} · {low}–{high} Hz")
    ax.set(xlabel="Cutoff HPF (Hz)", ylabel="FIR mặc định − FIR Kaiser (điểm %)", xticks=(40, 60, 80),
           title="Ảnh hưởng nội suy trong MATLAB")
    if replay:
        ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.27))
    for ax in axes.flat:
        ax.axhline(0, color="0.6", lw=0.8)
        ax.grid(alpha=0.2)
    fig.savefig(run / "comparison.png", dpi=300)
    fig.savefig(run / "comparison.pdf")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dsp04-run", type=Path, help="Mặc định lấy run DSP04 mới nhất.")
    args = parser.parse_args()
    baseline = args.dsp04_run or max((MAIN / "runs").glob("*_DSP04_butterworth*"))
    baseline = baseline.resolve()
    started = datetime.now(timezone.utc)
    stamp = started
    while True:
        run = MAIN / "runs" / f"{stamp:%Y%m%dT%H%M%SZ}_DSP_MATLAB_xcheck"
        try:
            run.mkdir()
            break
        except FileExistsError:
            stamp += timedelta(seconds=1)
    source = run / "source"
    source.mkdir()
    paths = [Path(__file__), Path(__file__).with_name("dsp_xcheck.m"), REPO / "configs/phase1.json",
             FILTERS, REPO / "simulation/python/dsp04_05/common.py"]
    for path in paths:
        shutil.copy2(path, source / path.name)
    datasheet = MAIN / "references/datasheets/INMP441.pdf"
    inputs = set(paths)
    if datasheet.is_file():
        inputs.add(datasheet)
    records, metrics = [], []
    job = {"order": 2, "checkpoints_hz": CHECKPOINTS, "bands_hz": BANDS, "kaiser_beta": 8.6,
           "records": records}
    command = [str(MATLAB), "-wait", "-logfile", "matlab.log", "-batch", "addpath('source'); dsp_xcheck"]
    tool = {}
    error = ""
    try:
        for ident, (name, native_fs, taps, cutoff, expected) in SIGNAL_FILES.items():
            wav = MAIN / "references/samples" / name
            if not wav.is_file():
                metrics.append(("wav_input", ident, "", "", str(wav), "BLOCKED", "job.json"))
                continue
            inputs.add(wav)
            if sha256(wav) != expected:
                raise ValueError(f"WAV khác SHA256 công bố trong handoff: {wav}")
            records.append(dict(id=ident, wav=wav.as_posix(), native_fs_hz=native_fs,
                                taps=taps, fir_cutoff_hz=cutoff))
        (run / "job.json").write_text(json.dumps(job, indent=2), encoding="utf-8")
        with (run / "matlab_console.log").open("wb") as log:
            subprocess.run(command, cwd=run, stdout=log, stderr=subprocess.STDOUT, check=True)
        tool = read_json(run / "matlab_version.json")
        checkpoints = compare_dsp04(run, baseline, read_json(source / "phase1.json"), inputs, metrics)
        replay = compare_replay(run, records, inputs, metrics)
        plot_comparison(run, checkpoints, replay)
    except FileNotFoundError as exc:
        error = traceback.format_exc()
        metrics.append(("required_file", "", "", "", str(exc), "BLOCKED", "run.log"))
    except Exception:
        error = traceback.format_exc()
        metrics.append(("execution", "", "", "", "", "FAIL", "run.log"))
    statuses = {r[5] for r in metrics}
    status = "FAIL" if "FAIL" in statuses else "BLOCKED" if "BLOCKED" in statuses else "PASS"
    csv_write(run / "metrics.csv", ["metric", "case", "value", "unit", "limit", "status", "source_file"], metrics)
    (run / "run.log").write_text(f"{status}\n{error}", encoding="utf-8")
    outputs = [{"path": p.relative_to(run).as_posix(), "sha256": sha256(p)}
               for p in sorted(run.rglob("*")) if p.is_file()]
    write_manifest(run, "DSP_MATLAB", sorted(inputs), {**job, "limits": LIMITS},
                   ["HPF bậc một, bilinear không prewarp, zero-state.",
                    "FFT toàn WAV, cửa sổ chữ nhật, công suất Parseval một phía, dải [lo, hi)."],
                   ["Nyquist gốc PCG/KAUH lần lượt 1/2 kHz. Phần gần mép bị ảnh hưởng bởi FIR.",
                    "WAV qua chuỗi thu nguồn. Bằng chứng chỉ áp dụng cho mô hình và ba WAV đã chọn."],
                   status, subprocess.list2cmdline([sys.executable, *sys.argv]),
                   {"outputs": outputs, "started_utc": started.isoformat(),
                    "matlab_command": command, "matlab_tool": tool, "matlab_cwd": str(run),
                    "dsp04_run": str(baseline), "references": ["INMP441.pdf tr. 4, 9, 13",
                    "reports/handoff/wave1_dsp04-05.md", "reports/handoff/wave2_dsp02-03.md",
                    "reports/handoff/wave3_lung-replay.md"]})
    print(f"{status} | {run}")
    if error:
        print(error, file=sys.stderr)
    return int(status != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
