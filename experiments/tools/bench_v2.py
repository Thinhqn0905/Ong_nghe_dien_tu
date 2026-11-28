"""Phân tích bench Wave 3 từ sidecar và raw I2S2–I2S4."""

import argparse
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.signal import periodogram
from scipy.stats import t

from bench import (
    DEFAULT_SAMPLES, FULL_SCALE, LIMITATIONS, MAIN_REPO, WORKTREE, Run, V2_BENCH_IDS, baseline, clipping,
    read_capture, verify_packing, write_json, write_listening_wav, write_raw_wav, write_wav,
)
from bench_wire import BACKENDS, COUNTER_NAMES, FS, PACKET_SAMPLES, U32_MASK

sys.path.insert(0, str(WORKTREE))
from dsp.stetho_dsp.filters import bandpass_sos, filter_block, initial_state

POINTS = (20, 30, 40, 60, 100, 500, 1000, 2000)
ANALOG = BACKENDS[2][0]
DIGITAL = BACKENDS[1][0]
CONDITION = ("fixture_id", "geometry_id", "tube_length_mm", "mode", "contact_force_n",
             "contact_point", "source_distance_mm", "source_id", "environment")
CALIBRATION_FIELDS = ("gain_mdb", "calibration_id")
CHAIN = ("backend_id", "adc_mpn", "channel", *CALIBRATION_FIELDS, "gain",
         "firmware_commit", "pcb_rev", "mic_lot", "power_source", "sensor_id", "adapter_id", "vbat_bypass")
INTEGRITY = ("dropped_frames", "missing_frames_at_end", "crc_errors", "invalid_headers",
             "discarded_bytes_after_sync", *COUNTER_NAMES)


class Failed(ValueError):
    """Capture hoặc chỉ tiêu kiểm tra không đạt."""


def number(value, label, minimum=0, strict=False):
    if (type(value) not in (float, int) or not math.isfinite(value)
            or value < minimum or (strict and value == minimum)):
        raise ValueError(f"{label}: giá trị số ngoài miền.")
    return float(value)


def rms(samples):
    return float(np.sqrt(np.mean(samples ** 2)))


def db(value):
    return 20 * math.log10(value) if value > 0 else None


def tone_fit(samples, fs, frequency):
    if len(samples) * frequency / fs < 5 or not 0 < frequency < fs / 2:
        raise ValueError(f"Cần ít nhất 5 chu kỳ và tone dưới Nyquist ({frequency:g} Hz).")
    phase = 2 * np.pi * frequency * np.arange(len(samples)) / fs
    design = np.column_stack((np.cos(phase), np.sin(phase), np.ones(len(samples))))
    coefs = np.linalg.lstsq(design, samples, rcond=None)[0]
    amplitude = float(np.hypot(*coefs[:2])) / math.sqrt(2)
    residual = rms(samples - design @ coefs)
    spectrum = np.abs(np.fft.rfft((samples - samples.mean()) * np.hanning(len(samples))))
    peak = (np.argmax(spectrum[1:]) + 1) * fs / len(samples)
    return amplitude, residual, peak


def fixed_points(rows, points):
    frequencies = [row["frequency_hz"] for row in rows]
    if sorted(frequencies) != sorted(points):
        raise ValueError(f"Cần đúng một capture cho từng tần số {points}.")


def same_settings(infos, fields, allow_missing_calibration=False):
    for key in fields:
        values = [info[key] for info in infos]
        if allow_missing_calibration and key in CALIBRATION_FIELDS:
            values = [value for value in values if value is not None]
        if any(value != values[0] for value in values[1:]):
            raise Failed("Điều kiện thu hoặc cấu hình chuỗi tín hiệu thay đổi.")


class Analysis:
    def __init__(self, run, plan_path, config):
        self.run = run
        self.path = run.input(plan_path)
        self.plan = run.json_input(self.path)
        self.ids = set()
        self.evidence = set()
        self.bands = {name: config["dsp"][f"{name}_band_hz"] for name in ("heart", "lung")}
        self.invalid_snr = False

    def metric(self, name, value, unit, source, case, status="MEASURED", limit=""):
        self.run.metric(name, value, unit, limit, status, source, case)

    def input(self, name):
        return self.run.input(self.path.parent / name)

    def signal(self, row, case, backend, state):
        path = self.input(row["metadata"])
        sidecar = self.run.json_input(path)
        evidence = sidecar["evidence_level"]
        if evidence not in ("BENCH_MEASURED", "SYNTHETIC_TEST"):
            raise ValueError(f"Mức bằng chứng đầu vào không phù hợp tại {path}.")
        self.evidence.add(evidence)
        if len(self.evidence) != 1:
            self.run.evidence = "BLOCKED"
            raise ValueError("Một kế hoạch chỉ được dùng một mức bằng chứng.")
        self.run.evidence = evidence
        self.metric("transport", None, "", path, case, sidecar["transport_status"], "PASS")
        if sidecar["transport_status"] != "PASS" or any(sidecar[key] != 0 for key in INTEGRITY):
            raise Failed(f"Lỗi transport hoặc counter tại {path}.")
        frames = sidecar["received_frames"]
        if (sidecar["stream_error"] or sidecar["sequence_gaps"] or frames <= 0
                or sidecar["expected_samples"] != frames * PACKET_SAMPLES
                or sidecar["sample_count"] != sidecar["expected_samples"]
                or ((sidecar["last_sequence"] - sidecar["first_sequence"]) & U32_MASK) != frames - 1):
            raise Failed(f"Số mẫu hoặc sequence không nhất quán tại {path}.")
        channel = "left" if backend == DIGITAL else self.plan["analog_channel"]
        if channel not in ("left", "right"):
            raise ValueError("analog_channel phải là left hoặc right.")
        mpn = "INMP441" if backend == DIGITAL else "PCM1808"
        actual = tuple(sidecar[key] for key in ("test_id", "wire_version", "backend_id", "adc_mpn",
                                                "channel", "fs_hz", "frame_format", "slot_bits"))
        versions = (2, 3, 4) if backend == ANALOG else (2, 4)
        expected = (self.run.args.test_id, actual[1], backend, mpn, channel, FS,
                    "philips_s24_slot32_stereo", 32)
        if (actual[1] not in versions or actual != expected or sidecar.get("source_state") != state
                or sidecar.get("vbat_bypass", 0) != int(actual[1] == 4)):
            raise Failed(f"Sai ID/backend/kênh/format/Fs hoặc source_state tại {path}. "
                         f"Thực tế {actual}, kỳ vọng {expected}, source_state kỳ vọng {state}.")
        if sidecar["run_id"] in self.ids:
            raise ValueError(f"Capture được dùng lại trong kế hoạch tại {path}.")
        self.ids.add(sidecar["run_id"])
        info, raw, words, counts = read_capture(self.run, path, None)
        fs = float(FS)
        if evidence == "BENCH_MEASURED":
            if not info["packing_verified"]:
                raise ValueError(f"Thiếu xác minh packing tại {path}.")
            proof = self.run.input(path.parent / info["packing_proof"])
            if self.run.inputs[proof] != info["packing_proof_sha256"]:
                raise ValueError(f"SHA256 proof khác sidecar tại {path}.")
            verify_packing(self.run, proof, info["packing_shift"], info, raw, words)
            self.run.input(path.parent / info["clock_trace_file"])
            fs = number(info["measured_fs_hz"], "measured_fs_hz", strict=True)
        tolerance = number(self.plan.get("fs_tolerance_ppm", 1000), "fs_tolerance_ppm")
        ppm = (fs / FS - 1) * 1e6
        self.metric("fs_error", ppm, "ppm", path, case,
                    "PASS" if abs(ppm) <= tolerance else "FAIL", f"|ppm| <= {tolerance:g}")
        if abs(ppm) > tolerance:
            raise Failed(f"Fs đo vượt dung sai tại {path}.")
        samples = counts.astype(np.float64) / FULL_SCALE
        clipped = clipping(counts)
        offset = abs(float(samples.mean()))
        self.metric("sample_count", len(samples), "samples", raw, case)
        self.metric("clipped_samples", clipped, "samples", raw, case,
                    "FAIL" if clipped else "PASS", "= 0")
        dc_limit = number(self.plan.get("max_abs_dc_fs", 1), "max_abs_dc_fs", strict=True)
        if dc_limit > 1:
            raise ValueError("max_abs_dc_fs phải ≤ 1.")
        self.metric("dc_offset", float(samples.mean()), "FS", raw, case,
                    "FAIL" if offset > dc_limit else "PASS", f"|DC| <= {dc_limit:g}")
        if clipped or offset > dc_limit:
            raise Failed(f"Clipping hoặc DC offset vượt ngưỡng tại {raw}.")
        return info, raw, samples, fs

    def tone(self, data, row, case):
        _, raw, samples, fs = data
        f = number(row["frequency_hz"], "frequency_hz", strict=True)
        fit_hz = number(row.get("measured_tone_hz", f), "measured_tone_hz", strict=True)
        resolution = fs / len(samples)
        if abs(fit_hz - f) > resolution:
            raise Failed(f"Tần số kích đo được cách {f:g} Hz quá một bin.")
        if "measured_tone_hz" in row:
            self.input(row["tone_trace_file"])
        amplitude, residual, peak = tone_fit(samples, fs, fit_hz)
        good = amplitude > 1 / FULL_SCALE and abs(peak - f) <= resolution
        self.metric("tone_peak", peak, "Hz", raw, case, "PASS" if good else "FAIL",
                    f"{f:g} ± {resolution:g}")
        if not good:
            raise Failed(f"Không thấy tone {f:g} Hz chiếm ưu thế tại {raw}.")
        self.metric("tone_rms", amplitude, "FS rms", raw, case)
        self.metric("tone_rms_dbfs", db(amplitude), "dBFS rms", raw, case)
        self.metric("tone_peak_dbfs", db(math.sqrt(2) * amplitude), "dBFS peak (sine)", raw, case)
        enough = len(samples) * fit_hz / fs >= 10 and residual > 0
        self.metric("thd_plus_n", db(residual / amplitude) if enough else None, "dB", raw, case,
                    "MEASURED" if enough else "BLOCKED", ">= 10 chu kỳ và phần dư > 0")
        return amplitude

    def stimulus(self, row):
        self.input(row["reference_file"])
        return number(row["source_vrms"], "source_vrms", strict=True)

    def noise(self, expected_states):
        rows = self.plan["noise"]
        states = [row["source_state"] for row in rows]
        if not states or len(set(states)) != len(states) or set(states) - expected_states:
            raise ValueError(f"Cần capture noise riêng cho từng trạng thái đã chọn: {expected_states}.")
        for row in rows:
            state = row["source_state"]
            info, raw, samples, _ = self.signal(row, state, ANALOG, state)
            value = rms(samples - samples.mean())
            self.metric("noise_rms", value, "FS rms", raw, state)
            self.metric("noise_floor", db(value), "dBFS rms", raw, state,
                        "MEASURED" if value else "BLOCKED")
            if value == 0:
                raise Failed(f"Không có dao động AC trong capture noise tại {raw}.")
            yield info, raw, value, state

    def adc(self):
        noise = list(self.noise({"SHORT", "TERMINATED"}))
        infos = [entry[0] for entry in noise]
        rows = self.plan["tones"]
        levels = []
        sweep = set()
        for index, row in enumerate(rows, 1):
            case = f"tone_{index:02d}"
            data = self.signal(row, case, ANALOG, "TONE")
            infos.append(data[0])
            amplitude = self.tone(data, row, case)
            voltage = self.stimulus(row)
            sweep.add(row["frequency_hz"])
            self.metric("adc_gain", db(amplitude / voltage), "dB(FS/V)", data[1], case)
            if row["frequency_hz"] == self.plan["full_scale_frequency_hz"]:
                levels.append((voltage, amplitude))
        same_settings(infos, CHAIN)
        if len(sweep) < 2 or len({voltage for voltage, _ in levels}) < 3:
            raise ValueError("Cần sweep ≥2 tần số và ≥3 mức kích khác nhau ở tần số đo full-scale.")
        voltage, amplitude = np.asarray(levels).T
        slope = float(voltage @ amplitude / (voltage @ voltage))
        error = float(np.max(np.abs(20 * np.log10(amplitude / (slope * voltage)))))
        limit = number(self.plan["max_linearity_error_db"], "max_linearity_error_db")
        self.metric("adc_linearity_error", error, "dB", self.path, "full_scale",
                    "PASS" if error <= limit else "FAIL", f"<= {limit:g}")
        if error > limit:
            raise Failed("Sai lệch tuyến tính vượt ngưỡng ngoại suy full-scale.")
        self.metric("adc_full_scale_estimate_rms", 1 / (math.sqrt(2) * slope), "V rms",
                    self.path, "full_scale")
        self.metric("adc_full_scale_estimate_pp", 2 / slope, "Vpp", self.path, "full_scale")
        maximum = int(np.argmax(voltage))
        self.metric("adc_highest_tested_input", float(voltage[maximum]), "V rms", self.path, "full_scale")
        self.metric("adc_headroom_at_highest_input", -db(float(amplitude[maximum]) * math.sqrt(2)),
                    "dB", self.path, "full_scale")
        for _, raw, value, state in noise:
            self.metric("adc_input_noise_estimate", value / slope * 1e6, "µV rms", raw, state)

    def afe(self):
        adc_scale = number(self.plan["adc_fs_peak_v"], "adc_fs_peak_v", strict=True)
        self.input(self.plan["adc_calibration_file"])
        noise = list(self.noise({"TERMINATED"}))
        rows = self.plan["tones"]
        fixed_points(rows, POINTS)
        gains = {}
        infos = [entry[0] for entry in noise]
        for row in rows:
            f = row["frequency_hz"]
            case = f"{f:g}Hz"
            data = self.signal(row, case, ANALOG, "TONE")
            infos.append(data[0])
            attenuation = number(row["attenuator_ratio"], "attenuator_ratio", strict=True)
            if attenuation > 1:
                raise ValueError("attenuator_ratio là Vout/Vin, tối đa 1.")
            self.input(row["attenuator_calibration_file"])
            vin = self.stimulus(row) * attenuation
            gain = self.tone(data, row, case) * adc_scale / vin
            gains[f] = gain, data[1]
            self.metric("afe_input", vin, "V rms", self.input(row["reference_file"]), case)
            self.metric("afe_gain", db(gain), "dB(V/V)", data[1], case)
        same_settings(infos, CHAIN)
        for f, (gain, raw) in sorted(gains.items()):
            self.metric("afe_relative_100hz", db(gain / gains[100][0]), "dB", raw, f"{f:g}Hz")
        for _, raw, value, state in noise:
            for f in (100, 1000):
                self.metric("afe_input_referred_noise", value * adc_scale / gains[f][0] * 1e6,
                            "µV rms", raw, f"{state}_{f}Hz")
        if "scope_file" in self.plan:
            scope = self.input(self.plan["scope_file"])
            for name, unit in (("bias_v", "V"), ("settle_s", "s")):
                self.metric(name, number(self.plan[name], name, minimum=-math.inf if unit == "V" else 0),
                            unit, scope, "scope")

    def mic(self):
        if "max_abs_dc_fs" not in self.plan:
            raise ValueError("A-B03 cần max_abs_dc_fs đã định trước.")
        rows = self.plan["tones"]
        fixed_points(rows, (20, 30, 40, 60, 1000))
        infos = []
        for row in rows:
            f = row["frequency_hz"]
            case = f"{f:g}Hz"
            data = self.signal(row, case, ANALOG, "TONE")
            infos.append(data[0])
            if f == 1000 and len(data[2]) != DEFAULT_SAMPLES:
                raise Failed("A-B03 cần 480.000 mẫu tại 1 kHz cho WAV 30 s.")
            self.tone(data, row, case)
            if f == 1000:
                counts = np.rint(data[2] * FULL_SCALE).astype(np.int32)
                wavs = {
                    "raw": write_raw_wav(self.run.path / "mic_1000hz_30s_raw.wav", counts,
                                         data[0]["packing_shift"]),
                    "listening": write_wav(self.run.path / "mic_1000hz_30s.wav", counts,
                                           dither_seed=self.run.args.pcm16_dither_seed),
                }
                self.wav_metadata("mic_1000hz_30s", data, wavs)
        same_settings(infos, CHAIN)

    def wav_metadata(self, case, data, wavs, **details):
        info, raw, _, fs = data
        write_json(self.run.path / f"{case}_wav.json", {
            "capture_run_id": info["run_id"], "source_raw": str(raw),
            "raw_sha256": self.run.inputs[raw], "measured_or_synthetic_fs_hz": fs,
            "wav_fs_hz": FS, "packing_shift": info["packing_shift"],
            "vbat_bypass": info["vbat_bypass"], "vbat_mv": info.get("vbat_mv"),
            "full_scale_counts": FULL_SCALE, "files": wavs, **details,
        })

    def compare(self, values, name, case):
        analog, digital = np.asarray(values).T
        delta = analog - digital
        count = len(delta)
        type_a = float(t.ppf(0.975, count - 1) * delta.std(ddof=1) / math.sqrt(count))
        type_b = number(self.plan["systematic_delta_u95_db"][name], name)
        expanded = math.hypot(type_a, type_b)
        value = float(delta.mean())
        for label, series in (("analog", analog), ("digital", digital)):
            self.metric(f"{name}_{label}_mean", float(series.mean()), "dB", self.path, case)
            self.metric(f"{name}_{label}_repeatability_sd", float(series.std(ddof=1)),
                        "dB", self.path, case)
        self.metric(f"{name}_repeat_pairs", count, "pairs", self.path, case)
        self.metric(f"{name}_delta_type_a_u95", type_a, "dB", self.path, case)
        self.metric(f"{name}_delta_systematic_u95", type_b, "dB", self.path, case)
        self.metric(f"{name}_delta_u95", expanded, "dB", self.path, case)
        status = "CONDITIONAL" if abs(value) <= expanded else "MEASURED"
        self.metric(f"{name}_delta", value, "dB", self.path, case, status, f"|Δ| > {expanded:.9g}")
        return "inconclusive" if status == "CONDITIONAL" else ("analog_higher" if value > 0 else "digital_higher")

    def transfer(self, repeat, label, backend):
        rows = repeat[label]
        fixed_points(rows, POINTS)
        result, infos = {}, []
        for row in sorted(rows, key=lambda row: row["frequency_hz"]):
            f = row["frequency_hz"]
            case = f'{repeat["id"]}_{label}_{f:g}Hz'
            data = self.signal(row, case, backend, "TONE")
            infos.append(data[0])
            reference = number(row["reference_rms"], "reference_rms", strict=True)
            self.input(row["reference_file"])
            result[f] = db(self.tone(data, row, case) / reference)
        return result, infos

    def absolute_blocker(self, analog_infos):
        ranges = {"gain_mdb": (-100000, 100000), "calibration_id": (1, U32_MASK)}
        missing = [key for key, (low, high) in ranges.items()
                   if any(type(info[key]) is not int or not low <= info[key] <= high
                          for info in analog_infos)]
        if missing:
            return "Metadata analog thiếu hoặc ngoài miền: " + ", ".join(missing)
        if not self.plan.get("analog_calibration_file"):
            return "Thiếu analog_calibration_file."
        try:
            profile = self.run.json_input(self.input(self.plan["analog_calibration_file"]))
            if profile["evidence_level"] != self.run.evidence:
                raise ValueError("Mức bằng chứng hiệu chuẩn khác capture.")
            for key in CALIBRATION_FIELDS:
                if type(profile[key]) is not int or any(info[key] != profile[key] for info in analog_infos):
                    raise ValueError(f"{key} trong profile khác metadata analog.")
            number(profile["adc_fs_peak_v"], "adc_fs_peak_v", strict=True)
        except (OSError, ValueError, KeyError, TypeError) as error:
            return f"Hồ sơ hiệu chuẩn analog không hợp lệ: {error}"
        return None

    def playback(self, repeat, label, backend):
        entry = repeat[label]
        case = f'{repeat["id"]}_{label}'
        states = ("on", "off", "handling") if self.plan.get("include_handling", False) else ("on", "off")
        captures = {state: self.signal(entry[state], f"{case}_{state}", backend, state.upper())
                    for state in states}
        infos = [data[0] for data in captures.values()]
        same_settings(infos, CHAIN + CONDITION + ("reference_level", "expected_samples"),
                      allow_missing_calibration=backend == ANALOG)
        on = captures["on"]
        result = {}
        spectra = {state: periodogram(data[2], data[3], window="hann", detrend="constant")
                   for state, data in captures.items()}
        wavs = {"raw": write_raw_wav(self.run.path / f"{case}_on_raw.wav",
                                      np.rint(on[2] * FULL_SCALE).astype(np.int32),
                                      on[0]["packing_shift"])}
        for name, (low, high) in self.bands.items():
            powers = {}
            for state, (f, psd) in spectra.items():
                data = captures[state]
                bins = (f >= low) & (f <= high)
                if np.count_nonzero(bins) < 2:
                    raise ValueError(f"G3 cần ≥2 bin PSD trong dải {name}.")
                power = float(psd[bins].sum() * (f[1] - f[0]))
                self.metric(f"{name}_band_power_{state}", power, "FS²", data[1], case)
                self.metric(f"{name}_band_energy_{state}", power * len(data[2]) / data[3],
                            "FS²·s", data[1], case)
                powers[state] = power
            p_on, p_off = powers["on"], powers["off"]
            valid = p_on > p_off > 0
            snr = 10 * math.log10((p_on - p_off) / p_off) if valid else None
            self.metric(f"{name}_snr", snr, "dB", on[1], case,
                        "MEASURED" if valid else "BLOCKED", "P_on > P_off > 0")
            result[name] = snr
            self.invalid_snr |= not valid
            if valid:
                self.metric(f"{name}_signal_band_energy", (p_on - p_off) * len(on[2]) / on[3],
                            "FS²·s", on[1], case)
            sos = bandpass_sos(name, on[3], self.bands)
            filtered, _ = filter_block(sos, on[2], initial_state(sos))
            overrange = int(np.count_nonzero(np.abs(filtered) > 1))
            self.metric(f"{name}_dsp_saturated_samples", overrange, "samples", on[1], case,
                        "FAIL" if overrange else "PASS", "= 0")
            wavs[name] = write_listening_wav(self.run.path / f"{case}_on_{name}.wav", filtered,
                                             dither_seed=self.run.args.pcm16_dither_seed)
            if overrange:
                self.wav_metadata(case, on, wavs)
                raise Failed("DSP WAV vượt thang; đã lưu bản PCM16 bão hòa.")
        self.wav_metadata(case, on, wavs,
                          dsp={"order_parameter": 2, "bands_hz": self.bands, "initial_state": "zero"})
        return result, infos

    def ab(self, sweep):
        if sweep and self.plan["reference_unit"] not in ("relative_drive", "Pa_rms"):
            raise ValueError("reference_unit phải là relative_drive hoặc Pa_rms.")
        repeats = self.plan["repeats"]
        labels = [repeat["id"] for repeat in repeats]
        if (len(set(labels)) != len(labels) or len(labels) < 3
                or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", label) for label in labels)):
            raise ValueError("G2/G3 cần ≥3 cặp lặp với ID hợp lệ và duy nhất.")
        self.input(self.plan["uncertainty_file"])
        measure = self.transfer if sweep else self.playback
        paired = []
        windows = set()
        chain_info = {"analog": [], "digital": []}
        for repeat in repeats:
            analog, a_info = measure(repeat, "analog", ANALOG)
            digital, d_info = measure(repeat, "digital", DIGITAL)
            if not a_info[0].get("geometry_id"):
                raise ValueError("G2/G3 cần geometry_id trong setup.")
            same_settings(a_info + d_info, CONDITION if sweep else CONDITION + ("reference_level",))
            if not sweep:
                same_settings(a_info + d_info, ("expected_samples",))
            else:
                for analog_info, digital_info in zip(a_info, d_info):
                    same_settings([analog_info, digital_info], ("expected_samples",))
            windows.add(tuple(info["expected_samples"] for info in a_info))
            chain_info["analog"].extend(a_info)
            chain_info["digital"].extend(d_info)
            paired.append((analog, digital))
        if len(windows) != 1:
            raise Failed("Số mẫu của cửa sổ thay đổi giữa các lần lặp.")
        for label, infos in chain_info.items():
            same_settings(infos, CHAIN + CONDITION + (() if sweep else ("reference_level",)),
                          allow_missing_calibration=label == "analog")
        if not sweep:
            reason = "G3 so SNR theo từng chuỗi."
        elif self.plan["reference_unit"] == "relative_drive":
            reason = "G2 dùng mức drive tương đối."
        else:
            reason = self.absolute_blocker(chain_info["analog"])
        decisions = {"comparison_scope": "relative_only" if reason else "absolute_and_relative"}
        if reason:
            decisions["scope_reason"] = reason
        else:
            number(self.plan["systematic_delta_u95_db"]["absolute"], "absolute")
        if sweep:
            for f in POINTS:
                pairs = [(a[f] - a[100], d[f] - d[100]) for a, d in paired]
                for label, (a, d) in zip(labels, pairs):
                    for branch, value in (("analog", a), ("digital", d)):
                        self.metric("relative_100hz", value, "dB", self.path, f"{label}_{branch}_{f:g}Hz")
                if f != 100:
                    decisions[f"{f:g}Hz"] = self.compare(pairs, "relative", f"{f:g}Hz")
                if f in POINTS[:4]:
                    digital = float(np.mean([value for _, value in pairs]))
                    self.metric("digital_v1_lf_checkpoint", digital, "dB", self.path, f"{f:g}Hz",
                                "CONDITIONAL" if digital < -12 else "MEASURED", ">= -12 (provisional)")
                if not reason:
                    for repeat, (analog, digital) in zip(repeats, paired):
                        for label, transfer in (("analog", analog), ("digital", digital)):
                            row = next(row for row in repeat[label] if row["frequency_hz"] == f)
                            self.metric("absolute_chain_transfer", transfer[f], "dB(FS rms/Pa rms)",
                                        self.input(row["metadata"]), f'{repeat["id"]}_{label}_{f:g}Hz')
                    decisions[f"absolute_{f:g}Hz"] = self.compare(
                        [(a[f], d[f]) for a, d in paired], "absolute", f"{f:g}Hz",
                    )
            pairs = [tuple(float(np.mean([chain[f] - chain[100] for f in POINTS[:4]]))
                           for chain in (a, d)) for a, d in paired]
            decisions["20_60Hz"] = self.compare(pairs, "relative", "20_60Hz")
        else:
            for band in self.bands:
                pairs = [(a[band], d[band]) for a, d in paired]
                decisions[band] = (
                    "BLOCKED" if any(None in pair for pair in pairs)
                    else self.compare(pairs, f"{band}_snr", band)
                )
        write_json(self.run.path / "comparison.json", decisions)
        if self.invalid_snr:
            raise ValueError("Thiếu SNR hợp lệ cho ít nhất một cặp/dải.")
        return "CONDITIONAL" if reason or "inconclusive" in decisions.values() else "PASS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=MAIN_REPO)
    parser.add_argument("--test-id", choices=V2_BENCH_IDS, required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--pcm16-dither-seed", type=int, help="Seed không âm cho dither TPDF của WAV nghe.")
    args = parser.parse_args()
    if args.pcm16_dither_seed is not None and args.pcm16_dither_seed < 0:
        parser.error("--pcm16-dither-seed phải không âm.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.case):
        parser.error("--case phải có 1–64 ký tự chữ/số/gạch.")
    args.action = "wave3_analysis"
    LIMITATIONS[args.action] = [
        "THD+N là phần dư sau fit tone + DC, trong băng thông lấy mẫu. Sai lệch tần số và clock làm tăng chỉ số.",
        "Full-scale ADC ngoại suy từ miền tuyến tính. Noise AFE gồm cả nguồn kích, fixture và ADC.",
        "SNR giả định nhiễu cộng, ổn định giữa ON/OFF. Delta dùng cặp lặp và độ không đảm bảo hệ thống do owner cung cấp.",
    ]
    run = Run(args)
    run.extra_sources = ("bench_v2.py",)
    run.parameters.update(tone_min_cycles=5, thd_n_min_cycles=10, dc_default_max_abs_fs=1,
                          measured_fs_default_tolerance_ppm=1000)
    run.assumptions.extend([
        "Sine toàn thang là 0 dBFS peak và xấp xỉ −3,01 dBFS rms.",
        "Dùng Fs đo từ trace cho tone và PSD bench; WAV khai báo 16 kHz danh định.",
    ])
    print(run.path, flush=True)
    try:
        analysis = Analysis(run, args.plan, baseline(run))
        if args.test_id in ("A-B03", "G3"):
            run.input(WORKTREE / "dsp/stetho_dsp/pipeline.py")
        if args.test_id == "G3":
            run.input(WORKTREE / "dsp/stetho_dsp/filters.py")
        action = {"A-B01": analysis.adc, "A-B02": analysis.afe, "A-B03": analysis.mic,
                  "G2": lambda: analysis.ab(True), "G3": lambda: analysis.ab(False)}
        outcome = action[args.test_id]() or "PASS"
        detail = ("Xem phạm vi so sánh và delta trong comparison.json." if outcome == "CONDITIONAL"
                  else "Đã tính các chỉ số từ capture và tham chiếu đã khai báo.")
    except Failed as error:
        outcome, detail = "FAIL", str(error)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        outcome, detail = "BLOCKED", f"{type(error).__name__}: {error}"
    run.finish(outcome, detail)
    print(f"{outcome} | {detail}")
    return {"PASS": 0, "CONDITIONAL": 0, "FAIL": 1, "BLOCKED": 2}[outcome]


if __name__ == "__main__":
    sys.exit(main())
