"""Kiểm reference điện V3; không thay ERC hoặc phép đo phần cứng."""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
MAIN = ROOT / "hardware/schematic/stethoscope_v1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(MAIN))
from check_netlist import check as check_main, components, read_netlist


def validate(ref):
    assert ref["sensor_count"] == {"INMP441": 1, "ICS-40730": 1}, "sensor_count"
    assert ref["status"] == "CONDITIONAL_ELECTRICAL"
    assert ref["din_ana_status"] == "LOCKED_D-V3M-10"
    assert ref["gpio_pad"] == {"4": 4, "5": 5, "6": 6, "8": 12, "21": 23}
    expected = {
        "J_DIG": ["3V3_MIC", "GND", "BCLK", "WS", "DIN_DIG", "GND_LR"],
        "J_ANA": ["3V3_MIC", "GND_PWR", "BCLK", "WS", "GND_IO", "DIN_ANA", "MCLK", "5V_ANA"],
    }
    assert set(ref["ports"]) == set(expected)
    for port, pins in expected.items():
        p = ref["ports"][port]
        assert p["pins"] == pins, port
        assert p["header"] == f"B{len(pins)}B-XH-A(LF)(SN)"
        assert p["housing"] == f"XHP-{len(pins)}"
        assert p["terminal"] == "SXH-001T-P0.6"
    assert ref["data"] == {"DIN_DIG": {"driver": "INMP441.SD", "gpio": 6},
                           "DIN_ANA": {"driver": "PCM1808.DOUT", "gpio": 9}}, "DIN độc lập"
    assert ref["clocks"] == {
        "BCLK": {"driver": "ESP_MASTER", "gpio": 4, "loads": ["INMP441.SCK", "PCM1808.BCK"]},
        "WS": {"driver": "ESP_MASTER", "gpio": 5, "loads": ["INMP441.WS", "PCM1808.LRCK"]},
        "MCLK": {"driver": "ESP_MASTER", "gpio": 8, "loads": ["PCM1808.SCKI"]},
    }, "một clock master"
    assert (ref["fs_hz"], ref["bclk_multiple"], ref["mclk_multiple"]) == (16000, 64, 256)
    assert not ref["power_gating"] and not ref["harness_y"] and ref["analog_1_to_1"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("baseline", "repeat"), default="baseline")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = Path("E:/PROJECTS/ong_nghe_dien_tu/runs") / f"{stamp}_M1_DUAL_ICD_{args.case}"
    run.mkdir(parents=True, exist_ok=False)
    rows = []

    def check(name, actual, expected, unit="", tolerance=0):
        actual, expected = (sorted(v) if isinstance(v, set) else v for v in (actual, expected))
        ok = abs(actual - expected) <= tolerance if isinstance(actual, (int, float)) else actual == expected
        rows.append(dict(id=name, actual=actual, expected=expected, unit=unit,
                         status="PASS" if ok else "FAIL", evidence="TOOL_CHECK"))

    ref = json.loads((HERE / "dual_reference.json").read_text(encoding="utf-8"))
    validate(ref)
    check("reference", True, True)
    text = (HERE / "dual_icd.md").read_text(encoding="utf-8")
    pins = {p: [] for p in ref["ports"]}
    for port, number, net in re.findall(r"^\| (J_DIG|J_ANA) \| (\d+) \| (\w+) \|", text, re.M):
        pins[port].append((int(number), net))
    for port, config in ref["ports"].items():
        check(port + "_markdown", pins[port], list(enumerate(config["pins"], 1)))
    nets, nc = read_netlist(MAIN / "stethoscope_v1.net")
    check_main(MAIN / "stethoscope_v1.net", "v3_dual")
    check("V3_DIN_DIG", nets["I2S_SD"], {"J2:5", "U1:6", "R4:1", "TP7:1"})
    check("V3_DIN_ANA", nets["DIN_ANA"], {"J7:6", "R28:2"})
    check("V3_DIN_ANA_MCU", nets["DIN_ANA_MCU"], {"U1:23", "R28:1", "TP10:1"})
    check("V3_BCLK_fanout", nets["I2S_SCK"], {"R2:2", "J2:3", "J7:3", "TP5:1"})
    check("V3_WS_fanout", nets["I2S_WS"], {"R3:2", "J2:4", "J7:4", "TP6:1"})
    candidates = {9: 17, 2: 38, 21: 23, 10: 18, 11: 19, 12: 20, 13: 21, 14: 22,
                  38: 31, 15: 8, 16: 9, 18: 11, 39: 32, 40: 33, 41: 34, 42: 35, 47: 24, 48: 25}
    reserved = {0, 3, 45, 46, 35, 36, 37, 19, 20, 43, 44, 17, 1, 7, 4, 5, 6, 8}
    check("candidate_resource_conflicts", sorted(set(candidates) & reserved), [])
    check("remaining_candidate_pads_NC", all(f"U1:{pad}" in nc for gpio, pad in candidates.items() if gpio != 21), True)
    check("GPIO21_assigned", "U1:23" not in nc, True)
    a1_path = ROOT / "hardware/schematic/analog_v2/analog_v2.net"
    a1 = ET.parse(a1_path).getroot()
    anets = {n.attrib["name"].rsplit("/", 1)[-1]: {f'{p.attrib["ref"]}:{p.attrib["pin"]}'
             for p in n.findall("node")} for n in a1.findall("nets/net")}
    check("A1_pin8_5V", {"J1:8", "U3:3", "U2:8"} <= anets["5V_ANA"], True)
    check("A1_pin3_BCLK", {"J1:3", "U3:8"} <= anets["BCLK"], True)
    for pin, main_net, a1_net in [
        (1, "3V3_MIC", "3V3_CART"), (2, "GND", "GND"),
        (3, "I2S_SCK", "BCLK"), (4, "I2S_WS", "WS"), (5, "GND", "GND"),
        (6, "DIN_ANA", "ADC_DOUT"), (7, "MCLK", "MCLK"), (8, "5V_ANA", "5V_ANA"),
    ]:
        check(f"J7_A1_1to1_pin{pin}", f"J7:{pin}" in nets[main_net] and f"J1:{pin}" in anets[a1_net], True)
    bom_path = ROOT / "hardware/handoff/07_bom.csv"
    bom = {r["id"]: r for r in csv.DictReader(bom_path.open(encoding="utf-8-sig"))}
    check("BOM_02_mics", {k: int(bom[k]["qty_per_set"]) for k in ("MIC_HS1271V", "ANA_MIC")},
          {"MIC_HS1271V": 1, "ANA_MIC": 1})
    check("BOM_J2", (bom["J2"]["mpn"], int(bom["J2"]["qty_per_set"])), ("B6B-XH-A(LF)(SN)", 1))
    check("BOM_R28", (bom["MAIN_R28"]["mpn"], int(bom["MAIN_R28"]["qty_per_set"])), ("0603WAF0000T5E", 1))
    check("BOM_TP10", (bom["MAIN_TP10"]["reference"], int(bom["MAIN_TP10"]["qty_per_set"])), ("MAIN.TP10", 0))

    # Chỉ tổng tụ nối trực tiếp rail–GND; không giả đó là toàn bộ inrush.
    def cap_uf(value):
        match = re.match(r"([\d.]+)([nuµ])F", value)
        assert match, value
        return float(match[1]) * (0.001 if match[2] == "n" else 1)

    main_values = {r: re.search(r'\(value\s+"([^"]+)"', b)[1] for r, b in components(MAIN / "stethoscope_v1.net").items()}
    a1_values = {c.attrib["ref"]: c.findtext("value") for c in a1.findall("components/comp")}

    def direct_caps(values, supply, ground):
        return sum(cap_uf(v) for r, v in values.items()
                   if r.startswith("C") and f"{r}:1" in supply and f"{r}:2" in ground)

    c3 = direct_caps(main_values, nets["3V3_SYS"] | nets["3V3_MIC"], nets["GND"])
    c3 += direct_caps(a1_values, anets["3V3_CART"], anets["GND"])
    c5 = direct_caps(a1_values, anets["5V_ANA"], anets["GND"])
    check("direct_3V3_nominal_cap", c3, 47.2, "uF", 1e-9)
    check("direct_5V_nominal_cap", c5, 11.2, "uF", 1e-9)
    dc = 100 + 2 + 2.5 + 0.6 + 11
    check("DUAL_3V3_typ", 100 + 2 + 2.2 + 0.375 + 5.9, 110.475, "mA", 1e-9)
    check("DUAL_3V3_stress", dc, 116.1, "mA", 1e-9)
    check("DUAL_3V3_TX0", 187 + dc - 100, 203.1, "mA", 1e-9)
    check("DUAL_3V3_TX20", 344 + dc - 100, 360.1, "mA", 1e-9)
    check("DUAL_3V3_source", 500 + dc - 100, 516.1, "mA", 1e-9)
    check("DUAL_5V_typ", 8.6 + 2 + 0.25, 10.85, "mA", 1e-9)
    check("DUAL_5V_stress", 11 + 2.7 + 0.5, 14.2, "mA", 1e-9)
    check("AP2112_thermal_limit", (0.8 * (125 - 45) / 184 - 4.95 * 80e-6) / (4.95 - 3.135) * 1000, 191.42, "mA", 0.01)
    check("AP2112_stress_Tj", 45 + 184 * ((4.95 - 3.135) * dc / 1000 + 4.95 * 80e-6), 83.85, "degC", 0.01)
    check("3V3_1ms_cap_current", c3 * 3.3, 155.76, "mA", 1e-9)
    check("5V_1ms_cap_current", c5 * 5, 56, "mA", 1e-9)
    check("5V_ideal_CC_charge_time", c5 * 5 / (30 - 14.2), 3.5443, "ms", 0.0001)
    check("5V_20mA_hot_DC", 4.75 - .020 * (1 + 5 + .12), 4.6276, "V", 1e-9)
    check("BCLK", ref["fs_hz"] * ref["bclk_multiple"], 1024000, "Hz")
    check("MCLK", ref["fs_hz"] * ref["mclk_multiple"], 4096000, "Hz")
    check("raw_dual_exceeds_UART", 2 * 16000 * 4 > 921600 / 10, True)

    negatives = []
    for name in ("5V_on_pin3", "shared_DIN", "second_clock_driver", "extra_microphone", "broken_1_to_1"):
        bad = copy.deepcopy(ref)
        if name == "5V_on_pin3":
            bad["ports"]["J_ANA"]["pins"][2], bad["ports"]["J_ANA"]["pins"][7] = "5V_ANA", "BCLK"
        elif name == "shared_DIN":
            bad["data"]["DIN_ANA"]["gpio"] = 6
        elif name == "second_clock_driver":
            bad["clocks"]["BCLK"]["driver"] = ["ESP_MASTER", "PCM1808"]
        elif name == "extra_microphone":
            bad["sensor_count"]["ICS-40730"] = 2
        else:
            bad["analog_1_to_1"] = False
        try:
            validate(bad)
            rejected = False
        except AssertionError:
            rejected = True
        negatives.append(dict(case=name, actual="FAIL" if rejected else "PASS", expected="FAIL", detected=rejected))
        check("guard_" + name, rejected, True)

    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    for source in sources["pdfs"]:
        b = Path(source["path"]).read_bytes()
        check("pdf_" + Path(source["path"]).name, b.startswith(b"%PDF") and hashlib.sha256(b).hexdigest() == source["sha256"], True)
    sweep = [dict(cap_pf=c, series_ohm=r, tr_series_only_ns=2.2*r*c*.001,
                  bclk_cap_avg_ma=c*1e-12*3.3*1024000*1000)
             for c in (20, 50, 100) for r in (0, 22, 33)]
    result = dict(status="PASS" if all(r["status"] == "PASS" for r in rows) else "FAIL",
                  checks=rows, negative_controls=negatives, rc_sweep=sweep,
                  baseline_main_net_count=len(nets), baseline_a1_net_count=len(anets))
    (run / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inputs = list(HERE.glob("*.*")) + [MAIN / f for f in ("stethoscope_v1.net", "check_netlist.py", "generate.py")]
    inputs += [a1_path, bom_path, ROOT / "docs/v3m/MASTER_PROMPT_MECH_V3.md", ROOT / "decisions/DECISIONS.md"]
    inputs += [ROOT / p for p in (
        "hardware/handoff/08_pin_map_icd.md", "hardware/handoff/09_power_budget.md",
        "hardware/handoff/11_connector_mechanical.md", "hardware/breadboard/fixture_two_rail.md",
        "docs/v2/power/power_tree.md", "docs/v2/power/sources.json",
        "hardware/schematic/reset_power_notes/C06_ap2112_thermal_limits.md",
        "mechanical/v3/audit_baseline.md", "mechanical/v3/design_decisions.md")]
    inputs += [Path(s["path"]) for s in sources["pdfs"]]
    manifest = dict(run_id=run.name, test_id="M1_DUAL_ICD", evidence_level="TOOL_CHECK", started_utc=stamp,
                    command=subprocess.list2cmdline([sys.executable, str(Path(__file__).resolve()), "--case", args.case]),
                    tool_version=sys.version, commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    source_status=subprocess.check_output(["git", "status", "--short"], cwd=ROOT, text=True).strip(),
                    inputs={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs if p.is_file()},
                    parameters=dict(fs_hz=16000, bclk_multiple=64, mclk_multiple=256, cc_5v_ma=30,
                                    theta_ja_c_w=184, vin_v=4.95, ambient_c=45),
                    assumptions=["Budget DC/peak/inrush chưa đo", "RC sweep bỏ qua Rdriver/inductance, không chứng minh ringing"],
                    outputs={"results.json": hashlib.sha256((run / "results.json").read_bytes()).hexdigest()},
                    outcome=result["status"], limitations=["ERC V3 ở verify.py; checker này không build firmware, scope hoặc bench", "GPIO21 chốt D-V3M-10, chờ kỹ sư duyệt"])
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f'{result["status"]}: {len(rows)} checks; {len(negatives)} expected FAIL controls; {run}')
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
