"""Đối chiếu I2S2 tổng hợp: word DMA → parser → DSP → PCM16."""

import io
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
import pytest
from scipy import signal

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experiments" / "tools"))
sys.path.insert(0, str(ROOT))

from bench import pcm16 as bench_pcm16, unpack24
from bench_wire import HEADER_V2, receive
from dsp.stetho_dsp.pipeline import BANDS, native_to_mono, filter_mono, pcm16 as dsp_pcm16
from dsp.stetho_dsp.filters import bandpass_sos

FS = 16000
FS24 = 1 << 23
KNOWN = [-FS24, -FS24 + 1, -65537, -257, -256, -1, 0, 1, 255,
         256, 257, 65537, FS24 - 2, FS24 - 1]


def make_wire(backend, channel, shift, samples):
    """Sinh bit 24 có dấu trong slot 32 bit; byte đệm cố ý khác 0."""
    adc = b"INMP441\0" if backend == 1 else b"PCM1808\0"
    gain = 0 if backend == 1 else -100001
    words = [((value & 0xFFFFFF) << shift) | (0xA5 if shift == 8 else 0)
             for value in samples]
    payload = struct.pack("<256I", *words)
    header = HEADER_V2.pack(b"I2S2", 2, 60, 7, 256, FS, backend, 1,
                            channel, 1, adc, gain, 0, 0, 0, 0, 0, 0)
    crc = zlib.crc32(payload, zlib.crc32(header[:-4]))
    return header[:-4] + struct.pack("<I", crc) + payload


@pytest.mark.parametrize("backend,channel", [(1, 0), (2, 0), (2, 1)])
@pytest.mark.parametrize("shift", [0, 8])
def test_wire_parser_dsp_scaling(backend, channel, shift):
    samples = (KNOWN * 19)[:256]
    wire = make_wire(backend, channel, shift, samples)
    wire_out, raw = io.BytesIO(), io.BytesIO()
    stats = receive(io.BytesIO(wire), wire_out, raw, 1, 1, False)
    assert stats["stream_error"] is None
    assert stats["sample_count"] == 256 and stats["crc_errors"] == 0
    assert stats["stream_metadata"]["channel"] == ("left", "right")[channel]
    assert stats["stream_metadata"]["fs_hz"] == FS
    assert stats["stream_metadata"]["backend_id"] == (
        "INMP441_I2S" if backend == 1 else "ICS40730_ADC_I2S")
    assert stats["stream_metadata"]["gain_mdb"] == (0 if backend == 1 else None)
    assert stats["stream_metadata"]["calibration_id"] is None
    assert raw.getvalue() == wire[60:]

    counts = unpack24(np.frombuffer(raw.getvalue(), dtype="<u4"), shift)
    np.testing.assert_array_equal(counts, samples)
    expected_fs = np.asarray(samples, dtype=np.float64) / FS24
    mono = native_to_mono(counts, FS, full_scale=FS24)
    np.testing.assert_array_equal(mono, expected_fs)

    # Đối chứng độc lập: chuẩn DSP lọc toàn chuỗi, benchmark lọc theo block.
    output = filter_mono(mono, "heart", block_size=17)
    expected_output = signal.sosfilt(bandpass_sos("heart", FS, BANDS), expected_fs)
    np.testing.assert_allclose(output, expected_output, rtol=0, atol=1e-12)
    expected_processed_pcm = np.rint(
        np.clip(expected_output, -1, 1)
        * np.where(expected_output < 0, 32768, 32767)).astype(np.int16)
    assert np.max(np.abs(dsp_pcm16(output).astype(np.int32)
                         - expected_processed_pcm.astype(np.int32))) <= 1

    # WAV bench cắt 8 LSB; WAV DSP làm tròn. Cùng mẫu raw lệch tối đa 1 LSB.
    bench = bench_pcm16(counts)
    expected_bench = np.array([value // 256 for value in samples], dtype=np.int16)
    np.testing.assert_array_equal(bench, expected_bench)
    dsp = dsp_pcm16(mono)
    assert np.max(np.abs(bench.astype(np.int32) - dsp.astype(np.int32))) <= 1
    assert bench[0] == -32768 and bench[13] == 32767


def test_wrong_shift_is_detected():
    samples = (KNOWN * 19)[:256]
    raw = make_wire(1, 0, 8, samples)[60:]
    wrong = unpack24(np.frombuffer(raw, dtype="<u4"), 0)
    assert not np.array_equal(wrong, samples)


def test_pcm16_saturates_after_dsp():
    values = np.array([-1.25, -1, 0, 1, 1.25])
    np.testing.assert_array_equal(dsp_pcm16(values),
                                  [-32768, -32768, 0, 32767, 32767])
