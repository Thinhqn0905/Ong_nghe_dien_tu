"""Run mới, CSV, hash và manifest cho DSP04/05."""

import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy
import scipy

REPO = Path(__file__).resolve().parents[3]
MAIN_REPO = Path("E:/PROJECTS/ong_nghe_dien_tu")
CONFIG = REPO / "configs/phase1.json"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def csv_write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def create_run(test_id, case):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = MAIN_REPO / "runs"
    base.mkdir(parents=True, exist_ok=True)
    run = base / f"{stamp}_{test_id}_{case}"
    suffix = 2
    while run.exists():
        run = base / f"{stamp}_{test_id}_{case}{suffix}"
        suffix += 1
    run.mkdir()
    return run


def write_manifest(run, test_id, inputs, parameters, assumptions, limitations,
                   outcome, command, extra=None):
    outputs = [p for p in sorted(run.iterdir()) if p.is_file() and p.name != "manifest.json"]
    manifest = {
        "run_id": run.name,
        "test_id": test_id,
        "evidence_level": "MODEL_SIM",
        "started_utc": datetime.strptime(run.name[:16], "%Y%m%dT%H%M%SZ").replace(
            tzinfo=timezone.utc).isoformat(),
        "command": command,
        "tool": {
            "python": platform.python_version(), "numpy": numpy.__version__,
            "scipy": scipy.__version__, "matplotlib": matplotlib.__version__,
        },
        "baseline": {"path": str(CONFIG), "sha256": sha256(CONFIG)},
        "source": {"path": str(Path(__file__).resolve()), "sha256": sha256(__file__)},
        "inputs": [{"path": str(Path(p).resolve()), "sha256": sha256(p)} for p in inputs],
        "parameters": parameters,
        "assumptions": assumptions,
        "outputs": [{"path": p.name, "sha256": sha256(p)} for p in outputs],
        "outcome": outcome,
        "limitations": limitations,
    }
    if extra:
        manifest.update(extra)
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def source_inputs(entry):
    return [CONFIG, entry, Path(__file__), REPO / "dsp/stetho_dsp/filters.py",
            REPO / "dsp/stetho_dsp/spectra.py"]


def command_line():
    return " ".join([sys.executable, *sys.argv])
