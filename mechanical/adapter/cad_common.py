"""Tiện ích chung cho builder CAD (tách từ adapter_v2_build.py, nay chỉ còn ở tag v2-handoff)."""
import hashlib
import json


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def record(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
