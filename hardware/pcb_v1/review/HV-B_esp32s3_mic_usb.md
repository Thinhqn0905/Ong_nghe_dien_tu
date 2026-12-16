# HV-B: Main_board - ESP32-S3, mic số, USB, đầu nối

Ngày: 2026-12-16. Nguồn sự thật: `Main_board/Main_board.net` (KiCad 9/10 export, 2026-12-16T16:59:41). Bằng chứng: TOOL_CHECK (phân tích netlist) + đọc code firmware; chưa có BENCH_MEASURED.
Script: `review/sim/HV-B/extract_pins.py`. Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T105637Z_HWV1_HV-B/` (`manifest.json` có sha256 input, `pins.json`, `U2_pin_table.md`).
Firmware đối chiếu: `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware/firmware/capture_i2s/` (Kconfig.projbuild, capture_dual.c, capture.c, battery_adc.c, sdkconfig.defaults*).

## Bảng chân U2 (ESP32-S3-WROOM-1-N8R8) đang dùng (còn lại đều unconnected)

| Pad | GPIO | Net | Đích |
|---|---|---|---|
| 2 | 3V3 | /3V3_SYS | C4 100nF, C5 22uF, R2 (EN pull-up), R3 (BOOT pull-up), R10, TP2, U1.5 |
| 3 | EN | /EN | C3, R2, SW1, TP3 |
| 27 | IO0 | /03_ESP32_S3/BOOT | R3 10k lên 3V3, SW2 xuống GND |
| 4 | IO4 | I2S_SCK_MCU | R6 0R -> /I2S_SCK -> U3.6 (mic), CN3.3 (cartridge), TP7 |
| 5 | IO5 | I2S_WS_MCU | R8 0R -> /I2S_WS -> U3.5, CN3.4, TP5 |
| 6 | IO6 | /I2S_SD | U3.3 (mic SD), R11 100k xuống GND, TP6 |
| 12 | IO8 | MCLK_MCU | R9 0R -> /MCLK -> CN3.7, TP9 |
| 23 | IO21 | DIN_ANA_MCU | R7 0R -> /DIN_ANA -> CN3.6 (PCM1808 DOUT) |
| 39 | IO1 | /VBAT_ADC | R14 160k (từ VBAT), R15 51k (GND), C8 100nF |
| 13 | IO19 (D-) | ESP_USB_N | R4 0R -> /USB_N -> D1.6 (USBLC6 I/O1) |
| 14 | IO20 (D+) | ESP_USB_P | R5 0R -> /USB_P -> D1.4 (USBLC6 I/O2) |
| 36/37 | RXD0/TXD0 | ESP_UART_RX/TX | không có đích (net treo) |
| 1, 40, 41_1..9 | GND | GND | đủ 11 pad GND |
| Các IO3, 45, 46, 35, 36, 37, 7, 9-18, 2, 38-42, 47, 48 | | unconnected | |

Mic U3 (B6B-XH-A, 6 chân): 1 GND, 2 3V3_MIC, 3 SD, 4 GND, 5 WS, 6 SCK. CN3 (B8B-XH-A, sang cartridge): 1 3V3_MIC, 2 GND, 3 SCK, 4 WS, 5 GND, 6 DIN_ANA, 7 MCLK, 8 5V_ANA.

## Phát hiện

| # | Mức | Vị trí | Bằng chứng | Đề xuất |
|---|---|---|---|---|
| 1 | BUG (có điều kiện) | U2 pad 10 = GPIO17 (UART1 TX), pad 36/37 = UART0 | Firmware `capture.c` (backend ICS43434/ICS40730/INMP441 đơn) stream dữ liệu qua UART1 TX GPIO17 921600 baud (`CONFIG_CAPTURE_UART_TX_GPIO` default 17). Trên PCB GPIO17 là pad 10 `unconnected-(U2-IO17-Pad10)`, không nối đâu, không có header UART. Chỉ có USB. | Phía FIRMWARE sửa: với PCB này chỉ dùng backend DUAL (USB-Serial-JTAG) hoặc BLE; hoặc đổi backend đơn sang usb_serial_jtag. Nếu cần UART bring-up thì thêm header TX/RX vào GPIO43/44 (phần cứng, tuỳ chọn). |
| 2 | RISK | UART0 GPIO43/44 (net ESP_UART_TX/RX treo); `sdkconfig.defaults` `CONFIG_ESP_CONSOLE_UART_DEFAULT=y` | Log ESP_LOGx của `capture_dual_app.c` (cố ý không đưa lên USB, có `#error`) đi ra UART0 là pin không dẫn ra ngoài. Không thấy log khi debug. | Chấp nhận (thiết kế cố ý giữ USB sạch) hoặc thêm 2 pad test cho GPIO43/44 ở phiên bản sau. |
| 3 | RISK | `/3V3_MIC`: R10 0R (3V3_SYS -> 3V3_MIC), C6 10uF, C7 100nF | R10 là 0R nên không tạo bộ lọc. Khi dùng backend BLE (TX burst ~ 100+ mA trên 3V3_SYS) nhiễu rail vào mic ICS-43434 (PSRR hữu hạn). Dual app tắt BT/WiFi nên ít nghiêm trọng. | Thay R10 bằng ferrite bead (vd 600R@100MHz, 0603) hoặc 10R + C6; bench: đo noise floor mic khi BLE bật. |
| 4 | RISK | U3 / mic daughter board | U3 chỉ có GND/3V3/SD/WS/SCK. Chân L/R (SELECT) và tụ 100nF sát chân VDD của IC mic nằm trên board mic, KHÔNG có trong snapshot. Firmware giả định ICS-43434 L/R=GND (slot trái, `CAPTURE_LEFT`). | Xác nhận trên board mic: L/R nối GND, tụ 100nF sát VDD. NOT_RUN vì thiếu schematic board mic. |
| 5 | RISK | Dual: I2S0 master + I2S1 slave dùng chung GPIO4/GPIO5 | `capture_dual.c`: `init_rx(analog,false)` rồi `init_rx(master,true)`; hai controller cùng BCLK/WS. PCB nối chung BCLK/WS cho mic và PCM1808 (đúng ý đồ), SD tách riêng (GPIO6, GPIO21) nên không xung đột dữ liệu. Việc IDF cho slave đọc lại pad do master lái cần bench. | Bench bằng logic analyzer ở TP5/TP7/TP6; xác nhận 2 kênh đồng bộ mẫu. |
| 6 | RISK | MCLK GPIO8 -> CN3.7 (4.096 MHz = 256*16k) | GPIO8 không phải strap/input-only, ESP32-S3 route MCLK qua GPIO matrix được; PCB đúng với `CONFIG_CAPTURE_PCM1808_MCLK_GPIO=8`. MCLK từ bộ chia phân số PLL 160 MHz có jitter; R9 0R đặt gần ESP (x=112.5) tốt cho series termination. | Bench: đo jitter/độ sạch MCLK ở TP9; thử R9 22-33R nếu ringing. |
| 7 | NOTE | Tốc độ mic | Firmware ghi ICS-43434 ở fs=16 kHz, BCLK=1.024 MHz vào Low-Power Mode. Chưa tự đọc datasheet DS-000069 trong run này. | Đối chiếu SOURCE_REPORTED với datasheet (dải SCK/fs của normal vs low-power). |
| 8 | NOTE | `04_INMP441.kicad_sch` | File mồ côi: không có trong `Main_board.kicad_sch` (chỉ 8 sheet: 01,02,03,04_ ICS-43434,05,06,07,08), nội dung gần như trùng `04_ ICS-43434.kicad_sch` (cùng text " ICS-43434", cùng ref U3/R10/R11/C6/C7), ngày 6/12. Netlist không có INMP441. Vậy chỉ một mic gắn, không có xung đột L/R. | Xoá hoặc ghi chú file cũ trước khi nộp. Sheet name có dấu cách ("04_ ICS-43434") dễ lỗi script. |
| 9 | NOTE | USB shield | USB1 pad EH (1..4) nối trực tiếp GND. | Chấp nhận; tuỳ chọn RC 1M//4.7nF nếu có nhiễu ESD. |
| 10 | NOTE | Test point | Thiếu TP cho DIN_ANA (GPIO21), BOOT/GPIO0, VBAT_ADC, 3V3_MIC, VBUS; chỉ 1 TP GND. | Thêm nếu còn chỗ; tối thiểu TP DIN_ANA cho bring-up PCM1808. |
| 11 | NOTE | GPIO3 (JTAG source) | NC. Với eFuse mặc định pin này không được đọc (USB-Serial-JTAG), floating không ảnh hưởng. | Giữ nguyên; không burn STRAP_JTAG_SEL. |


## Đã kiểm (kết quả PASS theo netlist)

1. Strapping: GPIO0 = R3 10k pull-up + SW2 xuống GND, không nguồn khác lái. GPIO45, GPIO46, GPIO3 NC (45/46 có pull-down nội, nên VDD_SPI = 3.3 V đúng với N8R8; 46 low khi download). Không net nào (mic SD, PCM1808 DOUT, MCLK, BCLK/WS) nằm trên pin strap: các net dùng GPIO4,5,6,8,21,1. PASS.
2. GPIO cấm: GPIO35/36/37 (octal PSRAM) NC; GPIO26-32 không ra chân module; không dùng. PASS.
3. USB: D- = GPIO19 -> R4 -> D1 pin6 (I/O1) ... D1 pin1 -> USB_D_N -> USB1 A7 và B7 (DN1/DN2 chung net); D+ = GPIO20 -> R5 -> D1 pin4 (I/O2) ... D1 pin3 -> USB_D_P -> A6 và B6. Không đổi chéo. USBLC6-2SC6: pin1/6 I/O1, pin3/4 I/O2, pin2 GND, pin5 VBUS (net /VBUS) đúng pinout SOT-23-6. Thứ tự đặt: connector -> D1 -> R4/R5 -> U2 (D1 y=99.6, R4/R5 y~88) hợp lý. CC1 (R13) và CC2 (R12) mỗi cái 5.1k xuống GND. VBUS 4 chân gộp, GND 4 pad shield + 4 GND. PASS. SBU1 NC (đúng).
4. I2S: ICS-43434 cấp 3.3 V (trong 1.8-3.3 V), SD có pull-down 100k (R11) đúng cho chân SD high-Z; C6 10uF + C7 100nF ở /3V3_MIC cách U3 chừng 6 mm (C7 x=108.7,y=84.2; U3 x=105.0,y=79.5 mặt dưới). MCLK GPIO8 -> R9 -> CN3.7, TP9. PASS (trừ #3, #4).
5. Pin map firmware vs PCB (đều khớp trừ #1/#2):

| Chức năng | Firmware | PCB | Kết quả |
|---|---|---|---|
| BCLK | GPIO4 | IO4 (pad 4) | khớp |
| WS | GPIO5 | IO5 | khớp |
| SD mic | GPIO6 | IO6 | khớp |
| MCLK PCM1808 | GPIO8 (range 8..8) | IO8 | khớp |
| DIN2 PCM1808 | GPIO21 (range 21..21) | IO21 (R7 -> CN3.6) | khớp |
| VBAT ADC | GPIO1 (ADC1_CH0), 160k/51k | IO1, R14 160k / R15 51k, C8 100nF | khớp |
| UART1 TX (backend đơn) | GPIO17 | NC | LỆCH (#1) |
| Console UART0 | GPIO43/44 | NC | RISK (#2) |
| LED | không dùng trong firmware | không có LED | n/a |
| USB-Serial-JTAG | GPIO19/20 (cố định) | IO19/IO20 | khớp |

   `reserved_gpio` trong `capture.c` và `_Static_assert` trong `capture_dual.c` khớp danh sách pin cấm (0,3,45,46,26-37,43,44,19,20).
6. Decoupling module: C4 100nF + C5 22uF ở 3V3_SYS cạnh pad 2 (C4 x=113.2, C5 x=111.6, y=73.2; cách U2 vài mm), EN có R2 pull-up + C3 + SW1 + TP3, 11 pad GND đủ. Thay 10uF bằng 22uF 0603: điện dung hiệu dụng giảm do DC bias (phần HV-E). PASS cơ bản.
7. Test point: TP1 VBAT, TP2 3V3_SYS, TP3 EN, TP4 GND, TP5 I2S_WS, TP6 I2S_SD, TP7 I2S_SCK (BCLK), TP8 5V_ANA (sau Q2), TP9 MCLK: tên khớp net. PASS (xem #10 về thiếu).

## Chưa kiểm / NOT_RUN

- Schematic board mic (L/R, tụ VDD) và datasheet ICS-43434 (dải fs/SCK, low-power): NOT_RUN.
- Giữ nhiễu rail BLE/mic, jitter MCLK, đồng bộ I2S0/I2S1 dùng chung BCLK/WS: cần BENCH_MEASURED.
- Khoảng cách/vùng cấm ăng-ten module, độ dài dây USB/I2S, DRC: thuộc HV-D, chưa kiểm ở đây. Vị trí footprint chỉ lấy gần đúng từ `.kicad_pcb`.
- Power path VBUS/VBAT, EN RC: thuộc HV-A.
- Không chạy ngspice (mục này là kiểm đấu nối).
