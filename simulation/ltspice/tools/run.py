"""Chạy từng SIM, giữ raw/log, xuất CSV/PNG và manifest bất biến."""
import argparse
import csv
import hashlib
import itertools
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy
from scipy.optimize import brentq

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
EXE = Path("D:/Subject_ProjectClass/AnalogDesign/LTspice.exe")
FOLDERS = {"SMOKE": "smoke_rc", "SIM01": "sim01_ldo", "SIM02": "sim02_en",
           "SIM03": "sim03_pdn", "SIM04": "sim04_clock", "SIM05": "sim05_sources"}


def read_text(path):
    data = Path(path).read_bytes()
    try:
        result = data.decode("utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    except UnicodeDecodeError:
        result = data.decode("cp1252")  # LTspice AC log dùng ký tự độ trong ANSI.
    return result.replace("\r\n", "\n")


def read_raw(path):
    """Đọc ASCII real/complex, một analysis, không .step."""
    header, values = read_text(path).split("Values:\n", 1)
    variables = [s.split()[1] for s in header.split("Variables:\n", 1)[1].splitlines() if s.strip()]
    points = int(re.search(r"No\. Points:\s*(\d+)", header)[1])
    nvar = int(re.search(r"No\. Variables:\s*(\d+)", header)[1])
    if nvar != len(variables) or "stepped" in header:
        raise ValueError("RAW schema không hỗ trợ")
    lines = values.splitlines()
    if len(lines) != points * nvar:
        raise ValueError("RAW bị cắt hoặc số điểm sai")
    complex_data = "complex" in header
    data = np.empty((points, nvar), dtype=complex if complex_data else float)
    for i in range(points):
        for j in range(nvar):
            tokens = lines[i*nvar+j].split()
            if j == 0 and int(tokens[0]) != i:
                raise ValueError("RAW index không liên tục")
            value = tokens[-1]
            data[i, j] = complex(*map(float, value.split(","))) if complex_data else float(value)
    if not np.isfinite(data).all() or not np.all(np.diff(data[:, 0].real) > 0):
        raise ValueError("RAW chứa NaN/Inf hoặc trục không tăng")
    return variables, data


def read_measures(path, expected):
    log = read_text(path)
    if re.search(r"^Error\b|\bFatal\b|^Measurement.*fail|Time step too small",log,re.M|re.I):
        raise ValueError(f"LTspice báo lỗi: {path}")
    result = {}
    for line in log.splitlines():
        match = re.match(r"^(\w+):\s+.*?=\s*(.*)$", line)
        if match:
            # WHEN lưu giá trị threshold trước AT, thời gian sau AT.
            at = re.search(r"\bAT\s+([-+\d.eE]+)", line)
            db = re.match(r"\(([-+\d.eE]+)dB,([-+\d.eE]+)°\)",match[2])
            if db:
                if float(db[2]) != 0:
                    raise ValueError("Chỉ hỗ trợ .meas AC magnitude có phase0")
                result[match[1]] = 10**(float(db[1])/20)
            else:
                result[match[1]] = float(at[1] if at else match[2].split()[0])
    if set(expected) != set(result) or not all(np.isfinite(v) for v in result.values()):
        raise ValueError(f".meas thiếu/sai: expected={expected}, actual={result}; xem {path}")
    return result


def csv_write(path, columns, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)


def sha(path):
    return {"path": str(Path(path).resolve()), "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}


def rc(t, resistance, capacitance, ramp):
    tau = resistance * capacitance
    t = np.asarray(t)
    before = 3.3/ramp * (t + tau*np.expm1(-t/tau))
    after = 3.3 - 3.3/ramp*tau*(-np.expm1(-ramp/tau))*np.exp(-np.maximum(t-ramp, 0)/tau)
    return np.where(t < ramp, before, after)


def cases(test):
    if test == "SMOKE":
        return [{}]
    if test == "SIM01":
        rows = [dict(zip(("VIN_DC", "COUT", "ESR", "RDROP", "IHI"), x)) for x in
                itertools.product((3.8, 4.3, 5.0), (1e-6, 10e-6), (0.02, 0.1), (0.25/0.6, 0.4/0.6), (0.4,))]
        return rows + [dict(VIN_DC=5.0, COUT=10e-6, ESR=0.02, RDROP=0.4/0.6, IHI=0.5)]
    if test == "SIM02":
        return [dict(RVAL=r, CVAL=1e-6*c*b, TRAMP=t, C_TOL=c, DC_BIAS=b) for r,c,b,t in
                itertools.product((9900, 10000, 10100), (0.8, 1, 1.2), (0.5, 1), (1e-6, 50e-3))]
    if test == "SIM03":
        return [dict(HAS=x) for x in (0, 1)]
    if test == "SIM04":
        return [dict(RD=r, TDLINE=t) for r,t in itertools.product((0,22,33), (0.2e-9,2e-9))]
    return [dict(VBAT=v, RI=r, ILOAD_DC=i) for v,r,i in
            itertools.product((3.3,3.8,4.5), (0.3,1.5,3.0), (0.05,0.4,0.5))]


def crossing(t, y):
    ix = np.flatnonzero((y[:-1] <= 0) & (y[1:] > 0))
    if len(ix) != 1:
        raise ValueError("Không có đúng một crossing")
    k = ix[0]
    return float(t[k] - y[k]*(t[k+1]-t[k])/(y[k+1]-y[k]))


def self_check():
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        raw = Path(directory)/"check.raw"
        for flag, vals in [("real", "0\t0\n1\n1\t1\n2\n"),
                           ("complex", "0\t1,0\n2,-3\n1\t2,0\n3,4\n")]:
            raw.write_text(f"Flags: {flag}\nNo. Points: 2\nNo. Variables: 2\nVariables:\n0 time time\n1 V(x) voltage\nValues:\n{vals}")
            names, data = read_raw(raw)
            assert data.shape == (2,2) and names == ["time", "V(x)"]
            if flag == "complex":
                assert data[0,1] == 2-3j
        log = Path(directory)/"check.log"
        log.write_text("t_high: v(en)=2.475 AT 0.013863\nrail_min: MIN(v(out))=3.29 FROM 0 TO 1\n")
        assert read_measures(log, ["t_high", "rail_min"]) == {"t_high":0.013863,"rail_min":3.29}
        try:
            read_measures(log, ["missing"])
        except ValueError:
            pass
        else:
            raise AssertionError("Parser phải báo thiếu .meas")
        log.write_bytes("z_1k: mag(v(x))=(-20dB,0°) at 1000\r\n".encode("cp1252"))
        assert read_measures(log,["z_1k"]) == {"z_1k":0.1}
        log.write_text("Error on line 1: Unknown control card\nrail_min: MIN(v(out))=3.29 FROM 0 TO 1\n")
        try:
            read_measures(log,["rail_min"])
        except ValueError:
            pass
        else:
            raise AssertionError("Phải từ chối log lỗi dù có đủ .meas")
    assert abs(rc(0.01, 1e4, 1e-6, 1e-12) - 3.3*(1-np.exp(-1))) < 1e-9
    assert abs(crossing(np.array([0.,1.,2.]), np.array([-2.,-1.,1.]))-1.5) < 1e-12
    print("SELF_CHECK PASS: real/complex RAW, .meas WHEN/aggregate/missing, RC, crossing")


def run(test):
    now = datetime.now(timezone.utc)
    run_id = now.strftime("%Y%m%dT%H%M%SZ") + f"_{test}_wave1"
    out = MAIN/"runs"/run_id
    out.mkdir(parents=True, exist_ok=False)
    template = BASE/FOLDERS[test]/("smoke.cir" if test=="SMOKE" else test.lower()+".cir")
    model = BASE/"models/ap2112_behavioral.lib"
    source_files = [Path(__file__), template, BASE/"README.md", model,
                    ROOT/"configs/phase1.json", ROOT/"docs/02_output_contract.md",
                    ROOT/"docs/01_phase1_sensor_simulation.md", ROOT/"ong_nghe_dien_tu.md",
                    MAIN/"references/datasheets/AP2112.pdf", MAIN/"references/datasheets/ESP32-S3-WROOM-1.pdf",
                    EXE, EXE.parent/"LTspiceHelp/commandlineswitches.htm"]
    manifest = dict(run_id=run_id, test_id=test, evidence_level="TOOL_CHECK" if test=="SMOKE" else "CIRCUIT_SIM",
                    started_utc=now.isoformat(), command=[sys.executable, *sys.argv], ltspice_commands=[],
                    tool={"ltspice_path":str(EXE), "python":sys.version, "numpy":np.__version__,
                          "scipy":scipy.__version__, "matplotlib":matplotlib.__version__},
                    source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                    inputs=[], input_paths=[str(p) for p in source_files], parameters={"cases":cases(test),
                    "units":{"RVAL":"ohm","CVAL":"F","TRAMP":"s","C_TOL":"ratio","DC_BIAS":"ratio",
                             "VIN_DC":"V","COUT":"F","ESR":"ohm","RDROP":"ohm","IHI":"A",
                             "HAS":"boolean","RD":"ohm","TDLINE":"s","VBAT":"V","RI":"ohm","ILOAD_DC":"A"}},
                    assumptions=["Tham số và tiêu chí cố định trước chạy: README.md, template và tools/run.py được hash.",
                                 "DC bias 0.5/1 là kịch bản khảo sát, không phải tolerance hãng.",
                                 "Mô hình LDO phản hồi tĩnh; không có vòng điều khiển/nhiệt/foldback/PSRR/noise.",
                                 "ESR/ESL/line/driver/Ri pin giả định, không phải phép đo."],
                    limitations=["Không kết luận bench/BLE hay an toàn 500mA liên tục.",
                                 "Brownout: chỉ đánh dấu rail <3.0V; chưa biết ngưỡng firmware.",
                                 "SIM02 ngưỡng logic theo VDD tức thời; thời gian .meas t_low/t_high dùng biên tại 3.3V."],
                    outcome="BLOCKED", outputs=[])
    metrics = []
    checks = []
    resonances = []
    figure, axis = plt.subplots(figsize=(10,5))
    try:
        manifest["inputs"] = [sha(p) for p in source_files]
        shutil.copy2(model, out/model.name)
        shutil.copy2(Path(__file__), out/"run_snapshot.py")
        shutil.copy2(BASE/"README.md", out/"model_notes.md")
        for number, params in enumerate(cases(test), 1):
            case = f"case{number:03d}"
            text = template.read_text(encoding="utf-8")
            text = text.replace("../models/ap2112_behavioral.lib", "ap2112_behavioral.lib")
            if params:
                text = re.sub(r"^\.param .*$", ".param "+" ".join(f"{k}={v:.12g}" for k,v in params.items()), text, count=1, flags=re.M)
            cir = out/f"{case}.cir"
            cir.write_text(text, encoding="ascii")
            command = [str(EXE), "-b", "-ascii", str(cir)]
            manifest["ltspice_commands"].append(command)
            completed = subprocess.run(command, cwd=out, capture_output=True, timeout=60,
                                       creationflags=subprocess.CREATE_NO_WINDOW)
            (out/f"{case}.console.txt").write_bytes(completed.stdout+completed.stderr)
            if completed.returncode:
                raise RuntimeError(f"LTspice exit={completed.returncode}: {case}")
            log, raw = cir.with_suffix(".log"), cir.with_suffix(".raw")
            manifest["tool"]["ltspice_version"] = read_text(log).splitlines()[0]
            expected = re.findall(r"^\.meas\s+\w+\s+(\w+)", text, re.M|re.I)
            values = read_measures(log, expected)
            names, data = read_raw(raw)
            if np.iscomplexobj(data):
                columns = [names[0]] + [n+s for n in names[1:] for s in ("_real", "_imag")]
                csv_data = np.column_stack([data[:,0].real] + [part for j in range(1,len(names)) for part in (data[:,j].real,data[:,j].imag)])
            else:
                columns, csv_data = names, data
            csv_write(out/f"{case}.csv", columns, csv_data)
            t = data[:,0].real
            signal = data[:,1]
            if test != "SIM03":
                signal = data[:,names.index("V(out)" if test in ("SMOKE","SIM01","SIM05") else "V(en)" if test=="SIM02" else "V(rx)")].real

            def metric(name, value, unit, limit="", status="RECORDED", level="CIRCUIT_SIM", source=None):
                metrics.append([name,case,value,unit,limit,status,source or raw.name,level])

            for name, value in values.items():
                unit = "s" if name in ("t63","t_low","t_high","rail_2v8","reset_fall","reset_rise","reset_release") else "ohm" if name.startswith("z_") else "A" if name in ("load_high","aa_current") else "W" if "loss" in name or name=="pin_peak" else "V"
                metric(name,value,unit,level=manifest["evidence_level"],source=log.name)
            if test == "SMOKE":
                delta = abs(values["t63"] - 0.0100005)
                metric("t63_error",delta,"s","<=2e-6", "PASS" if delta<=2e-6 else "FAIL","TOOL_CHECK",log.name)
            if test == "SIM02":
                mask = t < 0.119
                analytic = rc(t[mask],params["RVAL"],params["CVAL"],params["TRAMP"])
                err = float(np.max(np.abs(signal[mask]-analytic)))
                tau = params["RVAL"]*params["CVAL"]
                expected_high = brentq(lambda x: rc(x,params["RVAL"],params["CVAL"],params["TRAMP"])-2.475,1e-12,0.119)
                delta = abs(values["t_high"]-expected_high)
                checks.append([case,tau,expected_high,values["t_high"],delta,2e-6,err,2e-4,"PASS" if delta<=2e-6 and err<=2e-4 else "FAIL"])
                csv_write(out/f"{case}_derived.csv",["time_s","en_expected_v"],zip(t[mask],analytic))
                metric("analytic_max_error",err,"V","<=0.0002", "PASS" if err<=2e-4 else "FAIL")
                vdd = data[mask,names.index("V(vdd)")].real
                for ratio,label in ((0.25,"low"),(0.75,"high")):
                    delay = crossing(t[mask],signal[mask]-ratio*vdd)-values["rail_2v8"]
                    metric(f"startup_{label}_margin",delay,"s",">=50e-6","PASS" if delay>=50e-6 else "FAIL")
                width = values["reset_rise"]-values["reset_fall"]
                metric("reset_low_width",width,"s",">=50e-6","PASS" if width>=50e-6 else "FAIL",source=log.name)
            if test == "SIM01":
                status = "PASS" if 3.135<=values["rail_min"] and values["rail_max"]<=3.465 else "FAIL"
                metric("rail_5pct",values["rail_min"],"V","3.135<=rail_min; rail_max<=3.465",status,source=log.name)
                mask = (t>0.0028)&(t<0.0029)
                static_error = abs(float(np.mean(signal[mask]))-(3.3-0.0066*params["IHI"]))
                metric("static_equation_error",static_error,"V","<=1e-5","PASS" if static_error<=1e-5 else "FAIL")
                high = (t>=0.002001) & (t<0.0029)
                target = float(np.mean(signal[(t>0.0028)&(t<0.0029)]))
                bad = np.flatnonzero(high & (abs(signal-target)>0.01*3.3))
                settle = max(0.,float(t[bad[-1]+1]-0.002001)) if len(bad) else 0.
                metric("settling_1pct_after_load_edge",settle,"s","static-model-only")
            if test == "SIM03":
                metric("z_peak_frequency",float(t[np.argmax(abs(signal))]),"Hz")
                jw = 2j*np.pi*t
                admittance = 1/(0.1+jw*100e-9)
                for cap, esr, esl in ((100e-9,0.02,0.5e-9),(4.7e-6,0.03,1e-9),(10e-6,0.03,1e-9),(22e-6,0.04,2e-9)):
                    admittance += 1/(esr+jw*esl+1/(jw*(cap*params["HAS"]+1e-30)))
                error = float(np.max(abs(signal-1/admittance)/abs(1/admittance)))
                metric("impedance_analytic_relative_error",error,"ratio","<=1e-6","PASS" if error<=1e-6 else "FAIL")
                peaks = np.flatnonzero((abs(signal)[1:-1]>abs(signal)[:-2]) & (abs(signal)[1:-1]>abs(signal)[2:]))+1
                resonances.extend([case,float(t[k]),float(abs(signal[k])),raw.name,"CIRCUIT_SIM"] for k in peaks)
                axis.loglog(t,abs(signal),label=f"caps={params['HAS']}")
            else:
                axis.plot(t* (1e9 if test=="SIM04" else 1e3),signal,alpha=0.65,label=case)
            if test == "SIM04":
                metric("overshoot",max(0.,values["rx_max"]-3.3),"V")
                metric("undershoot",max(0.,-values["rx_min"]),"V")
                edge = (t>=12e-9+params["TDLINE"]) & (t<450e-9)
                bad = np.flatnonzero(edge & (abs(signal-3.3)>0.05*3.3))
                settle = max(0.,float(t[bad[-1]+1]-(12e-9+params["TDLINE"]))) if len(bad) else 0.
                metric("ringing_settling_5pct",settle,"s","first-rising-edge")
            if test == "SIM05":
                for name in ("aa_rail","usb_rail","switch_min"):
                    metric(name+"_in_spec",values[name],"V","3.0..3.6","PASS" if 3.0<=values[name]<=3.6 else "FAIL",source=log.name)
            print(f"{test} {case}/{len(cases(test))}: raw/log/.meas OK",flush=True)
        if checks:
            csv_write(out/"checkpoints.csv",["case","tau_s","expected_high_s","actual_high_s","delta_s","tolerance_s","max_voltage_error_v","voltage_tolerance_v","status"],checks)
        if test=="SIM03":
            csv_write(out/"resonances.csv",["case","frequency_hz","impedance_ohm","source_file","evidence_level"],resonances)
        axis.set(xlabel="Frequency (Hz)" if test=="SIM03" else "Time (ns)" if test=="SIM04" else "Time (ms)",
                 ylabel="|Z| (ohm)" if test=="SIM03" else "Voltage (V)",title=f"{test} / {manifest['evidence_level']} / assumed model")
        axis.grid(True,which="both",alpha=0.3)
        if len(cases(test))<=6:
            axis.legend()
        figure.tight_layout()
        figure.savefig(out/"response.png",dpi=300)
        figure.savefig(out/"response.pdf")
        manifest["outcome"] = "COMPLETED_WITH_FAILURES" if any(row[5]=="FAIL" for row in metrics) or any(row[-1]=="FAIL" for row in checks) else "COMPLETED"
    except Exception as error:
        manifest["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        plt.close(figure)
        csv_write(out/"metrics.csv",["metric","case","value","unit","limit","status","source_file","evidence_level"],metrics)
        (out/"cases.json").write_text(json.dumps(cases(test),indent=2),encoding="utf-8")
        manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
        manifest["outputs"] = [sha(p) for p in sorted(out.iterdir()) if p.is_file()]
        (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"RUN {out}: {manifest['outcome']}",flush=True)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test",choices=[*FOLDERS,"all","self-check"])
    args = parser.parse_args()
    if args.test=="self-check":
        self_check()
    else:
        for item in (["SMOKE","SIM02","SIM01","SIM03","SIM04","SIM05"] if args.test=="all" else [args.test]):
            run(item)
