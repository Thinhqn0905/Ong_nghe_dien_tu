# Firmware thu I²S V2

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`capture_i2s/`](capture_i2s) | Dự án ESP-IDF đích `esp32s3` |
| [`capture.c`](capture_i2s/main/capture.c), [`capture_backend.c`](capture_i2s/main/capture_backend.c), [`capture_profile.c`](capture_i2s/main/capture_profile.c) | Giám sát pin, gửi frame UART1 và chạy vòng đời driver cho backend được chọn khi build |
| [`battery_adc.c`](capture_i2s/main/battery_adc.c), [`battery_state.c`](capture_i2s/main/battery_state.c) | Đọc VIN qua ADC và quyết định cảnh báo/dừng thu |
| [`tests/check_battery_state.c`](capture_i2s/tests/check_battery_state.c) | Kiểm trạng thái pin phía host |

## Build và kiểm thử

Chạy từ gốc worktree trong PowerShell. Dùng ESP-IDF v6.1.1 và Python 3.10 cho các script host. Script đặt build và `sdkconfig` riêng cho hai backend, chạy test ngưỡng pin và sinh fixture từ header C của từng cấu hình. [Lệnh Gate D](../reports/handoff/v2_w1-fw.md)

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_D_GATE_fw'
New-Item -ItemType Directory $run | Out-Null
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench.py
py -3.10 experiments/tools/check_bench_v2.py --case pcm1808
py -3.10 simulation/python/regress_all.py
```

## Giao diện backend

<<<<<<< HEAD
| Thuộc tính | `INMP441_I2S` (mặc định) | `ICS40730_ADC_I2S` (Gate C1) |
|---|---|---|
| Vai trò | ESP32-S3 master, INMP441 slave | ESP32-S3 master, PCM1808 slave với MD1 = MD0 = FMT = 0 |
| I²S | Philips, 16 kHz, BCLK 1,024 MHz, 2 slot × 32 bit, 24 bit có nghĩa | Cùng định dạng Philips, lấy dữ liệu PCM1808 qua DOUT |
| GPIO từ ESP32-S3 | 4 BCLK, 5 WS, 6 DIN | 4 BCLK, 5 LRCK, 6 DIN, 8 MCLK cố định theo D-V2-09 |
| Kênh | Trái, L/R của mic nối GND | Trái, AFE nối VINL theo D-V2-08 |
| Khởi động | Bỏ 32 block đủ 256 mẫu, 512 ms | Phát MCLK trước, bật RX sau khoảng ngắn rồi bỏ tối thiểu 3,5 s theo block |

GPIO8 → SCKI cấp 4,096 MHz (256 Fs). Trong Kconfig, `CAPTURE_PCM1808_SETTLING_MS` mặc định 3500, làm tròn lên thành 219 block hay 56.064 mẫu. Gain AFE mặc định 20000 milli-dB (10×), có thể ghi đè cùng ID hiệu chuẩn. Các trường này dùng cho metadata. Tắt nguồn trước khi thay cartridge. [Kconfig](capture_i2s/main/Kconfig.projbuild) · [Trình tự cấp nguồn và clock ADC](../docs/v2/fw/capture_contract.md)
=======
Chọn lúc build trong `idf.py menuconfig` → **Bench capture** → **Capture backend**. Trong `sdkconfig`, `CONFIG_CAPTURE_BACKEND_INMP441=y` chọn `INMP441_I2S`, còn `CONFIG_CAPTURE_BACKEND_ICS40730=y` chọn `ICS40730_ADC_I2S (PCM1808, provisional)`. Lệnh Gate D dùng hai preset [INMP441](capture_i2s/sdkconfig.defaults.inmp441) và [PCM1808](capture_i2s/sdkconfig.defaults.pcm1808) để tái lập cả hai build. [Kconfig](capture_i2s/main/Kconfig.projbuild)

Để chọn và build tương tác, chạy trong PowerShell riêng rồi chọn backend ở `menuconfig`.

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
Set-Location firmware/capture_i2s
idf.py set-target esp32s3
idf.py menuconfig
idf.py build
```

| Thuộc tính | `INMP441_I2S` (mặc định) | `ICS40730_ADC_I2S` (provisional) |
|---|---|---|
| Vai trò | ESP32-S3 master, INMP441 slave | ESP32-S3 master, PCM1808 slave với MD1 = MD0 = FMT = 0 |
| I²S | Philips, 16 kHz, BCLK 1,024 MHz, 2 slot × 32 bit, 24 bit có nghĩa | Cùng định dạng Philips, lấy dữ liệu PCM1808 qua DOUT |
| GPIO tại ESP32-S3 | 4 BCLK, 5 WS, 6 DIN | 4 BCLK, 5 LRCK, 6 DIN, 8 MCLK theo D-V2-09 |
| Kênh | Trái, L/R của mic nối GND | Trái mặc định, chọn bằng `CAPTURE_PCM1808_CHANNEL` theo đầu vào ADC được nối |
| Warm-up | Bỏ 32 block đủ 256 sample, 512 ms | Bỏ 70 block đủ 256 sample, 1,12 s |

GPIO8 → SCKI cấp 4,096 MHz (256 Fs) theo D-V2-09. Đặt slot theo VINL/VINR thực tế, gain AFE (milli-dB) và ID hiệu chuẩn trong Kconfig. Gain và ID chỉ ghi metadata. Preset bỏ 1,12 s cho ADC. Với A1, dự trù ≥3,5 s để kiểm settling cả chuỗi theo hồ sơ bàn giao. Rail, clock và packing chờ đo. Tắt nguồn trước khi thay cartridge. [ICD](../hardware/handoff/08_pin_map_icd.md) · [Handoff firmware](../hardware/handoff/12_firmware_handoff.md)
>>>>>>> v2w/w5-docs

## Stream UART1

Dùng GPIO17 TX và GND chung với USB–TTL mức 3,3 V, 921600 baud 8N1. UART0 dùng cho log và mã nguyên nhân reset. Firmware chỉ khởi động phiên thu khi ESP-IDF báo bật nguồn hoặc reset ngoài. Ngưỡng VBAT theo D31, cầu chia 160/51 kΩ theo D32, settle ≥30 ms theo D36 và mức brownout danh định 2,98 V theo D35 ở cấu hình mặc định.

`I2S2` (INMP441) và `I2S3` (PCM1808) mang 256 từ DMA 32 bit mono mỗi frame, little-endian. Header lặp ở mỗi frame để có thể bắt đầu giữa luồng.

| Byte offset | Trường |
|---:|---|
| 0 | Bốn byte magic ASCII `I2S2` hoặc `I2S3` |
| 4 | Version u16 = 2/3, độ dài header u16 = 60/64 |
| 8 | Sequence u32, số mẫu u32, Fs u32 |
| 20 | Bốn byte: backend (1 INMP441, 2 ICS-40730), format (1 Philips 24/32 stereo), channel (0 trái, 1 phải), representation (1 DMA i32 little-endian) |
| 24 | Mã ADC ASCII 8 byte gồm NUL cuối (`INMP441` có ADC tích hợp, `PCM1808` là ADC rời) |
| 32 | i32 gain milli-dB (0 dB gain thêm ở INMP441, −100001 là chưa xác định), u32 calibration ID (0 nếu chưa hiệu chuẩn) |
| 40 | Bốn u32 tích lũy: overflow hàng đợi DMA, timeout DMA, block bỏ tại nguồn, short-read |
| 56 (I2S3) | u32 `settling_discarded_samples`, số mẫu startup trong các block đọc thành công đã bỏ |
| 56 / 60 | CRC32 tương thích zlib của toàn bộ header trước CRC nối tiếp payload |
| 60 / 64 | 1024 byte từ DMA, lưu cả byte đệm |

Timeout có thể đồng thời là short-read. Firmware bỏ cả block lỗi, tăng sequence sau warm-up và báo bộ đếm trong frame hợp lệ kế tiếp. Overflow ghi theo sự kiện driver, sample loss chưa xác định. Gap phía host có thể chứa block đã đếm tại nguồn. `PWR1` giữ định dạng Wave 3. Parser đọc cả bản ghi `I2S1` cũ.

<<<<<<< HEAD
Dùng `bench.py capture` để lưu `.wire`, raw DMA và JSON. Dùng `bench.py inspect` để xác minh packing với proof LA và xuất WAV. Shift 8 là dự kiến ở cả hai backend. Dùng PCM24 cho phân tích clipping, FFT và noise, PCM16 để nghe. [Quy trình thu](../docs/v2/fw/capture_contract.md)
=======
Dùng `bench.py capture` để lưu `.wire`, raw DMA và JSON, rồi `bench.py inspect` với proof LA của cùng capture. Shift 8 là dự kiến ở cả hai backend. V2 xuất PCM24 để phân tích và PCM16 để nghe, dùng hệ số 32768 phía âm và 32767 phía dương, làm tròn đến mã gần nhất với điểm giữa về mã chẵn. Mặc định dither tắt. [Hợp đồng capture](../docs/v2/fw/capture_contract.md) · [Quy trình thu V2](../experiments/README.md#bench-v2)
>>>>>>> v2w/w5-docs
