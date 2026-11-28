# Firmware thu I²S V2

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`capture_i2s/`](capture_i2s) | Dự án ESP-IDF đích `esp32s3` |
| [`capture.c`](capture_i2s/main/capture.c), [`capture_backend.c`](capture_i2s/main/capture_backend.c), [`capture_profile.c`](capture_i2s/main/capture_profile.c) | Giám sát pin, gửi frame UART1 và chạy vòng đời driver cho backend được chọn khi build |
| [`battery_adc.c`](capture_i2s/main/battery_adc.c), [`battery_state.c`](capture_i2s/main/battery_state.c) | Đọc VIN qua ADC và quyết định cảnh báo/dừng thu |
| [`tests/check_battery_state.c`](capture_i2s/tests/check_battery_state.c) | Kiểm trạng thái pin phía host |

## Build và kiểm thử

Chạy từ gốc worktree trong PowerShell. Script đặt build và `sdkconfig` riêng cho hai backend, chạy test ngưỡng pin và sinh fixture từ header C của từng cấu hình.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_D_GATE_fw'
New-Item -ItemType Directory $run | Out-Null
powershell -NoProfile -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench.py
```

## Giao diện backend

| Thuộc tính | `INMP441_I2S` (mặc định) | `ICS40730_ADC_I2S` (provisional) |
|---|---|---|
| Vai trò | ESP32-S3 master, INMP441 slave | ESP32-S3 master, PCM1808 slave với MD1 = MD0 = FMT = 0 |
| I²S | Philips, 16 kHz, BCLK 1,024 MHz, 2 slot × 32 bit, 24 bit có nghĩa | Cùng định dạng Philips, lấy dữ liệu PCM1808 qua DOUT |
| GPIO từ ESP32-S3 | 4 BCLK, 5 WS, 6 DIN | 4 BCLK, 5 LRCK, 6 DIN, 8 MCLK ứng viên |
| Kênh | Trái, L/R của mic nối GND | Trái mặc định, chọn bằng `CAPTURE_PCM1808_CHANNEL` theo đầu vào ADC được nối |
| Warm-up | Bỏ 32 block đủ 256 sample, 512 ms | Bỏ 70 block đủ 256 sample, 1,12 s |

GPIO8 → SCKI cấp 4,096 MHz (256 Fs). Ghi cấu hình pin ứng viên, gain AFE (milli-dB) và ID hiệu chuẩn bằng [Kconfig](capture_i2s/main/Kconfig.projbuild). Gain và ID hiệu chuẩn chỉ mô tả thiết lập. Chờ Gate C1 để chốt pin, rail và đầu vào ADC. Tắt nguồn trước khi thay cartridge.

## Stream UART1

Dùng GPIO17 TX và GND chung với USB–TTL mức 3,3 V, 921600 baud 8N1. UART0 dùng cho log và mã nguyên nhân reset. Firmware chỉ khởi động phiên thu khi ESP-IDF báo bật nguồn hoặc reset ngoài. Ngưỡng VBAT theo D31, cầu chia 160/51 kΩ theo D32, settle ≥30 ms theo D36 và mức brownout danh định 2,98 V theo D35 ở cấu hình mặc định.

`I2S2` little-endian mang 256 từ DMA 32 bit mono mỗi frame. Header lặp ở mỗi frame để có thể bắt đầu giữa luồng. Header có bố cục sau.

| Byte offset | Trường |
|---:|---|
| 0 | Bốn byte magic ASCII `I2S2` |
| 4 | Version u16 = 2, độ dài header u16 = 60 |
| 8 | Sequence u32, số mẫu u32, Fs u32 |
| 20 | Bốn byte: backend (1 INMP441, 2 ICS-40730), format (1 Philips 24/32 stereo), channel (0 trái, 1 phải), representation (1 DMA i32 little-endian) |
| 24 | Mã ADC ASCII 8 byte gồm NUL cuối (`INMP441` có ADC tích hợp, `PCM1808` là ADC rời) |
| 32 | i32 gain milli-dB (0 dB gain thêm ở INMP441, −100001 là chưa xác định), u32 calibration ID (0 nếu chưa hiệu chuẩn) |
| 40 | Bốn u32 tích lũy: overflow hàng đợi DMA, timeout DMA, block bỏ tại nguồn, short-read |
| 56 | CRC32 tương thích zlib của byte 0–55 nối tiếp payload |
| 60 | 1024 byte từ DMA, lưu cả byte đệm |

Timeout có thể đồng thời là short-read. Firmware bỏ cả block lỗi, tăng sequence sau warm-up và báo bộ đếm trong frame hợp lệ kế tiếp. Overflow ghi theo sự kiện driver, sample loss chưa xác định. Gap phía host có thể chứa block đã đếm tại nguồn. `PWR1` giữ định dạng Wave 3. Parser đọc cả bản ghi `I2S1` cũ.

Dùng `bench.py capture` để lưu `.wire`, raw DMA và JSON. Dùng `bench.py inspect` để xác minh packing với proof LA và xuất PCM16. Shift 8 là dự kiến ở cả hai backend. Sau giải mã signed 24 bit, PCM16 chia cho 256, làm tròn xuống và bão hòa trong [−32768, 32767]. Phân tích clipping, FFT và noise tiếp tục dùng mẫu 24 bit. [Quy trình thu](../experiments/README.md)
