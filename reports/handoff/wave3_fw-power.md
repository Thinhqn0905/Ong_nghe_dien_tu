# Handoff Wave 3 · fw-power

Các lệnh tái lập và kết quả dưới đây thuộc phiên bản D24 tại thời điểm bàn giao fw-power. Cấu hình D31 hiện hành và cách chạy kiểm tra host với `sdkconfig.h` sinh từ bản build sạch nằm trong [handoff fw-thresh](wave3_fw-thresh.md).

Firmware ESP32-S3 kiểm tra VBAT trước khi bật I²S và trong lúc thu. Khi xác nhận STOP, firmware dừng I²S, gửi trạng thái qua UART1 và kết thúc tác vụ thu. Hồi áp trong cùng phiên cấp nguồn không chạy lại tác vụ. C07 vẫn **PENDING_HARDWARE** vì chốt STOP chỉ có hiệu lực trong RAM. Khi MCU reset, firmware đánh giá VBAT lại từ đầu.

## Đối chiếu yêu cầu

| ID | Đối chiếu và bằng chứng |
|---|---|
| D23 · ADC | GPIO1 được ESP-IDF ánh xạ và kiểm đúng ADC1_CH0. `adc_oneshot` + `adc_cali`, atten 6 dB. Ưu tiên curve fitting. Nếu không được hỗ trợ, thử line fitting khi target có API đó và báo qua UART0. Trên ESP32-S3, lỗi khởi tạo/hiệu chuẩn dẫn tới STOP với giá trị VBAT không hợp lệ. [battery_adc.c](../../firmware/capture_i2s/main/battery_adc.c#L14), datasheet SoC v2.2 trang 24, 66 và [API hiệu chuẩn Espressif v6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/adc/adc_calibration.html). |
| D23 · Thời gian và hệ số | Chờ ít nhất 20 ms sau cấu hình ADC, cộng một tick để bù pha tick. Mỗi lần đọc lấy trung bình 16 lần chuyển đổi đã hiệu chuẩn, nhân `167/47` và làm tròn đến mV VBAT. Kconfig đặt R trên/dưới 120/47 kΩ, settle 20 ms, chu kỳ danh định 100 ms. Thiết kế D23 lấy áp sau công tắc ở VIN LDO và dùng tụ 100 nF tại nút ADC. [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild#L23), [đọc ADC](../../firmware/capture_i2s/main/battery_adc.c#L61), [kiểm áp lúc khởi động](../../firmware/capture_i2s/main/capture.c#L84). |
| D24/D26 · Khởi động | Dùng giá trị nhỏ nhất trong 3 lần đọc để quyết định. Cả 3 phải ≥3.900 mV mới bật I²S. Min từ 3.900 đến 4.000 mV khởi động ở WARN, min >4.000 mV khởi động ở NORMAL. Chọn điều kiện khởi động này để xác nhận nguồn đủ trước khi áp tải thu. [capture.c](../../firmware/capture_i2s/main/capture.c#L148), [battery_state.c](../../firmware/capture_i2s/main/battery_state.c#L5). |
| D24/D26 · Đang thu | 3 lần liên tiếp ≤4.000 mV chuyển NORMAL → WARN. 3 lần liên tiếp ≥4.050 mV chuyển WARN → NORMAL. 3 lần liên tiếp <3.900 mV chốt STOP từ cả hai trạng thái. Lỗi đo chốt STOP ngay. Giá trị mặc định 3 lần, 100 ms và biên hồi phục 50 mV là lựa chọn firmware để kiểm tiếp trên bench. Khi STOP, dừng tạo gói âm thanh và chờ UART1 gửi hết hàng đợi tối đa 100 ms. [battery_state.c](../../firmware/capture_i2s/main/battery_state.c#L13), [capture.c](../../firmware/capture_i2s/main/capture.c#L65), [vòng thu](../../firmware/capture_i2s/main/capture.c#L178). |
| D25 · Wi-Fi/BLE | `sdkconfig.defaults` tắt Wi-Fi và BT. CMake dùng `MINIMAL_BUILD`. Bằng chứng link kiểm danh sách component, archive trong map và symbol thực thi ELF. AP2112K-3.3 giữ CONDITIONAL theo D25. [sdkconfig.defaults](../../firmware/capture_i2s/sdkconfig.defaults), [CMake](../../firmware/capture_i2s/CMakeLists.txt). |
| D27/D28 · Pin và I²S | SCK/WS/SD = GPIO4/5/6, VBAT = GPIO1, UART1 TX = GPIO17, UART0 console TX/RX = GPIO43/44. Code chặn trùng chân, chân strap 0/3/45/46, PSRAM 35–37, USB 19/20 và console 43/44 trên các cấu hình capture. I²S Philips master RX, Fs 16 kHz, 2 slot 32 bit, trái khi L/R nối GND. Đối chiếu datasheet WROOM-1 v1.8 trang 11–12, INMP441 Rev.1.1 trang 11 và `components/soc/esp32s3/include/soc/uart_pins.h` của ESP-IDF. [capture.c](../../firmware/capture_i2s/main/capture.c#L108). |
| §4 · Pipeline | `I2S1` giữ cấu trúc frame và từ DMA 32 bit. Proof packing, WAV PCM16, sequence/gap/CRC tiếp tục được kiểm qua `check_bench.py`. Mẫu breakout HS1271V và packing DMA thực tế chờ T02–T03. [check_bench.py](../../experiments/tools/check_bench.py). |

### Trạng thái trên UART

`PWR1` dài 20 byte, little-endian theo `<4sIIII>`. Các trường lần lượt là magic, sequence của gói audio kế tiếp, VBAT mV, trạng thái và CRC32 của 16 byte đầu. Trạng thái 0/1/2 lần lượt là NORMAL/WARN/STOP, bit 8 đánh dấu khởi động. VBAT `0xFFFFFFFF` báo lỗi ADC và được parser ghi `null`. Firmware gửi lúc khởi động và khi đổi trạng thái. Nếu cần thu sự kiện khởi động, mở capture trước khi reset hoặc cấp nguồn.

Parser lưu `power_events` trong sidecar JSON. STOP trước audio trả BLOCKED. STOP giữa cửa sổ thu trả FAIL, giữ các mẫu đã nhận và wire gốc. Parser kết thúc khi đủ số frame yêu cầu, khi nhận STOP hợp lệ hoặc khi nhận dấu hiệu khởi động lại giữa cửa sổ. Các byte của `PWR1` nằm trong wire, còn raw giữ phần payload DMA. [bench_wire.py](../../experiments/tools/bench_wire.py#L11), [bench.py](../../experiments/tools/bench.py#L176).

## Tái lập

Chạy từ gốc worktree trên PowerShell. Chạy `check_bench.py` trước khi activate IDF. Venv IDF thiếu NumPy nên bước gọi gộp ban đầu dừng ở import. Hai lượt kiểm bên dưới đều chạy bằng Python host có NumPy/SciPy/pySerial.

```powershell
python experiments/tools/check_bench.py
$run = Join-Path 'E:/PROJECTS/ong_nghe_dien_tu/runs' (
    (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '_TOOL_CHECK_fw_power')
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
$fw = 'firmware/capture_i2s'
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" "$fw/main/battery_state.c" "$fw/tests/check_battery_state.c" -o "$run/battery_state.exe"
& "$run/battery_state.exe" | Set-Content -Encoding ascii "$run/battery_state.csv"
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'
python $idf --version
$idfArgs = @('-C', $fw, '-B', "$run/build", '-D', "SDKCONFIG=$run/sdkconfig")
python $idf @idfArgs build *> "$run/build.log"
python -m esptool --chip esp32s3 image-info "$run/build/capture_i2s.bin"
Get-FileHash "$run/build/capture_i2s.bin" -Algorithm SHA256
xtensa-esp-elf-nm --defined-only "$run/build/capture_i2s.elf"
```

## Kết quả và run

Các run nằm dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Mỗi manifest lưu đầu vào, đầu ra và SHA256. ESP-IDF v6.1.1 ở commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`, Xtensa GCC 15.2.0, MinGW GCC 6.3.0, Python 3.10.11.

- Build sạch lần 1 · `20261128T135440Z_TOOL_CHECK_fw_power`, SHA256 app `d24faf1066305acb5526642f1f7d9d54a6f7d7efba939d18f8a9f47d2b35b88a`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135440Z_TOOL_CHECK_fw_power/manifest.json>).
- Build sạch lần 2 · `20261128T135512Z_TOOL_CHECK_fw_power`, SHA256 app `358adb556328ce6f1e5f15072924c1760481ac03aa9d7586fe05df2eb3db68d3`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135512Z_TOOL_CHECK_fw_power/manifest.json>).
- Pipeline host · `20261128T135703Z_TOOL_CHECK_bench_fw` và `20261128T135734Z_TOOL_CHECK_bench_fw`. [Manifest lần 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135703Z_TOOL_CHECK_bench_fw/manifest.json>), [manifest lần 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135734Z_TOOL_CHECK_bench_fw/manifest.json>).
- Kiểm tái lập · `sdkconfig`, kết quả kiểm link và 35 dòng kiểm C giống từng byte. Cùng giá trị/trạng thái cho cả 25 metric bench khi bỏ cột đường dẫn. Hai ảnh app khác 70 byte, gồm 5 byte giờ compile, 32 byte hash ELF và 33 byte checksum/digest của ảnh. Phần còn lại giống từng byte. [Đối chiếu hai run](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135440Z_TOOL_CHECK_fw_power/replay_comparison.json>).

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| FW-PWR · Ảnh app | 224.016 × 2 | byte mỗi ảnh | BUILD_PASS | Hai build sạch và hai ảnh ESP32-S3 hợp lệ theo esptool. |
| D23 · Cấu hình đo | 6 / 16 / ≥20 | dB / lần chuyển đổi / ms | BUILD_PASS | PASS cấu hình. Settling, nhiễu và sai số ADC thực tế chờ bench. |
| D24/D26 · Máy trạng thái C | 35/35 | bước | TOOL_CHECK | PASS 8 ca, có hai biên, sụt áp rồi hồi và lỗi ADC. |
| D25 · Link RF | 0 / 0 / 0 | component / archive / symbol thực thi | BUILD_PASS | PASS kiểm Wi-Fi và BLE. |
| D26 · UART tổng hợp | 4 / 1 / 1 / 1 | trạng thái / lỗi ADC boot / lỗi CRC / boot khi đang thu | TOOL_CHECK | PASS parser. Case capture ngắt sớm giữ FAIL hoặc BLOCKED tương ứng. |
| C07/T10 · Phần cứng | — | — | — | PENDING_HARDWARE. |

## Tự kiểm

1. **Đảo hệ số hoặc lẫn đơn vị.** Tính độc lập `3.900 × 47/167 = 1.097,6 mV`, `4.000 × 47/167 = 1.125,7 mV`, `5.000 × 47/167 = 1.407,2 mV` tại đầu vào ADC. Cả ba nằm trong dải 0–1.600 mV của ATTEN2 trong bảng 5-6. Đối chiếu nhánh quy đổi ngược `167/47` và chia cho đủ 16 mẫu trước khi so ngưỡng VBAT. Với 120/47 kΩ và 100 nF lý tưởng, hằng số thời gian khoảng 3,38 ms. Bước áp 5 V còn sai lệch tương đương khoảng 13 mV VBAT sau 20 ms. Dung sai, tải ADC, xung áp và nhiễu cần đo trên mạch thực.
2. **Sai biên, sai debounce hoặc tự thu lại khi hồi áp.** Chạy C thuần của firmware trên host. Kiểm 3.899/3.900/4.000/4.001 mV khi boot, dao động quanh hai biên khi thu và quanh 4.050 mV khi hồi phục, rồi giữ STOP sau ba lần hồi tới 4.300 mV. Đối chiếu thứ tự kiểm trước khi bật I²S và thứ tự disable → báo STOP → kết thúc tác vụ. Chưa thử brownout/reset trên MCU.
3. **Sai chân hoặc thành phần RF bị kéo vào link.** So GPIO với `sdkconfig` sinh mới, bảng chân SoC/module, cấu hình UART mặc định và danh sách chân bị chặn. Đọc danh sách component, map và ELF của cả hai run. Kiểm SD lấy slot trái, 64 xung/frame. L/R nối GND, điện trở kéo xuống SD và tụ decoupling mic cần xác minh trên mẫu thật theo Fig. 7 của INMP441.
4. **Khung trạng thái làm mất mẫu hoặc giả STOP khi CRC sai.** Kiểm marker cắt qua biên đọc 4.096 byte, WARN/NORMAL chen giữa hai audio frame, STOP với dữ liệu dư trong cùng lần đọc, lỗi ADC lúc boot, CRC hỏng và cờ boot khi sequence sắp quay vòng. Đối chiếu chính xác payload DMA của ca STOP và chạy lại pipeline cũ.
5. **Kiểm trực quan và hồ sơ nguồn.** Gói firmware xuất binary, log, CSV và JSON. Đã render và mở từng ảnh của SoC trang 24/66, module trang 11/12 và INMP441 trang 11 để đọc cột pin, dải mV và sơ đồ nối mic. PDF lấy từ `references/datasheets/` repo chính, kiểm chữ ký `%PDF`, hash từng PDF trong manifest. Firmware dùng API công khai ESP-IDF.

## Điểm mở và bàn giao coordinator

- Cập nhật STATUS/SESSION_STATE với BUILD_PASS và TOOL_CHECK qua hai run sạch. D24 tiếp tục PROVISIONAL. D26/C07 giữ PENDING_HARDWARE. D25 giữ AP2112K-3.3 CONDITIONAL và chuyển số đo dòng đỉnh/trung bình, VIN/3V3, nhiệt độ cho phần cứng.
- Đồng bộ cầu chia phần cứng theo D23 trước khi nghiệm thu. Hai handoff `wave3_hw-handoff` và `wave3_schematic-src` còn ghi 36/10 kΩ. Với cầu chia đó, đầu vào 5.000 mV sẽ được firmware 120/47 kΩ đọc khoảng 3.862 mV theo hệ số danh định và có thể chốt STOP ngay lúc boot.
- Sau khi có board, đo đồng thời VIN và ADC ở 3,9/4,0 V, sau bật công tắc và khi tải I²S khởi động. So với đồng hồ chuẩn ở nhiều board, gồm vùng sai số 0,1 V theo D24. Dùng LA xác minh I²S thật sự dừng, UART báo STOP trước khi mất nguồn và raw/WAV giữ được phần đã thu. Thử sụt nhanh, hồi áp khi bỏ tải và reset do rail để quyết định có cần UVLO/latch phần cứng. Chốt STOP sau xác nhận phần mềm vẫn phụ thuộc MCU còn chạy và bên thu UART đã kết nối.
