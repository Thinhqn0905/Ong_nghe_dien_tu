# Kiến trúc V2 · Hai đường thu, một giao diện DSP

**DESIGN_ASSUMPTION.** Giữ đầu nghe ALPK2 FT-801 và ESP32-S3-WROOM-1-N8R8. Hai cấu hình thu là `DIGITAL_INMP441` và `ANALOG_ICS40730`. Main board, đế chuyển âm và giao diện phần mềm dùng chung nếu qua review điện, clock và cơ khí. [Master §1, §3–4](MASTER_PROMPT_V2.md) · [D15, D28, D31–D36](../../decisions/DECISIONS.md).

```mermaid
flowchart TD
    H["Đầu nghe<br/>ALPK2 FT-801"] --> T["Ống PVC và đế chuyển âm"]
    T --> S["Tắt nguồn, lắp một cartridge"]
    S --> D["Digital · INMP441"]
    S --> A["Analog · ICS-40730"]
    A --> F["AFE · Ghép AC, bias, gain, lọc"]
    F --> Q["Audio ADC · I²S"]
    D -->|I²S| M["Backend thu ESP32-S3"]
    Q -->|I²S| M
    M --> R["Lưu raw native và metadata"]
    R --> P["Giải mã, chuẩn hóa mono 16 kHz"]
    P --> DSP["DSP tim hoặc phổi"]
    DSP --> O["PCM16 · WAV<br/>BLE GATT/APP ở phase sau"]
```

### Lắp và cấp nguồn

- Kết thúc phiên thu, ngắt rail và nguồn cấp từ USB/nguồn lab, tháo cartridge cũ, kiểm chiều giắc và lắp một cartridge rồi cấp nguồn lại. Chọn backend khớp cartridge trước khi khởi tạo clock. Cấm hot-swap và thu đồng thời. Chỉ cartridge đang lắp được nối SD vào DIN để tránh hai output drive cùng đường.
- INMP441 giữ breakout HS1271V làm tham chiếu, L/R xuống GND để lấy slot trái. ICS-40730 có bottom port và cặp ngõ ra analog, ưu tiên AFE/ADC sát mic trên cartridge hoặc board analog riêng nếu có lợi về nhiễu. Chọn topology theo A/C. [D27–D28](../../decisions/DECISIONS.md) · [INMP441 Rev. 1.1 tr. 11–12, 17–19](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730 DS-000139 Rev. 1.1 tr. 1, 5, 8–9](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf).
- ICD phải ghi số chân và khóa hướng, mức logic, chiều tín hiệu, clock master/slave, slot/data width, rail và return, đường nối phần không dùng, chiều dài cáp, trình tự nguồn/lắp và điểm đo. J2 V1 có 3V3/GND/SCK/WS/SD/LR. MCLK và rail analog 5 V có thể cần thêm chân; 5 V chỉ đi vào rail được ADC/board quy định. Xác minh quản lý reset, sequencing và đường dòng hồi cùng topology. [Schematic V1](../../hardware/schematic/stethoscope_v1/04_INMP441.kicad_sch) · [PCM1808 Rev. B mục 5–6, 7.3–7.4](https://www.ti.com/lit/ds/symlink/pcm1808.pdf).
- Nguồn V1 **CONDITIONAL**: chọn loại trừ 3×AA hoặc USB bench qua SW1 break-before-make, AO3401A chống lắp ngược pin, AP2112K-3.3, USBLC6-2SC6 bảo vệ USB. EN dùng RC 10 kΩ/1 µF và brownout nội MCU mức 2,98 V. ADC đo VIN tại đầu vào LDO qua 160 kΩ/51 kΩ (1%) + 100 nF, chờ 30 ms. Dừng dưới 4,0 V, cảnh báo 4,0–4,1 V, bình thường trên 4,1 V theo D31 và debounce/hysteresis theo firmware. Nhánh analog cần budget rail riêng, dòng đỉnh/trung bình, ripple, sequencing, EN ramp và nhiệt. 3×AA chưa có rail 5 V ổn định. [D25–D26, D31–D36](../../decisions/DECISIONS.md) · [Bàn giao V1](../../hardware/HANDOFF_V1.md) · [C07](../../hardware/schematic/reset_power_notes/C07_adc_error_budget.md).

### Hợp đồng mẫu và dữ liệu

| Điểm giao | Dữ liệu cần giữ |
|---|---|
| Backend → kho raw | Theo Fs native, 24 bit hữu ích trong `int32` có sign extension hoặc DMA gốc kèm mô tả unpack. Ghi nhánh, part/board revision, firmware SHA, Fs native, thứ tự slot/kênh, endian, bit shift/alignment, LSB scale, đơn vị, gain AFE và calibration, số mẫu, drop/overflow/clipping, fixture, timestamp và SHA256. |
| Kho raw → DSP | Giải mã đúng slot và signedness, quy về mono 16 kHz, resample có lọc chống alias khi Fs khác. Giữ float32 theo thang FS chung có metadata hoặc kiểu nguyên giữ độ phân giải. Khi đo ngưỡng nhiễu, giữ mẫu trước lượng tử PCM16 và ghi noise bandwidth. Khi so độ nhạy tuyệt đối, dùng cùng chuẩn hiệu chuẩn và lưu gain từng nhánh. |
| DSP → đầu ra | Chế độ tim 20–500 Hz hoặc phổi 50–2.000 Hz. Giữ kết quả và cấu hình lọc, FFT/STFT, SNR cùng raw. PCM16 mono 16 kHz chỉ ở điểm xuất WAV hoặc schema BLE đã review cho phase sau. |

V1 `capture_i2s` là đường hồi quy UART hiện hữu, lấy slot trái và đóng khung ở PCM16. Profile D phải cung cấp đường giữ bit hữu ích và chứng minh với vector signed, rail clipping, mất frame và kiểm packing LA/tone khi có board. [Capture V1](../../firmware/capture_i2s/main/capture.c) · [Hợp đồng đầu ra](../02_output_contract.md) · [Master §8](MASTER_PROMPT_V2.md).

### Rà pin map và clock

Số pad lấy theo ESP32-S3-WROOM-1/WROOM-1U v1.8 tr. 10–12, Fig. 3-1/Bảng 3-1. N8R8 dùng flash 8 MB và Octal PSRAM 8 MB trên ESP32-S3R8 theo Bảng 1-1. Net V1 đối chiếu D28, Kconfig và `verify.py --case rc_reset`. [Datasheet WROOM v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild) · [Netlist checker](../../hardware/schematic/stethoscope_v1/check_netlist.py).

| Chức năng | GPIO / pad | Chiều tại MCU và disposition |
|---|---|---|
| I²S BCLK / WS / DIN | 4 / 4, 5 / 5, 6 / 6 | Ra / ra / vào khi MCU làm master. INMP441 dùng Philips I²S, 24 bit signed, 2 × 32 BCLK/frame, lệch 1 bit. 16 kHz × 64 = 1,024 MHz. Giữ mức thấp cho L/R bên cartridge digital, kiểm kéo xuống SD 100 kΩ trên breakout trước khi bố trí thêm. |
| VBAT | 1 / 39 | Analog vào ADC1_CH0. Giữ riêng khỏi các tín hiệu clock. |
| Native USB D− / D+ | 19 / 13, 20 / 14 | Hai chiều, giữ cho USB. |
| UART0 TX / RX; UART1 TX | 43 / 37, 44 / 36; 17 / 10 | UART0 ra/vào cho log và nạp, J4 chỉ GND/TX/RX. UART1 TX ra UART stream, J5. |
| EN và BOOT | EN / 3; 0 / 27 | EN vào reset RC, BOOT giữ strap và nút. |
| Các strap còn lại | 3 / 15, 45 / 26, 46 / 16 | Dành cho thiết lập JTAG, VDD_SPI và boot/ROM log theo eFuse/strap. Tránh tải cartridge. WROOM tr. 13–15, Bảng 4-1 và §4.1–4.4. |
| Octal PSRAM | 35–37 / 28–30 | Dành cho PSRAM, loại khỏi pool GPIO theo chú thích b của Bảng 3-1. |
| MCLK ứng viên | **8 / 12**, dự phòng **18 / 11** | Ra khi MCU phát MCLK cho ADC; hai pad có no-connect ở schematic V1. Đánh giá GPIO8 trước vì nằm cùng cạnh module với GPIO4–6 và giữ GPIO7 cho LED tùy chọn của handoff V1. Chỉ dùng sau review chức năng ghép chân, thiết kế giắc, đường hồi, crosstalk và driver. |

SDK ESP32-S3 v6.1.1 có GPIO matrix cho MCLK. Nhánh digital tiếp tục dùng `I2S_GPIO_UNUSED` cho MCLK. Ví dụ **CONDITIONAL** cho PCM1808 slave, format I²S: MCU tạo WS 16 kHz, BCLK 1,024 MHz khi chọn frame 64 BCLK và MCLK 4,096 MHz khi chọn 256×Fs, tức 4×BCLK. TI cũng liệt kê 384× và 512× tại 16 kHz. PCM1808 chỉ nhận frame 48 BCLK ở slave khi MCLK bằng 384×Fs. Tần số, hướng clock và GPIO vẫn là ứng viên. Sau khi A/C chọn ADC/carrier, C/D cần rà nguồn clock, timing, mức logic, format, slot và MCLK/SCKI, rồi kiểm scope/LA ở đầu nhận và raw tone trước khi chốt ICD. [ESP-IDF v6.1.1, I²S Clock và GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html) · [PCM1808 Rev. B §7.3.2–7.3.5, Bảng 1–3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Pin map bàn giao V1](../../hardware/handoff/pinmap.md).
