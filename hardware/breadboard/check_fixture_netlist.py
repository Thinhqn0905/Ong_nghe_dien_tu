"""Xuất netlist KiCad và đối chiếu hai đầu nối với ICD 08 và tài liệu bench."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAIN = ROOT / "hardware/schematic/main"
A1 = ROOT / "hardware/schematic/cartridge_a1"
BENCH = ROOT / "hardware/breadboard"
ICD = ROOT / "hardware/handoff/08_pin_map_icd.md"
REF = ROOT / "docs/design/afe/reference_netlist.md"
KICAD = Path("C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe")

# Thứ tự circuit, tên ICD, net main V3 và net A1.
EXPECTED = {
    1: ("3V3_CART", "3V3_MIC", "3V3_CART"),
    2: ("GND_PWR", "GND", "GND"),
    3: ("BCLK", "I2S_SCK", "BCLK"),
    4: ("WS", "I2S_WS", "WS"),
    5: ("GND_IO", "GND", "GND"),
    6: ("DIN", "DIN_ANA", "ADC_DOUT"),
    7: ("MCLK", "MCLK", "MCLK"),
    8: ("5V_ANA", "5V_ANA", "5V_ANA"),
}

SOURCES = {
    "PCM1808_SLES177B.pdf": "https://www.ti.com/lit/ds/symlink/pcm1808.pdf",
    "ESP32-S3.pdf": "https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf",
    "ESP32-S3-WROOM-1.pdf": "https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf",
    "AO3401A.pdf": "https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf",
    "AP2112.pdf": "https://www.diodes.com/datasheet/download/AP2112.pdf",
    "INMP441.pdf": "https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf",
    "MCP6022_DS20001685F.pdf": "https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf",
    "ICS-40730_DS-000139_Rev1.1.pdf": "https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf",
    "JST_XH_eXH.pdf": "https://www.jst-mfg.com/product/pdf/eng/eXH.pdf",
}


def compare(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: thực tế {actual!r}, kỳ vọng {expected!r}")


def header(nets, ref):
    pins = {int(pin): name for name, nodes in nets.items()
            for node in nodes for part, pin in [node.split(":")] if part == ref}
    if not pins:
        raise ValueError(f"{ref}: map chân netlist rỗng")
    return pins


def document_rows(path, pattern):
    matches = re.findall(pattern, path.read_text(encoding="utf-8"), re.M)
    compare(f"{path.name}, số dòng đầu nối", len(matches), 8)
    return {int(pin): tuple(names) for pin, *names in matches}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(kicad, main_repo):
    now = datetime.now(timezone.utc)
    output = main_repo / "runs" / f"{now:%Y%m%dT%H%M%SZ}_M4_FIXTURE_netlist"
    output.mkdir()
    commands = []
    manifest = {
        "run_id": output.name, "test_id": "M4_FIXTURE", "started_utc": now.isoformat(),
        "evidence_level": "TOOL_CHECK", "outcome": "FAIL",
        "entry_point": [sys.executable, *sys.argv], "command": commands,
        "tools": {"Python": sys.version.split()[0]},
        "parameters": {"connector_circuits": 8, "harness": "1:1", "strap_ohm": 10000},
        "assumptions": ["D-V3M-10, ICD 08 và fixture DevKit một nhánh"],
        "limitations": ["Chỉ kiểm tài liệu và netlist KiCad; số đo bench PENDING_HARDWARE"],
        "inputs": {},
    }

    def command(log, *argv):
        argv = list(map(str, argv))
        commands.append(argv)
        with (output / log).open("wb") as stream:
            subprocess.run(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=True)
        return (output / log).read_text(encoding="utf-8").strip()

    try:
        manifest["baseline_commit"] = command("git.log", "git", "rev-parse", "HEAD")
        manifest["tools"]["KiCad"] = command("kicad.log", kicad, "version")
        files = [
            Path(__file__), ICD, REF, ROOT / "decisions/DECISIONS.md",
            BENCH / "wiring.md", BENCH / "fixture_two_rail.md", BENCH / "README.md",
            BENCH / "bom_thu.md", ROOT / "hardware/handoff/15_release_checklist.md",
            ROOT / "docs/design/power/power_tree.md", A1 / "bom_analog.csv",
            *MAIN.glob("*.kicad_sch"), *A1.glob("*.kicad_sch"),
            *(folder / name for folder in (MAIN, A1) for name in
              (f"{folder.name}.net", f"{folder.name}.pdf", "check_netlist.py")),
            MAIN / "generate.py",
        ]
        manifest["inputs"].update({p.relative_to(ROOT).as_posix(): sha256(p) for p in files})
        for name, url in SOURCES.items():
            path = main_repo / "references/datasheets" / name
            with path.open("rb") as file:
                compare(name, file.read(4), b"%PDF")
            manifest["inputs"][str(path)] = {"sha256": sha256(path), "url": url,
                                             "local_access_utc": now.isoformat()}
        child_env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        for folder, fmt in ((MAIN, "kicadsexpr"), (A1, "kicadxml")):
            name = folder.name
            fresh = output / f"{name}.net"
            command(f"{name}-export.log", kicad, "sch", "export", "netlist", "--format", fmt,
                    folder / f"{name}.kicad_sch", "-o", fresh)
            print(command(f"{name}-check.log", sys.executable, "-B", folder / "check_netlist.py", fresh))
            reader = (
                "from pathlib import Path; import json, sys; from check_netlist import read_netlist; "
                "live = read_netlist(Path(sys.argv[1])); saved = read_netlist(Path(sys.argv[2])); "
                "assert live == saved, 'Netlist xuất lại lệch bản merge'; "
                "print(json.dumps({k: sorted(v) for k, v in live[0].items()}, sort_keys=True))"
            )
            argv = [sys.executable, "-c", reader, str(fresh), str(folder / f"{name}.net")]
            commands.append({"cwd": str(folder), "argv": argv})
            result = subprocess.run(argv, cwd=folder, env=child_env, capture_output=True, check=False)
            (output / f"{name}-nets.json").write_bytes(result.stdout)
            (output / f"{name}-compare.log").write_bytes(result.stderr)
            result.check_returncode()
        main, analog = [json.loads((output / f"{folder.name}-nets.json").read_text(encoding="utf-8"))
                        for folder in (MAIN, A1)]
        main_pins = header(main, "J7")
        analog_pins = header(analog, "J1")
        compare("MAIN.J7", main_pins, {p: row[1] for p, row in EXPECTED.items()})
        compare("A1.J1", analog_pins, {p: row[2] for p, row in EXPECTED.items()})
        icd_pins = document_rows(ICD, r"^\| ([1-8]) \| ([A-Z0-9_]+)")
        compare("ICD", icd_pins, {p: (row[0],) for p, row in EXPECTED.items()})
        pattern = r"^\| ([1-8]) \| `([A-Z0-9_]+)` \| `([A-Z0-9_]+)` \| `([A-Z0-9_]+)` \|"
        compare("wiring.md", document_rows(BENCH / "wiring.md", pattern), EXPECTED)
        # Nguồn tham chiếu A1 gồm tên tín hiệu và net ở phía cartridge.
        reference_pins = document_rows(REF, pattern)
        compare(REF.name, {p: (names[0], names[2]) for p, names in reference_pins.items()},
                {p: (row[0], row[2]) for p, row in EXPECTED.items()})
        actual = {p: (icd_pins[p][0], main_pins[p], analog_pins[p]) for p in sorted(main_pins)}
        (output / "connector.json").write_text(json.dumps(actual, indent=2) + "\n", encoding="utf-8")
        manifest["outcome"] = "PASS"
        print("PASS: MAIN.J7 (J_ANA) ↔ A1.J1, 8/8 circuit khớp ICD 08 và wiring.")
    finally:
        manifest["outputs"] = {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()}
        (output / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad", type=Path, default=KICAD)
    parser.add_argument("--main-repo", type=Path, default=Path("E:/PROJECTS/ong_nghe_dien_tu"))
    args = parser.parse_args()
    run(args.kicad.resolve(), args.main_repo.resolve())
