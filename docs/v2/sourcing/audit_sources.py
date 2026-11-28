import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import pymupdf
import requests
from PIL import Image, ImageDraw

ROOT = Path("E:/PROJECTS/ong_nghe_dien_tu")
PACKAGE = Path(__file__).resolve().parent
TDK = "https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/"
MICROCHIP = "https://ww1.microchip.com/downloads/"
MODEL_URL = MICROCHIP + "en/DeviceDoc/MCP6021_MM_B.zip"
TI = "https://www.ti.com/lit/ds/symlink/"
PDFS = [
    ("datasheets/ICS-40730_DS-000139_Rev1.1.pdf", "DS-000139 / 1.1", r"Revision:\s*1\.1", [
        TDK + "DS-000139-ICS-40730-v1.1.pdf?VersionId=IVQKr8vz7woyQPI5EBsWrZWWRALQNIAC",
        "https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf",
    ]),
    ("datasheets/AN-1165_Rev1.0.pdf", "AN-1165 / 1.0", r"AN-1165[\s\S]*Revision:\s*1\.0", [
        TDK + "AN-1165%20%E2%80%93%20Op%20Amps%20for%20MEMS%20Microphone%20Preamp%20Circuits.pdf?VersionId=kIrX2XKkBnGl5CFvqF5u5npSKUgx.U_x",
        "https://invensense.tdk.com/wp-content/uploads/2015/02/Op-Amps-for-MEMS-Microphone-Preamp-Circuits.pdf",
    ]),
    ("datasheets/PCM1808_SLES177B.pdf", "SLES177B", r"SLES177B", [TI + "pcm1808.pdf"]),
    ("datasheets/PCM186x_SLAS831D.pdf", "SLAS831D", r"SLAS831D", [TI + "pcm1860.pdf", TI + "pcm1861.pdf"]),
    ("datasheets/MCP6022_DS20001685F.pdf", "DS20001685F", r"DS20001685F", [
        MICROCHIP + "aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf",
    ]),
    ("datasheets/ICS-40730_PCN-000772.pdf", "PCN-000772 / QAF-009-00 v6.6", r"PCN-000772[\s\S]*ICS-40730", [
        "https://www.mouser.com/PCN/TDK_PCN_000772.pdf",
        "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf",
    ]),
    ("datasheets/MCP6002.pdf", "DS20001733L", r"DS20001733L", []),
    ("datasheets/INMP441.pdf", "DS-INMP441-00 / 1.1", r"DS-INMP441-00\s+Revision:\s*1\.1", []),
    ("papers/OMES_2025.pdf", "15(21), 11569", r"11569", []),
    ("papers/R02.pdf", "110810", r"110810", []),
    ("papers/R04_diaphragm_design.pdf", "PMC12363398", r"Gaudio", []),
    ("papers/ieeesensors2025_gaudio.pdf", "IEEE 25(14)", r"Gaudio", []),
]
RANGES = {
    "ICS-40730_DS-000139_Rev1.1": range(1, 16),
    "ICS-40730_PCN-000772": (1, 2),
    "INMP441": (*range(1, 17), 17, 19),
    "PCM1808_SLES177B": range(1, 27),
    "PCM186x_SLAS831D": (1, 7, 8, 9, 12, 13, 14, 29, 35, 36, 47, 53, 58, 59),
    "MCP6022_DS20001685F": (*range(1, 14), 23),
    "MCP6002": range(1, 13),
    "AN-1165_Rev1.0": range(1, 12),
    "OMES_2025": (1, *range(10, 17), 22, 23),
    "R02": (1, 3, 4, 5),
    "R04_diaphragm_design": (1, 7, 8, 9, 12, 14, 23, 24, 25, 26),
    "ieeesensors2025_gaudio": range(1, 13),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_pdf(data, pattern):
    if not data.startswith(b"%PDF"):
        raise ValueError("Phản hồi thiếu chữ ký %PDF")
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        pages = [page.get_text(sort=True) for page in pdf]
        if not re.search(pattern, "\n".join(page.get_text() for page in pdf), re.I):
            raise ValueError("Không tìm thấy revision/ID yêu cầu")
    return pages


def audit_pdf(spec, fetch, run):
    rel, revision, pattern, urls = spec
    path = ROOT / "references" / rel
    entry = {"path": rel, "revision": revision, "urls": urls, "attempts": []}
    if fetch and not path.exists():
        for url in urls:
            try:
                resp = requests.get(url, timeout=(8, 30))
                attempt = {"url": url, "final_url": resp.url, "http": resp.status_code}
                entry["attempts"].append(attempt)
                resp.raise_for_status()
                checked_pdf(resp.content, pattern)
                path.write_bytes(resp.content)
                break
            except (ValueError, RuntimeError, requests.RequestException) as exc:
                if not entry["attempts"] or entry["attempts"][-1]["url"] != url:
                    entry["attempts"].append({"url": url})
                entry["attempts"][-1]["reason"] = str(exc)
    try:
        data = path.read_bytes()
        pages = checked_pdf(data, pattern)
    except (OSError, ValueError, RuntimeError) as exc:
        return dict(entry, status="BLOCKED", reason=str(exc))
    extracted = "\n".join(f"\n===== TRANG PDF {i} =====\n{page}" for i, page in enumerate(pages, 1))
    (run / f"{path.stem}.txt").write_text(extracted, encoding="utf-8")
    return dict(entry, status="SOURCE_REPORTED", sha256=digest(data), pages=len(pages))


def render(run, inputs):
    for entry in inputs:
        if "pages" not in entry:
            continue
        path = ROOT / "references" / entry["path"]
        with pymupdf.open(path) as pdf:
            numbers = [i for i in RANGES[path.stem] if i <= len(pdf)]
            for offset in range(0, len(numbers), 6):
                sheet = Image.new("RGB", (1500, 1300), "white")
                draw = ImageDraw.Draw(sheet)
                for slot, number in enumerate(numbers[offset:offset + 6]):
                    pix = pdf[number - 1].get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2), alpha=False)
                    page = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                    page.thumbnail((492, 620))
                    x, y = (slot % 3) * 500, (slot // 3) * 650
                    draw.text((x + 5, y + 3), f"{path.stem}  p. {number}", fill="black")
                    sheet.paste(page, (x + 4, y + 22))
                sheet.save(run / f"{path.stem}_{offset // 6 + 1}.jpg", quality=85)


def audit_model(fetch):
    path = ROOT / "references/vendor_models/MCP6021_MM_B_Microchip.zip"
    entry = {"path": path.name, "url": MODEL_URL, "revision": "B (27-Aug-06, Level 1.17)"}
    try:
        pending_download = not path.exists() and fetch
        if pending_download:
            response = requests.get(MODEL_URL, timeout=(8, 30))
            entry["http"] = response.status_code
            entry["final_url"] = response.url
            response.raise_for_status()
            data = response.content
        else:
            data = path.read_bytes()
        if not data.startswith(b"PK\x03\x04"):
            raise ValueError("Phản hồi thiếu chữ ký ZIP")
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if archive.testzip() is not None:
                raise ValueError("CRC ZIP lỗi")
            member = "MCP6021.txt"
            model = archive.read(member)
            subckt = model.splitlines()[0].decode("ascii")
            if subckt != ".SUBCKT MCP6021 1 2 3 4 5" or not all(
                marker in model for marker in (b"MCP6021R,MCP6022,MCP6023", b"REV B: 27-Aug-06")
            ):
                raise ValueError("Header model hoặc revision sai")
        if pending_download:
            path.write_bytes(data)
        return dict(entry, status="SOURCE_REPORTED", sha256=digest(data), member=member,
                    member_sha256=digest(model), subckt=subckt)
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, requests.RequestException) as exc:
        return dict(entry, status="BLOCKED", reason=str(exc))


def audit_sourcing():
    columns = (
        "mpn,function,manufacturer,lifecycle,package,seller,url,local_overseas,"
        "observed_at,price_vnd,moq,lead_time,orderability_evidence,authenticity_risk,fallback_status"
    ).split(",")
    with (PACKAGE / "sourcing_v2.csv").open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != columns:
            raise ValueError("Cột CSV không khớp §5.1")
        rows = list(reader)
    channels = {"hshop.vn": 1, "icdayroi.com": 2, "linhkiendayroi.com": 2, "shopee.vn": 3}
    order = []
    seen = set()
    sensors = {"ICS-40730", "EV_ICS-40730-FX"}
    for row in rows:
        domain = urlsplit(row["url"]).hostname
        order.append(channels.get(domain, 4))
        key = (row["mpn"], row["url"])
        if key in seen or urlsplit(row["url"]).scheme != "https":
            raise ValueError(f"URL thiếu hoặc trùng: {key}")
        seen.add(key)
        if row["price_vnd"] and not row["price_vnd"].isdigit():
            raise ValueError(f"Giá cần là số nguyên VND: {key}")
        datetime.strptime(row["observed_at"], "%Y-%m-%d")
        if domain == "shopee.vn" and "MANUAL_CHECK" not in row["orderability_evidence"]:
            raise ValueError(f"Thiếu MANUAL_CHECK: {key}")
        if row["mpn"] in sensors and "BLOCKING_ANALOG_BENCH" not in row["fallback_status"]:
            raise ValueError(f"Thiếu blocker analog: {key}")
    if order != sorted(order):
        raise ValueError("Sai thứ tự kênh mua")
    if not sensors.issubset({row["mpn"] for row in rows}):
        raise ValueError("Thiếu dòng ICS bare hoặc flex")
    return {"columns": len(columns), "rows": len(rows), "unique_mpn_url": len(seen)}


def main():
    started = datetime.now(timezone.utc)
    run = ROOT / "runs" / f"{started:%Y%m%dT%H%M%SZ}_V2-W1A_source_audit"
    run.mkdir()
    fetch = "--fetch" in sys.argv
    inputs = [audit_pdf(spec, fetch, run) for spec in PDFS]
    if "--render" in sys.argv:
        render(run, inputs)
    model = audit_model(fetch)
    sourcing = audit_sourcing()
    outputs = {p.name: digest(p.read_bytes()) for p in sorted(run.iterdir())}
    authored = {p.name: digest(p.read_bytes()) for p in sorted(PACKAGE.iterdir()) if p.is_file()}
    manifest = {
        "run_id": run.name, "test_id": "V2-W1A", "started_utc": started.isoformat(),
        "command": ["py", "-3.10", *sys.argv], "evidence_level": "SOURCE_REPORTED / TOOL_CHECK",
        "tool": {"python": sys.version, "pymupdf": pymupdf.VersionBind, "requests": requests.__version__},
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "source_sha256": authored, "inputs": inputs, "vendor_models": [model], "sourcing_csv": sourcing,
        "outputs": outputs,
        "parameters": {"pdf_header": "%PDF", "hash": "SHA-256", "render_scale": 1.2},
        "assumptions": ["PDF trong references được giữ nguyên sau khi lưu."],
        "outcome": "CONDITIONAL", "limitations": ["Kiểm tài liệu và định dạng. Gate mua hàng độc lập."],
    }
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(run)
    for entry in inputs:
        print(entry["path"], entry.get("sha256", entry.get("reason")))
    print(model)
    print(sourcing)


if __name__ == "__main__":
    main()
