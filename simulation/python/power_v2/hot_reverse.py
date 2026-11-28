"""D-V2-25: CC, tụ nguồn và ba ứng viên; chỉ MODEL_SIM."""
import argparse
import json
import platform
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
import scipy
from scipy.linalg import expm
from scipy.optimize import brentq

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "simulation/ltspice/tools"))
from run import MAIN, EXE, csv_write, read_raw, read_measures, sha
import j6_5v

NET = ROOT / "simulation/ltspice/power_v2"
TEST = "PWR_SIM05V_05"
PDFS = [
    ("LM66100_SLVSEZ8A_hot_reverse.pdf", "https://www.ti.com/lit/ds/symlink/lm66100.pdf",
     "83c17370a97b85ecebe20605da0b955d4ff6f9a474e9692b611a6685d7ad0f00", "tr. 3-5, 9: CE=VOUT; RON max 120mOhm @5V; tOFF 2us typ"),
    ("SS14_Vishay_88746_hot_reverse.pdf", "https://www.vishay.com/docs/88746/ss12.pdf",
     "b32a2d93d2d2cf9f48d6cf678ab03713956b7501029c0424c6a554425df562da", "tr. 1-3: 40V, VF max 0.5V @1A; curve typ"),
    ("1N4734A_Vishay_85816_hot_reverse.pdf", "https://www.vishay.com/docs/85816/1n4728a.pdf",
     "eb8913e493841b5d9e32c25ee452764810d6a2acb8f800203f8953df28203f79", "Rev 2.7, tr. 1-2: 5.6V, 45mA test, tolerance 5%; proxy generic"),
]
LIMITS = [
    "CC tức thời một quadrant, R nguồn 0.2/2 ohm; COUT 0/10/100uF, ESR 0.1 ohm là giả định, chưa biết nguồn lab thật.",
    "Rail trước cắm 4.9V bằng nguồn nạp tháo rời; VMID 2.45V. Không có ESR/ESL rail, bounce, nhiệt/trip F1 hoặc SOA Q2.",
    "Q2 dùng lại behavioral cũ; turn-off vùng VSG 0.5-2.5V chưa hiệu chuẩn, không bảo đảm rail âm thực.",
    "SS14: mô hình VF cố định 0.25/0.5V và rò 2uA là độ nhạy, không phải model hãng hay bound rò toàn nhiệt.",
    "LM66100: CE=VOUT, RON 0.12 ohm (max @5V, không có hàng 4.75V), ON/OFF 150/-35mV typ, trễ 2/20us. Khóa VIN<1.5V là giả định ngoài dải hoạt động, chưa có max/trace hot-plug.",
    "Zener 5.6V + bleeder 1k trên rail: model generic, không phải xác nhận MPN; không chặn đường ngược Q2.",
    "Tải IC giảm dưới 2.5V; clamp nguồn nội không biết. Dòng ngược IC chỉ báo theo nhánh tải giả định hoặc control clamp 10ohm, không dự đoán silicon.",
    "PCM1808 tr.4 VCC >=-0.3V. MCP6022 tr.3 KHÔNG có VDD-VSS min -0.3V; dùng ngưỡng rail sàng lọc, không gán abs max đó cho MCP6022.",
    "Không có 3V3/I2S cấp ngược, USB, chân tín hiệu, sequencing hai rail. MODEL_SIM, mọi gate bench PENDING_HARDWARE.",
]


def cases():
    base = dict(FORWARD=0, VIN=4.75, ICC=0.03, RSOURCE=0.2, COUT=0,
                RFUSE=5, RON=0.12, RWIRE=1, CSCALE=1, ISTEP=0.0058,
                STOP=0.02, START=120e-6, MAXSTEP=2e-6, VF=0.25, TOFF=2e-6,
                CLAMP=0)
    rows = []
    for mode in ("q2", "schottky", "ideal", "zener"):
        for cc in (0.03, 0.1):
            for cap in (0, 10e-6, 100e-6):
                rows.append((f"{mode}_{cc*1000:g}mA_{cap*1e6:g}uF", mode,
                             base | dict(ICC=cc, COUT=cap)))
        for vin in (4.75, 5):
            for rf, ron in ((3.5, 0.06), (5, 0.12)):
                rows.append((f"{mode}_forward_{vin:g}V_r{rf:g}", mode,
                             base | dict(FORWARD=1, VIN=vin, RFUSE=rf, RON=ron,
                                         START=1e-3, STOP=0.005)))
    rows += [
        ("q2_source2ohm", "q2", base | dict(RSOURCE=2)),
        ("q2_halfstep", "q2", base | dict(COUT=100e-6, MAXSTEP=1e-6)),
        ("ideal_halfstep", "ideal", base | dict(COUT=100e-6, MAXSTEP=1e-6)),
        ("ideal_delay20us", "ideal", base | dict(COUT=100e-6, TOFF=20e-6)),
        ("schottky_VF500mV", "schottky", base | dict(FORWARD=1, VF=0.5, START=1e-3, STOP=0.005)),
        ("forced_on_control", "forced", base),
        ("forced_on_clamp_control", "forced", base | dict(CLAMP=1, ICC=0.1)),
    ]
    return rows


def variant(mode):
    model = (NET / "j6_5v_behavioral.inc").read_text(encoding="utf-8")
    old = "limit((V(source,gate)-0.5)/2,0,1)/{RON}"
    if mode == "ideal":
        # shortcut: trễ thuần thay IC thật, cần model/trace trước chốt thiết kế.
        start = model.index("BQ2 ")
        end = model.index("\n", start)
        model = model[:start] + ("VQ2 fused channel 0\nSQ2 channel source control 0 IDEAL\n"
                                ".model IDEAL SW(Ron=0.12 Roff=5Meg Vt=57.5m Vh=92.5m)\n"
                                "BCTRL control 0 V=if(time<119.98u,1,if(delay(V(fused),{TOFF})<1.5,-1,delay(V(fused,source),{TOFF})))") + model[end:]
        model = model.replace("I(BQ2)", "I(VQ2)")
    elif mode == "forced":
        model = model.replace(old, "1/{RON}")
    if mode == "schottky":
        model = model.replace("RWOUT source ana", "RWOUT blocked ana")
        model += "\nBSER source blocked I=max((V(source,blocked)-{VF})/0.05,0)+min(V(source,blocked)/5Meg,0)\n.save I(BSER)\n"
    if mode == "zener":
        model += "\nDZ 0 ana Z56\n.model Z56 D(Is=1p N=1.5 Rs=2 BV=5.6 Ibv=5m)\nRBLEED ana 0 1k\n"
    model = model.replace("(13.95m+", "(0.25m+")
    model += "\nBPCM ana 0 I=11m*limit(V(ana)/2.5,0,1)\nBMCP ana 0 I=2.7m*limit(V(ana)/2.5,0,1)\n"
    # shortcut: clamp chỉ là control đo được sai phạm, không phải diode nội IC.
    model += "BCLPCM ana 0 I={CLAMP}*min((V(ana)+0.3)/10,0)\nBCLMCP ana 0 I={CLAMP}*min((V(ana)+0.3)/10,0)\n"
    return model


def below_duration(t, y, threshold):
    """Tích phân thời gian dưới ngưỡng với nội suy tuyến tính giao điểm."""
    dt = np.diff(t)
    a, b = y[:-1] - threshold, y[1:] - threshold
    duration = float(dt[(a < 0) & (b < 0)].sum())
    cross = (a < 0) != (b < 0)
    fraction = np.abs(np.minimum(a[cross], b[cross])) / np.abs(b[cross] - a[cross])
    return duration + float((dt[cross] * fraction).sum())


def metrics(signals, p):
    t = signals["time"]
    mask = t >= p["START"]
    t = t[mask]
    s = {key: value[mask] for key, value in signals.items()}
    rail, iq = s["v(ana)"], s["i(bq2)"]
    fuse_i = (s["v(j6)"] - s["v(fused)"]) / p["RFUSE"]
    power = (s["v(fused)"] - s["v(source)"]) * (iq + s["i(dbody)"])
    return dict(rail_min_V=float(rail.min()), rail_end_V=float(rail[-1]),
                negative_ms=below_duration(t, rail, 0) * 1000,
                below_abs_ms=below_duration(t, rail, -0.3) * 1000,
                input_peak_A=float(abs(s["i(vj6)"]).max()),
                cc_peak_A=float(abs(s["i(bcc)"]).max()),
                channel_reverse_A=float(max(0, -iq.min())),
                protection_reverse_A=float(max(0, -s.get("i(bser)", iq).min())),
                protection_reverse_end_A=float(max(0, -s.get("i(bser)", iq)[t >= p["STOP"] - 0.001].min())),
                q2_energy_J=float(np.trapezoid(power, t)),
                f1_energy_J=float(np.trapezoid(fuse_i**2 * p["RFUSE"], t)),
                f1_i2t_A2s=float(np.trapezoid(fuse_i**2, t)),
                pcm_reverse_A=float(max(0, -(s["i(bpcm)"] + s["i(bclpcm)"]).min())),
                mcp_reverse_A=float(max(0, -(s["i(bmcp)"] + s["i(bclmcp)"]).min())),
                precharge_V=float(np.interp(119.99e-6, signals["time"], signals["v(ana)"])))


def self_check():
    assert abs(below_duration(np.array([0., 1., 2.]), np.array([1., -1., 1.]), 0) - 1) < 1e-12
    assert below_duration(np.array([0., 1.]), np.array([0., 1.]), 0) == 0
    assert len(cases()) == 47
    assert "SQ2" in variant("ideal") and "BSER" in variant("schottky")
    assert "RBLEED" in variant("zener")
    j6_5v.self_check()


def inputs():
    main = ROOT / "hardware/schematic/stethoscope_v1/stethoscope_v1.net"
    analog = ROOT / "hardware/schematic/analog_v2/analog_v2.net"
    nets, _ = j6_5v.read_netlist(main)
    for net, pins in {"5V_LAB_RAW": "J6:1 F1:1", "5V_LAB_FUSED": "F1:2 Q2:3",
                      "5V_ANA": "Q2:2 J7:8 TP9:1", "Q2_GATE": "Q2:1 R26:1"}.items():
        assert nets[net] == set(pins.split())
    assert {"J6:2", "R26:2"} <= nets["GND"]
    parts = j6_5v.components(main)
    for ref, value in {"Q2": "AO3401A", "F1": "MF-NSMF020X-2", "R26": "10k"}.items():
        assert f'(value "{value}")' in parts[ref]
    tree = ET.parse(analog)
    values = {c.attrib["ref"]: c.findtext("value") for c in tree.findall("./components/comp")}
    for ref, value in {"C4": "100nF", "C5": "1uF 10V", "C9": "100nF", "C10": "10uF 16V",
                       "C3": "47uF 10V", "R4": "10k 1%", "R5": "10k 1%"}.items():
        assert values[ref] == value, (ref, values[ref])
    for net, pins in {"/5V_ANA": "J1:8 U2:8 R4:1 C4:1 C5:1 U3:3 C9:1 C10:1 TP8:1",
                      "/VMID": "R4:2 R5:1 C3:1 U2:5 TP13:1"}.items():
        actual = {n.attrib["ref"] + ":" + n.attrib["pin"] for n in tree.findall(f"./nets/net[@name='{net}']/node")}
        assert actual == set(pins.split())
    ground = {n.attrib["ref"] + ":" + n.attrib["pin"] for n in tree.findall("./nets/net[@name='/GND']/node")}
    assert set("C4:2 C5:2 C9:2 C10:2 C3:2 R5:2 U2:4 U3:2".split()) <= ground
    paths = [main, analog, Path(__file__), Path(j6_5v.__file__), NET / "j6_5v_behavioral.inc",
             NET / f"{TEST}.cir", ROOT / "simulation/ltspice/tools/run.py", EXE,
             ROOT / "decisions/DECISIONS.md", ROOT / "docs/02_output_contract.md",
             ROOT / "hardware/schematic/stethoscope_v1/check_netlist.py",
             ROOT / "simulation/python/xcheck_5v/run.py"]
    paths += list((MAIN / "references/upstream/hot_reverse_20261129").glob("*"))
    records = [sha(p) for p in paths]
    for name, pages, url, digest in j6_5v.SOURCES:
        path = MAIN / "references/datasheets" / name
        assert path.read_bytes().startswith(b"%PDF-") and sha(path)["sha256"] == digest
        records.append(dict(**sha(path), url=url, revision_pages=pages))
    return records


def bleeder(out):
    # Không tính dòng tải IC: xả thụ động rail + VMID khi J6 đã tháo.
    matrix = np.array([[-(1/1000 + 1/10000)/11.2e-6, 1/10000/11.2e-6],
                       [1/10000/47e-6, -(1/10000 + 1/10000)/47e-6]])
    voltage = lambda t: expm(matrix * t) @ np.array([4.9, 2.45])
    crossing = brentq(lambda t: voltage(t)[0] - 0.3, 0, 1)
    assert abs(voltage(crossing)[0] - 0.3) < 1e-8
    assert all(voltage(t)[0] < 0.3 for t in np.linspace(crossing + 1e-6, 1, 100))
    csv_write(out / "bleeder.csv", ["metric", "value", "unit", "scope"],
              [["rail_below_0.3V", crossing, "s", "MODEL_SIM; loads off; J6 disconnected; no backfeed"],
               ["power_at_5V", 25e-3, "W", "DERIVED 5^2/1000"]])


def plot(out, waves):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    for cap in (0, 10, 100):
        s = waves[f"q2_30mA_{cap}uF"]
        x = (s["time"] - 120e-6) * 1e3
        axes[0, 0].plot(x, s["v(ana)"], label=f"Q2, Cnguồn={cap} µF")
        axes[0, 1].plot(x, -s["i(bq2)"] * 1e3, label=f"Q2, {cap} µF")
    for mode, label in (("q2", "Q2"), ("schottky", "Q2 + Schottky"),
                        ("ideal", "LM66100 proxy"), ("zener", "Q2 + Zener + 1k")):
        s = waves[f"{mode}_30mA_100uF"]
        x = (s["time"] - 120e-6) * 1e3
        axes[1, 0].plot(x, s["v(ana)"], label=label)
        s = waves[f"{mode}_forward_4.75V_r5"]
        axes[1, 1].plot(s["time"] * 1e3, s["v(ana)"], label=label)
    for ax in (axes[0, 0], axes[1, 0]):
        ax.axhline(-0.3, color="red", ls=":", label="PCM1808 abs min")
        ax.set(xlim=(-0.01, 3), ylabel="5V_ANA tại IC (V)", xlabel="Sau cắm ngược (ms)")
    axes[0, 1].set(xlim=(-0.01, 0.6), ylabel="Dòng ngược kênh Q2 (mA)", xlabel="Sau cắm ngược (ms)")
    axes[1, 1].axhline(4.5, color="red", ls=":", label="PCM1808 operating min")
    axes[1, 1].set(xlim=(1.8, 3.3), ylabel="5V_ANA tại IC (V)", xlabel="Tải 14,2 → 20 mA (ms)")
    for ax in axes.flat:
        ax.grid(alpha=0.25)
        ax.legend(fontsize=7)
    fig.suptitle("PWR_SIM05V_05 · MODEL_SIM · CC 30 mA; Rnguồn 0,2 Ω; F1 5 Ω\n"
                 "Tụ rail 11,2 µF; C_VM 47 µF · Tụ nguồn/trễ IC là giả định")
    fig.savefig(out / "result.png", dpi=300, bbox_inches="tight", pad_inches=0.15)
    fig.savefig(out / "result.pdf", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    with pymupdf.open(out / "result.pdf") as doc:
        assert len(doc) == 1
        for block in doc[0].get_text("blocks"):
            assert doc[0].rect.contains(pymupdf.Rect(block[:4])), block
        doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(out / "result_page1.png")


def run(tag):
    self_check()
    now = datetime.now(timezone.utc)
    out = MAIN / "runs" / f"{now:%Y%m%dT%H%M%SZ}_{TEST}_{tag}"
    out.mkdir(exist_ok=False)
    manifest = dict(run_id=out.name, test_id=TEST, evidence_level="MODEL_SIM", started_utc=now.isoformat(),
                    command=[sys.executable, *sys.argv], baseline_commit=subprocess.check_output(
                        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    tool=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, matplotlib=matplotlib.__version__,
                              pymupdf=pymupdf.VersionBind, ltspice=subprocess.check_output(
                                  ["powershell", "-NoProfile", "-Command", f"(Get-Item '{EXE}').VersionInfo.FileVersion"],
                                  text=True).strip()),
                    parameters=dict(cases={name: dict(mode=mode, **p) for name, mode, p in cases()},
                                    units={"ICC": "A", "COUT": "F", "RSOURCE/RFUSE/RON/RWIRE": "ohm",
                                           "TOFF/START/STOP/MAXSTEP": "s", "VIN/VF": "V"}),
                    assumptions=LIMITS, limitations=LIMITS, outcome="BLOCKED", ltspice_commands=[])
    rows, waves, checks = [], {}, []
    try:
        manifest["inputs"] = inputs()
        for name, url, digest, pages in PDFS:
            path = MAIN / "references/datasheets" / name
            assert path.read_bytes().startswith(b"%PDF-") and sha(path)["sha256"] == digest
            manifest["inputs"].append(dict(**sha(path), url=url, revision_pages=pages,
                                           accessed_utc=now.isoformat()))
        shutil.copy2(__file__, out / "runner_snapshot.py")
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        for name, mode, p in cases():
            folder = out / name
            folder.mkdir()
            (folder / "j6_variant.inc").write_text(variant(mode), encoding="utf-8")
            title, body = (NET / f"{TEST}.cir").read_text(encoding="utf-8").split("\n", 1)
            if p["COUT"] == 0:
                body = body.replace("CLAB cap 0 {COUT+1f}\n", "")
            (folder / f"{TEST}.cir").write_text(title + "\n.param " + " ".join(
                f"{key}={value:.12g}" for key, value in p.items()) + "\n" + body, encoding="utf-8")
            command = [str(EXE), "-b", "-ascii", f"{TEST}.cir"]
            manifest["ltspice_commands"].append(dict(cwd=str(folder), argv=command))
            result = subprocess.run(command, cwd=folder, capture_output=True, timeout=90)
            (folder / "console.log").write_bytes(result.stdout + result.stderr)
            result.check_returncode()
            measured = read_measures(folder / f"{TEST}.log", ["rail_min", "input_peak", "source_cc_peak"])
            names, data = read_raw(folder / f"{TEST}.raw")
            s = {key.lower(): data[:, i] for i, key in enumerate(names)}
            if mode == "ideal":
                s["i(bq2)"] = s["i(vq2)"]
            assert s["time"][-1] >= p["STOP"] * (1 - 1e-8)
            csv_write(folder / "waveform.csv", names, data)
            m = metrics(s, p)
            assert abs(m["rail_min_V"] - measured["rail_min"]) < 0.002
            assert m["cc_peak_A"] <= p["ICC"] * 1.00001
            if not p["FORWARD"]:
                assert abs(m["precharge_V"] - 4.9) < 0.001, (name, m["precharge_V"])
            rows.append(dict(case=name, mode=mode, **p, **m))
            waves[name] = s
            print(name, f"rail={m['rail_min_V']:.6g} V, Irev={m['channel_reverse_A']:.6g} A", flush=True)
        byname = {r["case"]: r for r in rows}
        # Đối chứng DC độc lập: KVL với tải 19.75mA + divider + bleeder.
        for r in rows:
            if r["FORWARD"]:
                resistance = r["RFUSE"] + r["RWIRE"] + r["RSOURCE"] + 0.001
                resistance += 0.12 if r["mode"] == "ideal" else r["RON"]
                vf = r["VF"] if r["mode"] == "schottky" else 0
                resistance += 0.05 if r["mode"] == "schottky" else 0
                conductance = 1 / 20000 + (1 / 1000 if r["mode"] == "zener" else 0)
                expected = (r["VIN"] - vf - resistance * 0.01975) / (1 + resistance * conductance)
                delta = abs(r["rail_min_V"] - expected)
                assert delta < 0.002, (r["case"], delta)
                checks.append([r["case"], "KVL_V", r["rail_min_V"], expected, delta, 0.002, "PASS"])
        expected_peak = 9.9 / (5 + 1 + 0.12 + 0.001 + 0.1)
        actual_peak = byname["q2_30mA_100uF"]["channel_reverse_A"]
        delta = abs(actual_peak / expected_peak - 1)
        assert delta < 0.02
        checks.append(["q2_30mA_100uF", "peak_R_proxy_A", actual_peak, expected_peak, delta, 0.02, "PASS"])
        for name in ("q2_30mA_0uF", "q2_30mA_100uF"):
            s = waves[name]
            mask = s["time"] >= 120e-6
            rail = s["v(ana)"][mask]
            expected = 11.2e-6 * (rail[-1] - rail[0])
            actual = np.trapezoid(sum(s[f"i(c{n})"][mask] for n in (4, 5, 9, 10)), s["time"][mask])
            delta = abs(actual / expected - 1)
            assert delta < 0.005, (name, delta)
            checks.append([name, "capacitor_charge_C", actual, expected, delta, 0.005, "PASS"])
        for mode in ("q2", "ideal"):
            a, b = byname[f"{mode}_30mA_100uF"], byname[f"{mode}_halfstep"]
            for key, tolerance in (("rail_min_V", 0.002), ("channel_reverse_A", 0.01),
                                   ("q2_energy_J", 0.02), ("f1_energy_J", 0.02)):
                delta = abs(a[key] - b[key]) / max(abs(a[key]), 1e-9) if key != "rail_min_V" else abs(a[key] - b[key])
                assert delta <= tolerance, (mode, key, delta)
                checks.append([mode, key, a[key], b[key], delta, tolerance, "PASS"])
        assert byname["forced_on_control"]["rail_min_V"] < -0.3
        assert byname["forced_on_clamp_control"]["pcm_reverse_A"] > 0.001
        assert byname["forced_on_clamp_control"]["mcp_reverse_A"] > 0.03
        assert byname["schottky_VF500mV"]["rail_min_V"] < 4.5
        assert byname["q2_30mA_100uF"]["channel_reverse_A"] > 0.03 * 10
        csv_write(out / "summary.csv", list(rows[0]), [[r[k] for k in rows[0]] for r in rows])
        csv_write(out / "checks.csv", ["case", "metric", "actual", "reference", "delta", "limit", "status"], checks)
        metric_rows = []
        for r in rows:
            for key, unit, limit, status in [
                ("rail_min_V", "V", ">=-0.3 PCM1808; >=4.5 operating if forward",
                 "PASS" if r["rail_min_V"] >= (4.5 if r["FORWARD"] else -0.3) else "FAIL"),
                ("protection_reverse_A", "A", "<=2uA peak protected branch DESIGN_ASSUMPTION; ideal needs dynamic review",
                 "CONDITIONAL" if r["mode"] == "ideal" else "PASS" if r["protection_reverse_A"] <= 2e-6 else "FAIL"),
            ]:
                metric_rows.append([key, r["case"], r[key], unit, limit, status, f"{r['case']}/{TEST}.raw"])
        csv_write(out / "metrics.csv", ["metric", "case", "value", "unit", "limit", "status", "source_file"], metric_rows)
        bleeder(out)
        plot(out, waves)
        manifest["outcome"] = "CONDITIONAL"
        manifest["results"] = "47 case; giữ FAIL control/chặn dòng Q2/sụt Schottky; bench PENDING_HARDWARE"
    except Exception as error:
        manifest["error"] = repr(error)
        raise
    finally:
        manifest["outputs"] = [sha(p) for p in sorted(out.rglob("*")) if p.is_file() and p.name != "manifest.json"]
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("baseline", "replay"), required=True)
    run(parser.parse_args().case)
