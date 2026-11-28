"""Thu và phân tích dữ liệu I²S cho T02–T06."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import wave

import numpy as np
import scipy
from scipy.signal import periodogram
import serial

from bench_wire import COUNTER_NAMES, FS, LEGACY_METADATA, PACKET_SAMPLES, STREAM_BAUD, U32_MASK, receive

MAIN_REPO = Path("E:/PROJECTS/ong_nghe_dien_tu")
WORKTREE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORKTREE))
from dsp.stetho_dsp.pipeline import pcm16 as dsp_pcm16

BASELINE = WORKTREE / "configs/phase1.json"
DEFAULT_SAMPLES = 30 * FS
V2_BENCH_IDS = ("A-B01", "A-B02", "A-B03", "G2", "G3")
FULL_SCALE = 1 << 23
METADATA_FIELDS = (
    "sensor_id", "mic_lot", "pcb_rev", "firmware_commit", "gain", "mode",
    "adapter_id", "tube_length_mm", "source_id", "reference_level",
    "environment", "power_source", "fixture_id", "contact_force_n",
    "contact_point", "source_distance_mm",
)
MATCH_FIELDS = tuple(key for key in METADATA_FIELDS if key != "reference_level") + (
    "backend_id", "adc_mpn", "channel", "gain_mdb", "calibration_id", "vbat_bypass",
)
LIMITATIONS = {
    "capture": [
        "Cửa sổ bắt đầu ở frame hợp lệ đầu tiên. Mất dữ liệu trước đó không định lượng được.",
        "Thời gian host kể cả thời gian đồng bộ và buffer UART. Fs thật cần trace WS.",
        "Số tràn DMA tính từ lúc khởi động và không xác định vị trí mẫu đã mất.",
    ],
    "inspect": [
        "Shift lấy từ tài liệu đối chiếu LA với raw, cần người đo xác nhận độc lập.",
        "WAV từ capture có lỗi nối các mẫu nhận được liên tiếp; vị trí mất mẫu nằm trong metadata.",
        "Kiểm tra tone chỉ đánh giá tần số. Đo BCLK/WS/SD và rail thực hiện riêng.",
    ],
    "sweep": [
        "Đáp tuyến tương đối theo biên độ nguồn tham chiếu và điều kiện fixture.",
        "Mốc 20–60 Hz dưới −12 dB báo cảnh báo G2, cần kiểm tra nguồn và đo lại.",
    ],
    "snr": [
        "Giả định noise cộng và có mức ổn định giữa hai lần ghi.",
        "PSD Hann toàn cửa sổ, bỏ DC, tích phân các bin tâm nằm trong dải.",
        "Mốc 10 dB áp dụng riêng cho chỉ số SNR. Tính lặp lại của đặc trưng cần đánh giá riêng.",
    ],
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


class Run:
    def __init__(self, args):
        now = datetime.now(timezone.utc)
        prefix = f"{now:%Y%m%dT%H%M%SZ}_{args.test_id}_{args.case}"
        parent = args.repo_root.resolve() / "runs"
        parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(1, 100):
            self.path = parent / (prefix if attempt == 1 else f"{prefix}_{attempt:02}")
            try:
                self.path.mkdir()
                break
            except FileExistsError:
                continue
        else:
            raise OSError("Không tạo được thư mục run riêng.")
        self.inputs = {}
        self.archived = []
        self.metrics = []
        self.evidence = "TOOL_CHECK" if getattr(args, "wire_file", None) else "BLOCKED"
        self.assumptions = []
        self.parameters = {
            key: str(value) if isinstance(value, Path) else value
            for key, value in vars(args).items()
        }
        self.started = now.isoformat()
        self.args = args

    def input(self, path):
        path = Path(path).resolve()
        if path not in self.inputs:
            self.inputs[path] = sha256(path) if path.is_file() else None
        if self.inputs[path] is None:
            raise ValueError(f"Thiếu input {path}")
        return path

    def json_input(self, path):
        return json.loads(self.input(path).read_text(encoding="utf-8-sig"))

    def metric(self, name, value, unit, limit, status, source, case=None):
        self.metrics.append((name, case or self.args.case, value, unit, limit, status, str(source)))

    def finish(self, outcome, detail):
        with (self.path / "metrics.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("metric", "case", "value", "unit", "limit", "status", "source_file"))
            writer.writerows(self.metrics)
        (self.path / "run.log").write_text(f"{outcome} | {detail}\n", encoding="utf-8")
        write_json(self.path / "manifest.json", {
            "run_id": self.path.name,
            "test_id": self.args.test_id,
            "evidence_level": self.evidence,
            "started_utc": self.started,
            "working_directory": str(Path.cwd()),
            "command": [sys.executable, *sys.argv],
            "tool": {"python": platform.python_version(), "numpy": np.__version__,
                     "scipy": scipy.__version__, "pyserial": serial.VERSION},
            "baseline_sha256": self.inputs.get(BASELINE.resolve()),
            "source": {
                "git_head": subprocess.run(
                    ["git", "-C", str(WORKTREE), "rev-parse", "HEAD"],
                    capture_output=True, text=True, check=False,
                ).stdout.strip() or None,
                "sha256": {name: sha256(Path(__file__).with_name(name))
                     for name in ("bench.py", "bench_wire.py", *getattr(self, "extra_sources", ()))},
            },
            "inputs": [{"path": str(path), "sha256": digest} for path, digest in self.inputs.items()],
            "parameters": self.parameters,
            "assumptions": self.assumptions,
            "outputs": [{"path": str(path), "sha256": sha256(path)}
                        for path in [*sorted(self.path.iterdir()), *self.archived] if path.is_file()],
            "outcome": outcome,
            "detail": detail,
            "limitations": LIMITATIONS[self.args.action],
        })


def baseline(run):
    config = run.json_input(BASELINE)
    expected = {"sample_rate_hz": FS, "slot_bits": 32, "slots_per_frame": 2,
                "active_slot": "left", "payload_bits": 24, "bclk_hz": FS * 64,
                "format": "Philips I2S"}
    if any(config["acquisition"].get(key) != value for key, value in expected.items()):
        raise ValueError("Cấu hình baseline khác giao thức capture.")
    run.parameters.update(fs_hz=FS, packet_samples=PACKET_SAMPLES, adc_full_scale_counts=FULL_SCALE)
    return config


def capture(args, run, _config):
    if args.wire_file and args.test_id in V2_BENCH_IDS:
        run.evidence = "SYNTHETIC_TEST"
    if args.samples <= 0 or args.samples % PACKET_SAMPLES or args.samples // PACKET_SAMPLES >= (1 << 31):
        raise ValueError(f"--samples phải là bội dương của {PACKET_SAMPLES}, dưới 2^31 frame.")
    if args.test_id in ("T02", "T03") and args.samples != DEFAULT_SAMPLES and args.port:
        raise ValueError("Cửa sổ bench T02/T03 yêu cầu 480000 mẫu.")
    if args.timeout_s <= args.samples / FS or not math.isfinite(args.timeout_s):
        raise ValueError("Timeout phải hữu hạn và dài hơn cửa sổ thu.")
    info = run.json_input(args.setup)
    if set(METADATA_FIELDS) - info.keys() or any(info[key] in (None, "") for key in METADATA_FIELDS):
        raise ValueError("Thiếu thông tin setup/fixture bắt buộc.")
    target = args.samples // PACKET_SAMPLES
    run.parameters.update(baud=STREAM_BAUD, serial_format="8N1", expected_frames=target,
                          sample_window_s=args.samples / FS)
    raw_path = run.path / f"{args.stem}.bin"
    wire_path = run.path / f"{args.stem}.wire"
    source = run.input(args.wire_file).open("rb") if args.wire_file else serial.Serial(
        args.port, STREAM_BAUD, timeout=0.2, xonxoff=False, rtscts=False, dsrdtr=False,
    )
    with source, raw_path.open("xb") as raw, wire_path.open("xb") as wire:
        stats = receive(source, wire, raw, target, args.timeout_s, live=bool(args.port))
    metadata = stats["stream_metadata"]
    counters = COUNTER_NAMES if metadata and metadata["wire_version"] >= 2 else COUNTER_NAMES[:1]
    outcomes = []
    for key, expected, unit in (
        ("sample_count", args.samples, "samples"),
        ("received_frames", target, "frames"),
        ("dropped_frames", 0, "frames"),
        ("missing_frames_at_end", 0, "frames"),
        ("crc_errors", 0, "errors"),
        ("invalid_headers", 0, "headers"),
        ("discarded_bytes_after_sync", 0, "bytes"),
        *((key, 0, "events") for key in counters),
    ):
        value = stats[key] if stats["first_sequence"] is not None else None
        status = "BLOCKED" if value is None else ("PASS" if value == expected else "FAIL")
        run.metric(key, value, unit, f"= {expected}", status, raw_path)
        outcomes.append(status)
    wrong_version = args.test_id in V2_BENCH_IDS and metadata and metadata["wire_version"] == 1
    outcome = "BLOCKED" if stats["first_sequence"] is None else (
        "FAIL" if "FAIL" in outcomes or stats["stream_error"] or wrong_version else "PASS"
    )
    if wrong_version:
        stats["stream_error"] = "ID Wave 3 yêu cầu I2S2, I2S3 hoặc I2S4."
    if args.port and stats["first_sequence"] is not None:
        run.evidence = "BENCH_MEASURED"
    if stats["first_sequence"] is None:
        stats["sample_count"] = None
    info.update(stats)
    info.update(metadata or dict.fromkeys(LEGACY_METADATA))
    info.update({
        "run_id": run.path.name, "test_id": args.test_id, "evidence_level": run.evidence,
        "expected_samples": args.samples, "expected_duration_s": args.samples / FS,
        "payload_bits": 24,
        "slot_bits": 32, "raw_file": str(raw_path), "raw_sha256": sha256(raw_path),
        "wire_file": str(wire_path), "wire_sha256": sha256(wire_path),
        "packing_shift": None, "packing_verified": False, "packing_proof": None,
        "lsb_full_scale": 1 / FULL_SCALE, "transport_status": outcome,
        "original_raw_file": None,
    })
    sidecar = run.path / f"{args.stem}.json"
    write_json(sidecar, info)
    if args.port and stats["first_sequence"] is not None:
        archive = args.repo_root.resolve() / "experiments/raw" / run.path.name
        archive.mkdir(parents=True)
        archived_raw = archive / raw_path.name
        with raw_path.open("rb") as source, archived_raw.open("xb") as destination:
            shutil.copyfileobj(source, destination)
        if sha256(archived_raw) != info["raw_sha256"]:
            raise ValueError(f"SHA256 bản lưu capture không khớp tại {archived_raw}.")
        info["original_raw_file"] = str(archived_raw)
        archived_metadata = archive / sidecar.name
        write_json(archived_metadata, {**info, "raw_file": archived_raw.name})
        write_json(sidecar, info)
        run.archived.extend((archived_raw, archived_metadata))
    return outcome, stats["stream_error"] or "Kiểm tra cửa sổ sequence, CRC và bộ đếm DMA."


def read_capture(run, metadata, shift):
    data_path = run.input(metadata)
    info = {**LEGACY_METADATA, **run.json_input(data_path)}
    packing = info["packing_shift"] if shift is None else shift
    if not isinstance(packing, int) or not 0 <= packing <= 8:
        raise ValueError(f"Cần shift 0–8 bit có căn cứ cho {data_path}.")
    if (info["fs_hz"], info["representation"], info["payload_bits"]) != (FS, "dma_i32le", 24):
        raise ValueError(f"Representation không phù hợp tại {data_path}.")
    if info["channel"] != "left" and (info["channel"], info.get("backend_id")) != (
        "right", "ICS40730_ADC_I2S",
    ):
        raise ValueError(f"Representation không phù hợp tại {data_path}.")
    raw = run.input(data_path.parent / info["raw_file"])
    if run.inputs[raw] != info["raw_sha256"]:
        raise ValueError(f"SHA256 raw khác metadata tại {raw}.")
    if raw.stat().st_size == 0 or raw.stat().st_size != 4 * info["sample_count"]:
        raise ValueError(f"Kích thước raw không khớp số mẫu tại {raw}.")
    words = np.fromfile(raw, dtype="<u4")
    return info, raw, words, unpack24(words, packing)


def unpack24(words, packing):
    payload = (words >> packing).astype(np.int32) & 0xFFFFFF
    return (payload ^ FULL_SCALE) - FULL_SCALE


def verify_packing(run, proof_path, shift, info, raw, words):
    proof = run.json_input(proof_path)
    if proof["firmware_commit"] != info["firmware_commit"]:
        raise ValueError("Firmware của đối chiếu packing khác capture.")
    if proof.get("raw_sha256") != run.inputs[raw] or proof.get("capture_run_id") != info["run_id"]:
        raise ValueError("SHA256 raw hoặc run ID của đối chiếu packing khác capture.")
    trace = run.input(proof_path.parent / proof["trace_file"])
    if proof.get("trace_sha256") != run.inputs[trace]:
        raise ValueError("SHA256 trace packing không khớp.")
    first = info["first_sequence"]
    last_frame = (info["last_sequence"] - first) & U32_MASK
    gaps = [((gap["first_missing_sequence"] - first) & U32_MASK, gap["frames"])
            for gap in info["sequence_gaps"]]
    matched = []
    expected = []
    for pair in proof["pairs"]:
        offset = pair["raw_byte_offset"]
        sequence = pair["sequence"]
        if type(offset) is not int or not 0 <= offset < words.nbytes or offset % 4:
            raise ValueError("Offset raw phải theo biên từ 4 byte và nằm trong capture.")
        if type(sequence) is not int or not 0 <= sequence <= U32_MASK:
            raise ValueError("Sequence phải nằm trong miền uint32.")
        frame = (sequence - first) & U32_MASK
        raw_frame = offset // (4 * PACKET_SAMPLES)
        if (frame > last_frame
                or any(start <= frame < start + count for start, count in gaps)
                or raw_frame != frame - sum(count for start, count in gaps if start < frame)):
            raise ValueError("Sequence của cặp packing không khớp offset raw.")
        word = words[offset // 4]
        if int(word) != int(pair["dma_word_hex"], 16):
            raise ValueError(f"Từ DMA tại offset {offset} không khớp proof.")
        la_sample = pair["la_signed24"]
        if type(la_sample) is not int or not -FULL_SCALE <= la_sample < FULL_SCALE:
            raise ValueError("Giá trị LA ngoài miền signed 24 bit.")
        matched.append(word)
        expected.append(la_sample)
    if not expected or not min(expected) < 0 < max(expected):
        raise ValueError("Cần cả mẫu dương và âm trong đối chiếu packing.")
    matched_words = np.asarray(matched, dtype="<u4")
    shifts = [option for option in range(9) if unpack24(matched_words, option).tolist() == expected]
    if shifts != [shift]:
        raise ValueError(f"Đối chiếu LA không xác nhận duy nhất shift {shift}: {shifts}.")


def clipping(samples):
    return int(np.count_nonzero((samples == -FULL_SCALE) | (samples == FULL_SCALE - 1)))


def pcm16(samples):
    """Phép cắt bit cũ để đối chiếu regression scaling."""
    return np.clip(samples >> 8, -32768, 32767).astype("<i2")


def write_wav(path, samples, *, dither_seed=None):
    return write_listening_wav(path, np.asarray(samples, dtype=np.float64) / FULL_SCALE,
                               dither_seed=dither_seed)


def write_listening_wav(path, samples, *, dither_seed=None):
    metadata = {"file": path.name, "encoding": "mono_pcm_s16le", "purpose": "listening",
                "quantization": "nearest_ties_to_even_saturate", "dither": "none",
                "counts_per_full_scale_negative": 32768, "counts_per_full_scale_positive": 32767}
    if dither_seed is not None:
        rng = np.random.default_rng(dither_seed)
        samples = samples + (rng.random(samples.shape) - rng.random(samples.shape)) / 32768
        metadata.update(dither="TPDF", dither_seed=dither_seed, dither_peak_fs=2**-15)
    pcm = dsp_pcm16(samples)
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, FS, 0, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())
    return metadata


def write_raw_wav(path, samples, shift):
    words = np.asarray(samples, dtype="<i4")
    if np.any((words < -FULL_SCALE) | (words >= FULL_SCALE)):
        raise ValueError("Mẫu raw ngoài miền signed 24 bit.")
    pcm = words.view(np.uint8).reshape(-1, 4)[:, :3]
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 3, FS, 0, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())
    return {"file": path.name, "encoding": "mono_pcm_s24le", "purpose": "measurement",
            "quantization": "none", "dither": "none", "full_scale_counts": FULL_SCALE,
            "packing_shift": shift}


def inspect(args, run, _config):
    proof = run.input(args.packing_proof) if args.packing_proof else None
    info, raw, words, samples = read_capture(run, args.metadata, args.packing_shift)
    if args.test_id != info["test_id"]:
        raise ValueError("ID phân tích phải khớp ID capture.")
    run.evidence = info["evidence_level"]
    if run.evidence == "BENCH_MEASURED" and proof is None:
        raise ValueError("Cần trace và đối chiếu raw để xác nhận shift bench.")
    if proof is not None:
        verify_packing(run, proof, args.packing_shift, info, raw, words)
    run.input(WORKTREE / "dsp/stetho_dsp/pipeline.py")
    run.assumptions.append("WAV PCM24 giữ mẫu đã unpack; WAV PCM16 nghe dùng lượng tử hóa DSP.")
    clip_count = clipping(samples)
    stable = info["transport_status"] == "PASS"
    stem = Path(args.metadata).stem
    wav = run.path / f"{stem}.wav"
    listening = write_wav(wav, samples, dither_seed=getattr(args, "pcm16_dither_seed", None))
    decoded = write_raw_wav(run.path / f"{stem}_raw.wav", samples, args.packing_shift)
    info.update({
        "analysis_run_id": run.path.name, "raw_file": str(raw), "packing_shift": args.packing_shift,
        "packing_verified": proof is not None, "packing_proof": str(proof) if proof else None,
        "packing_proof_sha256": run.inputs.get(proof), "clipped_samples": clip_count,
        "wav_file": wav.name, "wav_encoding": "mono_pcm_s16le", "wav_lsb_full_scale": 2**-15,
        "wav_fs_hz": FS, "wav_exports": {"raw": decoded, "listening": listening},
        "first_raw_words_hex": [f"{word:08x}" for word in words[:8]],
        "first_decoded_samples": samples[:8].tolist(),
    })
    run.metric("transport", None, "", "PASS", info["transport_status"], args.metadata)
    run.metric("sample_count", len(samples), "samples", f'= {info["expected_samples"]}',
               "PASS" if len(samples) == info["expected_samples"] else "FAIL", raw)
    for key, value in (("min", int(samples.min())), ("max", int(samples.max()))):
        run.metric(key, value, "counts", "", "MEASURED", raw)
    run.metric("clipped_samples", clip_count, "samples", "= 0",
               "FAIL" if clip_count else "PASS", raw)
    outcome = "PASS" if stable and not clip_count else "FAIL"
    if args.test_id in ("T02", "T03"):
        expected_hz = 1000
        resolution = FS / len(samples) if stable and not clip_count else None
        peak = None
        tone_status = "BLOCKED"
        if resolution is not None:
            ac = samples.astype(np.float64) - samples.mean()
            spectrum = np.abs(np.fft.rfft(ac * np.hanning(len(ac))))
            if np.any(spectrum[1:]):
                peak = float((np.argmax(spectrum[1:]) + 1) * resolution)
                tone_status = "PASS" if abs(peak - expected_hz) <= resolution else "FAIL"
            else:
                tone_status = "FAIL"
        run.metric("fft_resolution", resolution, "Hz", "", "MEASURED" if resolution else "BLOCKED", raw)
        run.metric("tone_peak", peak, "Hz", "1000 ± 1 FFT bin", tone_status, raw)
        if tone_status != "PASS":
            outcome = "FAIL" if tone_status == "FAIL" or outcome == "FAIL" else "BLOCKED"
    write_json(run.path / f"{stem}.json", info)
    return outcome, "Kiểm tra raw/WAV, continuity transport, clipping và tone theo ID."


def validated_signal(run, metadata, test_id):
    info, raw, words, samples = read_capture(run, metadata, None)
    if info["test_id"] != test_id or info["transport_status"] != "PASS":
        raise ValueError(f"Capture sai ID hoặc transport lỗi tại {metadata}.")
    if info["evidence_level"] == "BENCH_MEASURED":
        if not info["packing_verified"]:
            raise ValueError(f"Packing bench chưa xác minh tại {metadata}.")
        proof = run.input(info["packing_proof"])
        if run.inputs[proof] != info["packing_proof_sha256"]:
            raise ValueError(f"SHA256 đối chiếu packing khác metadata tại {proof}.")
        verify_packing(run, proof, info["packing_shift"], info, raw, words)
    elif info["evidence_level"] != "TOOL_CHECK":
        raise ValueError(f"Mức bằng chứng capture không hợp lệ tại {metadata}.")
    if clipping(samples):
        raise ValueError(f"Clipping tại {raw}.")
    return info, samples.astype(np.float64) / FULL_SCALE


def tone_amplitude(samples, frequency):
    phase = 2 * np.pi * frequency * np.arange(len(samples)) / FS
    design = np.column_stack((np.cos(phase), np.sin(phase), np.ones(len(samples))))
    coefs = np.linalg.lstsq(design, samples, rcond=None)[0]
    return float(np.hypot(*coefs[:2])) / math.sqrt(2)


def sweep(args, run, config):
    sweep_path = run.input(args.table)
    frequencies = config["dsp"]["checkpoint_hz"]
    ref_hz = config["dsp"]["relative_reference_hz"]
    run.parameters.update(frequency_hz=frequencies, relative_reference_hz=ref_hz, minimum_mounts=3,
                          g2_warning_db=-12, magnitude="RMS fitted tone")
    required = {"mount", "frequency_hz", "metadata", "reference_amplitude_rms",
                "reference_unit", "reference_file", "quality"}
    rows = {}
    with sweep_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Thiếu cột bắt buộc trong bảng sweep.")
        for row in reader:
            key = row["mount"].strip(), int(row["frequency_hz"])
            if not key[0] or key[1] not in frequencies or key in rows:
                raise ValueError(f"Lần gá/tần số trống, sai lưới hoặc trùng tại {key}.")
            rows[key] = row
    mounts = sorted({mount for mount, _ in rows})
    transfers = {}
    errors = {}
    common_setup = None
    used_raw = set()
    for key, row in rows.items():
        try:
            if row["quality"] != "OK":
                raise ValueError(f"Chất lượng đo đánh dấu {row['quality']}.")
            if not all(row[name].strip() for name in ("reference_file", "reference_unit", "metadata")):
                raise ValueError("Thiếu metadata, file tham chiếu hoặc đơn vị.")
            run.input(sweep_path.parent / row["reference_file"])
            ref = float(row["reference_amplitude_rms"])
            if not math.isfinite(ref) or ref <= 0:
                raise ValueError("RMS nguồn tham chiếu phải dương và hữu hạn.")
            info, samples = validated_signal(run, sweep_path.parent / row["metadata"], args.test_id)
            if info["run_id"] in used_raw:
                raise ValueError("Một capture được dùng cho nhiều điểm sweep.")
            if len(samples) < FS / key[1]:
                raise ValueError("Cửa sổ ngắn hơn một chu kỳ kích.")
            setup = (info["evidence_level"], row["reference_unit"], *(info[field] for field in MATCH_FIELDS))
            if common_setup is not None and setup != common_setup:
                raise ValueError("Điều kiện gá/thu, đơn vị tham chiếu hoặc mức bằng chứng khác các điểm trước.")
            amplitude = tone_amplitude(samples, key[1])
            if amplitude <= 0:
                raise ValueError("Biên độ mic bằng 0, không tính được tỷ số.")
            transfer_db = 20 * (math.log10(amplitude) - math.log10(ref))
            common_setup = setup
            used_raw.add(info["run_id"])
            transfers[key] = amplitude, ref, transfer_db
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors[key] = str(error)
    if common_setup is not None:
        run.evidence = common_setup[0]
    result_rows = []
    valid_mounts = 0
    for mount in mounts:
        if all((mount, frequency) in transfers for frequency in frequencies):
            valid_mounts += 1
        for frequency in frequencies:
            key = mount, frequency
            amplitude, ref, transfer_db = transfers.get(key, (None, None, None))
            reference = transfers.get((mount, ref_hz))
            status, detail, relative_db = "PASS", "", None
            if amplitude is None or reference is None:
                status = "BLOCKED"
                detail = errors.get(key, "Thiếu capture." if key not in rows else "Thiếu mốc 100 Hz hợp lệ.")
            else:
                relative_db = transfer_db - reference[2]
            warning = relative_db is not None and 20 <= frequency <= 60 and relative_db < -12
            source = rows.get(key, {}).get("metadata")
            source = (sweep_path.parent / source).resolve() if source else sweep_path
            run.metric("relative_amplitude", relative_db, "dB", "so với 100 Hz", status, source,
                       f"{mount}/{frequency}Hz")
            result_rows.append((mount, frequency, amplitude, ref, relative_db, status, warning, detail, source))
    with (run.path / "response.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("mount", "frequency_hz", "mic_rms_fs", "reference_rms", "relative_to_100hz_db",
                         "status", "g2_warning", "detail", "source_file"))
        writer.writerows(result_rows)
    ok = valid_mounts >= 3 and valid_mounts == len(mounts)
    run.metric("complete_mounts", valid_mounts if mounts else None, "mounts", ">= 3 và đủ điểm cho mỗi lần",
               "PASS" if ok else "BLOCKED", sweep_path)
    return ("PASS" if ok else "BLOCKED"), "Hoàn tất khi mỗi lần gá có đủ lưới đo hợp lệ và có ít nhất 3 lần gá."


def band_power(samples, band):
    frequencies, psd = periodogram(samples, FS, window="hann", detrend="constant", scaling="density")
    bins = (frequencies >= band[0]) & (frequencies <= band[1])
    if not np.any(bins):
        raise ValueError("Cửa sổ quá ngắn cho độ phân giải dải SNR.")
    return float(psd[bins].sum() * (FS / len(samples)))


def snr(args, run, config):
    on_meta, on = validated_signal(run, args.on, args.test_id)
    off_meta, off = validated_signal(run, args.off, args.test_id)
    if on_meta["run_id"] == off_meta["run_id"] or (
        on_meta.get("source_state"), off_meta.get("source_state")
    ) != ("ON", "OFF"):
        raise ValueError("Cần hai capture riêng với source_state ON và OFF đúng thứ tự.")
    if len(on) != len(off) or any(on_meta[k] != off_meta[k] for k in (
        *MATCH_FIELDS, "evidence_level", "packing_shift",
    )):
        raise ValueError("ON/OFF khác thời lượng hoặc điều kiện thu.")
    run.evidence = on_meta["evidence_level"]
    band = config["dsp"]["heart_band_hz" if args.test_id == "T05" else "lung_band_hz"]
    run.parameters.update(band_hz=band, minimum_snr_db=10, psd_bin_hz=FS / len(on))
    p_on, p_noise = band_power(on, band), band_power(off, band)
    run.metric("p_on", p_on, "FS²", "", "MEASURED", args.on)
    run.metric("p_noise", p_noise, "FS²", "", "MEASURED", args.off)
    value = None
    outcome = "BLOCKED"
    detail = "Không ước lượng được SNR vì cần P_on > P_noise > 0."
    if p_on > p_noise > 0:
        value = 10 * math.log10((p_on - p_noise) / p_noise)
        outcome = "PASS" if value >= 10 else "FAIL"
        detail = "So SNR in-band với mốc nội bộ 10 dB."
    run.metric("snr_in_band", value, "dB", ">= 10", outcome, args.on)
    return outcome, detail


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    actions = parser.add_subparsers(dest="action", required=True)
    test_ids = {
        "capture": ("T02", "T03", "T04", "T05", "T06", *V2_BENCH_IDS),
        "inspect": ("T02", "T03", "T04", "T05", "T06", *V2_BENCH_IDS),
        "sweep": ("T04",),
        "snr": ("T05", "T06"),
    }
    sub = {}
    for action, ids in test_ids.items():
        sub[action] = actions.add_parser(action)
        sub[action].add_argument("--test-id", choices=ids, required=True)
        sub[action].add_argument("--case", required=True)
    source = sub["capture"].add_mutually_exclusive_group(required=True)
    source.add_argument("--port")
    source.add_argument("--wire-file", type=Path)
    sub["capture"].add_argument("--setup", type=Path, required=True)
    sub["capture"].add_argument("--stem", required=True)
    sub["capture"].add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    sub["capture"].add_argument("--timeout-s", type=float, default=40)
    sub["inspect"].add_argument("--metadata", type=Path, required=True)
    sub["inspect"].add_argument("--packing-shift", type=int, choices=range(9), required=True)
    sub["inspect"].add_argument("--packing-proof", type=Path)
    sub["inspect"].add_argument("--pcm16-dither-seed", type=int,
                                help="Seed không âm cho dither TPDF của WAV nghe.")
    sub["sweep"].add_argument("--table", type=Path, required=True)
    sub["snr"].add_argument("--on", type=Path, required=True)
    sub["snr"].add_argument("--off", type=Path, required=True)
    args = parser.parse_args()
    if getattr(args, "pcm16_dither_seed", None) is not None and args.pcm16_dither_seed < 0:
        sub["inspect"].error("--pcm16-dither-seed phải không âm.")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.case):
        parser.error("--case phải có 1–64 ký tự chữ/số/gạch.")
    if args.action == "capture" and not re.fullmatch(
        rf"\d{{8}}_{args.test_id}_[a-zA-Z0-9_-]+_run\d{{2,}}", args.stem,
    ):
        parser.error("--stem theo YYYYMMDD_Txx_micA_adapterL30_run01, không kèm phần mở rộng.")
    return args


def main():
    args = parse_args()
    run = Run(args)
    print(run.path, flush=True)
    actions = {"capture": capture, "inspect": inspect, "sweep": sweep, "snr": snr}
    try:
        outcome, detail = actions[args.action](args, run, baseline(run))
    except (OSError, ValueError, KeyError, TypeError) as error:
        outcome, detail = "BLOCKED", f"{type(error).__name__}: {error}"
    run.finish(outcome, detail)
    print(f"{outcome} | {detail}")
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[outcome]


if __name__ == "__main__":
    sys.exit(main())
