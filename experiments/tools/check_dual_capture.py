"""Đối chứng I2S5 với fixture encoder C và các ca lỗi tổng hợp."""

import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib

from dual_capture import Decoder


def amend(frame, *writes, end=False):
    data = bytearray(frame)
    for offset, value in writes:
        struct.pack_into("<I", data, offset, value)
    if end:
        data = data[:128]
    struct.pack_into("<I", data, 124, zlib.crc32(data[:124] + data[128:]))
    return data


def main(run):
    wire = (run / "encoder-fixture.wire").read_bytes()
    length = 1152
    frames = [wire[i:i + length] for i in range(0, 4 * length, length)]
    ends = [wire[i:i + 128] for i in range(4 * length, len(wire), 128)]
    assert len(ends) == 2
    digital_id = None
    for chunk_size in (1, 3, 127, 128, 509, 4096):
        decoder = Decoder()
        decoded = [record for i in range(0, len(wire), chunk_size)
                   for record in decoder.feed(wire[i:i + chunk_size])]
        assert len(decoded) == 6 and not any(decoder.finish().values()), chunk_size
        assert [h["wire_byte_offset"] for h, _ in decoded] == [0, 1152, 2304, 3456, 4608, 4736]
        if digital_id is None:
            digital_id = decoded[0][0]["sensor_id"]
            assert digital_id in (1, 3), digital_id
        assert [h["sensor_id"] for h, _ in decoded] == [digital_id, 2, digital_id, 2, digital_id, 2]

    corrupt = bytearray(frames[0])
    corrupt[-1] ^= 1
    malformed = amend(frames[0], (64, 255))
    drop_end = amend(ends[0], (116, 1))
    dma_end = amend(frames[2], (64, 0), (68, 6), (100, 1), (104, 1), (108, 1), (112, 1), end=True)
    cases = {
        "valid": (wire, "PASS"),
        "digital_only": (frames[0] + frames[2] + ends[0], "PASS"),
        "analog_only": (frames[1] + frames[3] + ends[1], "PASS"),
        "corrupt_crc": (corrupt + wire[len(corrupt):], "FAIL"),
        "bad_header": (malformed + wire[len(malformed):], "FAIL"),
        "resync_noise": (b"ROM boot log\r\n" + wire, "FAIL"),
        "truncated": (wire[:-5], "FAIL"),
        "missing_end": (wire[:-128], "FAIL"),
        "usb_drop": (frames[0] + frames[1] + frames[3] + drop_end + ends[1], "FAIL"),
        "dma_fault": (frames[0] + frames[1] + frames[3] + dma_end + ends[1], "FAIL"),
        "duplicate": (frames[0] + wire, "FAIL"),
        "mixed_epoch": (wire + amend(ends[0], (8, 46)), "FAIL"),
        "cross_stream_start": (frames[0] + amend(frames[1], (40, 101)) + frames[2]
                               + amend(frames[3], (40, 101)) + ends[0]
                               + amend(ends[1], (40, 101)), "FAIL"),
    }
    results = {"evidence_level": "SYNTHETIC_TEST", "fragment_sizes": [1, 3, 127, 128, 509, 4096]}
    for name, (data, expected) in cases.items():
        input_path = run / f"{name}.wire"
        input_path.write_bytes(data)
        target = run / f"test_{name}"
        mode = name.split("_")[0] if name.endswith("_only") else "dual"
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("dual_capture.py")),
                                 "--wire-file", str(input_path), "--run", str(target), "--mode", mode],
                                capture_output=True, encoding="utf-8")
        report = json.loads((target / "results.json").read_text(encoding="utf-8"))
        assert (report["status"], result.returncode) == (expected, int(expected != "PASS")), (name, result)
        assert (target / "capture.wire").read_bytes() == data
        results[name] = {"expected": expected, "actual": report["status"], "streams": report["streams"],
                         "wire_errors": report["wire_errors"]}
    digital_name = "ICS-43434" if digital_id == 3 else "INMP441"
    for stream, sensor in enumerate((digital_name, "ICS-40730")):
        raw = (run / "test_valid" / f"0000002d_{sensor}.bin").read_bytes()
        prefix = struct.pack("<3I", 0x800000a5, 0x7fffff5a, 0x12000000 | stream)
        assert raw == prefix + bytes(1012) + prefix[:8] + struct.pack("<I", 0x12000100 | stream) + bytes(1012)
        info = results["valid"]["streams"][stream]
        assert (info["raw_samples"], info["frames_received"], info["settling_frames_received"]) == (512, 2, 1)
        assert info["last"]["calibration_id"] == 101 + stream and info["last"]["vbat_mv"] == 4550
    assert results["usb_drop"]["streams"][0]["sequence_gaps"] == 1
    assert results["usb_drop"]["streams"][0]["gaps_match_usb_drops"]
    assert results["dma_fault"]["streams"][0]["last"]["flags"] == 6
    assert results["dma_fault"]["streams"][0]["last"]["dma_overflows"] == 1
    assert results["corrupt_crc"]["wire_errors"]["crc_errors"] == 1
    assert results["bad_header"]["wire_errors"]["header_errors"] == 1
    assert results["truncated"]["wire_errors"]["trailing_bytes"] == 123
    (run / "dual-host-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} ca I2S5 va {len(results['fragment_sizes'])} co doan doc")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
