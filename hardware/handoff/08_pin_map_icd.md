# 08 · ICD pin map main V3

**CONDITIONAL_ELECTRICAL.** Một main ESP32-S3-WROOM-1-N8R8 cho A-D, A-A và B. DIN_DIG dùng GPIO6/pad 6. D-V3M-10 chốt DIN_ANA GPIO21/pad 23, kỹ sư duyệt trước chốt PCB. [Dual ICD](../../docs/design/electrical/dual_icd.md) · [Schematic main](../schematic/main/README.md)

## J_DIG · MAIN.J2

JST B6B-XH-A(LF)(SN), XHP-6 và 6 terminal SXH-001T-P0.6. Bước chân 2,50 mm. Các tín hiệu dùng logic 3,3 V. Xác minh thứ tự chân phía HS1271V trên mẫu. [JST eXH tr. 1, 3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)

| Cổng | Pin | Net main | GPIO / pad WROOM | Đích |
|---|---:|---|---|---|
| J2 J_DIG | 1 | 3V3_MIC | — | INMP441 VDD |
| J2 J_DIG | 2 | GND | — | GND mic |
| J2 J_DIG | 3 | I2S_SCK | 4 / 4 qua R2 | INMP441 SCK |
| J2 J_DIG | 4 | I2S_WS | 5 / 5 qua R3 | INMP441 WS |
| J2 J_DIG | 5 | I2S_SD (DIN_DIG) | 6 / 6 | INMP441 SD; R4 100 kΩ, TP7 |
| J2 J_DIG | 6 | GND | — | L/R = GND, slot trái |

## J_ANA · MAIN.J7 nối 1:1 với A1.J1

JST B8B-XH-A(LF)(SN), XHP-8 và 8 terminal SXH-001T-P0.6. Với cáp tháo ở cả hai đầu, dùng cùng header, housing và terminal tại A1.J1. Đánh dấu No. 1 circuit trên cả hai đầu vì hai mặt ghép nhìn đối diện phản chiếu. Hai dây hồi GND_PWR/GND_IO cùng net GND, nối đủ cả hai. AWG26, OD cách điện 0,9–1,9 mm là DESIGN_ASSUMPTION theo dải terminal. [JST eXH tr. 1, 3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [Đầu nối và bao lắp](11_connector_mechanical.md)

| Circuit J7/J1 | Tên ICD | Net main | Đích trên A1 / hướng tín hiệu |
|---:|---|---|---|
| 1 | 3V3_CART | 3V3_MIC | Main → A1 3V3_CART, VDD mic và PCM1808 |
| 2 | GND_PWR | GND | Hồi nguồn, AGND PCM1808 qua mass cục bộ |
| 3 | BCLK | I2S_SCK | GPIO4/pad 4 qua R2 → BCK U3.8, 1,024 MHz |
| 4 | WS | I2S_WS | GPIO5/pad 5 qua R3 → LRCK U3.7, 16 kHz |
| 5 | GND_IO | GND | Hồi tín hiệu, DGND PCM1808 qua mass cục bộ |
| 6 | DIN | DIN_ANA | A1 ADC_DOUT → MAIN.R28 → GPIO21/pad 23 và TP10 |
| 7 | MCLK | MCLK | GPIO8/pad 12 qua R27 → SCKI U3.6, 4,096 MHz |
| 8 | 5V_ANA | 5V_ANA | Main J6/F1/Q2 → PCM1808 VCC và MCP6022 VDD |

Tên giao diện DIN ở circuit 6 chỉ dữ liệu analog trên J_ANA. A1.U3.9 → A1.R28 → A1.J1.6 → MAIN.J7.6 → MAIN.R28.2 → MAIN.R28.1 → U1.23 và TP10 (DIN_ANA_MCU). MAIN.R28 0 Ω/0603 (0603WAF0000T5E) dùng cách ly tại MCU. A1.R28 sát nguồn DOUT. R4 100 kΩ chỉ tải DIN_DIG, lắp trên main cố định. TP7 và TP10 thuộc hai net độc lập. [Ràng buộc clock và placement](10_pcb_constraints.md#fan-out-clock-v3-và-hai-din)

> **5 V chỉ ở J7.8/A1.J1.8. J7.3/A1.J1.3 là BCLK logic 3,3 V.**

## Chế độ và chân cục bộ

- **INMP441.** ESP cấp clock, mic ở slave. Philips I²S, 24 bit MSB trước, trễ một BCLK, hai slot 32 bit. L/R (chân 4) nối GND trên cartridge để lấy slot trái lúc WS thấp. Nối các chân GND 5/6/9 và decouple VDD sát IC. Đặt pull-down SD 100 kΩ trên bus tại main qua MAIN.R4, kiểm breakout trước khi cộng thêm điện trở. Các số chân IC tra theo datasheet, thứ tự header HS1271V cần đo continuity trên mẫu D27. [INMP441 Rev. 1.1, tr. 4–5, 8, 10–12](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)
- **PCM1808 tham chiếu.** A1 kéo **MD0 chân 10, MD1 chân 11 và FMT chân 12** xuống DGND qua **R7, R8 và R9, mỗi điện trở 10 kΩ**, lần lượt. Dùng netlist đúng revision để lắp. SLES177B tr. 16 Bảng 2/3 quy định 000 cho Philips I²S slave. ESP master 16 kHz, 24 bit, 64 BCK/frame, SCKI = 256 × Fs. AFE vào VINL chân 13 qua C7 2,2 µF, preset đọc slot 0. VINR chân 14 ghép AC về AGND qua C8 2,2 µF để giữ bias DC nội, cần xác nhận A-B01. VREF chân 1 chỉ decouple về AGND. VDD số 2,7–3,6 V, VCC analog 4,5–5,5 V tại chân chip, danh định 3,3 V và 5 V. [PCM1808 tr. 3–4, 7, 14–17, 19–21](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Đồng bộ F02](14_OPEN_ISSUES.md)
- **ICS-40730 A1.** VDD chân 1 dùng 3V3_CART trong dải 1,5–3,63 V, chân 4 về GND. OUT+ chân 2 tới MCP6022 qua tụ ghép A1 C2, OUT− chân 3 để NC. MCP6022 gain 10× tham chiếu dùng 5V_ANA và tạo VBIAS cục bộ. CONDITIONAL theo D-V2-08. [Schematic KiCad A1](../schematic/cartridge_a1/README.md) · [ICS-40730 DS-000139 Rev. 1.1, tr. 3, 6, 8](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/DS-000139-ICS-40730-v1.1.pdf?VersionId=IVQKr8vz7woyQPI5EBsWrZWWRALQNIAC)
## Tài nguyên WROOM-1-N8R8

GPIO4/5/6/8/21 dùng pad 4/5/6/12/23. Đối chiếu bảng chân và các chân giữ riêng trước khi đổi variant hoặc preset. [WROOM v1.8, Bảng 1-1, Bảng 3-1 và §4](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)

| Chức năng giữ riêng | GPIO / pad | Xử lý |
|---|---|---|
| Strap | GPIO0 / 27, GPIO3 / 15, GPIO45 / 26, GPIO46 / 16 | Giữ BOOT, JTAG, VDD_SPI và ROM/boot theo cấu hình module. GPIO3 theo eFuse và mạch strap của main. |
| Octal PSRAM N8R8 | GPIO35–37 / 28–30 | Dành cho PSRAM theo chú thích Bảng 3-1. |
| Native USB | GPIO19–20 / 13–14 | D−/D+ hai chiều qua R9/R8, U5 tại J3. Shield J3 về GND. |
| UART | GPIO43 / 37, GPIO44 / 36, GPIO17 / 10 | UART0 TX/RX J4 chân 2/3, chân 1 GND. UART1 TX J5 chân 1, chân 2 GND, 921600 baud 8N1. Logic 3,3 V với mass chung, để hở VCC USB–UART. |
| Đo VBAT | GPIO1 / 39 | Analog vào ADC1_CH0, 160 kΩ/51 kΩ + 100 nF, chờ 30 ms. Firmware main áp dụng lockout D31 dưới 4,0 V. Ngưỡng vận hành pin analog chờ D-V2-10. |
| LED, EN và nguồn MCU | GPIO7 / 7, EN / 3, VDD / 2, GND / 1, 40, EPAD 41 | LED tùy chọn. D35 dùng EN RC 10 kΩ/1 µF + nút reset và brownout nội. ESP-IDF 6.1.1, `components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power` dòng 33–34, ghi `ESP_BROWNOUT_DET_LVL_SEL_3` là 2,98 V. Firmware bật `CONFIG_ESP_BROWNOUT_DET=y` và chọn mức 3. Ngưỡng silicon trên mẫu `PENDING_HARDWARE` (T01). VDD/GND theo hướng dẫn module. [sdkconfig.defaults](../../firmware/capture_i2s/sdkconfig.defaults#L6-L8) |

## Dây, trình tự lắp và điểm đo

- A-D gắn J2, J7 rỗng và J6 tắt. A-A gắn J7, J2 rỗng và cấp đủ hai rail trước clock. B gắn cả hai cổng, giữ cả hai nhánh có nguồn khi chọn stream. Dùng hai bó dây và hai strain relief riêng, chiều dài mẫu 50 mm/nhánh rồi thử 100 mm (DESIGN_ASSUMPTION). [Đầu nối](11_connector_mechanical.md)
- Tắt SW1, ngắt AA, USB, lab và USB–UART. Kiểm continuity và cách ly từng bó; với J7 đối chiếu đủ tám hốc. Giữ tải rời khi đo điện áp từng hốc. Chỉ gắn cáp sau khi tắt/ngắt nguồn và rail đã xả. Kiểm MAIN.TP9 < 0,5 V trước thao tác J6. Cấm hot-swap, harness Y, nối chung SD/DOUT và tắt riêng một rail trong khi clock đang chạy. Ca cắm ngược J6 khi tụ còn điện vẫn FAIL. [FT-2R](../breadboard/fixture_two_rail.md) · [Điểm mở](14_OPEN_ISSUES.md)
- Dùng một clock master. Đo mức logic và cạnh tại hai đầu nhận BCLK/WS, SCKI tại ADC, GPIO6 và GPIO21. Kiểm 64 BCLK/frame, trễ một bit, slot trái và setup/hold; TI đặc tả tải DOUT 20 pF. Lưu LA/scope/raw cùng preset, chiều dài dây và điều kiện nguồn. G0, rail, timing và alignment PENDING_HARDWARE. [Firmware](12_firmware_handoff.md)

| Pad trên main | Net main | Pad cùng số trên A1 | Net A1 |
|---|---|---|---|
| MAIN.TP1 | VBAT (VIN sau SW1) | A1.TP1 | VBIAS |
| MAIN.TP2 | 3V3_SYS | A1.TP2 | AMP_OUT |
| MAIN.TP3 | EN | A1.TP3 | ADC_VREF |
| MAIN.TP4 | GND | A1.TP4 | MCLK |
| MAIN.TP5 | I2S_SCK | A1.TP5 | BCLK |
| MAIN.TP6 | I2S_WS | A1.TP6 | WS |
| MAIN.TP7 | I2S_SD | A1.TP7 | ADC_DOUT |
| MAIN.TP8 | MCLK | A1.TP8 | 5V_ANA |
| MAIN.TP9 | 5V_ANA | A1.TP9 | 3V3_CART |
| MAIN.TP10 | DIN_ANA_MCU | A1.TP10 | GND |

Các pad còn lại trên A1 gồm A1.TP11 MIC_P, A1.TP12 AFE_IN, A1.TP13 VMID và A1.TP14 ADC_L. [Netlist main](../schematic/main/main.net) · [Netlist A1](../schematic/cartridge_a1/cartridge_a1.net)
