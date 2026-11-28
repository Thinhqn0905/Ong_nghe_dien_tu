# Đấu dây theo nhãn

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
- (**) Khi dùng capture V1, VIN_sense là rail trước LDO (ví dụ test point VBUS của chính USB cấp cho DevKit, nếu đã đo và xác minh sơ đồ mẫu). Chỉ đưa rail đó vào đầu 160 kΩ. Xác minh GPIO1 nằm trong giới hạn D32, rail ổn định >4,1 V theo firmware để thực hiện bài tone. Nếu dùng fixture rời, chạy VBAT từ nguồn trước LDO tương ứng. [D31/D32/D36](../../decisions/DECISIONS.md)

## A-B01 · PCM1808 độc lập, chế độ slave I²S thử

```text
Nguồn 5 V  ────────────────────► VCC (3) ── 0,1 µF // 10 µF ── AGND
Nguồn 3,3 V ───────────────────► VDD (4) ── 0,1 µF // 10 µF ── DGND
                                 VREF (1) ── 0,1 µF // 10 µF ── AGND
GND nguồn và ESP32 ───────────── DGND (5) ── AGND (2) gần IC
GND ──────────────────────────── MD0 (10), MD1 (11), FMT (12)
MCLK đồng bộ ──────────────────► SCKI (6)
ESP32 BCLK ────────────────────► BCK (8)
ESP32 WS   ────────────────────► LRCK (7)
ESP32 DIN  ◄──────────────────── DOUT (9)
Generator HI ─── 1 µF nối tiếp ► VINL (13)
AGND/terminator ─ 1 µF nối tiếp ► VINR (14)
Generator LO ─────────────────── AGND tại đầu vào
```

Chọn clock cùng miền, LRCK 16 kHz, BCK 1,024 MHz và SCKI 4,096 MHz (256 × Fs, 64 BCK/frame) cho cấu hình tham chiếu. Ghi GPIO thật và pinout backend từ Codex-D trước khi đấu. SCKI là ngõ vào bắt buộc. Nếu chỉ đo ADC bằng LA, dùng bộ clock đồng bộ đã kiểm 3,3 V và rút ESP32. Xác minh mạch module có oscillator/strap/điều chỉnh nguồn sẵn và tránh drive hai ngõ ra. Với tụ phân cực, cực dương hướng chân VIN nếu generator zero offset. Kiểm bias phía chân trước sweep. Khi đo nền, thay đầu generator bằng terminator tại phía ngoài tụ AC theo trở nguồn đã ghi. Giữ cả hai kênh ở trạng thái xác định. Scope mức thật tại VIN, chỉnh Hi-Z/50 Ω và tránh đặt generator với DC offset tùy ý. [TI SLES177B tr. 3–4, 7, 14–16, 19 Hình 26, 21 §10.1](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## A-B02/A-B03 · AFE và carrier ICS-40730

```text
A-B02  Generator ─ attenuator ─ trở nguồn giả ─► [AFE IN · PLACEHOLDER]
       [AFE OUT · PLACEHOLDER] ─► probe/tải đại diện ADC đã duyệt

A-B03  Carrier ICS-40730             [AFE · PLACEHOLDER]           PCM1808
       VDD (1) ◄── MIC_VDD đã duyệt
       VDD (1) ── 100 nF ── GND
       GND (4) ── GND analog
       OUTPUT+ (2) ─────────────────► [IN+]
       OUTPUT− (3) ─────────────────► [IN− nếu chọn vi sai]
                                      [OUT + ghép AC]* ───────────► VINL (13)
       GND carrier/AFE ──────────────────────────────────────────── AGND (2)
```

**BLOCKED · chờ Codex-C.** Các đầu trong ngoặc vuông là điểm chức năng, chưa là nhãn đấu dây trên hardware. Trước khi cấp nguồn điền topology, rail/bias, phần tử ghép AC, gain/chế độ/sơ đồ, trở tải, pin header và điểm đo. (*) Chỉ lắp phần tử ghép AC tại giao diện ADC theo thiết kế đã duyệt, kiểm tránh ghép lặp. MIC_VDD nằm trong 1,5–3,63 V. Hãng nêu offset điển hình OUTPUT+ 0,72 V và OUTPUT− 0,66 V. Trở nguồn 430 Ω vi sai, 180 Ω cho OUTPUT+, 250 Ω cho OUTPUT− theo Bảng 1. Với cấu hình single-ended, để output không dùng hở. Cả hai ngõ của mic cần DC blocking khi dùng vi sai theo ứng dụng tr. 9. Đọc hướng pin 1/kích thước lỗ theo [carrier reference](../../mechanical/assembly_guide.md#reference-chuyển-kỹ-sư-carrier-ics-40730). [TDK DS-000139 Rev. 1.1 tr. 3 Bảng 1, tr. 6 Bảng 4, tr. 8–9](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf)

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
- P-B02 theo [hồ sơ V1](../HANDOFF_V1.md): nếu thử chuỗi 3×AA/USB thì chọn đúng một nguồn qua SW1, đo VIN sau SW1. Với nguồn lab mô phỏng ramp, tháo pin và đường cấp USB khỏi node cấp nguồn. Dùng UART console không cấp 3V3 từ adapter. Đo trace tại module và lưu reset reason. Dùng RC 10 kΩ/1 µF, nút RESET và BOR nội 2,98 V. Khi cần cưỡng bức dip trực tiếp vào rail 3V3, dùng fixture nguồn điều khiển riêng đã duyệt, cô lập LDO/USB và ghi cấu hình. [D31–D36](../../decisions/DECISIONS.md)
