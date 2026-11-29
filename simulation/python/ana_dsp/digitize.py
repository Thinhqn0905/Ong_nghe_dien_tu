"""ANA_DSP01: trích Figure 3 vector từ DS-000139 Rev 1.1."""

import argparse
import csv
import hashlib
import json
import platform
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator
from matplotlib.transforms import blended_transform_factory
import numpy as np
import pdfplumber
import pymupdf

MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
PDF = MAIN / "references/datasheets/ICS-40730_DS-000139_Rev1.1.pdf"
REPO = Path(__file__).resolve().parents[3]
CSV = REPO / "docs/design/dsp/ics40730_fig3.csv"
META = REPO / "docs/design/dsp/ics40730_fig3.json"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sample_curve(path):
    points = [np.asarray(path[0][1], dtype=float)]
    for part in path[1:]:
        if part[0] != "c":
            raise ValueError("Figure 3 phải là cubic Bézier")
        start, a, b, end = points[-1], *map(lambda x: np.asarray(x, dtype=float), part[1:])
        t = np.linspace(0, 1, 17)[1:, None]
        points.extend((1-t)**3*start + 3*(1-t)**2*t*a + 3*(1-t)*t*t*b + t**3*end)
    return np.asarray(points)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=CSV.parent)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    csv_path = output / CSV.name
    meta_path = output / META.name
    if PDF.read_bytes()[:4] != b"%PDF":
        raise ValueError("Nguồn không phải PDF")
    with pdfplumber.open(PDF) as doc:
        if len(doc.pages) != 15 or "Figure 3. Typical Frequency Response" not in doc.pages[6].extract_text():
            raise ValueError("Sai tài liệu hoặc trang Figure 3")
        page = doc.pages[6]
        plot = [c for c in page.curves if 80 < c["x0"] < 82 and c["x1"] > 287 and c["top"] < 83.5]
        if len(plot) != 1:
            raise ValueError("Không nhận diện duy nhất đường đáp tuyến")
        p = sample_curve(plot[0]["path"])[::-1]
        if np.any(np.diff(p[:, 0]) <= 0):
            raise ValueError("Đường vector không đơn điệu theo tần số")
        # Trục từ grid vector: x=81.2/143.8/206.5/269.1 tại 10/100/1k/10k Hz.
        major = np.array([81.2, 143.8, 206.5, 269.1])
        slope, offset = np.polyfit(np.arange(1, 5), major, 1)
        # y=159.2 tại 0 dB, bước 19.02 pt/5 dB.
        y0, pt_per_db = 159.2, -19.02/5
        hz = np.array([20, 30, 40, 60, 100, 200, 500, 1000, 2000, 5000, 10000, 20000])
        x = slope*np.log10(hz) + offset
        if x[0] < p[0, 0] or x[-1] > p[-1, 0]:
            raise ValueError("Checkpoint ngoài nét vector")
        gain_1k = (np.interp(x, p[:, 0], p[:, 1])-y0)/pt_per_db
        gain_100 = gain_1k - gain_1k[np.where(hz == 100)[0][0]]
        output.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["frequency_hz", "source_gain_db_re_1khz", "relative_to_100hz_db", "read_uncertainty_db"])
            w.writerows(zip(hz, np.round(gain_1k, 4), np.round(gain_100, 4), [0.35]*len(hz)))
    meta = {
        "document": "ICS-40730 DS-000139 Rev 1.1 (2020-05-19)",
        "pdf_path": str(PDF), "pdf_sha256": digest(PDF),
        "source_url": "https://www.invensense.tdk.com/en-us/products/microphone/ics-40730",
        "tdk_pdf_url": "https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf",
        "url_verification": "Trang TDK liệt kê DS-000139 v1.1; tải lại URL PDF bị HTTP 403 trong môi trường này; hash thuộc PDF local đã kiểm %PDF và nội dung revision.",
        "accessed_utc": datetime.now(timezone.utc).isoformat(),
        "page": 7, "figure": 3, "source_level": "SOURCE_REPORTED typical curve",
        "method": "Trích tâm nét cubic Bézier PDF; hồi quy các vạch thập phân; nội suy tuyến tính theo tọa độ PDF/log Hz.",
        "axes": {"x_pdf_pt_per_decade": slope, "x_pdf_pt_offset": offset, "y_zero_pdf_pt": y0, "y_pdf_pt_per_db": pt_per_db},
        "read_uncertainty": {"gain_db": 0.35, "frequency_percent": 2.0,
                             "basis": "Ước lượng đọc hình gồm nửa nét, tọa độ grid làm tròn và nội suy; không phải tolerance sản phẩm."},
        "normalization": "Figure 3: dB re 1 kHz; cột thứ ba trừ giá trị nội suy 100 Hz.",
        "absolute_1khz": "Table 1 p.3: -32 dBV differential / -38 dBV single-ended at 94 dB SPL, 1 kHz, typical; không cộng vào CSV relative.",
        "csv_sha256": digest(csv_path), "coverage_hz": [int(hz[0]), int(hz[-1])]
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    fig, ax = plt.subplots(figsize=(9, 4.5)); ax.semilogx(hz, gain_100, "o-", label="ICS-40730 Fig. 3 (số hóa)")
    f = np.geomspace(20, 20000, 500)
    h = 20*np.log10(f/np.hypot(f, 20)); h -= 20*np.log10(100/np.hypot(100, 20))
    ax.semilogx(f, h, "--", label="HPF fc=20 Hz (giả định)")
    ax.axvspan(20, 60, color="#1f77b4", alpha=.10)
    ax.set_xticks([20, 60, 100, 1000, 10000], labels=["20", "60", "100", "1.000", "10.000"])
    ax.xaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10)))
    ax.text(np.sqrt(20*60), .06, "20–60 Hz", ha="center", color="#164667",
            transform=blended_transform_factory(ax.transData, ax.transAxes))
    ax.set(xlabel="Tần số (Hz)", ylabel="dB so với 100 Hz", title="ICS-40730: hình hãng và mô hình đơn giản")
    ax.grid(True, which="both", alpha=.3); ax.legend(); fig.tight_layout()
    fig.savefig(output / "ics40730_fig3.png", dpi=300)
    fig.savefig(output / "ics40730_fig3.pdf", metadata={"CreationDate": None})
    plt.close(fig)
    started = datetime.now(timezone.utc)
    run = MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_ANA_DSP01_fig3"
    run.mkdir(parents=True, exist_ok=False)
    for name in ("ics40730_fig3.csv","ics40730_fig3.json","ics40730_fig3.png","ics40730_fig3.pdf"):
        shutil.copy2(output/name, run/name)
    outputs = [{"path":p.name,"sha256":digest(p)} for p in sorted(run.iterdir())]
    manifest = {"run_id":run.name,"test_id":"ANA_DSP01","started_utc":started.isoformat(),
        "evidence_level":"SOURCE_REPORTED + MODEL_SIM","command": [sys.executable, *sys.argv],
        "tool_versions":{"python":platform.python_version(),"numpy":np.__version__,"pdfplumber":pdfplumber.__version__},
        "inputs":[{"path":str(PDF),"sha256":digest(PDF)},{"path":str(Path(__file__)),"sha256":digest(__file__)}],
        "parameters":{"pdf_page":7,"figure":3,"reference_hz":100,"read_uncertainty_db":0.35},
        "outputs":outputs,"outcome":{"status":"PASS","point_count":len(hz),"figure_20hz_db_re100":float(gain_100[0])},
        "limitations":["Figure 3 là typical và chuẩn hóa 1 kHz; không phải tolerance sensor.","HPF fc20 là model riêng, không được cascade lên đường hãng."]}
    (run/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"ANA_DSP01 {run} SHA256={digest(PDF)}")


if __name__ == "__main__":
    main()
