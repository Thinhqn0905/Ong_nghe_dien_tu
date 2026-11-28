"""Xuất BOM KiCad và kiểm dữ liệu bàn giao D35 trong thư mục run mới."""

import argparse
import concurrent.futures
import csv
import hashlib
import html
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
HANDOFF = ROOT / "hardware/handoff"
CAD = ROOT / "hardware/schematic/stethoscope_v1"
BOM_FIELDS = "Reference,Value,Footprint,MPN"
DATE_STAMP = "%Y%m%dT%H%M%SZ"
ACTIVE_PATTERN = re.compile(
    r"TL431|LM393|BAT54S|RV1|\bTP(?:8|9|1[0-2])\b|\bR(?:13|1[5-9]|2[0-4])\b"
    r"|MAX809|TLV803|120\s*k(?:Ω|ohm)?|47\s*k(?:Ω|ohm)?\s*R12|36\s*k(?:Ω|ohm)"
    r"|chờ\s+SIM05\s+Rev\.B|Reset_Supervisor",
    re.IGNORECASE,
)
SOURCING_REQUIRED = {"R11", "R12", "R14", "C6", "R25", "Q1", "U5", "SW1", "J1", "J4", "SW2_SW3"}
EXTERNAL = re.compile(r"https?://[^\s>)\"'|]+")
LOCAL = re.compile(r"\[[^]\n]*\]\(([^)\s]+)\)")
NET_PINS = {
    "EN": {"R14:2", "C6:1", "SW2:1", "U1:3", "TP3:1"},
    "VBAT_ADC": {"R11:2", "R12:1", "C10:1", "U1:39"},
    "BAT_RAW": {"J1:1", "Q1:3"},
    "AA_PLUS": {"Q1:2", "SW1:1"},
    "Q1_GATE": {"Q1:1", "R25:1"},
    "VBAT": {"SW1:2", "R11:1", "U2:1", "U2:3"},
    "USB_VBUS": {"SW1:3", "U5:5"},
    "USB_DP": {"J3:A6", "J3:B6", "U5:1", "U5:6", "R8:1"},
    "USB_DM": {"J3:A7", "J3:B7", "U5:3", "U5:4", "R9:1"},
    "UART0_TX": {"J4:2", "U1:37"},
    "UART0_RX": {"J4:3", "U1:36"},
    "3V3_SYS": {"R14:1"},
    "GND": {"J1:2", "C6:2", "SW2:2", "R25:2", "R12:2", "C10:2", "U5:2", "J3:S1", "J4:1"},
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def active_lines(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if re.match(r"^#{1,6}\s+HISTORY\b", line):
            break
        yield line


def audit_links(files):
    urls = set()
    for path in files:
        for line in active_lines(path):
            urls.update(EXTERNAL.findall(line))
            for target in LOCAL.findall(line):
                relative = unquote(urlsplit(target).path)
                if relative and not target.startswith(("https://", "http://")):
                    assert (path.parent / relative).exists(), (path, target)
    # CSV lưu URL mua/datasheet theo cột, không cắt dấu ngoặc trong URI.
    for name, columns in (
        ("bom_candidates.csv", ("supplier_url", "datasheet_url")),
        ("bom_sourcing_vn.csv", ("url",)),
        ("bom_v1_summary.csv", ("url_mua",)),
    ):
        for row in read_csv(HANDOFF / name):
            urls.update(row[col] for col in columns if row.get(col))
    return sorted({url.split("#", 1)[0].rstrip(".,") for url in urls})


def fetch(run, item):
    number, url = item
    request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    final_url, code = "", ""
    try:
        try:
            response = urlopen(request, timeout=18)
        except HTTPError as error:
            response = error
        with response:
            final_url, code = response.url, response.code
            payload = response.read()
    except (OSError, ValueError, HTTPException) as error:
        return dict(id=number, url=url, http=code, final_url=final_url, title="", status="TIMEOUT_OR_NETWORK",
                    snapshot="", sha256="", error=str(error))
    is_pdf = payload.startswith(b"%PDF")
    suffix = "pdf" if is_pdf else "html"
    path = run / "http" / f"{number:03d}.{suffix}"
    path.write_bytes(payload)
    body = payload.decode("utf-8", errors="replace") if not is_pdf else ""
    title_match = re.search(r"<title[^>]*>(.*?)</title>", body, re.IGNORECASE | re.DOTALL)
    title = " ".join(html.unescape(title_match[1]).split()) if title_match else ""
    title = "".join(char for char in title if char.isprintable())
    status = "PDF" if is_pdf else "HTML"
    if code >= 400:
        status = "HTTP_ERROR"
    elif re.search(r"not found|access denied|security verification|just a moment", title, re.I):
        status = "SOFT_ERROR"
    elif urlsplit(url).path.lower().endswith(".pdf") and not is_pdf:
        status = "PDF_EXPECTED"
    return dict(id=number, url=url, http=code, final_url=final_url, title=title, status=status,
                snapshot=path.relative_to(run).as_posix(), sha256=digest(path), error="")


def audit_netlist(raw_bom, path):
    document = ElementTree.parse(path).getroot()
    components = document.findall("./components/comp")
    assert len(components) == len(raw_bom)
    assert {part.attrib["ref"] for part in components} == raw_bom.keys()
    assert not any(part.find("./property[@name='dnp']") is not None for part in components)
    nets = {
        net.attrib["name"].rsplit("/", 1)[-1]: {f"{node.attrib['ref']}:{node.attrib['pin']}" for node in net}
        for net in document.findall("./nets/net")
    }
    for net, pins in NET_PINS.items():
        assert pins <= nets[net], (net, pins - nets[net])
    for net in ("EN", "VBAT_ADC", "BAT_RAW", "AA_PLUS", "Q1_GATE"):
        assert nets[net] == NET_PINS[net], (net, nets[net] - NET_PINS[net])
    assert {pin for pins in nets.values() for pin in pins if pin.startswith("J4:")} == {"J4:1", "J4:2", "J4:3"}
    for ref, value in {"C6": "1µF", "R11": "160k 1%", "R12": "51k 1%", "R14": "10k 1%",
                       "R25": "10k", "Q1": "AO3401A", "U5": "USBLC6-2SC6"}.items():
        assert raw_bom[ref]["Value"] == value, ref
    assert raw_bom["J1"]["MPN"] == "B2B-XH-A"
    assert raw_bom["SW1"]["MPN"] == "MTS-103 (ON-OFF-ON)"


def audit_bom(run, bom_rows):
    raw = {row["Reference"]: row for row in bom_rows}
    summary = read_csv(HANDOFF / "bom_v1_summary.csv")
    sources = read_csv(HANDOFF / "bom_sourcing_vn.csv")
    candidates = read_csv(HANDOFF / "bom_candidates.csv")
    refs = Counter(ref for row in summary for ref in row["reference"].split())
    candidate_refs = Counter(row["id"] for row in candidates if row["id"] in raw)
    missing = sorted(raw.keys() - refs.keys())
    extra = sorted(refs.keys() - raw.keys())
    duplicates = sorted(ref for ref, occurrences in refs.items() if occurrences != 1)
    assert len(raw) == len(bom_rows) == 42
    assert not (missing or extra or duplicates), (missing, extra, duplicates)
    assert candidate_refs == Counter(raw.keys())
    outside = {row["id"] for row in summary if not row["reference"] and row["doi_chieu"]}
    assert Counter(row["id"] for row in candidates if row["id"] not in raw) == Counter(outside)
    assert SOURCING_REQUIRED <= {row["id"] for row in sources}
    assert all(row["Footprint"] and not ACTIVE_PATTERN.search(row["Reference"]) for row in bom_rows)
    crosswalk, totals = [], defaultdict(lambda: defaultdict(Decimal))
    for row in summary:
        refs_in_row = row["reference"].split()
        qty = int(row["so_luong_1_bo"])
        assert int(row["so_luong_3_bo"]) == qty * 3
        assert len(refs_in_row) == int(row["so_vi_tri_cad"])
        if row["id"] == "J2_J4_J5":
            assert qty == 11
            for ref, dimension in {"J2": "1x06", "J4": "1x03", "J5": "1x02"}.items():
                assert dimension in raw[ref]["Footprint"]
        elif row["trang_thai_lap"] == "PAD PCB":
            assert qty == 0 and all(ref.startswith("TP") for ref in refs_in_row)
        elif refs_in_row:
            assert qty == len(refs_in_row)
        if refs_in_row:
            for summary_key, cad_key in (("value_cad", "Value"), ("footprint_cad", "Footprint"), ("mpn_cad", "MPN")):
                expected = " | ".join(dict.fromkeys(raw[ref][cad_key] for ref in refs_in_row))
                assert row[summary_key] == expected, (row["id"], summary_key)
        for ref in refs_in_row:
            crosswalk.append(dict(**raw[ref], group=row["id"], status=row["trang_thai_lap"], source=row["doi_chieu"]))
        if not row["gia_goi"]:
            assert row["trang_thai_gia"] in {"THIẾU GIÁ", "KHÔNG TÍNH"}
            continue
        package, minimum = int(row["so_luong_moi_goi"]), int(row["so_luong_mua_toi_thieu"])
        price = Decimal(row["gia_goi"])
        assert qty > 0 and package > 0 and minimum >= package and price > 0
        assert Decimal(row["gia_phan_bo_don_vi"]) == Decimal(f"{price/package:.4f}")
        for source_id in row["doi_chieu"].split():
            matching = [s for s in sources if s["id"] == source_id and s["url"] == row["url_mua"]]
            assert len(matching) == 1, (row["id"], source_id)
            source = matching[0]
            assert (source["display_price"], source["currency"], source["so_luong_moi_goi"],
                    source["so_luong_mua_toi_thieu"]) == (
                        row["gia_goi"], row["tien_te"], row["so_luong_moi_goi"], row["so_luong_mua_toi_thieu"])
        for builds in (1, 3):
            used = qty * builds
            allocated = Decimal(f"{used * price / package:.4f}")
            spend = math.ceil(max(used, minimum) / package) * price
            assert allocated == Decimal(row[f"thanh_tien_lap_{builds}_bo"])
            assert spend == Decimal(row[f"chi_mua_goi_{builds}_bo"])
            totals[row["tien_te"]][f"allocated_{builds}"] += allocated
            totals[row["tien_te"]][f"purchase_{builds}"] += spend
    write_csv(run / "crosswalk.csv", sorted(crosswalk, key=lambda row: row["Reference"]))
    audit_netlist(raw, run / "netlist.xml")
    return dict(designators=len(raw), missing=missing, extra=extra, duplicates=duplicates, footprints=len(raw),
                priced_groups=sum(bool(row["gia_goi"]) for row in summary),
                unpriced_groups=[row["id"] for row in summary if row["trang_thai_gia"] == "THIẾU GIÁ"],
                totals={currency: {key: str(value) for key, value in amounts.items()}
                        for currency, amounts in totals.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--main-repo", type=Path, default=Path("E:/PROJECTS/ong_nghe_dien_tu"))
    p.add_argument("--kicad", type=Path, default=Path("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"))
    p.add_argument("--repeat-of", type=Path)
    options = p.parse_args()
    stamp = datetime.now(timezone.utc)
    run = options.main_repo / "runs" / f"{stamp.strftime(DATE_STAMP)}_BOM_FIX_d35"
    run.mkdir()
    (run / "http").mkdir()
    print(run, flush=True)
    sch = CAD / "stethoscope_v1.kicad_sch"
    cli = str(options.kicad)
    commands = [
        [cli, "sch", "export", "bom", "--fields", BOM_FIELDS, "--output", str(run / "bom_raw.csv"), str(sch)],
        [cli, "sch", "export", "netlist", "--format", "kicadxml", "-o", str(run / "netlist.xml"), str(sch)],
    ]
    for index, command in enumerate(commands, start=1):
        with (run / f"kicad_{index}.log").open("wb") as log:
            subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    files = sorted(HANDOFF.glob("*.md")) + [CAD / "README.md", ROOT / "decisions/README.md"]
    inputs = files + sorted(HANDOFF.glob("bom*.csv")) + sorted(CAD.glob("*.kicad_sch"))
    for path in inputs:
        for number, line in enumerate(active_lines(path) if path.suffix == ".md" else
                                      path.read_text(encoding="utf-8-sig").splitlines(), start=1):
            if path.suffix != ".kicad_sch":
                assert not ACTIVE_PATTERN.search(line), (path, number, line)
    result = audit_bom(run, read_csv(run / "bom_raw.csv"))
    urls = audit_links(files)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        links = list(executor.map(lambda item: fetch(run, item), enumerate(urls, start=1)))
    write_csv(run / "http_status.csv", links)
    result["http"] = dict(Counter(f"{row['http']} {row['status']}".strip() for row in links))
    result["url_count"] = len(links)
    stable_outputs = ("bom_raw.csv", "crosswalk.csv")
    if options.repeat_of:
        result["repeat_of"] = str(options.repeat_of)
        result["same_bom_and_crosswalk"] = all(
            digest(run / name) == digest(options.repeat_of / name) for name in stable_outputs)
        assert result["same_bom_and_crosswalk"]
    outputs = {path.relative_to(run).as_posix(): digest(path) for path in sorted(run.rglob("*")) if path.is_file()}
    version = subprocess.check_output([cli, "version"], text=True).strip()
    references = options.main_repo / "references/datasheets"
    pdf_inputs = {}
    for name in ("AO3401A.pdf", "AP2112.pdf", "ESP32-S3-WROOM-1.pdf", "INMP441.pdf",
                 "GCT_USB4105.pdf", "JST_XH_eXH.pdf", "USBLC6-2_ST.pdf"):
        pdf = references / name
        if pdf.is_file():
            assert pdf.read_bytes().startswith(b"%PDF"), pdf
            pdf_inputs[str(pdf)] = digest(pdf)
    manifest = dict(run_id=run.name, test_id="BOM_FIX", evidence_level="TOOL_CHECK",
                    started_utc=stamp.isoformat(), command=[sys.executable, *sys.argv],
                    tool={"KiCad": version, "Python": sys.version.split()[0]}, commands=commands,
                    baseline=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    inputs={str(path.relative_to(ROOT)): digest(path) for path in [Path(__file__), *inputs]},
                    references=pdf_inputs, outputs=outputs, outcome=result,
                    limitations=["GET không xác nhận biến thể, giá hoặc tồn kho. So với bảng giá đã đọc.",
                                 "Dự toán chưa có VAT bổ sung, vận chuyển, PCB và cơ khí.",
                                 "T01 và fit mẫu còn mở."])
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
