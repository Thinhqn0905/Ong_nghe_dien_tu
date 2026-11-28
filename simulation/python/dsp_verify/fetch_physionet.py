"""Tải PCG Challenge 2016 và đối chiếu SHA256 do PhysioNet công bố."""

import hashlib
import json
import urllib.request
from pathlib import Path

BASE = "https://physionet.org/files/challenge-2016/1.0.0/training-a/"
DEST = Path("E:/PROJECTS/ong_nghe_dien_tu/references/samples/physionet_2016")
NAMES = [f"a{i:04d}.wav" for i in range(1, 6)]


def main():
    checksums = urllib.request.urlopen(BASE + "SHA256SUMS", timeout=30).read()
    official = {parts[1].decode(): parts[0].decode() for line in checksums.splitlines()
                if len(parts := line.split()) == 2}
    DEST.mkdir(parents=True, exist_ok=True)
    records = []
    for name in NAMES:
        expected = official[name]
        path = DEST / name
        if not path.exists():
            payload = urllib.request.urlopen(BASE + name, timeout=60).read()
            actual = hashlib.sha256(payload).hexdigest()
            if actual != expected:
                raise ValueError(f"SHA256 không khớp: {name}")
            path.write_bytes(payload)
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA256 không khớp: {name}")
        records.append({"file": str(path), "url": BASE + name, "sha256": actual,
                        "official_sha256": expected, "status": "PASS"})
    print(json.dumps({"checksum_url": BASE + "SHA256SUMS",
                      "checksum_sha256": hashlib.sha256(checksums).hexdigest(),
                      "records": records}, indent=2))


if __name__ == "__main__":
    main()
