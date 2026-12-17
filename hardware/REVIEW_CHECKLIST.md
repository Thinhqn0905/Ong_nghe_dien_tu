# Checklist review phần cứng V1

Dành cho kỹ sư phần cứng trước layout và trong bring-up. Đánh dấu cột **KQ**: `OK` / `NG` / `N/A`, ghi người kiểm và ngày. Tài liệu gốc: [HANDOFF_V1.md](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) (branch `hardware`), [schematic PDF](schematic/main/main.pdf), [requirements](handoff/requirements.md), [DECISIONS](../decisions/DECISIONS.md) D23–D36.

## Mức 1 — có thể làm board không chạy hoặc hỏng

| # | Điểm review | Cách kiểm | Tham chiếu | KQ | Ghi chú |
|---|---|---|---|---|---|
| 1 | Reset EN = RC 10 kΩ / 1 µF + brownout 2,98 V | Đo ramp VIN/3V3/EN khi bật SW1 (pin và USB); EN phải lên sau khi 3V3 ≥ 3,0 V ổn định ≥ 50 µs. Nếu ramp chậm (≥ ~50 ms) cân nhắc supervisor IC | D35, SIM02 RC-only, Espressif checklist | | |
| 2 | AP2112K-3.3 CONDITIONAL | Ước lượng dòng đỉnh ESP32 (BLE phase sau); diện tích đồng tản nhiệt; đo nhiệt và sụt áp trên PCB. Dòng liên tục đề xuất ≤ 191 mA @ VIN 4,95 V, TA 45 °C | D25, C06 | | |
| 3 | Dropout khi pin yếu | VIN tại chân LDO ≥ 3,8 V khi tải xung; firmware dừng < 4,0 V | D31, D36, SIM05 Rev.B | | |
| 4 | Q1 AO3401A chống lắp ngược pin | G=1, S=2, D=3 (AOS Rev 3.1 tr.1); drain → pin +, source → tải; thử lắp ngược pin có giới hạn dòng | D33 | | |
| 5 | SW1 MTS-103 AA/OFF/USB | Đúng ON-OFF-ON break-before-make, ≥ 1 A; đi dây ra 3 pad; kiểm không cấp ngược USB ↔ pin ở cả 3 vị trí | D33, D34, PWR-06 | | |

## Mức 2 — chức năng và độ bền

| # | Điểm review | Cách kiểm | Tham chiếu | KQ | Ghi chú |
|---|---|---|---|---|---|
| 6 | Board mic ICS-43434 (U3 trên PCB v1; trước đây breakout INMP441 HS1271V, J2) | Đo continuity 6 chân, hướng lắp, lỗ âm trên mẫu thật; chốt footprint/harness có khóa | D27, review D03 | | |
| 7 | USB: U5 USBLC6-2SC6, 90 Ω, shield | Đối chiếu pinout với PDF ST (hiện theo symbol KiCad); ESD sát J3, GND ngắn; thử hai chiều cắm | D33, D34, USB-02 | | |
| 8 | Đo pin 160k/51k + 100 nF → GPIO1 | Tụ sát chân ADC; V_ADC ≤ 1,4 V trong 5 ms đầu (worst 1,35 V @ 5,5 V); dòng chích khi ESP tắt; hiệu chuẩn 2 điểm | D32, D36, C07 | | |
| 9 | I²S BCLK 1,024 MHz, R damping | Clock ngắn, mặt GND liên tục; chừa footprint 22–33 Ω; LA đo T02/T03 | SIM04, MIC-04 | | |
| 10 | Anten WROOM | Keep-out nhô ra mép board hoặc trống ≥ 15 mm; kiểm vỏ, hộp pin | MCU-02 | | |

## Mức 3 — chốt trước layout

| # | Điểm review | Cách kiểm | Tham chiếu | KQ | Ghi chú |
|---|---|---|---|---|---|
| 11 | Footprint PROVISIONAL (62/62 đã gán) | Đổi theo nguồn hàng và khả năng hàn; R/C 0603, tụ ≥ 4,7 µF 0805, USB4105, JST-XH, header 2,54, nút 6×6, TP 1,5 mm | D34, BOM 42/42 | | |
| 12 | Strapping pins | GPIO0/3/45/46 không kéo sai; GPIO35–37 không dùng (PSRAM octal N8R8) | D28, MCU-01 | | |
| 13 | Decoupling | 22 µF + 100 nF sát WROOM; 100 nF + 4,7 µF sát mic; CIN/COUT AP2112 | PWR-04 | | |
| 14 | Test point | TP_VBAT, TP_3V3, TP_EN, TP_GND, TP_BCLK, TP_WS, TP_SD chạm được bằng probe | test_points_bringup.md | | |
| 15 | UART0 J4 chỉ GND/TX/RX | Ghi rõ trên silkscreen: không nối VCC của USB-TTL | D34 | | |

## Cơ khí (adapter FT-801 ↔ mic số ICS-43434)

| # | Điểm review | Cách kiểm | Tham chiếu | KQ | Ghi chú |
|---|---|---|---|---|---|
| 16 | Đo mẫu thật trước khi in | Theo [measurement_checklist](../mechanical/measurement_checklist.md): OD/ID ống PVC đầu cắt, breakout, lỗ âm | adapter V1 PROVISIONAL | | |
| 17 | Barb Ø5 mm vào ống PVC ID 4 mm | Lắp thử, kiểm rò âm theo [acoustic_test_protocol](../mechanical/acoustic_test_protocol.md) | Matsuyoshi tr.1 (ống binaural Ø5 mm) | | |
