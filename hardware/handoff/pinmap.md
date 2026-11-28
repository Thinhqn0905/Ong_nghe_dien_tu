# Pin map đề xuất · ESP32-S3-WROOM-1-N8R8

Đối chiếu [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild), [sdkconfig.defaults](../../firmware/capture_i2s/sdkconfig.defaults) và schematic D35. Số pad theo datasheet WROOM v1.8 tr.10–12 Bảng 3-1 và Fig.9-1. J2 là header cho breakout HS1271V, thứ tự chân phía breakout cần kiểm trên mẫu.

| Net | GPIO / pad WROOM | Chiều nhìn từ WROOM | Nối / trạng thái |
|---|---|---|---|
| I2S_BCLK | GPIO4 / 4 | Ra | `CAPTURE_BCLK_GPIO=4` → SCK mic, footprint R series và TP ở đầu nhận |
| I2S_WS | GPIO5 / 5 | Ra | `CAPTURE_WS_GPIO=5` → WS mic, footprint R series và TP ở đầu nhận |
| I2S_SD | GPIO6 / 6 | Vào | `CAPTURE_SD_GPIO=6` ← SD mic, 100 kΩ xuống GND nếu breakout chưa có |
| CAPTURE_TX | GPIO17 / 10 | Ra | J5 chân 1 TX, chân 2 GND. UART1 921600 baud 8N1 → RX USB–TTL 3,3 V. Dùng GND chung |
| UART0_TX / UART0_RX | GPIO43 / 37, GPIO44 / 36 | Ra / vào | J4 chân 1 GND, chân 2 TX, chân 3 RX. UART TTL 3,3 V để log/nạp dự phòng |
| USB_DM / USB_DP | GPIO19 / 13, GPIO20 / 14 | Hai chiều | D− / D+ native USB qua R9/R8. U5 sát J3, shield S1 nối GND |
| VSENSE | GPIO1 / 39 | Analog vào | ADC1_CH0; đọc VBAT (VIN sau selector) qua R11/R12/C10 theo D32; kiểm config firmware trước T01 |
| LED_STATUS | GPIO7 / 7 | Ra | Tùy chọn, 1 kΩ khởi đầu. Firmware thu hiện chưa điều khiển |
| EN | EN / 3 | Vào | R14 10 kΩ ±1% lên 3V3_SYS, C6 1 µF và nút RESET SW2 xuống GND, TP3. Brownout nội ESP32-S3 danh định 2,98 V theo D35 |
| BOOT_N | GPIO0 / 27 | Vào lúc strap | SW3 BOOT xuống GND, R10 10 kΩ kéo lên 3V3_SYS |
| 3V3_SYS / GND | VDD / 2, GND / 1, 40, EPAD 41 | Nguồn / mass | Decoupling sát module; áp dụng footprint và hướng dẫn lắp hãng |
| MIC_LR / MIC_CHIPEN | GND / 3V3_MIC | Mức cố định | L/R kéo thấp để lấy trái, CHIPEN lên VDD tại mic nếu có chân. Giữ GND chung với WROOM |

### Chân cần dành riêng

| GPIO | Pad | Xử lý |
|---|---|---|
| 0 | 27 | BOOT strap. Giữ BOOT thấp cùng GPIO46 ở mức thấp để vào Joint Download Boot, theo Bảng 4-3. |
| 3 | 15 | Strap chọn JTAG tùy eFuse. Review mức mặc định theo §4.3, để kỹ sư quyết nếu phải dùng JTAG, tránh tải ngoại vi trong lúc reset. |
| 45 | 26 | Strap VDD_SPI, kiểm eFuse/variant. Tránh tải đổi mức trong reset. |
| 46 | 16 | Strap boot và ROM log. Giữ mức phù hợp theo Bảng 4-3/§4.4. |
| 35–37 | 28–30 | Dùng cho octal PSRAM của N8R8. |
| 19/20, 43/44 | 13/14, 37/36 | Dành cho native USB và UART0 như trên. |

### Đối chiếu firmware

- GPIO4/5/6 trùng §6.2 của đề bài. GPIO17 là đường UART1 dữ liệu bổ sung từ Kconfig, tách khỏi log/nạp UART0. Không thấy trùng chân giữa bốn mặc định firmware, strap, USB và PSRAM của N8R8.
- `capture.c` lấy `stereo[i][0]` ở cấu hình Philips stereo 32 bit. Dây L/R kéo thấp là điều kiện để lấy đúng kênh. Đối chiếu LA và raw cùng lần thu trước khi xác nhận alignment. Xem T02/T03.
- `sdkconfig.defaults` khai báo flash 8 MB. Nếu dùng PSRAM hoặc đổi biến thể module, đối chiếu cấu hình build và firmware revision trước khi phát hành pin map chế tạo. Kỹ sư firmware chốt cách nhận biết chế độ AA nếu triển khai ADC tự động. [Điểm mở](open_questions.md)
