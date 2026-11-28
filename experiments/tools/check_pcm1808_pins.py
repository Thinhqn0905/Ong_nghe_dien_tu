"""Đối chiếu pin PCM1808 trong preset và sdkconfig sau build với bảng J_CART."""

import argparse
import json
import re
from pathlib import Path


PIN_KEYS = {
    "BCLK": "CONFIG_CAPTURE_BCLK_GPIO",
    "WS": "CONFIG_CAPTURE_WS_GPIO",
    "DIN": "CONFIG_CAPTURE_SD_GPIO",
    "MCLK": "CONFIG_CAPTURE_PCM1808_MCLK_GPIO",
}
BACKEND = "CONFIG_CAPTURE_BACKEND_ICS40730"


def read_icd(path):
    pins = {}
    lines = iter(path.read_text(encoding="utf-8").splitlines())
    if not any(line.startswith("## J_CART") for line in lines):
        raise ValueError(f"{path}: thiếu mục J_CART")

    for row in lines:
        if row.startswith("## "):
            break
        match = re.match(r"^\|\s*(\d+)\s*\|\s*(\w+)\s*/\s*GPIO(\d+)\b", row)
        if match and match[2] in PIN_KEYS:
            circuit, signal, gpio = match.groups()
            if signal in pins:
                raise ValueError(f"{path}: lặp tín hiệu {signal} trong J_CART")
            pins[signal] = {"circuit": int(circuit), "gpio": int(gpio)}

    missing = PIN_KEYS.keys() - pins.keys()
    if missing:
        raise ValueError(f"{path}: thiếu GPIO cho {', '.join(sorted(missing))} trong J_CART")
    for key in ("circuit", "gpio"):
        if len({pin[key] for pin in pins.values()}) != len(pins):
            raise ValueError(f"{path}: trùng {key} trong J_CART")
    return pins


def check_config(path, pins):
    expected = {BACKEND: "y"}
    expected.update({key: str(pins[signal]["gpio"]) for signal, key in PIN_KEYS.items()})
    actual = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, _, value = line.strip().partition("=")
        if key in expected:
            if key in actual:
                raise ValueError(f"{path}: lặp {key}")
            actual[key] = value
    for key, value in expected.items():
        if actual.get(key) != value:
            raise ValueError(f"{path}: {key}={actual.get(key, 'thiếu')}, cần {value}")
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icd", type=Path)
    parser.add_argument("preset", type=Path)
    parser.add_argument("sdkconfig", type=Path)
    args = parser.parse_args()
    try:
        pins = read_icd(args.icd)
        preset = check_config(args.preset, pins)
        sdkconfig = check_config(args.sdkconfig, pins)
    except (OSError, ValueError) as error:
        parser.exit(1, f"FAIL: {error}\n")
    print(json.dumps({"status": "PASS", "j_cart": pins, "preset": preset,
                      "sdkconfig": sdkconfig}, indent=2))


if __name__ == "__main__":
    main()
