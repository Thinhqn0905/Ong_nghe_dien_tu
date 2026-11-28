"""Verify the Phase 1 workspace and local reference inventory."""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "README.md", "AGENTS.md", "CLAUDE.md", "STATUS.md", "SESSION_STATE.md",
    "ong_nghe_dien_tu.md", "Instruction/Session_Checklist.md",
    "Instruction/Evidence_Integrity.md", "Instruction/Research_Roadmap.md",
    "Instruction/NeedtoDo.md", "flow/README.md", "requirements/TRACEABILITY.md",
    "docs/01_phase1_sensor_simulation.md", "docs/02_output_contract.md",
    "decisions/DECISIONS.md", "references/README.md",
)
REQUIRED_PATHS = (
    "simulation/python", "simulation/matlab", "simulation/ltspice",
    "mechanical", "hardware/schematic", "hardware/pcb_v1", "firmware",
    "dsp", "app", "experiments/raw", "experiments/processed",
    "experiments/reports", "reports/evidence", "runs",
)


def read_json(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def check_baseline(config):
    acquisition = config["acquisition"]
    expected_clock = (
        acquisition["sample_rate_hz"]
        * acquisition["slot_bits"]
        * acquisition["slots_per_frame"]
    )
    if acquisition["bclk_hz"] != expected_clock:
        raise ValueError("BCLK disagrees with Fs and frame width")
    dsp = config["dsp"]
    nyquist = acquisition["sample_rate_hz"] / 2
    for band in (dsp["heart_band_hz"], dsp["lung_band_hz"]):
        if not 0 < band[0] < band[1] < nyquist:
            raise ValueError(f"Invalid DSP band: {band}")
    response_markers = dsp["checkpoint_hz"]
    if response_markers != sorted(set(response_markers)):
        raise ValueError("Expected sorted, unique frequency checkpoints")
    if not all(dsp["sweep_min_hz"] <= f <= dsp["sweep_max_hz"] for f in response_markers):
        raise ValueError("A checkpoint is outside the model sweep")
    if not all(math.isfinite(fc) and fc > 0 for fc in dsp["model_cutoffs_hz"]):
        raise ValueError("Nonpositive or invalid cutoff")
    print(f"OK baseline: Fs={acquisition['sample_rate_hz']} Hz, BCLK={expected_clock} Hz")


def check_references(records, upstream):
    for asset in records["files"]:
        if asset["status"] != "DOWNLOADED":
            print(f"OPEN reference {asset['id']}: {asset['status']}")
            continue
        path = ROOT / "references" / asset["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
            raise ValueError(f"Hash mismatch: {path}")
        print(f"OK reference {asset['id']}: {asset['path']}")

    clone = ROOT / "references/upstream/omes"
    if not clone.is_dir():
        print("OPEN OMES clone: see references/README.md")
        return
    result = subprocess.run(
        ["git", "-C", str(clone), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    )
    if result.stdout.strip() != upstream["commit"]:
        raise ValueError("OMES checkout differs from the pinned commit")
    print(f"OK OMES: {upstream['commit']}")


def main():
    for name in REQUIRED_FILES:
        if not (ROOT / name).is_file():
            raise ValueError(f"Missing project file: {name}")
    for name in REQUIRED_PATHS:
        if not (ROOT / name).is_dir():
            raise ValueError(f"Missing workspace directory: {name}")
    config = read_json("configs/phase1.json")
    check_baseline(config)
    check_references(read_json("references/downloads.json"), config["upstream"])

    for package in ("numpy", "scipy", "matplotlib"):
        try:
            print(f"FOUND {package} {version(package)}")
        except PackageNotFoundError:
            print(f"OPEN Python package: {package}")
    # LTspice is not on PATH; registry points to a stale D:/AnalogDesign path
    ltspice = os.environ.get("LTSPICE_EXE", "D:/Subject_ProjectClass/AnalogDesign/LTspice.exe")
    for name, fallback in (("matlab", None), ("LTspice", ltspice)):
        found = shutil.which(name) or (fallback if fallback and os.path.isfile(fallback) else None)
        print(f"PATH {name}: {found or 'unresolved'}")
    print("TOOL_CHECK: workspace structure and downloaded reference hashes verified")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Workspace check failed: {error}")
