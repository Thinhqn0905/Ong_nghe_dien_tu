"""Đối chiếu ICD với datasheet, cấu hình thu và netlist V1, rồi render tài liệu."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import json
import re
import subprocess
import sys

import markdown
from playwright.sync_api import sync_playwright
import pymupdf


ROOT = Path(__file__).resolve().parents[2]
REPO_MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
AFE = ROOT.parent / "w1-afe"
PDF_PAGES = {
    "ESP32-S3-WROOM-1.pdf": (3, 11, 12, 13, 14, 15),
    "INMP441.pdf": (4, 5, 8, 10, 11, 12),
    "ICS-40730_DS-000139_Rev1.1.pdf": (3, 6, 8),
    "PCM1808_SLES177B.pdf": (3, 4, 7, 14, 15, 16, 17, 19, 21),
    "JST_XH_eXH.pdf": (1, 3, 4, 5),
}
DOCS = [
    ROOT / "hardware/handoff" / name
    for name in ("08_pin_map_icd.md", "11_connector_mechanical.md", "pinmap.md", "README.md")
] + [ROOT / "reports/handoff/v2_w2-icd.md"]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def source_pages(run, inputs):
    sources = {}
    for name, pages in PDF_PAGES.items():
        path = REPO_MAIN / "references/datasheets" / name
        inputs.append(path)
        if not path.read_bytes().startswith(b"%PDF"):
            raise ValueError(f"Sai định dạng PDF: {path}")
        with pymupdf.open(path) as pdf:
            for number in pages:
                page = pdf[number - 1]
                sources[name, number] = " ".join(page.get_text().split())
                page.get_pixmap(dpi=120).save(run / f"{path.stem}-{number:02}.png")
    return sources


def audit(run, inputs):
    fw = ROOT / "firmware/capture_i2s"
    kconfig = fw / "main/Kconfig.projbuild"
    preset = fw / "sdkconfig.defaults.pcm1808"
    backend = fw / "main/capture_backend.c"
    profile = fw / "main/capture_profile.c"
    v1 = ROOT / "hardware/schematic/main/check_netlist.py"
    a1 = AFE / "docs/design/afe/reference_netlist.md"
    a1_design = AFE / "docs/design/afe/design.md"
    inputs.extend([kconfig, preset, backend, profile, v1, a1, a1_design])
    sources = source_pages(run, inputs)
    icd = DOCS[0].read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([1-8]) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$", icd, re.M)
    expected = [
        ("3V3_CART", "VDD mic", "VDD PCM1808 chân 4"),
        ("GND_PWR", "GND chung", "AGND PCM1808 chân 2"),
        ("BCLK", "SCK chân 1", "BCK chân 8"),
        ("WS", "WS chân 3", "LRCK chân 7"),
        ("GND_IO", "GND chung", "DGND PCM1808 chân 5"),
        ("DIN", "SD chân 2", "DOUT chân 9"),
        ("MCLK", "NC", "SCKI chân 6"),
        ("5V_ANA", "NC", "VCC PCM1808 chân 3"),
    ]
    checks = {
        "pin_j_cart": [int(row[0]) for row in rows] == list(range(1, 9)) and all(
            net in row[1] and digital in row[3] and analog in row[4]
            for row, (net, digital, analog) in zip(rows, expected)
        )
    }
    defaults = dict(re.findall(r"config (\w+)\n(?:[^\n]+\n)*?\s+default (\d+)\n", kconfig.read_text(encoding="utf-8")))
    gpio = {name: int(defaults[f"CAPTURE_{key}_GPIO"]) for name, key in
            (("BCLK", "BCLK"), ("WS", "WS"), ("DIN", "SD"), ("MCLK", "PCM1808_MCLK"))}
    pad = {4: 4, 5: 5, 6: 6, 8: 12, 0: 27, 3: 15, 45: 26, 46: 16, 35: 28, 36: 29,
           37: 30, 19: 13, 20: 14, 43: 37, 44: 36, 17: 10, 1: 39, 7: 7}
    wroom = " ".join(sources["ESP32-S3-WROOM-1.pdf", n] for n in (11, 12))
    uart_names = {43: "TXD0", 44: "RXD0"}
    checks["gpio_pad_wroom"] = all(
        re.search(rf"\b{uart_names.get(g, f'IO{g}')}(?: b)? {p} I/O/T .*?\bGPIO{g}\b", wroom)
        for g, p in pad.items()
    )
    checks["gpio_reserve"] = len(set(gpio.values())) == 4 and set(gpio.values()).isdisjoint(
        {0, 3, 45, 46, 35, 36, 37, 19, 20, 43, 44, 17, 1, 7}
    )
    checks["gpio_icd_fw"] = all(
        any(row[1] == f"{name} / GPIO{g}, pad {pad[g]}" for row in rows) for name, g in gpio.items()
    ) and f"CONFIG_CAPTURE_PCM1808_MCLK_GPIO={gpio['MCLK']}" in preset.read_text(encoding="utf-8")
    fw_source = backend.read_text(encoding="utf-8") + profile.read_text(encoding="utf-8")
    checks["mode_fw"] = all(token in fw_source for token in (
        "I2S_ROLE_MASTER", "I2S_MCLK_MULTIPLE_256", "I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG",
        "I2S_DATA_BIT_WIDTH_32BIT", "I2S_SLOT_MODE_STEREO", "CAPTURE_LEFT",
        "capture_backend_mclk_gpio = -1", "capture_backend_warmup_packets = 70",
        "capture_backend_warmup_packets = 32",
    )) and defaults["CAPTURE_PCM1808_CHANNEL"] == "0"
    checks["clock_ratios"] = 16000 * 64 == 1024000 and 16000 * 256 == 4096000 and any(
        "16 4.096 6.144 8.192" in sources["PCM1808_SLES177B.pdf", n] for n in (14, 15)
    )
    ti_pins = sources["PCM1808_SLES177B.pdf", 3]
    ti_mode = sources["PCM1808_SLES177B.pdf", 16]
    checks["adc_pin_mode"] = all(f"{name} {pin}" in ti_pins for pin, name in enumerate(
        "VREF AGND VCC VDD DGND SCKI LRCK BCK DOUT MD0 MD1 FMT VINL VINR".split(), 1
    )) and "Low Low Slave mode" in ti_mode and "0 Low I2S, 24-bit" in ti_mode
    checks["digital_mic_pin_slot"] = all(needle in sources["INMP441.pdf", 8] for needle in (
        "1 SCK", "2 SD", "3 WS", "4 L/R", "7 VDD", "8 CHIPEN", "100 kΩ pulldown"
    )) and "Left Channel (L/R = 0)" in sources["INMP441.pdf", 12]
    checks["legacy_j2"] = all(token in v1.read_text(encoding="utf-8") for token in (
        '"3V3_MIC": "R5:2 J2:1', '"I2S_SCK": "R2:2 J2:3', '"I2S_WS": "R3:2 J2:4',
        '"I2S_SD": "U1:6 J2:5', 'J2:2 J2:6',
    )) and "3V3_MIC, GND, SCK, WS, SD, GND" in icd
    a1_text = a1.read_text(encoding="utf-8")
    (run / "w1-afe_reference_netlist.md").write_bytes(a1.read_bytes())
    (run / "w1-afe_design.md").write_bytes(a1_design.read_bytes())
    checks["a1_interface_delta"] = all(s in a1_text for s in (
        "1 GND; 2 +3V3; 3 +5VA", "GPIO7", "3 OUTPUT−→NC", "GND–ADC_R", "10 kΩ mỗi điện trở",
    )) and all(s in icd for s in ("GPIO7", "GPIO8", "OUT− chân 3 để NC", "`J_CART` và `A1`"))
    jst_housing = sources["JST_XH_eXH.pdf", 4]
    jst_header = sources["JST_XH_eXH.pdf", 5]
    checks["jst_key_and_size"] = all(s in jst_housing for s in ("XHP-8", "22.3", "No. 1 circuit")) and all(
        s in jst_header for s in ("B8B-XH-A", "22.4", "No. 1 circuit")
    )
    return {"checks": checks, "gpio": gpio, "rows": rows}


def render(run):
    css = """
      @page { size: A4; margin: 11mm; }
      body { font: 10pt/1.38 'Segoe UI', sans-serif; overflow-wrap: anywhere; }
      h1, h2, h3 { color: #173951; break-after: avoid; }
      table { border-collapse: collapse; width: 100%; font: inherit; }
      th, td { border: 1px solid #a8b5c0; padding: 4px; text-align: left; vertical-align: top; }
      th { background: #e6eff4; }
      tr { break-inside: avoid; }
      .icd table:first-of-type th:first-child { min-width: 2.5em; }
      .icd table:first-of-type th:nth-child(2) { min-width: 8em; }
      .index table th:first-child { min-width: 16em; }
      .report { font-size: 9.5pt; }
      .report table th:first-child { min-width: 9em; }
      li { break-inside: avoid; }
      pre { white-space: pre-wrap; }
      a { color: #165779; }
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        page = browser.new_page()
        for source in DOCS:
            body = markdown.markdown(source.read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])
            page_class = {"08_pin_map_icd": "icd", "README": "index", "v2_w2-icd": "report"}.get(source.stem, "")
            page.set_content(f'<!doctype html><meta charset="utf-8"><style>{css}</style>'
                             f'<body class="{page_class}">{body}</body>')
            output = run / f"{source.stem}.pdf"
            page.pdf(path=output, prefer_css_page_size=True, print_background=True)
            with pymupdf.open(output) as pdf:
                for index, sheet in enumerate(pdf, 1):
                    sheet.get_pixmap(dpi=120).save(run / f"{source.stem}-{index:02}.png")
        return browser.version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("initial", "replay"))
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    run = REPO_MAIN / "runs" / f"{started:%Y%m%dT%H%M%SZ}_W2_ICD_{args.case}"
    run.mkdir()
    inputs = DOCS + [Path(__file__), ROOT / "docs/design/MASTER_PROMPT_V2.md",
                    ROOT / "decisions/DECISIONS.md", ROOT / "mechanical/adapter_v2_build.py"]
    results = audit(run, inputs)
    browser_version = render(run)
    check_path = run / "checks.json"
    check_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    equal = args.compare is None or check_path.read_bytes() == args.compare.read_bytes()
    if args.compare:
        inputs.append(args.compare)
    passed = all(results["checks"].values()) and equal
    manifest = {
        "run_id": run.name,
        "test_id": "W2_ICD",
        "evidence_level": "TOOL_CHECK",
        "started_utc": started.isoformat(),
        "command": "py -3.10 reports/handoff/check_w2_icd.py " + subprocess.list2cmdline(sys.argv[1:]),
        "tool": {name: version(name) for name in ("PyMuPDF", "Markdown", "playwright")}
        | {"Python": sys.version.split()[0], "Edge": browser_version},
        "source_commit": git("rev-parse", "HEAD"),
        "inputs": {str(path): digest(path) for path in inputs},
        "outputs": {path.name: digest(path) for path in sorted(run.iterdir())},
        "parameters": {"case": args.case, "compare": str(args.compare or "")},
        "outcome": "PASS" if passed else "FAIL",
        "limitations": "TOOL_CHECK tài liệu và render. Chờ C/D review và đo trên phần cứng.",
    }
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(run)
    print(results["checks"], "trùng lượt trước:", equal)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
