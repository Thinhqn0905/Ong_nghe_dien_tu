# Đấu dây theo nhãn

Các ca D-B01/D-B02 và A-B01–03 dùng DevKit/fixture **một nhánh**, nhận SD hoặc DOUT vào GPIO6. Bảng J7/J1 đối chiếu harness V3 với các tín hiệu tương đương trên fixture. Khi dùng main, DIN analog đi vào GPIO21/pad 23 qua MAIN.R28 và TP10. [ICD main](../handoff/08_pin_map_icd.md)

Nhãn đầu nối dựa trên mẫu tham chiếu và ghi rõ nơi còn chờ G0. Số trong ngoặc là chân **IC**, cần continuity qua board trước khi quy sang header. Một khối tại một thời điểm, nguồn tắt khi đấu. [An toàn và trình tự](README.md)

## D-B01/D-B02 · INMP441

```text
ESP32-S3 (3,3 V)                      HS1271V (đọc chữ trên PCB)
3V3  ───────────────────────────────► VDD (VCC nếu PCB dùng nhãn đó)
GND  ──────────────────────────────── GND ───── L/R (slot trái)
GPIO4 ──────────────────────────────► SCK
GPIO5 ──────────────────────────────► WS
GPIO6 ◄────────────────────────────── SD
                                      VDD ─┤100 nF├─ GND*
                                       SD ─┤100 kΩ├─ GND*

GPIO17 TX ─────► RX USB–UART 3,3 V    GND ───── GND USB–UART
VIN_sense** ─┤160 kΩ├─┬─ GPIO1        GND scope/LA ───── GND
                      ├─┤ 51 kΩ├─ GND
                      └─┤100 nF├─ GND
```

- (*) Kiểm C sát VDD và R kéo SD trên breakout. Bổ sung linh kiện nếu thiếu. HS1271V ảnh tham chiếu thấy hai cụm `L/R–WS–SCK` và `GND–VDD–SD`. Đánh dấu hướng nhìn bằng ảnh mẫu và đấu theo chữ từng chân. Kiểm CHIPEN đã lên VDD trên breakout nếu truy được. Nguồn 5 V không vào chân mic. [Review D03](../../reports/review/wave3_schematic_review_by_D.md), [DS-INMP441-00 tr. 8, 11, 15](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)
- Khi mic cấp từ rail riêng, giữ WS/SCK thấp hoặc high-Z đến khi VDD mic ổn định và dừng cả hai trước khi ngắt VDD. Dùng scope xác nhận ở đầu mic khi bật/tắt. [DS-INMP441-00 tr. 10](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)
- (**) Khi thu UART trên DevKit, VIN_sense là rail trước LDO (ví dụ test point VBUS của chính USB cấp cho DevKit, nếu đã đo và xác minh sơ đồ mẫu). Chỉ đưa rail đó vào đầu 160 kΩ. Xác minh GPIO1 nằm trong giới hạn D32, rail ổn định >4,1 V theo firmware để thực hiện bài tone. Nếu dùng fixture rời, chạy VBAT từ nguồn trước LDO tương ứng. [D31/D32/D36](../../decisions/DECISIONS.md)

## A-B01 · PCM1808 độc lập

```text
Generator HI ── tụ AC 2,2 µF ──► VINL (13)
AGND ────────── tụ AC 2,2 µF ──► VINR (14)
Generator LO ──────────────────── AGND gần đầu vào
```

### J_ANA · JST XH 8 chân, bước 2,50 mm

J_ANA và J1 của A1 nối 1:1 theo số circuit. Xác định chân 1 trên header B8B-XH-A(LF)(SN) và housing XHP-8 bằng dấu và continuity qua bó dây đã lắp. Với module, đi từ **nhãn in thực tế → sơ đồ/continuity → chân IC**. Ví dụ `SCK` có thể chỉ BCK hoặc SCKI. Ghi ảnh và bản đồ nhãn thực vào phiếu trước khi nối.

> **CẢNH BÁO CẤP ĐIỆN — 5 V chỉ ở chân 8. Chân 3 là BCLK logic 3,3 V.**
>
> Khi tắt mọi nguồn, kiểm continuity cả 8 đường và cách ly rail với nhau, với GND và tín hiệu. Giữ cartridge rời, cấp nguồn giới hạn dòng cho fixture và đo từng hốc so với GND theo bảng dưới. Xác nhận chân 1 có 3,3 V và chỉ chân 8 có 5 V. Tắt nguồn và chờ rail về 0 V trước khi gắn cartridge. Dừng nếu sai pin, sai rail hoặc có chập.

| J7/J1 | Net ICD | Net KiCad main | Net KiCad A1 | Đích ở fixture analog |
|---:|---|---|---|---|
| 1 | `3V3_CART` | `3V3_MIC` | `3V3_CART` | PCM1808 VDD (4), thêm ICS-40730 VDD (1) ở A-B03 |
| 2 | `GND_PWR` | `GND` | `GND` | AGND (2) và GND nguồn analog |
| 3 | `BCLK` | `I2S_SCK` | `BCLK` | GPIO4 → BCK (8), 1,024 MHz |
| 4 | `WS` | `I2S_WS` | `WS` | GPIO5 → LRCK (7), 16 kHz |
| 5 | `GND_IO` | `GND` | `GND` | DGND (5), hồi clock/DOUT |
| 6 | `DIN` | `DIN_ANA` | `ADC_DOUT` | GPIO6 ← DOUT (9) |
| 7 | `MCLK` | `MCLK` | `MCLK` | GPIO8 → SCKI (6), 4,096 MHz (256 × Fs) |
| 8 | `5V_ANA` | `5V_ANA` | `5V_ANA` | PCM1808 VCC (3), thêm MCP6022 VDD (8) ở A-B02/A-B03 |

Main V3 theo D-V2-16 và ICD 08 nhận lab 5,00 V / 30 mA tại MAIN.J6.1 (+)/MAIN.J6.2 (GND). MAIN.J6.1 → F1 Bourns MF-NSMF020X-2 (1206, giữ 200 mA tại 23 °C) → Q2 AO3401A → `5V_ANA` → J_ANA.8. Lab 3,30 V vào `3V3_SYS` tại MAIN.TP2 sau khi cô lập đầu ra AP2112, qua MAIN.R5 0 Ω đến J_ANA.1. [Sheet 08](../schematic/main/08_Cartridge_V2.kicad_sch) · [Fixture hai rail và phiếu kiểm hốc](fixture_two_rail.md)

1. **5V_ANA chỉ cấp VCC PCM1808 và VDD MCP6022.** Dải làm việc của PCM1808 tại chân IC là VCC 4,5–5,5 V và VDD 2,7–3,6 V. Giữ GPIO, VDD số và ICS-40730 ở miền 3,3 V. Nối cả hai dây GND của JST. Nối AGND–DGND ngay dưới/gần ADC, bố trí đường hồi clock xa bias/mic. Trên bare PCM1808PWR đã hàn carrier, đặt 100 nF // 10 µF sát từng nút VCC→AGND, VDD→DGND, VREF (1)→AGND. VREF chỉ decouple.
2. Bare A1 kéo MD0 (10) qua R7, MD1 (11) qua R8 và FMT (12) qua R9 xuống DGND. Mỗi R là 10 kΩ, 1%. Kiểm trạng thái 000 chọn slave Philips I²S 24 bit. Với module, xác minh strap thực cho cả ba mức thấp và ngoại vi đã lắp, gồm LDO, tụ AC, oscillator và chân nối GND. Chỉ nối SCKI/BCK/LRCK khi đã xác minh các chân này là input và clock onboard đã cô lập. Module thiếu đường vào rail tách biệt hoặc không chứng minh được mode/clock thì dùng bare fixture. Dùng một bộ tụ AC cho mỗi đường, tính cả tụ sẵn trên module. [SLES177B tr. 16 Bảng 2–3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
3. Thực hiện [quy trình hai rail](fixture_two_rail.md), gồm kiểm cách ly LDO, continuity, đo đủ tám hốc và kiểm backfeed khi cartridge rời. Giữ MCU reset (EN thấp), bật 3,30 V rồi 5,00 V, kiểm rail và bias trước khi nhả EN. Khi tắt, dừng clock, tắt 5,00 V rồi 3,30 V và kiểm rail về 0 V. Cấm hot-swap.
4. Bật generator sine zero offset sau khi bias ổn định. Kiểm Hi-Z/50 Ω của generator và đo biên độ thực tại VINL sau tụ bằng probe trở kháng cao. Dùng tụ ghép AC không phân cực theo BOM thử. VREF và bias VINL/R xấp xỉ 2,5 V. VINR luôn có tụ về AGND khi đo VINL. Với bài xác minh slot, đổi tone sang VINR trong một ca chẩn đoán riêng, giữ VINL ghép AC về AGND và chuyển lại VINL trước sweep. Kiểm scope và PCM cùng lúc. [Tiêu chí mức kích và kế hoạch thu](README.md#thu-analog)
5. Với `SHORT`, tháo generator và nối đầu phía nguồn của tụ VINL về AGND. Với `TERMINATED`, thay bằng trở kết cuối đã ghi, ví dụ 50 Ω về AGND để mô phỏng trở ra generator. Giữ nguyên tụ AC và bias DC nội ở cả hai ca.

Nguồn cho sơ đồ dây và rail là [ICD 08](../handoff/08_pin_map_icd.md), [netlist A1](../schematic/cartridge_a1/cartridge_a1.net) và [TI SLES177B tr. 3–4, 14–17, 19 Hình 26, 21 §10](https://www.ti.com/lit/ds/symlink/pcm1808.pdf).

## A-B02 · MCP6022 gain 10×

```text
Generator → attenuator → MIC_P → C2 2,2 µF → AFE_IN → U2A IN+ (3)
U2A OUT (1) → AMP_OUT → R6 100 Ω → AA → C7 2,2 µF → PCM1808 VINL (13)
                                   AA → C6 10 nF → GND
```

| Mạng A1 | Đấu dây trên MCP6022-I/SN SOIC-8 đã hàn carrier |
|---|---|
| Nguồn | Chân 8 → 5V_ANA, chân 4 → GND. C4 100 nF // C5 1 µF sát chân 8–4 |
| VMID | 5V_ANA → R4 10 kΩ → VMID → R5 10 kΩ → GND. VMID → C3 47 µF → GND, cực dương ở VMID. VMID vào U2B IN+ (5) |
| VBIAS | Nối OUT B (7) với IN− B (6). Nút chung là VBIAS; đưa về AFE_IN qua R1 100 kΩ và về FB qua R3 1 kΩ |
| Gain | IN− A (2) là FB. R2 9 kΩ nối AMP_OUT–FB. Gain danh định 1 + 9 kΩ/1 kΩ = 10 |
| Ghép ADC | Với module có tụ VINL sẵn, đưa AA đến phía nguồn của tụ nếu đã xác minh tụ đáp ứng C7. Nếu không, dùng bare fixture để giữ đúng một C7 và một C8 |

- Mô phỏng trở ra OUT+ tại MIC_P khoảng 180 Ω Thévenin. Tính cả trở ra generator và attenuator khi chọn trở nối tiếp, rồi đo tỷ số Vout/Vin từ đầu generator đến MIC_P dưới tải ở từng tần số. Mass generator về AGND. Để đo noise, tháo nguồn kích và kết cuối phía nguồn của C2 tại MIC_P bằng khoảng 180 Ω về AGND, hoặc dùng pad đã đo có cùng trở ra và đầu vào kết cuối. Giữ C2 và mạng bias. Đo AMP_OUT bằng scope trước khi ghép ADC.
- Điểm đo theo netlist A1 gồm A1.TP11 MIC_P, A1.TP12 AFE_IN, A1.TP13 VMID, A1.TP1 VBIAS, A1.TP2 AMP_OUT, A1.TP14 ADC_L, A1.TP3 ADC_VREF, A1.TP4–TP7 MCLK/BCLK/WS/ADC_DOUT và A1.TP8–TP10 5V_ANA/3V3_CART/GND. Trên breadboard, gắn nhãn theo net. Số TP là tham chiếu schematic. [Netlist A1](../schematic/cartridge_a1/cartridge_a1.net) · [Microchip DS20001685F tr. 1, 3–4](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf)

## A-B03 · ICS-40730 trên carrier

Giữ AFE và ADC A-B02. Khi đã tắt nguồn, tháo attenuator, trở nguồn giả và generator khỏi MIC_P. Kiểm đúng mã, lô, dấu pin 1, đường lỗ bottom-port, thông khí và continuity qua carrier trước khi gắn.

| Chân IC | Nối theo nhãn carrier đã đo |
|---|---|
| 1 VDD | 3V3_CART, C1 100 nF sát VDD–GND |
| 2 OUT+ | MIC_P → C2 → AFE_IN như A-B02 |
| 3 OUT− | NC, để hở và cách ly |
| 4 GND | GND analog gần AFE |

Đo VDD, offset MIC_P điển hình 0,72 V, AFE_IN/VBIAS/AMP_OUT và ADC_L/VREF trước tone. Dải VDD hoạt động mic 1,5–3,63 V. **BLOCKING_ANALOG_BENCH** đến khi có ICS-40730 đúng mã và carrier đã lắp có lỗ âm thông. [TDK DS-000139 Rev. 1.1 tr. 3 Bảng 1, tr. 6 Bảng 4, tr. 8–9](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) · [Procurement](../../docs/design/sourcing/procurement_decision.md)

## P-B01/P-B02 · AP2112K-3.3 và EN/BOR

```text
P-B01  Nguồn lab giới hạn dòng ─── VIN (1)             VOUT (5) ── tải
                    VIN ────────── EN (3)             VOUT (5) ── 1 µF ── GND
                    VIN ─ 1 µF ── GND                 GND (2) ─────────── GND
                                                       NC (4) để hở

P-B02  VIN sau chọn nguồn ─► VIN AP2112         VOUT ──► 3V3 ESP32-S3
                  VIN ─┤160 kΩ├─┬─ GPIO1       3V3 ─┤10 kΩ├─┬─ EN/CHIP_PU MCU
                                ├─ 51 kΩ ─ GND              ├─ 1 µF ─ GND
                                └─ 100 nF ─ GND             └─ RESET N.O. ─ GND
Scope CH1: VIN sau chọn nguồn   CH2: 3V3 tại MCU   CH3: EN/CHIP_PU tại MCU
```

- P-B01 dùng SOT-25 trên fixture, C vào/ra 1 µF X7R/X5R sát chân cho cấu hình datasheet, kiểm giá trị hiệu dụng tại bias. Cấu hình tụ của bản project được đo riêng khi chuyển P-B02. Xác minh EN của AP2112 và EN/CHIP_PU của ESP32-S3 là hai nút riêng. [AP2112 DS39724 Rev. 2-2 tr. 1–2, 8](https://www.diodes.com/datasheet/download/AP2112.pdf)
- P-B02 theo [mạch tham chiếu](../handoff/reference_circuits.md): nếu thử chuỗi 3×AA/USB thì chọn đúng một nguồn qua SW1, đo VIN sau SW1. Với nguồn lab mô phỏng ramp, tháo pin và đường cấp USB khỏi node cấp nguồn. Dùng UART console không cấp 3V3 từ adapter. Đo trace tại module và lưu reset reason. Dùng RC 10 kΩ/1 µF, nút RESET và BOR nội 2,98 V. Khi cần cưỡng bức dip trực tiếp vào rail 3V3, dùng fixture nguồn điều khiển riêng đã duyệt, cô lập LDO/USB và ghi cấu hình. [D31–D36](../../decisions/DECISIONS.md)
