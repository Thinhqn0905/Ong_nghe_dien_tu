"""Chạy checkpoint Python/MATLAB vào run mới và đối chiếu."""

import csv
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from model import hpf_db

REPO = Path(__file__).resolve().parents[3]
MAIN = Path("E:/PROJECTS/ong_nghe_dien_tu")
MATLAB = Path("E:/Programer/bin/matlab.exe")
FS = [20,30,40,60,100,500,1000,2000]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    start = datetime.now(timezone.utc)
    run = MAIN / "runs" / f"{start:%Y%m%dT%H%M%SZ}_ANA_DSP02_matlab"
    run.mkdir(parents=True, exist_ok=False)
    script = REPO / "simulation/matlab/ana_dsp/ana_dsp_check.m"
    src = script.parent.as_posix(); out = run.as_posix()
    cmd = [str(MATLAB), "-batch", f"addpath('{src}'); ana_dsp_check('{out}');"]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (run/"matlab.log").write_text(result.stdout+result.stderr, encoding="utf-8")
    if result.returncode: raise RuntimeError(f"MATLAB exit {result.returncode}; {run/'matlab.log'}")
    with (run/"checkpoints_matlab.csv").open(newline="") as f: rows = list(csv.DictReader(f))
    if len(rows) != 24: raise AssertionError("Sai số checkpoint")
    comparison = []
    for row in rows:
        f, fc = float(row["frequency_hz"]), float(row["cutoff_hz"])
        expected = float(hpf_db(f, fc)); actual = float(row["gain_db"])
        comparison.append((f,fc,expected,actual,actual-expected))
    with (run/"comparison.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["frequency_hz","cutoff_hz","python_db","matlab_db","delta_db"]); w.writerows(comparison)
    maximum = max(abs(r[-1]) for r in comparison)
    if maximum > 1e-10: raise AssertionError("Python/MATLAB không khớp")
    inputs = [script, REPO/"simulation/python/ana_dsp/model.py", Path(__file__)]
    outputs = [{"path":p.name,"sha256":digest(p)} for p in sorted(run.iterdir()) if p.name != "manifest.json"]
    manifest={"run_id":run.name,"test_id":"ANA_DSP02","started_utc":start.isoformat(),"evidence_level":"MODEL_SIM","command":"py -3.10 simulation/python/ana_dsp/check_matlab.py","tool_versions":{"python":platform.python_version(),"matlab":(run/"matlab_version.txt").read_text().strip()},"inputs":[{"path":str(p),"sha256":digest(p)} for p in inputs],"parameters":{"fc_hz":[20,40,60],"frequency_hz":FS,"formula":"-10 log10(1+(fc/f)^2)"},"outputs":outputs,"outcome":{"status":"PASS","max_delta_db":maximum,"fc60_at20_db":float(hpf_db(20,60)),"fc20_at20_db":float(hpf_db(20,20))},"limitations":["Cross-tool chỉ kiểm cùng biểu thức toán, không xác nhận đáp tuyến mic thật."]}
    (run/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(run, "max delta", maximum)


if __name__ == "__main__": main()
