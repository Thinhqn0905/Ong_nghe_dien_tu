# Tài nguyên chân main V3 — M-W1

**Kết luận cuối (D-V3M-10, codex-D M-W2): DIN_ANA = GPIO21 / pad 23; DIN_DIG = GPIO6 / pad 6.** GPIO9 và GPIO2 bị loại vì có glitch mức thấp ~60 µs khi cấp nguồn (SoC v2.2 Bảng 2-1/2-2), xem [dual_gpio_clock](../fw/dual_gpio_clock.md). Phần phân tích ứng viên bên dưới (đề xuất ban đầu GPIO9) giữ làm căn cứ; chờ kỹ sư duyệt. BCLK GPIO4, WS GPIO5 và MCLK GPIO8 giữ nguyên. Trạng thái chung `CONDITIONAL_ELECTRICAL`; đây chưa phải pin map đã freeze.

## Căn cứ và phạm vi

Đối chiếu [ICD 08 V2 draft 6](../../../hardware/handoff/08_pin_map_icd.md), [netlist main](../../../hardware/schematic/stethoscope_v1/stethoscope_v1.net), [D28/D-V2-09](../../../decisions/DECISIONS.md) và [WROOM-1/1U v1.8, tr. 11–12 Bảng 3-1, tr. 13–16 §4](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). PDF local, URL và SHA256 ở [sources.json](sources.json). Pad là số chân **module**, không phải số GPIO hoặc chân SoC QFN.

| Tài nguyên | GPIO / pad module | Kết luận |
|---|---|---|
| Digital hiện có | 4/4 BCLK; 5/5 WS; 6/6 DIN | Giữ; J2.5 và J7.6 V2 đang chung net I2S_SD |
| MCLK A1 | 8/12 | Giữ GPIO8, 256×Fs; không lấy GPIO8 làm DIN2 |
| Strap | 0/27; 3/15; 45/26; 46/16 | Loại, kể cả chân đang NC |
| Octal PSRAM N8R8 | 35/28; 36/29; 37/30 | Loại theo chú thích b Bảng 3-1 |
| USB | 19/13; 20/14 | Giữ native USB D−/D+ |
| UART | 43/37; 44/36; 17/10 | Giữ UART0 TX/RX và UART1 TX |
| VBAT | 1/39 | Giữ ADC1_CH0, D32/D36 |
| LED | 7/7 | Giữ riêng dù netlist hiện NC; không tận dụng NC để đổi chức năng |
| Nguồn/reset | GND 1/40/41; 3V3 2; EN 3 | Không phải GPIO |

## Ứng viên DIN thứ hai

Tất cả chân dưới đây là I/O/T trong Bảng 3-1 và NC trên main **baseline V2**. M-W2 đã dùng GPIO9/pad17 cho DIN_ANA/R28/TP10 trên source main V3, không còn NC; các ứng viên khác vẫn NC. GPIO9 còn PROVISIONAL đến M-W3. Chức năng phụ không có nghĩa đang được dùng; kiểm lại khi đổi main/variant/peripheral.

| Nhóm ưu tiên | GPIO / pad module | Lý do và điều kiện |
|---|---|---|
| 1 — đề xuất | **9/17** | Không strap/PSRAM/USB/UART đang dùng; GPIO matrix làm input. Mất quyền dùng TOUCH9/ADC1_CH8/FSPIHD trên chân này nếu nhận đề xuất |
| 2 — dự phòng gần chức năng đơn giản | 2/38; 21/23 | Không xung đột baseline; GPIO2 có TOUCH2/ADC1_CH1, GPIO21 GPIO thông dụng |
| 3 — SPI/touch dự phòng | 10/18; 11/19; 12/20; 13/21; 14/22; 38/31 | Chưa dùng trong main; giữ lại nếu kỹ sư cần FSPI/SUBSPI/ADC/touch sau này |
| 4 — UART/32 kHz dự phòng | 15/8; 16/9; 18/11 | Có U0RTS/U0CTS, XTAL_32K hoặc U1RXD/CLK_OUT3; không ưu tiên GPIO18 vì có thể cần UART1 RX |
| 5 — debug | 39/32; 40/33; 41/34; 42/35 | Có MTCK/MTDO/MTDI/MTMS; giữ JTAG thuận tiện cho kỹ sư |
| 6 — phụ thuộc variant | 47/24; 48/25 | N8R8 có thể xét; không chọn mặc định vì chú thích c quy định 1,8 V trên variant S3R16 V |

Không có GPIO22–34 trên header module WROOM này; không suy từ pin map devkit. Baseline V2 pad17 NC; netlist V3 phải có U1.17/MAIN.R28.1/TP10 trên DIN_ANA_MCU. Checker dùng pad17 độc lập với generator; sai chân bị từ chối.

## Delta và hợp đồng với firmware

1. Main revision mới tách **J7.6 khỏi I2S_SD/GPIO6** rồi nối `DIN_ANA` → GPIO9/pad17. `DIN_DIG` giữ J2.5 → GPIO6/pad6, R4 100 kΩ và TP7. Thêm TP riêng DIN_ANA. A1.J1.6 và A1.R28 giữ nguyên.
2. Firmware analog V2 vẫn dùng GPIO6 trên **main V2**; profile V3 analog dùng GPIO9 trên **main V3**. Không dùng nhầm preset theo cảm biến mà bỏ qua revision main. Giữ hồi quy preset V2 ở gói codex-D; gói này không sửa firmware.
3. Một controller phát BCLK/WS/MCLK, controller RX thứ hai chỉ nhận clock qua GPIO matrix. Cần codex-D chứng minh trên ESP-IDF 6.1.1: input fan-in từ GPIO4/5 đang làm output, không cấu hình lại pad thành input-only hoặc chiếm output của master. Không cần thêm chân clock nếu SDK/chip thực hiện được.
4. Nếu không chứng minh được common clock: ghi `BLOCKED` cho dual, trình owner phương án khác trong W3; không tự thêm hai bộ clock hoặc gọi hai luồng sample-synchronous.

Đầu vào W3: pin đã duyệt, netlist main revision mới, build/map GPIO, init/start/stop hai RX, trace clock và raw marker hai luồng. GPIO9 còn `PROVISIONAL` cho đến khi các bên xác nhận. Xem [dual ICD](dual_icd.md) và [delta cho kỹ sư](main_delta_for_engineer.md).
