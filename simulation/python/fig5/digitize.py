"""Số hóa Fig. 5 của đúng bản PDF R05, xuất bằng chứng vào một run mới."""

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from contextlib import closing
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pdfplumber
import pypdfium2
from PIL import Image, ImageDraw


DOC_ID = "DS-INMP441-00 Rev.1.1"
PDF_RELATIVE = "datasheets/INMP441.pdf"
WORKTREE = Path(__file__).resolve().parents[3]
FIGURE_PAGES = {4: "table1", 9: "fig4_fig5", 13: "table7", 14: "fig12"}
SCALE = 4
PLOT_BOX = (352, 117, 531, 261)


def file_record(path):
    return {"path": path.as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sample_path(path):
    command, start = path[0]
    assert command == "m"
    points = [np.array([start])]
    t = np.linspace(0, 1, 129)[:, None]
    for command, *vertices in path[1:]:
        end = np.array(vertices[-1])
        if command == "l":
            points.append(end[None, :])
        else:
            assert command in {"c", "v", "y"}
            first = start if command == "v" else np.array(vertices[0])
            second = end if command == "y" else np.array(vertices[-2])
            points.append(((1 - t)**3 * start + 3 * (1 - t)**2 * t * first
                           + 3 * (1 - t) * t**2 * second + t**3 * end)[1:])
        start = end
    return np.concatenate(points)


def read_figure(pdf):
    with pdfplumber.open(pdf) as document:
        page = document.pages[8]
        caption = page.extract_text()
        assert all(part in caption for part in ("Figure 4.", "Figure 5.", "Typical Frequency Response",
                                                 "DS-INMP441-00", "Revision: 1.1"))
        left, top, right, bottom = PLOT_BOX
        lines = [line for line in page.lines if left < line["x0"] < right
                 and top < line["top"] <= line["bottom"] < bottom]
        verticals = sorted(line["x0"] for line in lines if line["height"] > 140)
        horizontals = sorted(line["top"] for line in lines if line["width"] > 175)
        border, = [rect for rect in page.rects if left < rect["x0"] < left + 1
                   and right - 1 < rect["x1"] < right and top < rect["top"] < top + 1]
        curves = sorted((curve for curve in page.curves if left < curve["x0"]
                         and curve["x1"] < right and top < curve["top"]
                         and curve["bottom"] < bottom), key=lambda curve: curve["x0"])

    assert len(verticals) == 27 and len(horizontals) == 2 and len(curves) == 2
    assert all(curve["stroke"] and not curve["fill"] for curve in curves)
    # Hồi quy theo các tick lớn, kiểm tra bằng các tick nhỏ độc lập.
    major = np.array(verticals)[[8, 17, 26]]
    x_slope, x_offset = np.polyfit([2, 3, 4], major, 1)
    x_to_hz = lambda x: 10**((np.asarray(x) - x_offset) / x_slope)
    tick_freqs = np.r_[np.arange(2, 10)*10, np.arange(1, 10)*100,
                       np.arange(1, 10)*1000, 10000]
    minor = ~np.isin(tick_freqs, [100, 1000, 10000])
    tick_error = float(np.max(np.abs(x_to_hz(np.array(verticals)[minor]) / tick_freqs[minor] - 1))*100)
    assert tick_error < 1, "Sai lệch tick nhỏ vượt 1%"
    y_slope, y_offset = np.polyfit([10, -20], [border["top"], border["bottom"]], 1)
    y_error = float(np.max(np.abs((np.array(horizontals) - y_offset) / y_slope - [0, -10])))
    assert y_error < 0.05, "Sai lệch tick dB kiểm tra vượt 0,05 dB"

    low, high = (sample_path(curve["path"]) for curve in curves)
    seam = high[0, 0]
    assert low[0, 0] < seam < low[-1, 0] < high[-1, 0]
    assert np.all(np.diff(low[:, 0]) > 0) and np.all(np.diff(high[:, 0]) > 0)
    assert abs(np.interp(seam, low[:, 0], low[:, 1]) - high[0, 1]) < 0.05
    path = np.vstack([low[low[:, 0] < seam], high])
    return path, {
        "coordinates": "PDF point, gốc trên trái",
        "x_scale": "log10(Hz)",
        "x_ticks_hz_pdf_pt": dict(zip([100, 1000, 10000], major.tolist())),
        "x_pdf_pt_per_decade": x_slope,
        "x_pdf_pt_offset": x_offset,
        "held_out_minor_tick_count": int(minor.sum()),
        "max_minor_tick_error_percent": tick_error,
        "left_border_label_hz": 10,
        "left_border_hz_if_calibration_extended": float(x_to_hz(border["x0"])),
        "y_scale": "dB tuyến tính",
        "y_ticks_db_pdf_pt": {10: border["top"], -20: border["bottom"]},
        "y_pdf_pt_per_db": y_slope,
        "y_pdf_pt_offset": y_offset,
        "max_held_out_db_tick_error_db": y_error,
    }


def digital_filter(fs):
    assert fs == 16000, "Bảng 1 trích riêng giá trị của baseline 16 kHz"
    hpf_hz = [3.7, 10.4, 21.6]
    return {
        "SOURCE_REPORTED": {
            "table1_page4": {"group_delay_us": {"48000": 359, "16000": 1078},
                             "group_delay_samples": 17.2, "ripple_db_plus_minus": 0.04,
                             "stopband_attenuation_db": 60, "passband_end_at_48khz_hz": 20300},
            "page13_fig12_page14": {"lpf_passband_fs_factor": 0.423, "lpf_minus6db_fs_factor": 0.5},
            "table7_page13": {"fs_hz": 48000, "hpf_hz": hpf_hz,
                              "attenuation_db": [-3, -0.5, -0.1],
                              "mems_natural_minus3db_hz": 60},
        },
        "DERIVED": {"fs_hz": fs, "lpf_passband_end_hz": 0.423 * fs,
                    "lpf_minus6db_hz": 0.5 * fs,
                    "hpf_hz": [round(f * fs / 48000, 4) for f in hpf_hz]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-main", type=Path, required=True)
    args = parser.parse_args()
    main_repo = args.repo_main.resolve()
    registry = main_repo / "references/downloads.json"
    pdf = main_repo / "references" / PDF_RELATIVE
    config = WORKTREE / "configs/phase1.json"
    registered, = [entry for entry in json.loads(registry.read_text(encoding="utf-8"))["files"]
                   if entry["path"] == PDF_RELATIVE]
    source = file_record(pdf)
    assert source["sha256"] == registered["sha256"] and registered["status"] == "DOWNLOADED"

    started = datetime.now(timezone.utc)
    run_id = f"{started:%Y%m%dT%H%M%SZ}_DSP01_fig5digitize"
    run = main_repo / "runs" / run_id
    run.mkdir(parents=True, exist_ok=False)
    with pypdfium2.PdfDocument(pdf) as document:
        for number, label in FIGURE_PAGES.items():
            with closing(document[number - 1]) as page, closing(page.render(scale=SCALE)) as bitmap:
                bitmap.to_pil().save(run / f"source_p{number:02d}_{label}.png", dpi=(72*SCALE, 72*SCALE))

    path, axes = read_figure(pdf)
    lo, hi = 10**((path[[0, -1], 0] - axes["x_pdf_pt_offset"]) / axes["x_pdf_pt_per_decade"])
    # Làm tròn biên vào trong nét vẽ trước khi lấy mẫu.
    start, end = np.ceil(lo * 1000)/1000, np.floor(hi * 1000)/1000
    baseline = json.loads(config.read_text(encoding="utf-8"))
    checkpoints = np.array([*baseline["dsp"]["checkpoint_hz"], 5000, 10000, 15000])
    frequency = np.unique(np.r_[np.geomspace(start, end, 241).round(3),
                                checkpoints[(start <= checkpoints) & (checkpoints <= end)]])
    x = axes["x_pdf_pt_per_decade"] * np.log10(frequency) + axes["x_pdf_pt_offset"]
    assert np.all((path[0, 0] <= x) & (x <= path[-1, 0]))
    y = np.interp(x, path[:, 0], path[:, 1])
    gain = (y - axes["y_pdf_pt_offset"]) / axes["y_pdf_pt_per_db"]
    with (run / "datasheet_fig5_points.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["frequency_hz", "source_gain_db"])
        writer.writerows((f"{f:.3f}", f"{db:.3f}") for f, db in zip(frequency, gain))

    # Đối chiếu tọa độ trích xuất với raster từ renderer độc lập.
    with Image.open(run / "source_p09_fig4_fig5.png") as source_image:
        page_image = source_image.convert("RGB")
    pixels = np.array(page_image)
    px, py = np.rint(np.column_stack([x, y]) * SCALE).astype(int).T
    centerline_hits = float(np.mean(np.max(pixels[py, px], axis=1) < 128))
    assert centerline_hits >= 0.99, "Độ khớp nét raster dưới 99%"
    # Mốc đọc mắt từ trang 9, với dung sai nửa dB.
    visual_db = {30: -7.5, 100: -1.2, 1000: 0.0, 10000: -1.4}
    visual_actual = {f: float(gain[frequency == f].item()) for f in visual_db}
    assert all(abs(visual_actual[f] - db) <= 0.5 for f, db in visual_db.items())
    crop = (325*SCALE, 111*SCALE, 536*SCALE, 301*SCALE)
    overlay = page_image.crop(crop)
    draw = ImageDraw.Draw(overlay)
    for i, (u, v) in enumerate(zip(px - crop[0], py - crop[1])):
        draw.point((u, v), fill="#00b5ff")
        if i % 8 == 0 or frequency[i] in checkpoints or i == len(px) - 1:
            draw.ellipse((u-4, v-4, u+4, v+4), outline="#e40065", width=2)
    overlay.save(run / "fig5_overlay.png", dpi=(72*SCALE, 72*SCALE))

    assumptions = ["Fig. 5 là đáp tuyến typical của mic hoàn chỉnh.",
                   "Giữ nguyên mốc dB trang 9. Hãng không ghi tần số chuẩn hóa; plateau gần 0 dB."]
    limitations = ["Trang 9 không nêu Fs, SPL, gá đo, số mẫu hoặc dung sai của Fig. 5.",
                   "Biên trái ghi 10 Hz lệch lưới log và nằm ngoài nét đo; bỏ khỏi hiệu chỉnh.",
                   "Chỉ nội suy dọc nét vẽ trong miền bao phủ; không suy ra sai số sản phẩm."]
    metadata = {
        "run_id": run_id,
        "document": DOC_ID,
        "source": {"pdf": f"references/{PDF_RELATIVE}", "sha256": source["sha256"],
                   "registry_id": registered["id"], "url": registered["url"],
                   "pdf_page": 9, "printed_page": 9, "figure": 5,
                   "evidence_level": "SOURCE_REPORTED"},
        "evidence_level": "DERIVED",
        "method": "Tách hai path vector PDF khỏi lưới, lấy tâm nét line/Bézier, lấy mẫu theo log10(Hz) và các mốc DSP01 trong nét.",
        "axes": axes,
        "normalization": assumptions[1],
        "measurement_conditions": limitations[0],
        "read_uncertainty": {
            "gain_db": 0.2, "frequency_percent": 4.2,
            "basis": "Ước lượng bảo thủ từ nửa nét biểu diễn (~0,62 pt), nửa pixel render (0,125 pt) và độ lệch tick kiểm tra. Sai số Hz và dB chủ yếu theo từng trục.",
        },
        "vector_frequency_range_hz": [lo, hi],
        "coverage_hz": [start, end],
        "point_count": len(frequency),
        "csv_sha256": file_record(run / "datasheet_fig5_points.csv")["sha256"],
        "checks": {"min_raster_centerline_hit_fraction": 0.99, "raster_centerline_hit_fraction": centerline_hits,
                   "visual_landmark_expected_db": visual_db, "visual_landmark_tolerance_db": 0.5,
                   "visual_landmark_actual_db": visual_actual},
    }
    write_json(run / "datasheet_fig5_metadata.json", metadata)
    write_json(run / "digital_filter_values.json", digital_filter(baseline["acquisition"]["sample_rate_hz"]))
    summary = (f"PASS | {len(frequency)} points | {start:.3f}–{end:.3f} Hz | "
               f"raster centerline {centerline_hits:.2%}")
    (run / "run.log").write_text(summary + "\n", encoding="utf-8")
    levels = {"datasheet_fig5_points.csv": "DERIVED", "datasheet_fig5_metadata.json": "DERIVED",
              "digital_filter_values.json": ["SOURCE_REPORTED", "DERIVED"],
              "fig5_overlay.png": "DERIVED", "run.log": "TOOL_CHECK"}
    outputs = []
    for artifact in sorted(run.iterdir()):
        record = file_record(artifact)
        record["path"] = artifact.name
        record["evidence_level"] = levels.get(artifact.name, "SOURCE_REPORTED")
        outputs.append(record)
    write_json(run / "manifest.json", {
        "run_id": run_id, "test_id": "DSP01", "case": "fig5digitize",
        "evidence_level": ["SOURCE_REPORTED", "DERIVED", "TOOL_CHECK"],
        "started_utc": started.isoformat(),
        "command": subprocess.list2cmdline([sys.executable, *sys.argv]),
        "working_directory": Path.cwd().as_posix(),
        "tool_versions": {"python": platform.python_version(),
                          "pdfium": str(pypdfium2.PDFIUM_INFO),
                          **{p: version(p) for p in ["numpy", "pdfplumber", "pypdfium2", "Pillow"]}},
        "source_sha256": source["sha256"],
        "baseline_sha256": file_record(config)["sha256"],
        "inputs": [source, file_record(registry), file_record(config), file_record(Path(__file__).resolve())],
        "parameters": {"render_dpi": 72*SCALE, "bezier_samples_per_segment": 129,
                       "log_grid_points": 241, "frequency_unit": "Hz", "gain_unit": "dB"},
        "outputs": outputs, "assumptions": assumptions, "limitations": limitations,
        "outcome": {"status": "PASS", "scope": "SHA256, hiệu chỉnh trục, trích nét và đối chiếu raster"},
    })
    print(f"{run}\n{summary}")


if __name__ == "__main__":
    main()
