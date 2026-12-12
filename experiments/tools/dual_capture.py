"""Thu CDC-ACM hoặc đọc lại I2S5. Lưu wire, DMA gốc và chỉ mục từng frame."""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import sys
import time
import zlib


MAGIC = b"I2S5"
HEADER = struct.Struct("<4sHHIIIIQQqqqIIBBBBiI8s9I")
BLOCK = 256
SETTLING, END, FAILED = 1, 2, 4
SENSORS = {
    1: ("INMP441", b"INMP441\0"),
    2: ("ICS-40730", b"PCM1808\0"),
    3: ("ICS-43434", b"ICS43434"),
}
MODES = {
    "dual": (b"S", ((1, 3), (2,))),
    "digital": (b"D", ((1, 3),)),
    "analog": (b"A", ((2,),)),
}
FIELDS = (
    "magic version header_bytes epoch fs_hz bclk_hz mclk_hz sequence first_stream_sample "
    "master_enable_before_us master_enable_after_us read_done_us sample_count flags sensor_id "
    "format slot representation gain_mdb calibration_id adc_mpn settling_samples clipping_code_hits "
    "dma_overflows dma_timeouts dropped_packets short_reads usb_dropped_packets vbat_mv crc32"
).split()
COUNTERS = ("dma_overflows", "dma_timeouts", "dropped_packets", "short_reads", "usb_dropped_packets")
CONSTANTS = (
    "fs_hz", "bclk_hz", "mclk_hz", "master_enable_before_us", "master_enable_after_us",
    "sensor_id", "format", "slot", "representation", "gain_mdb", "calibration_id", "adc_mpn",
)


def valid_header(h):
    end = bool(h["flags"] & END)
    sensor = SENSORS.get(h["sensor_id"])
    return (
        h["version"] == 5 and h["header_bytes"] == HEADER.size
        and h["flags"] in (0, SETTLING, END, END | FAILED)
        and h["sample_count"] == (0 if end else BLOCK)
        and sensor is not None and h["adc_mpn"] == sensor[1]
        and (h["format"], h["slot"], h["representation"]) == (1, 0, 1)
        and (h["fs_hz"], h["bclk_hz"], h["mclk_hz"]) == (16000, 1024000, 4096000)
        and h["first_stream_sample"] == h["sequence"] * BLOCK
        and 0 <= h["master_enable_before_us"] <= h["master_enable_after_us"]
        and (h["read_done_us"] >= h["master_enable_before_us"] or (end and h["sequence"] == 0))
    )


class Decoder:
    def __init__(self):
        self.buffer = bytearray()
        self.offset = 0
        self.errors = dict(header_errors=0, crc_errors=0, discarded_bytes=0, trailing_bytes=0)

    def feed(self, chunk):
        self.buffer.extend(chunk)
        cursor = 0
        while True:
            match = self.buffer.find(MAGIC, cursor)
            if match < 0:
                match = max(cursor, len(self.buffer) - len(MAGIC) + 1)
                self.errors["discarded_bytes"] += match - cursor
                cursor = match
                break
            self.errors["discarded_bytes"] += match - cursor
            cursor = match
            if len(self.buffer) - cursor < HEADER.size:
                break
            h = dict(zip(FIELDS, HEADER.unpack_from(self.buffer, cursor)))
            if not valid_header(h):
                self.errors["header_errors"] += 1
                self.errors["discarded_bytes"] += 1
                cursor += 1
                continue
            payload_start = cursor + HEADER.size
            end = payload_start + 4 * h["sample_count"]
            if end > len(self.buffer):
                break
            payload = bytes(self.buffer[payload_start:end])
            crc = zlib.crc32(self.buffer[cursor:payload_start - 4])
            if zlib.crc32(payload, crc) != h["crc32"]:
                self.errors["crc_errors"] += 1
                self.errors["discarded_bytes"] += 1
                cursor += 1
                continue
            h["wire_byte_offset"] = self.offset + cursor
            h["magic"] = MAGIC.decode()
            h["adc_mpn"] = h["adc_mpn"].rstrip(b"\0").decode()
            h["vbat_mv"] = None if h["vbat_mv"] == 0xffffffff else h["vbat_mv"]
            yield h, payload
            cursor = end
        del self.buffer[:cursor]
        self.offset += cursor

    def finish(self):
        self.errors["trailing_bytes"] = len(self.buffer)
        return self.errors


class Capture:
    def __init__(self, directory, resources):
        self.directory = directory
        self.resources = resources
        self.decoder = Decoder()
        self.wire = resources.enter_context((directory / "capture.wire").open("xb"))
        self.streams = {}

    def feed(self, chunk):
        self.wire.write(chunk)
        for h, payload in self.decoder.feed(chunk):
            key = h["epoch"], h["sensor_id"]
            if key not in self.streams:
                self.streams[key] = Stream(self.directory, self.resources, *key)
            self.streams[key].append(h, payload)

    def complete(self, sensor_groups):
        return any(
            all(
                any((epoch, s) in self.streams and self.streams[epoch, s].ended for s in group)
                for group in sensor_groups
            )
            for epoch, _ in self.streams
        )

    def summary(self, sensor_groups):
        epochs = {epoch for epoch, _ in self.streams}
        starts = {(s.first["master_enable_before_us"], s.first["master_enable_after_us"])
                  for s in self.streams.values()}
        results = [s.summary() for s in self.streams.values()]
        errors = self.decoder.finish()
        found = {sensor for _, sensor in self.streams}
        allowed = {s for group in sensor_groups for s in group}
        sensors_ok = (
            len(found) == len(sensor_groups)
            and found.issubset(allowed)
            and all(len(found.intersection(group)) == 1 for group in sensor_groups)
        )
        ok = (len(epochs) == len(starts) == 1
              and sensors_ok
              and not any(errors.values()) and all(s["status"] == "PASS" for s in results))
        return {"status": "PASS" if ok else "FAIL", "wire_errors": errors, "streams": results}


class Stream:
    def __init__(self, directory, resources, epoch, sensor):
        stem = directory / f"{epoch:08x}_{SENSORS[sensor][0]}"
        self.raw = resources.enter_context(stem.with_suffix(".bin").open("xb"))
        self.index = resources.enter_context(stem.with_suffix(".jsonl").open("x", encoding="utf-8"))
        self.first = self.last = None
        self.frames = self.settling_frames = self.raw_samples = self.next_sequence = self.gaps = 0
        self.ended = self.invalid_order = self.changed = False

    def append(self, h, payload):
        seq = h["sequence"]
        self.invalid_order |= self.ended or seq < self.next_sequence
        self.gaps += max(0, seq - self.next_sequence)
        if self.first is None:
            self.first = h
        self.changed |= any(h[k] != self.first[k] for k in CONSTANTS)
        if self.last is not None:
            monotonic = (*COUNTERS, "settling_samples", "clipping_code_hits", "read_done_us")
            self.changed |= any(h[k] < self.last[k] for k in monotonic)
        end = bool(h["flags"] & END)
        self.ended |= end
        self.next_sequence = max(self.next_sequence, seq + (not end))
        self.frames += not end
        self.settling_frames += bool(h["flags"] & SETTLING)
        h["raw_byte_offset"] = self.raw_samples * 4 if payload else None
        self.raw.write(payload)
        self.raw_samples += h["sample_count"]
        self.index.write(json.dumps(h) + "\n")
        self.last = h

    def summary(self):
        reconciled = self.ended and self.gaps == self.last["usb_dropped_packets"]
        ok = (self.frames > self.settling_frames and reconciled
              and not (self.last["flags"] & FAILED or self.changed or self.invalid_order)
              and not any(self.last[k] for k in COUNTERS))
        return {
            "status": "PASS" if ok else "FAIL", "sensor": SENSORS[self.first["sensor_id"]][0],
            "epoch": self.first["epoch"], "frames_received": self.frames,
            "settling_frames_received": self.settling_frames, "raw_samples": self.raw_samples,
            "sequence_gaps": self.gaps, "end_received": self.ended, "gaps_match_usb_drops": reconciled,
            "metadata_changed": self.changed, "invalid_order": self.invalid_order, "last": self.last,
        }


def receive(port, command, seconds, capture, sensors):
    import serial

    with serial.Serial(port, timeout=0.1, write_timeout=1) as device:
        device.write(command)
        try:
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline and not capture.complete(sensors):
                capture.feed(device.read(device.in_waiting or 1))
        finally:
            if not capture.complete(sensors):
                device.write(b"Q")
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline and not capture.complete(sensors):
                    capture.feed(device.read(device.in_waiting or 1))


def sha256(path):
    with path.open("rb") as file:
        digest = hashlib.sha256()
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--port", help="Cổng CDC-ACM, ví dụ COM7")
    source.add_argument("--wire-file", type=Path, help="Đọc lại wire và giữ nguyên byte")
    parser.add_argument("--run", type=Path, required=True, help="Thư mục run mới, chưa tồn tại")
    parser.add_argument("--setup", type=Path, help="JSON fixture, PCB, firmware_commit, lô mic")
    parser.add_argument("--mode", choices=MODES, default="dual")
    parser.add_argument("--seconds", type=float, default=35, help="Thời gian thu gồm startup")
    args = parser.parse_args()
    if args.port and (not args.setup or not 0 < args.seconds < 1800):
        parser.error("Thu live cần --setup và 0 < --seconds < 1800.")
    setup = json.loads(args.setup.read_text(encoding="utf-8")) if args.setup else {}
    if args.port and (not isinstance(setup, dict) or not setup.get("firmware_commit")):
        parser.error("Setup live cần firmware_commit.")
    command, sensors = MODES[args.mode]
    started = datetime.now(timezone.utc).isoformat()
    args.run.mkdir()
    io_error = None
    with ExitStack() as resources:
        capture = Capture(args.run, resources)
        try:
            if args.port:
                receive(args.port, command, args.seconds, capture, sensors)
            else:
                with args.wire_file.open("rb") as source:
                    for chunk in iter(lambda: source.read(4096), b""):
                        capture.feed(chunk)
        except (OSError, ImportError, KeyboardInterrupt) as exc:
            io_error = str(exc) or type(exc).__name__
        summary = capture.summary(sensors)
    if io_error is not None:
        summary.update(status="FAIL", io_error=io_error)
    report = args.run / "results.json"
    report.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "run_id": args.run.name, "test_id": "V3-DUAL", "started_utc": started,
        "command": [sys.executable, *sys.argv], "tool": sys.version, "source_sha256": sha256(Path(__file__)),
        "evidence_level": "TOOL_CHECK",
        "parameters": {"mode": args.mode, "wall_capture_seconds": args.seconds if args.port else None,
                       "port": args.port, "fps_nominal": 16000},
        "setup": setup, "inputs": {str(p): sha256(p) for p in (args.wire_file, args.setup) if p},
        "outputs": {p.name: sha256(p) for p in args.run.iterdir()},
        "outcome": summary["status"], "limitations": "Chỉ kiểm toàn vẹn transport. Fs và packing chờ trace.",
    }
    (args.run / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                            encoding="utf-8")
    print(summary["status"], report)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
