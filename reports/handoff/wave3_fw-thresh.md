# Handoff Wave 3 · fw-thresh

D31 áp dụng cho VBAT đã hiệu chuẩn, quy về đầu vào LDO. Khi khởi động, firmware dùng giá trị nhỏ nhất của ba lần đọc. Dưới 4.000 mV là STOP, 4.000–4.100 mV là WARN, trên 4.100 mV là NORMAL. Khi đang thu, ba lần đọc liên tiếp dưới 4.000 mV chốt STOP. Ba lần đọc liên tiếp từ 4.100 mV trở xuống chuyển NORMAL → WARN nếu chưa chốt STOP. WARN → NORMAL cần ba lần đọc liên tiếp từ 4.150 mV trở lên. Chọn 4.150 mV để giữ biên hồi 50 mV của fw-power và tránh đổi trạng thái khi áp dao động sát 4.100 mV. Chu kỳ đọc danh định là 100 ms.

Lỗi ADC chốt STOP ngay. Khi STOP, firmware kết thúc phiên thu. Hồi lên 4.300 mV trong cùng phiên vẫn giữ STOP. Sau reset, firmware đánh giá nguồn lại từ đầu theo D26. [D31](../../decisions/DECISIONS.md#L34) · [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild#L58) · [Máy trạng thái](../../firmware/capture_i2s/main/battery_state.c) · [Vòng thu](../../firmware/capture_i2s/main/capture.c#L149).

## Tái lập

Chạy từ gốc worktree trong PowerShell mới. Python host cần NumPy, SciPy và pySerial. Chạy Python host trước khi kích hoạt môi trường ESP-IDF. Thư mục build và `sdkconfig` mới nằm trong mỗi run. Khi dùng lại `sdkconfig` cũ, kiểm tra các giá trị đã lưu vì ESP-IDF ưu tiên chúng hơn mặc định Kconfig. Test C lấy các hằng số cấu hình từ header sinh bởi ESP-IDF và đối chiếu với các trạng thái kỳ vọng viết theo D31.

```powershell
$root = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $root ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_TOOL_CHECK_fw_thresh')
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
python experiments/tools/check_bench.py
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'
$fw = 'firmware/capture_i2s'
python $idf --version
python $idf -C $fw -B "$run/build" -D "SDKCONFIG=$run/sdkconfig" build
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" -I "$run/build/config" `
    "$fw/main/battery_state.c" "$fw/tests/check_battery_state.c" -o "$run/battery_state.exe"
& "$run/battery_state.exe"
python -m esptool --chip esp32s3 image-info "$run/build/capture_i2s.bin"
Get-FileHash "$run/build/capture_i2s.bin" -Algorithm SHA256
```

Lượt 2 lưu `reproduce.ps1` và `record_manifest.py`. Gọi `powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File <reproduce.ps1> -RunRoot $root`, rồi gọi `python <record_manifest.py> <thư_mục_run_mới>` để ghi metrics và manifest SHA256 cho lượt mới.

## Kết quả

Hai lượt chính dùng ESP-IDF v6.1.1 tại commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`, Xtensa GCC 15.2.0, MinGW GCC 6.3.0, Python 3.10.11 và esptool 5.7.0. Các manifest chứa lệnh, phiên bản công cụ, snapshot nguồn và SHA256 của đầu vào, log, cấu hình và ảnh firmware.

- Lượt 1 · `20261128T141424Z_TOOL_CHECK_fw_thresh`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141424Z_TOOL_CHECK_fw_thresh/manifest.json>) · [CSV C](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141424Z_TOOL_CHECK_fw_thresh/battery_state.csv>) · [Manifest Python](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141427Z_TOOL_CHECK_bench_fw/manifest.json>).
- Lượt 2 · `20261128T141923Z_TOOL_CHECK_fw_thresh`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141923Z_TOOL_CHECK_fw_thresh/manifest.json>) · [CSV C](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141923Z_TOOL_CHECK_fw_thresh/battery_state.csv>) · [Manifest Python](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141926Z_TOOL_CHECK_bench_fw/manifest.json>).

Lượt chuẩn bị `20261128T141157Z_TOOL_CHECK_fw_thresh` bị treo khi chuyển hướng toàn bộ luồng lúc dot-source `export.ps1`. Đã giữ manifest BLOCKED và kích hoạt trực tiếp trong hai lượt chính. Lượt 1 sinh đủ kết quả build và test. Bước đóng gói manifest PowerShell của lượt đó chưa kết thúc, nên manifest được lập lại từ tệp kết quả đã sinh bằng `record_manifest.py`.

| ID | Giá trị mỗi lượt | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| D31 · Ngưỡng STOP / trên của WARN / hồi từ WARN | 4.000 / 4.100 / 4.150 | mV VBAT | TOOL_CHECK | PASS cấu hình sinh mới và test biên |
| D31/D26 · Máy trạng thái | 54/54 trong 10 ca | bước | TOOL_CHECK | PASS biên, debounce, hồi áp và lỗi ADC |
| D26 · PWR1 / pipeline | 25 | metric | TOOL_CHECK | PASS kiểm thử tổng hợp. Ca SNR có công suất ON bằng OFF trả BLOCKED theo kỳ vọng |
| FW · Ảnh app ESP32-S3 | 224.016 | byte | BUILD_PASS | PASS clean build và esptool image-info |
| C07/T01–T03/T10 · Phần cứng | — | — | HARDWARE_TEST | NOT_RUN, chờ board và đồ gá |

Hậu kiểm tính lại SHA256 cho 46 mục mỗi manifest. Snapshot nguồn, `sdkconfig`, header sinh và 54 bước test C trùng nhau. Cả 25 metric Python trùng sau khi bỏ cột đường dẫn. Hai ảnh app khác 67 byte trong giờ biên dịch, SHA256 ELF, checksum và digest ảnh. Mọi byte còn lại trùng. [Đối chiếu hai lượt và hash datasheet](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T141923Z_TOOL_CHECK_fw_thresh/replay_comparison.json>).

| Ảnh app | SHA256 |
|---|---|
| Lượt 1 | `ff3dd41eba88c06142b063136d2eefad9a5132fced4d7b78d41329c163ace751` |
| Lượt 2 | `4c69d0291fa4f435a17030e645f74b7659b6eded0deb3646c9695c9862bdc8a9` |

## Tự kiểm

| Mục đối chiếu | Kiểm tra và bằng chứng |
|---|---|
| D31 · Sai dấu hoặc lệch một mV tại biên | Boot kiểm 3.999 / 4.000 / 4.100 / 4.101 mV. Khi thu, mẫu đúng 4.000 mV đặt lại chuỗi đếm STOP. Mẫu 4.100 mV được tính vào chuỗi chuyển WARN. Ba mẫu 4.101 mV vẫn giữ WARN khi đang hồi. Kiểm 4.149 / 4.150 / 4.151 mV và đặt lại chuỗi hồi khi có mẫu dưới 4.150 mV. [Test C](../../firmware/capture_i2s/tests/check_battery_state.c#L52). |
| D26 · Chốt STOP bị mất khi hồi áp hoặc khi ADC báo lỗi | Sụt áp liên tục từ NORMAL và WARN, rồi hồi 4.300 mV. Mô phỏng ADC lỗi khi boot, khi đang NORMAL và khi đang WARN. Đọc luồng thực từ preflight trước khi bật I²S và từ nhánh disable I²S → gửi STOP → thoát phiên thu. Cần bench để kiểm reset, tốc độ dừng và thời gian UART gửi hết. [Test C](../../firmware/capture_i2s/tests/check_battery_state.c#L59) · [capture.c](../../firmware/capture_i2s/main/capture.c#L149). |
| D23/D28 · Nhầm điện áp tại ADC với VBAT hoặc nhầm chân | Tính độc lập với cầu chia 120/47 kΩ. Các mốc 4.000 / 4.100 / 4.150 mV tại VIN tương ứng 1.125,75 / 1.153,89 / 1.167,96 mV tại GPIO1/ADC1_CH0, trong dải ATTEN2 0–1.600 mV. Đối chiếu GPIO1 tại bảng 2-8 và điều kiện 100 nF, DC, 25 °C, Wi-Fi tắt tại bảng 5-6 của datasheet SoC v2.2 tr.24, 66. Đọc lại nhánh calibration và quy đổi 16 mẫu. Sai số động, nhiễu và dung sai phần cứng chờ bench. [battery_adc.c](../../firmware/capture_i2s/main/battery_adc.c#L61) · [C07](../../hardware/schematic/reset_power_notes/C07_adc_error_budget.md). |
| Brief §0, §4 · Nhầm target, pin I²S hoặc định dạng stream | Đối chiếu `esp32s3` trong sdkconfig và esptool, GPIO4/5/6, cấu hình Philips 16 kHz và hai slot 32 bit trong capture. Đối chiếu GPIO module và INMP441 24 bit signed, 64 BCLK/frame, tức 1,024 MHz danh định. Python kiểm WAV PCM16, mẫu, sequence, CRC, mất frame, clipping và các sự kiện PWR1. Clock và packing DMA trên board chờ T02–T03. [capture.c](../../firmware/capture_i2s/main/capture.c#L156) · [check_bench.py](../../experiments/tools/check_bench.py#L209). |
| Brief §7–8 · Đầu ra, tái lập và mức bằng chứng | Hai môi trường build sạch dùng thư mục run riêng. Đối chiếu hash, CSV máy trạng thái, metric pipeline và ảnh firmware như bảng kết quả. Gói xuất binary, CSV, JSON và log. Do pdftoppm báo thiếu font, đã render lại bằng PyMuPDF 1.28.2 và mở từng PNG của SoC v2.2 tr.24, 66, WROOM-1 v1.8 tr.11–12 và INMP441 Rev.1.1 tr.11. Bảng chân, dải mV, sơ đồ mic và đơn vị đều đọc được. PDF cục bộ có chữ ký `%PDF` và lấy từ `references/datasheets/` của repo chính. |

Đã rà `3900`, `4000`, `4050` và cách ghi theo V trong firmware, tools, README và handoff. `4000` ở Kconfig và test là biên STOP mới. Handoff fw-power có dẫn chiếu D31 ngay đầu tài liệu để nhận diện các lệnh và bằng chứng D24 lịch sử. Các mô hình và tài liệu phần cứng trước D31 còn mốc cũ trong `wave3_power-budget`, `wave3_power-reset`, `wave3_hw-handoff`, `wave3_sch-redraw` và `hardware/handoff/README.md`. Bằng chứng của các run đó gắn với điều kiện đã ghi khi chạy. Máy trạng thái và bộ parser dùng mã dự án từ commit `7662364694ed20f43dc708b61e640af254480895`; không lấy mã từ `references/upstream/`.

## Điểm mở và bàn giao coordinator

- Ghi D31 đã triển khai trong STATUS/SESSION_STATE, kèm BUILD_PASS và TOOL_CHECK. Nếu cần bổ sung D31 trong DECISIONS, ghi mặc định hồi WARN → NORMAL từ 4.150 mV, ba lần đọc liên tiếp theo chu kỳ danh định 100 ms. Đồng bộ tài liệu phần cứng hiện hành với D31 khi bàn giao.
- C07/T01/T10 chờ phần cứng. Sau G0, đo đồng thời VIN tại LDO và ADC bằng nguồn chuẩn quanh 4.000 / 4.100 / 4.150 mV, kiểm thêm tải xung, sụt và hồi áp, reset và thời gian flush UART. Đo clock/packing thực ở T02–T03. Chốt phần bảo vệ nguồn dựa trên VIN và 3V3 thực khi tải thay đổi.
