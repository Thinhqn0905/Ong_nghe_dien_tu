# Thu và phân tích bench

## Bench V2

| Công cụ | Vai trò |
|---|---|
| [`bench.py`](tools/bench.py) và [`bench_wire.py`](tools/bench_wire.py) | Thu UART hoặc replay wire, giữ DMA gốc và metadata, kiểm CRC/gap và packing, xuất WAV PCM24/PCM16 |
| [`bench_v2.py`](tools/bench_v2.py) | Đọc plan và dữ liệu capture hoặc số đo tham chiếu cho A-B01/A-B02/A-B03, G2/G3 |
| [`check_bench_v2.py`](tools/check_bench_v2.py), [`check_capture_v2.py`](tools/check_capture_v2.py) | Smoke `SYNTHETIC_TEST` và replay fixture C từ hai build Gate D |

Dùng [sơ đồ và phiếu bench](../hardware/breadboard/README.md), [firmware V2](../firmware/README.md) và [hợp đồng capture](../docs/design/fw/capture_contract.md) để tạo setup, proof LA và plan. `COM7` là ví dụ cổng thu. Điền đường dẫn JSON từ capture vào lệnh inspect và dùng shift đã kiểm trên cùng trace. V2 phân tích trên PCM24 hoặc raw đã giải mã, lưu PCM16 để nghe. Phép đo vật lý còn `PENDING_HARDWARE`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/bench.py capture --test-id A-B03 --case mic1000 --port COM7 --setup setup.json --stem 20261129_A-B03_mic1000_run01
py -3.10 experiments/tools/bench.py inspect --test-id A-B03 --case mic1000_packing --metadata "<capture-run>/20261129_A-B03_mic1000_run01.json" --packing-shift 8 --packing-proof proof.json
py -3.10 experiments/tools/bench_v2.py --test-id A-B03 --case mic_check --plan mic-plan.json
```

Kiểm pipeline host từ gốc worktree bằng các lệnh bàn giao. [Fixture và tiêu chí](../reports/handoff/v2_w3-fix-bench.md)

```powershell
py -3.10 experiments/tools/check_bench_v2.py --case scalingrelease1
py -3.10 experiments/tools/check_bench.py
```

## Phase 1 · luồng V1

Phần này dùng quy trình T01–T06 và mô tả wire `I2S1` của bản ghi V1. Preset V2 dùng wire `I2S2` như ở mục trên.

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`tools/bench.py`](tools/bench.py), [`tools/bench_wire.py`](tools/bench_wire.py) | Capture, kiểm transport và packing, xuất WAV, tính đáp tuyến và SNR |
| [`tools/check_bench.py`](tools/check_bench.py) | Tái lập kiểm host trên dữ liệu tổng hợp |
| `raw/`, `processed/` | Dữ liệu gốc và dữ liệu dẫn xuất cục bộ, bị gitignore |

Chạy lệnh từ gốc worktree. Handoff Wave 3 ghi `BUILD_PASS` cho firmware và `TOOL_CHECK` cho pipeline host. T01–T06 trên thiết bị và G2 vẫn chờ fixture, trace và phép đo. [Handoff build/host](../reports/handoff/wave3_bench-fw.md) · [Protocol phantom](../mechanical/phantom_protocol_t04_t07.md)

## Chuẩn bị trên phantom

1. Sau G0, xác nhận pin map của mẫu thật và L/R nối GND. Chạy T01 với scope trước khi thu, ghi rail, EN, ripple, nguồn và revision. Trong T02, lưu trace BCLK/WS/SD để kiểm 1.024 MHz, 16 kHz, 64 BCLK mỗi frame và trễ Philips 1 bit. Ghi ID và lô mic, adapter, chiều dài ống, lực/điểm đặt và khoảng cách đến nguồn.
2. Dự án `firmware/capture_i2s/` dùng ESP-IDF v6.1.1, target `esp32s3` và flash 8 MB. Kích hoạt môi trường và build theo [README firmware](../firmware/README.md). Mục **Bench capture** trong `menuconfig` đặt BCLK/WS/SD mặc định GPIO4/5/6 và UART1 TX mặc định GPIO17. Xác nhận chân theo G0 trước khi nối. Nạp bằng tác vụ `flash` của ESP-IDF với các tham số build đã dùng và `-p` trỏ tới cổng nạp thực tế.
3. Nối UART1 TX vào RX của USB–UART mức 3.3 V và nối chung GND. Stream 921600 baud, 8N1, không flow control. Dùng cổng COM của bộ chuyển cho host và cổng console riêng để xem log. Reset board trước mỗi lần thu để bắt đầu với bộ đếm DMA mới. Giữ tone hoặc trạng thái ON/OFF ổn định suốt cửa sổ. Chỉ dùng USB và thiết bị lab khi thử trên phantom.

Mỗi packet little-endian có `I2S1 | seq_u32 | count_u32 | dma_overflows_u32 | crc_u32 | count × int32`. CRC-32/ISO-HDLC tính trên 16 byte đầu cộng payload. `count=256`, sequence quay vòng modulo 2³². Firmware đọc hai slot 32 bit từ DMA và gửi nguyên từ slot trái, trong đó INMP441 phát 24 bit có nghĩa. [API I²S ESP-IDF v6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/i2s.html), [API UART ESP-IDF v6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/uart.html).

## T02/T03 · Capture, packing và WAV

Tạo `setup.json` theo mẫu và thay các giá trị bằng thông tin phép đo. Với T05/T06, thêm `"source_state": "ON"` hoặc `"OFF"`.

```json
{
  "sensor_id": "micA", "mic_lot": "lo-thuc-te", "pcb_rev": "fixture-r1",
  "firmware_commit": "git-sha-da-nap", "gain": 1, "mode": "raw",
  "adapter_id": "adapterL30", "tube_length_mm": 30,
  "source_id": "tone-1k", "reference_level": "muc-nguon-da-ghi",
  "environment": "phong-va-dieu-kien-do", "power_source": "nguon-lab",
  "fixture_id": "phantom-r1", "contact_force_n": 1,
  "contact_point": "vi-tri-da-danh-dau", "source_distance_mm": 20
}
```

Đặt cùng stem theo [đề bài, mục 13](../ong_nghe_dien_tu.md) cho `.bin`, `.json`, `.wire` và `.wav`. Công cụ in đường dẫn run có manifest, log và metrics. Capture bench sao lưu `.bin` và JSON sang `experiments/raw/<run_id>/` trong repo chính. Giữ `.wire` để xem lại lỗi truyền. Dùng 480.000 mẫu mặc định cho cửa sổ tone 1 kHz trong 30 s. Với T04–T06, có thể đặt `--samples` theo bội 256 và điều chỉnh `--timeout-s`. Thay COM7 bằng cổng thu thực tế và đặt `$captureMetadata` thành đường dẫn JSON từ lệnh capture.

```powershell
python experiments/tools/bench.py capture --test-id T03 --case micA_tone --port COM7 --setup setup.json --stem 20261128_T03_micA_adapterL30_run01
python experiments/tools/bench.py inspect --test-id T03 --case micA_tone_wav --metadata $captureMetadata --packing-shift 8 --packing-proof packing.json
```

Chọn shift sau khi đối chiếu với LA của chính capture đang giải mã. Lấy `capture_run_id` từ `run_id` trong JSON capture và sao chép `raw_sha256`, `firmware_commit`. Trong `packing.json`, thêm `trace_file` (đường dẫn tương đối tính từ proof) và `trace_sha256`. Trong mảng `pairs`, mỗi cặp ghi các trường sau.

| Trường | Cách lấy |
|---|---|
| `raw_byte_offset` | Vị trí byte từ đầu file `.bin`, bắt đầu từ 0 và chia hết cho 4. |
| `sequence` | Sequence uint32 của packet `I2S1` chứa từ đó, lấy từ `.wire`. Raw chỉ chứa payload của các packet hợp lệ đã giữ, nên dùng `first_sequence` và `sequence_gaps` để định vị khi có khoảng trống. |
| `dma_word_hex` | Chuỗi hex biểu diễn nguyên từ 32 bit little-endian tại offset. |
| `la_signed24` | Giá trị signed 24 bit đọc độc lập từ word WS/SD tương ứng trên trace. |

Chọn cả mẫu âm và dương đủ để xác định duy nhất shift. Proof cũ cần bổ sung thông tin từ capture gốc trước khi dùng lại. WAV là PCM16 mono 16 kHz, lấy 16 bit cao từ mẫu đã giải mã với 1 count = 2⁻¹⁵ FS. Raw giữ nguyên từ DMA và thang mẫu giải mã 24 bit là 2⁻²³ FS/count. Nếu transport lỗi, xem metadata trước khi nghe WAV vì công cụ nối các mẫu nhận được qua khoảng trống.

## T04–T06 · Phân tích

- **T04** thu và chạy `inspect --test-id T04` cho từng tần số trong lưới Phase 1. Tháo/lắp lại ít nhất 3 lần. Lập `sweep.csv` với các cột `mount,frequency_hz,metadata,reference_amplitude_rms,reference_unit,reference_file,quality`. Dùng JSON từ `inspect`, giữ file đo tham chiếu cùng điều kiện và cùng đơn vị RMS. Đặt `quality=OK` cho điểm đủ tín hiệu, hoặc `WEAK`/`CLIPPED` khi nguồn yếu hoặc clip. Đường dẫn tương đối tính từ CSV. Công cụ xuất từng lần gá và đánh dấu cảnh báo G2 trong vùng 20–60 Hz.
- **T05/T06** thu ON/OFF thành hai capture cùng số mẫu, gain, vị trí gá và môi trường. Chạy `inspect` với đúng ID trước khi tính SNR. Ghi đặc trưng S1/S2 hoặc chu kỳ thở qua các lần gá bên cạnh chỉ số SNR. Với `P_on <= P_noise` hoặc `P_noise <= 0`, SNR để trống với trạng thái `BLOCKED`.

Đặt `$onMetadata` và `$offMetadata` thành đường dẫn JSON từ các lượt `inspect` tương ứng.

```powershell
python experiments/tools/bench.py sweep --test-id T04 --case adapterL30 --table sweep.csv
python experiments/tools/bench.py snr --test-id T05 --case heart_micA --on $onMetadata --off $offMetadata
```

Kiểm pipeline host trước khi có fixture.

```powershell
python experiments/tools/check_bench.py
```

Host dùng Python 3.10 với NumPy 2.0.2, SciPy 1.15.3 và pySerial 3.5. Mã thoát `0` là PASS, `1` là FAIL, `2` là BLOCKED. `check_bench.py` chạy dữ liệu giả lập và xuất manifest `TOOL_CHECK`.
