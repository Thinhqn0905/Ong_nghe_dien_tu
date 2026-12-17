# Firmware thu âm ống nghe điện tử (`capture_i2s`, ESP32-S3)

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`capture_i2s/`](capture_i2s) | Dự án ESP-IDF v6.1.1 đích `esp32s3` |
| [`capture.c`](capture_i2s/main/capture.c), [`capture_backend.c`](capture_i2s/main/capture_backend.c), [`capture_profile.c`](capture_i2s/main/capture_profile.c) | Giám sát VBAT, phát frame (`I2S2`/`I2S3`/`I2S4`/`PWR1`) qua USB Serial-JTAG (mặc định, PCB v1) hoặc UART1 GPIO17 (breadboard) cho các backend đơn (`ics43434`, `inmp441`, `pcm1808`, `bench_ft2r`) |
| [`capture_dual.c`](capture_i2s/main/capture_dual.c), [`capture_dual_app.c`](capture_i2s/main/capture_dual_app.c), [`capture_dual_wire.c`](capture_i2s/main/capture_dual_wire.c) | Thu song song V3 (I2S0 Master + I2S1 Slave, DIN2 GPIO21) và xuất frame `I2S5` qua USB Serial-JTAG |
| [`capture_ble_app.c`](capture_i2s/main/capture_ble_app.c), [`ble_stetho.c`](capture_i2s/main/ble_stetho.c), [`dsp_sos.c`](capture_i2s/main/dsp_sos.c) | Backend BLE thời gian thực trên ESP32-S3 (NimBLE GATT server + bộ lọc IIR SOS Butterworth + decimate 8 kHz + khóa an toàn VBAT) |
| [`battery_adc.c`](capture_i2s/main/battery_adc.c), [`battery_state.c`](capture_i2s/main/battery_state.c) | Đọc VBAT qua ADC1_CH0 (GPIO1, cầu chia 160/51 kΩ) và máy trạng thái `NORMAL`/`WARN`/`STOP`/`BYPASS` |
| [`tests/build_gate_d.ps1`](capture_i2s/tests/build_gate_d.ps1) | Script Gate D build toàn bộ 6 preset ESP32-S3, kiểm tra Kconfig/ELF và chạy toàn bộ test C phía host (chạy độc lập trong worktree firmware hoặc đầy đủ trên nhánh `main`) |
| [`tests/check_dsp_sos.c`](capture_i2s/tests/check_dsp_sos.c), [`tests/check_battery_state.c`](capture_i2s/tests/check_battery_state.c), [`tests/capture_fixture.c`](capture_i2s/tests/capture_fixture.c), [`tests/dual_wire_fixture.c`](capture_i2s/tests/dual_wire_fixture.c) | Bộ test đơn vị và sinh fixture chuẩn C11 phía host |

## Cảm biến mặc định: TDK InvenSense ICS-43434 (DS-000069)

Firmware sử dụng **ICS-43434** làm micro MEMS số I²S mặc định (thay cho INMP441, vẫn giữ nhánh legacy `INMP441` để tương thích ngược):

- **Định dạng I²S**: Philips tiêu chuẩn, 24-bit bù hai căn trái trong khung 32-bit stereo (`64 × Fs` BCLK/WS), chân `L/R` nối `GND` (kênh trái, `slot = 0`).
- **Tần số lấy mẫu**: 16 kHz → `BCLK = 1,024 MHz`, tự động vào chế độ **Low-Power Mode** của ICS-43434 (`230 µA` điển hình, `64 dBA` SNR, thời gian thức dậy `< 20 ms` theo DS-000069).
- **Khởi động (warm-up)**: Bỏ `CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS` block đầu tiên (mặc định `16` block × 256 mẫu = `256 ms`, dư biên an toàn so với `< 20 ms` wake-up).
- **Chân I²S mặc định (ESP32-S3)**: `BCLK = GPIO4`, `WS = GPIO5`, `SD/DIN = GPIO6` (không cần MCLK).

## Danh sách 6 preset cấu hình (`sdkconfig.defaults.*`)

Chọn preset qua `-D SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.defaults.<preset>` hoặc cấu hình tương tác trong `idf.py menuconfig` → **Bench capture** → **Capture backend**.

| Preset | Tệp defaults | Backend Kconfig | Giao thức xuất | Cảm biến & cấu hình chính |
|---|---|---|---|---|
| `ics43434` *(mặc định)* | [`sdkconfig.defaults.ics43434`](capture_i2s/sdkconfig.defaults.ics43434) | `CAPTURE_BACKEND_ICS43434` | USB Serial-JTAG (`I2S2`, `PWR1`) | ICS-43434 (`backend=3`, `adc_mpn="ICS43434"`), GPIO4/5/6, warmup 16 block (256 ms), BT tắt |
| `inmp441` *(legacy)* | [`sdkconfig.defaults.inmp441`](capture_i2s/sdkconfig.defaults.inmp441) | `CAPTURE_BACKEND_INMP441` | USB Serial-JTAG (`I2S2`, `PWR1`) | INMP441 (`backend=1`, `adc_mpn="INMP441"`), GPIO4/5/6, warmup 32 block (512 ms), BT tắt |
| `pcm1808` | [`sdkconfig.defaults.pcm1808`](capture_i2s/sdkconfig.defaults.pcm1808) | `CAPTURE_BACKEND_ICS40730` | USB Serial-JTAG (`I2S3`, `PWR1`) | ICS-40730 + AFE + PCM1808 (`backend=2`, `adc_mpn="PCM1808"`), BCLK/WS GPIO4/5, DOUT PCM1808 → **GPIO21** (`CAPTURE_PCM1808_DIN_GPIO`, net `DIN_ANA` qua R7) + `MCLK = GPIO8` (4,096 MHz), settling **5 s** trên PCB v1 với R1 = 10k (313 block), gain metadata mặc định 20000 mB (10×) |
| `bench_ft2r` | [`sdkconfig.defaults.bench_ft2r`](capture_i2s/sdkconfig.defaults.bench_ft2r) | `CAPTURE_BACKEND_ICS40730` + `CAPTURE_VBAT_BENCH_BYPASS` | USB Serial-JTAG (`I2S4`, `PWR1`) | Như `pcm1808` nhưng bật bypass khóa VBAT **chỉ dùng cho fixture FT-2R cấp 3,30 V giới hạn dòng tại TP2** (pin và VOUT U2 đã cách ly); vẫn giữ brownout 2,98 V |
| `dual` | [`sdkconfig.defaults.dual`](capture_i2s/sdkconfig.defaults.dual) | `CAPTURE_BACKEND_DUAL` + `CAPTURE_DUAL_DIGITAL_ICS43434` | USB Serial-JTAG (`I2S5`) | Thu song song digital (mặc định ICS-43434 trên DIN1 GPIO6; có tùy chọn legacy INMP441) + analog PCM1808 trên DIN2 GPIO21 (MCLK GPIO8); lệnh USB `S` (dual), `D` (digital), `A` (analog), `Q` (dừng) |
| `ble` | [`sdkconfig.defaults.ble`](capture_i2s/sdkconfig.defaults.ble) | `CAPTURE_BACKEND_BLE` + `BT_ENABLED` + `BT_NIMBLE_ENABLED` | BLE GATT (NimBLE) | ICS-43434 trên GPIO4/5/6, bộ lọc SOS IIR thời gian thực (`raw`/`heart`/`lung`), 16 kHz hoặc decimate 8 kHz, tên thiết bị `StethoMonitor-S3`, `ATT_PREFERRED_MTU=247`, bảo vệ VBAT chủ động |

## Khớp phần cứng PCB v1 (`hardware/pcb_v1/Main_board`, 2026-12-16)

- PCB v1 chỉ đưa USB native (GPIO19/20) ra USB-C. GPIO17 (UART1 TX) và UART0 (GPIO43/44) không ra chân. Vì vậy backend đơn mặc định stream qua **USB Serial-JTAG** (`CAPTURE_STREAM_USB_SERIAL_JTAG`), console giữ ở UART0 để log không lẫn vào luồng nhị phân. Công cụ host mở cổng COM USB như cũ, baud bị bỏ qua. Chọn `CAPTURE_STREAM_UART1` khi dùng devkit/breadboard có USB-UART ở GPIO17.
- Không có host đọc USB thì gói bị bỏ sau 250 ms (tăng `dropped_packets`). `PWR1` không gửi được chỉ ghi cảnh báo, không reset chip.
- Preset `pcm1808` và `dual` bỏ 5 s đầu của kênh analog (`CAPTURE_PCM1808_SETTLING_MS=5000`). Cartridge PCB v1 đã đổi R1 sang 10k (R1·C2 = 0,22 s); SIM2-A (ngspice + model Microchip, Monte Carlo 600 mẫu) cho |VINL−VREF| < 5 mV sau tối đa 4,1 s, đã tính bộ lọc thông cao của PCM1808. Nếu board còn R1 = 100k thì phải đặt 18000.
- PCM1808 DOUT nối GPIO21 (`DIN_ANA`, R7 0R). GPIO6 là SD của ICS-43434 trên đầu nối U3.
- Pin map đã đối chiếu netlist: BCLK GPIO4, WS GPIO5, SD GPIO6, MCLK GPIO8, DIN_ANA GPIO21, VBAT GPIO1 (160k/51k), BOOT GPIO0, EN RC.

## Giao thức BLE GATT (`ble` preset)

Dịch vụ GATT 128-bit cho ESP32-S3 (NimBLE, `MAX_CONNECTIONS=1`, quảng bá UUID dịch vụ trong gói chính và tên thiết bị trong scan response):

| Thành phần | UUID 128-bit | Thuộc tính | Định dạng dữ liệu |
|---|---|---|---|
| **Service** | `57E70001-0000-1000-8000-00805F9B34FB` | Primary Service | Dịch vụ ống nghe điện tử (`StethoMonitor-S3`) |
| **Control** | `57E70002-0000-1000-8000-00805F9B34FB` | Write / Write No Response | Lệnh 1–4 byte: `0x01` START `[0x01, mode, rate, sensor]`, `0x02` STOP, `0x03` SET_MODE `[0x03, mode]`, `0x04` SET_GAIN `[0x04, gain_db_i8]`, `0x05` REQ_STATUS |
| **Audio** | `57E70003-0000-1000-8000-00805F9B34FB` | Notify | `[seq_u32_le (4B)][sample_index_u32_le (4B)][PCM16_LE[]]`, tự động chia mảnh `<= (ATT_MTU - 3 - 8)` byte chẵn |
| **Status** | `57E70004-0000-1000-8000-00805F9B34FB` | Read / Notify | UTF-8 JSON phát định kỳ mỗi 1 s và khi đổi trạng thái: `{"sensor":"ICS43434","mode":"heart","fs":16000,"enc":"pcm16","vbat_mv":...,"vbat_state":"NORMAL","seq":...,"drops":...,"clip":...,"mtu":...}` |

Tham số lệnh Control:
- `mode`: `0` = `raw` (DC blocker `r = 0.996`), `1` = `heart` (Butterworth bandpass bậc 2: 20–500 Hz), `2` = `lung` (Butterworth bandpass bậc 2: 50–2000 Hz).
- `rate`: `0` = 16 kHz, `1` = 8 kHz (lọc chống aliasing Butterworth LPF bậc 4 @ 3400 Hz trước khi decimate 2:1).
- `gain_db`: số nguyên có dấu `int8_t`, tự động kẹp trong `[-12, +24]` dB, bão hòa đối xứng PCM16 kèm bộ đếm `clip`.
- `sensor`: `0` = `ICS43434` (mặc định trên backend BLE).

## Build và kiểm thử độc lập (Windows PowerShell 5.1)

Dùng ESP-IDF v6.1.1, GCC (MinGW/MSYS2) cho unit test C11 phía host và Python 3.10. Luôn đặt thư mục build / run ngoài cây nguồn Git để giữ worktree sạch.

### 1. Chạy Gate D đầy đủ (tất cả 6 preset + toàn bộ test C phía host)

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$run = Join-Path $env:TEMP ('fw_gate_d_' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))
New-Item -ItemType Directory -Path $run | Out-Null
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
```

Để chỉ build một nhóm preset (ví dụ 3 preset chính `ics43434`, `dual`, `ble`):

```powershell
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run -Presets ics43434,dual,ble
```

Khi chạy trong worktree `firmware` độc lập (không có `experiments/tools/` hoặc `hardware/handoff/`), script tự động bỏ qua bước kiểm tra script ngoài repo và ghi chú vào log; khi gộp vào nhánh `main` đầy đủ, script tự động chạy cả `check_dual_capture.py` và `check_pcm1808_pins.py`.

### 2. Chạy riêng các unit test C11 phía host

```powershell
$tmp = Join-Path $env:TEMP 'fw_host_tests'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$fw = 'firmware/capture_i2s'

# 1) Bộ lọc DSP SOS (không phụ thuộc ESP-IDF)
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" "$fw/main/dsp_sos.c" "$fw/tests/check_dsp_sos.c" -o "$tmp/check_dsp_sos.exe" -lm
& "$tmp/check_dsp_sos.exe"

# 2) Máy trạng thái pin VBAT (dùng sdkconfig.h của preset đã build)
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" -I "$run/ics43434/build/config" "$fw/main/battery_state.c" "$fw/tests/check_battery_state.c" -o "$tmp/battery_state.exe"
& "$tmp/battery_state.exe"

# 3) Fixture header/slot UART1 (ics43434 hoặc inmp441)
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" -I "$run/ics43434/build/config" "$fw/main/capture_profile.c" "$fw/tests/capture_fixture.c" -o "$tmp/capture_fixture.exe"
& "$tmp/capture_fixture.exe" "$tmp/capture_fixture.bin"

# 4) Fixture encoder I2S5 dual-capture
$idfComp = 'E:/Espressif/esp-idf-v6.1.1/components'
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" -I "$run/dual/build/config" -I "$idfComp/esp_common/include" -I "$idfComp/esp_rom/include" "$fw/main/capture_dual_wire.c" "$fw/tests/dual_wire_fixture.c" -o "$tmp/dual_wire_fixture.exe"
& "$tmp/dual_wire_fixture.exe" "$tmp/encoder-fixture.wire"
```

### 3. Build một preset riêng lẻ hoặc cấu hình tương tác

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
. E:\Espressif\esp-idf-v6.1.1\export.ps1

$fw = (Resolve-Path 'firmware/capture_i2s').Path
$out = Join-Path $env:TEMP 'build_ble'
idf.py -C $fw -B "$out/build" -D "SDKCONFIG=$out/sdkconfig" -D "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.ble" set-target esp32s3
idf.py -C $fw -B "$out/build" -D "SDKCONFIG=$out/sdkconfig" -D "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.ble" build
```

Để build trên nhánh `main` đầy đủ kèm bộ kiểm thử Python:

```powershell
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench.py
py -3.10 experiments/tools/check_bench_v2.py --case pcm1808
py -3.10 experiments/tools/check_bench_v2.py --case ft2r --ft2r
py -3.10 simulation/python/regress_all.py
```

## Stream UART1 và an toàn nguồn (các preset đơn)

Dùng GPIO17 TX và GND chung với USB–TTL mức 3,3 V, 921600 baud 8N1. UART0 dùng cho log và mã nguyên nhân reset. Các preset đơn chỉ khởi động phiên thu khi ESP-IDF báo bật nguồn (`ESP_RST_POWERON`) hoặc reset ngoài (`ESP_RST_EXT`). Ngưỡng VBAT theo D31 (`STOP < 4000 mV`, `WARN <= 4100 mV`, hồi phục `>= 4150 mV`, debounce 3 lần đọc), cầu chia 160/51 kΩ theo D32, settle ≥ 30 ms theo D36 và brownout phần cứng 2,98 V theo D35.

`I2S2` (ICS-43434 / INMP441) và `I2S3` (PCM1808) mang 256 từ DMA 32-bit mono mỗi frame, little-endian. Header lặp ở mỗi frame để có thể đồng bộ giữa luồng.

| Byte offset | Trường |
|---:|---|
| 0 | Bốn byte magic ASCII `I2S2` hoặc `I2S3` |
| 4 | Version u16 = 2/3, độ dài header u16 = 60/64 |
| 8 | Sequence u32, số mẫu u32 (`256`), Fs u32 (`16000`) |
| 20 | Bốn byte: `backend` (`1` = INMP441, `2` = ICS-40730/PCM1808, `3` = ICS-43434), `format` (`1` = Philips 24/32 stereo), `channel` (`0` = trái, `1` = phải), `representation` (`1` = DMA i32 little-endian) |
| 24 | Mã ADC ASCII 8 byte (`ICS43434` đủ 8 ký tự, `INMP441\0`, `PCM1808\0`) |
| 32 | `i32 gain_mdb` (`0` ở mic số, `-100001` chưa xác định), `u32 calibration_id` (`0` chưa hiệu chuẩn) |
| 40 | Bốn `u32` tích lũy: overflow hàng đợi DMA, timeout DMA, block bỏ tại nguồn, short-read |
| 56 (`I2S3`) | `u32 settling_discarded_samples`, số mẫu startup đã bỏ |
| 56 / 60 | CRC32 tương thích zlib của toàn bộ header trước CRC nối tiếp payload |
| 60 / 64 | 1024 byte từ DMA (256 × 4 byte, giữ nguyên byte đệm) |

Khi bật bypass (`bench_ft2r`), firmware phát `I2S4` với header 72 byte: giữ offset 0–55, `settling_discarded_samples` ở offset 56, `vbat_bypass = 1` ở offset 60, `vbat_mv` ở offset 64 (`0xffffffff` khi ADC lỗi), CRC32 ở offset 68 và payload ở offset 72. Gói nguồn `PWR1` (20 byte) báo trạng thái pin khi khởi động và khi chuyển trạng thái (`0` = NORMAL, `1` = WARN, `2` = STOP, `3` = BYPASS; bit 8 là cờ boot).
