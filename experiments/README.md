# Thu và phân tích bench Phase 1

## Chuẩn bị trên phantom

1. Sau G0, xác nhận pin map của mẫu thật và L/R nối GND. Chạy T01 với scope trước khi thu, ghi rail, EN, ripple, nguồn và revision. Trong T02, lưu trace BCLK/WS/SD để kiểm 1.024 MHz, 16 kHz, 64 BCLK mỗi frame và trễ Philips 1 bit. Ghi ID và lô mic, adapter, chiều dài ống, lực/điểm đặt và khoảng cách đến nguồn.
2. Dự án `firmware/capture_i2s/` nhắm ESP32-S3, ESP-IDF v5.4.2 và flash 8 MB. Trong môi trường ESP-IDF, chạy `idf.py -C firmware/capture_i2s menuconfig`, `idf.py -C firmware/capture_i2s build` và `idf.py -C firmware/capture_i2s -p COM<NẠP> flash`. Mục **Bench capture** đặt BCLK/WS/SD mặc định GPIO4/5/6 và UART1 TX mặc định GPIO17. Xác nhận các chân theo G0 trước khi nối.
3. Nối UART1 TX vào RX của USB–UART mức 3.3 V và nối chung GND. Stream 921600 baud, 8N1, không flow control. Dùng cổng COM của bộ chuyển cho host và cổng console riêng để xem log. Reset board trước mỗi lần thu để bắt đầu với bộ đếm DMA mới. Giữ tone hoặc trạng thái ON/OFF ổn định suốt cửa sổ. Chỉ dùng USB và thiết bị lab khi thử trên phantom.

Mỗi packet little-endian có `I2S1 | seq_u32 | count_u32 | dma_overflows_u32 | crc_u32 | count × int32`. CRC-32/ISO-HDLC tính trên 16 byte đầu cộng payload. `count=256`, sequence quay vòng modulo 2³². Firmware đọc hai slot 32 bit từ DMA và gửi nguyên từ slot trái. Giao thức dùng các API [I²S](https://docs.espressif.com/projects/esp-idf/en/v5.4.2/esp32s3/api-reference/peripherals/i2s.html) và [UART](https://docs.espressif.com/projects/esp-idf/en/v5.4.2/esp32s3/api-reference/peripherals/uart.html) của ESP-IDF.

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

Đặt cùng stem theo §13 cho `.bin`, `.json`, `.wire` và `.wav`. Công cụ in đường dẫn run có manifest, log và metrics. Capture bench sao lưu `.bin` và JSON sang `experiments/raw/<run_id>/` trong repo chính. Giữ `.wire` để xem lại lỗi truyền. Dùng 480.000 mẫu mặc định cho cửa sổ tone 1 kHz trong 30 s. Với T04–T06, có thể đặt `--samples` theo bội 256 và điều chỉnh `--timeout-s`.

```powershell
python experiments/tools/bench.py capture --test-id T03 --case micA_tone --port COM7 --setup setup.json --stem 20261128_T03_micA_adapterL30_run01
python experiments/tools/bench.py inspect --test-id T03 --case micA_tone_wav --metadata <duong-dan-JSON-capture> --packing-shift 8 --packing-proof packing.json
```

Chỉ dùng shift 8 sau khi so khớp với LA. Trong `packing.json` ghi `firmware_commit`, `trace_file`, `trace_sha256` và `pairs`, mỗi cặp có `dma_word_hex` và `la_signed24`. Lấy từ cùng word WS/SD và từ DMA tương ứng, có cả mẫu âm và dương đủ để xác định duy nhất shift. Kiểm tra lại khi firmware hoặc cấu hình I²S thay đổi. WAV là PCM24 mono với scale 1 count = 2⁻²³ FS. Nếu transport lỗi, xem metadata trước khi nghe WAV vì công cụ nối các mẫu nhận được qua khoảng trống.

## T04–T06 · Phân tích

- **T04** thu và chạy `inspect --test-id T04` cho từng tần số trong lưới Phase 1. Tháo/lắp lại ít nhất 3 lần. Lập `sweep.csv` với các cột `mount,frequency_hz,metadata,reference_amplitude_rms,reference_unit,reference_file,quality`. Dùng JSON từ `inspect`, giữ file đo tham chiếu cùng điều kiện và cùng đơn vị RMS. Đặt `quality=OK` cho điểm đủ tín hiệu, hoặc `WEAK`/`CLIPPED` khi nguồn yếu hoặc clip. Đường dẫn tương đối tính từ CSV. Công cụ xuất từng lần gá và đánh dấu cảnh báo G2 trong vùng 20–60 Hz.
- **T05/T06** thu ON/OFF thành hai capture cùng số mẫu, gain, vị trí gá và môi trường. Chạy `inspect` với đúng ID trước khi tính SNR. Ghi đặc trưng S1/S2 hoặc chu kỳ thở qua các lần gá bên cạnh chỉ số SNR. Với `P_on <= P_noise` hoặc `P_noise <= 0`, SNR để trống với trạng thái `BLOCKED`.

```powershell
python experiments/tools/bench.py sweep --test-id T04 --case adapterL30 --table sweep.csv
python experiments/tools/bench.py snr --test-id T05 --case heart_micA --on <JSON-inspect-ON> --off <JSON-inspect-OFF>
python experiments/tools/check_bench.py
```

Host dùng Python 3.10 với NumPy 2.0.2, SciPy 1.15.3 và pySerial 3.5. Mã thoát `0` là PASS, `1` là FAIL, `2` là BLOCKED. `check_bench.py` chạy dữ liệu giả lập và xuất manifest `TOOL_CHECK`.
