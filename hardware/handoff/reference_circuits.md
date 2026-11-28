# Mạch kết nối tham khảo

**Phiên bản** V2 draft 5 · **Owner** C / kỹ sư · **Đầu vào** KiCad main V2/A1, D32/D35/D36, D-V2-16/20/22, review D · **Điểm mở** review F02/F04, fixture hai rail, kiểm mẫu · **Ngày** 2026-11-29

[KiCad main và lệnh tái tạo V1](../schematic/stethoscope_v1/README.md) · [Schematic PDF theo revision source](../schematic/stethoscope_v1/stethoscope_v1.pdf) · [Đối chiếu netlist](../schematic/stethoscope_v1/check_netlist.py) · [Review độc lập V1](../../reports/handoff/wave3_sch-review.md) · [Đóng điểm review theo D35](../../reports/handoff/wave3_hw-handoff.md)

Snapshot digital V1 ghi ERC 0, 25 net đối chiếu và 62/62 footprint (TOOL_CHECK). [Source KiCad digital](../schematic/stethoscope_v1/README.md) · [Review độc lập V1](../../reports/handoff/wave3_sch-review.md)

**Cartridge A1 · CONDITIONAL.** Schematic dùng ba strap 10 kΩ theo D-V2-12. Bản hiện hành gồm R28 và tụ đã áp MPN theo D-V2-20/22. Run `20261128T220735Z_V2-W2C_schematic` ghi ERC 0/0 và đối chiếu 21 net. J1 nối 1:1 theo số circuit của J_CART, với chân 3 là BCLK và 5 V chỉ ở chân 8. Kiểm continuity và đo từng hốc theo ICD trước khi cấp điện. Fit, rail và timing trên mẫu còn `PENDING_HARDWARE`. [Source KiCad A1](../schematic/analog_v2/) · [PDF 4 trang](../schematic/analog_v2/analog_v2.pdf) · [Netlist XML](../schematic/analog_v2/analog_v2.net) · [Kết quả kiểm](../schematic/analog_v2/verification.json) · [ICD](08_pin_map_icd.md)

**Main V2 · CONDITIONAL.** [PDF 9 trang](../schematic/stethoscope_v1/stethoscope_v1.pdf) và [kết quả kiểm hiện hành](../schematic/stethoscope_v1/verification.json) theo D-V2-16/20. J6 nhận CH2 5,00 V / 30 mA. J6.1 đi qua F1 Bourns MF-NSMF020X-2 (PTC 1206, giữ 200 mA tại 23 °C) và Q2 AO3401A đến J_CART.8/TP9. J6.2 về GND, R26 10 kΩ kéo gate Q2 xuống GND. Theo D-V2-20, GPIO8 WROOM pad 12 → MAIN.R27 → `MCLK` tại MAIN.TP8/J7.7. A1.U3.9 → A1.R28 → `ADC_DOUT` tại A1.TP7/J1.6 → `I2S_SD` tại MAIN.J7.6/GPIO6. Cả hai vị trí 0603 lắp 0 Ω mặc định. DNP mở đường tín hiệu. Thử 22–33 Ω sau khi đo ringing tại chân nhận. Rail 3V3 cartridge đến từ AP2112 qua R5, hoặc từ TP2 khi cấp trực tiếp 3,30 V và đã cách ly LDO. Kiểm trình tự cấp rail, inrush, backfeed và timing trên mẫu. [Nguồn lab và nguồn pin](09_power_budget.md) · [Điểm mở](14_OPEN_ISSUES.md) · [Review độc lập](../../reports/review/v2_prerelease_by_D.md)

Sheet 06 ghi chờ **30 ms theo D36** (đã đồng bộ firmware và script C07). [Điểm mở Q11](14_OPEN_ISSUES.md)

Tên net theo [requirements](requirements.md) và [pin map](pinmap.md). Giá trị dưới đây phục vụ schematic review và thử mẫu. Kỹ sư phần cứng chọn linh kiện, footprint, giá trị lắp và bố trí theo mẫu thực tế.

## Nguồn, tách USB và pin · PWR-01–06

```text
AA+  ── J1 JST-XH 2P ── Q1 AO3401A ── SW1.AA (1)
VBUS ── J3, nhánh ESD U5 ─────────────── SW1.USB (3)
Q1 gate ── R25 10 kΩ ── GND

SW1.COM (2) ── VIN ─── AP2112K-3.3 ─── 3V3_SYS
               │      EN=VIN, NC hở      │
        10 µF + 100 nF            10 µF + 100 nF
               │                         │
AA−, USB GND, WROOM GND ──────────────────┴── GND chung
```

- AP2112K-3.3TRG1 SOT25: pad 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT. Kiểm 10 µF danh định theo đường (C(V,T)) để điện dung hiệu dụng đạt ≥1 µF theo datasheet. Tụ đặt sát từng chân nguồn, đường về GND ngắn. Xác nhận inrush ở đầu cắm USB khi chốt tụ/bảo vệ. [AP2112 tr.1–3, 8, 12](https://www.diodes.com/datasheet/download/AP2112.pdf)
- `VIN_load ≈ OCV_pack − IIN×(R_pack+R_contact+R_switch+R_wire) − V_drop_protection`. Lấy OCV và nội trở theo mẫu AA mới/yếu, nhiệt và tải. Nội trở điển hình 150–300 mΩ/cell mới của E91 thuộc điều kiện hãng. Đo sụt trong xung trên pack ba viên thật.
- Tại 600 mA, dùng 0,400 V dropout max trong bảng để rà sơ bộ. `3,3×1,015 + 0,400 = 3,7495 V`, cách mốc VIN 3,8 V khoảng 50,5 mV. Bảng ±1,5% ở 1–30 mA, nên phép cộng này chỉ là screening. Cần thêm sai lệch line/load/nhiệt, ripple và dynamic sag. Không ngoại suy đặc tính dropout 500 mA từ đường điển hình để bảo đảm.
- `P≈(VIN−VOUT)×IOUT`. Với VIN 5,0 V và VOUT 3,3 V, 100/500 mA liên tục tương ứng 0,17/0,85 W. Theo θJA tham chiếu 184 °C/W, tăng nhiệt ước lượng lần lượt 31/156 °C ở steady-state. Con số này minh họa rủi ro 500 mA liên tục và chưa dự đoán junction của board. Kỹ sư chốt copper area, nhiệt độ vỏ/môi trường, duty của xung và derating đo được. S1 case025 ghi xung 500 mA dài 1 ms.
- SW1 MTS-103 ON-OFF-ON nối dây ba pad. Xác nhận chân chung, break-before-make và khả năng đóng cắt DC trên mẫu. Ở OFF cả hai đường hở. Chuyển nguồn sau khi kết thúc thu, ghi lại power cycle. Chỉ dùng USB để nạp/đo ở vị trí USB. Khi có cả pin và USB tại fixture, đo đường dương chưa chọn với tải/SMU phù hợp để phân biệt điện áp do rò và năng lượng cấp ngược. Kiểm backfeed khi board OFF qua ADC, USB D±, UART và I²S. Chốt việc khóa/che cổng USB khi chạy pin hoặc cách ngăn kết nối dữ liệu ngoài chế độ USB trong review.
- S5 Wave 1 mô phỏng gián đoạn selector 100 µs, rail xuống 1,52227 V. Nếu khảo sát tụ giữ áp, giới hạn lý tưởng `C ≥ I×Δt/ΔV`; ví dụ 500 mA, 100 µs, 0,165 V cho khoảng 303 µF trước khi tính ESR, DC bias, sai số và inrush. 100 µs là stimulus mô phỏng, thời gian ngắt cơ khí thực có thể dài hơn. V1 dự kiến cho phép reset khi chuyển nguồn. SIM05 Rev.B ghi 117 PASS_IN_ENVELOPE, 7 FAIL_IN_ENVELOPE do nhiệt và 168 OUT_OF_ENVELOPE. AP2112 behavioral áp dụng cho DC/dropout/nhiệt theo D31. Đo quá độ tải, ổn định vòng, nhiệt và backfeed tại T01. [SIM05 Rev.B](../../reports/handoff/wave3_power-reset.md)

## Reset và nạp · RST-01–03, MCU-01

```text
3V3_SYS ── R14 10 kΩ ±1% ── EN (WROOM pad 3, TP3)
                             ├── C6 1 µF ── GND
                             └── SW2 RESET ── GND
3V3_SYS ── R10 10 kΩ ───── GPIO0 ── SW3 BOOT ── GND
```

- D35 áp dụng RC theo Espressif. Hằng số thời gian danh định 10 ms, dòng qua R14 khi giữ nút khoảng 0,33 mA tại 3,3 V. Timing thực phụ thuộc ramp, ngưỡng EN, sai số R và điện dung hiệu dụng. Đo VIN/3V3/EN ở T01 theo RST-02. SIM02 RC-only FAIL ở ramp 50 ms. [sheet reset](../schematic/stethoscope_v1/02_Reset_EN.kicad_sch) · [Espressif · power-up/reset](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing)
- Firmware bật brownout nội mức danh định 2,98 V. Đo rail và log reset ở T01 khi boot, sụt tải và hồi nguồn. [D35](../../decisions/DECISIONS.md#L38)
- USB-Serial/JTAG gốc dùng nạp. Khi vào ROM thủ công, giữ BOOT, nhấn/thả RESET, giữ BOOT đến sau khi EN lên và strap được lấy mẫu. J4 có GND/TX/RX, dùng UART0 TTL 3,3 V dự phòng. [Espressif USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html)

## Phân phối 3V3 và I²S · PWR-04, MCU-02, MIC-01–04

```text
3V3_SYS ────────── WROOM VDD (pad 2), 22 µF || 100 nF → GND sát module
    └── 0 Ω ───── 3V3_MIC, 4,7 µF || 100 nF → GND sát connector
                   └── INMP441 VDD / CHIPEN, 100 nF tại cảm biến
GPIO4 ── R_BCLK ── SCK            R_BCLK/R_WS tại WROOM, 0 Ω khởi đầu
GPIO5 ── R_WS ──── WS             L/R → GND ở breakout, SD Hi-Z ngoài slot
GPIO6 ◀─────────── SD ──100 kΩ── GND (nếu breakout thiếu pulldown)
```

S3 có tụ cho `|Z|_max≈0,1363 Ω` so với `62,8319 Ω` không tụ tại 100 MHz trong mô hình, giúp định hướng bố trí tụ. Đo rail tại mỗi tải với đường mass ngắn và kiểm sụt trên dây. Nhánh 0 Ω dành cho đo dòng và khảo sát. Đối chiếu 3V3_MIC, rail peak và mức GPIO với MIC-01 trước khi chốt nguồn mic. Thay đổi topology chỉ lập đề xuất nếu rail/logic margin thiếu.

S4 so sánh 0/22/33 Ω trong đường truyền ideal 50 Ω, cạnh 2 ns, tải 15 pF. Với nhánh dây dài, overshoot lần lượt 2,21997/0,66038/0,16984 V. Ước lượng damping nguồn theo `Rseries ≈ Z0−Rdriver`, rồi chọn sau khi đo mức và timing ở chân nhận, bao gồm cả undershoot. Kiểm ground return và chiều dài dây trong fixture. Tụ dẫn nguồn nhỏ đặt sát chân, giữ bottom port thông và tránh vùng anten khi bố trí dây mic.

## Sense VIN/VBAT · ADC-01–02

```text
BAT_RAW (đầu pack tại J1) ── điểm đo pack riêng nếu bố trí
VBAT (VIN sau SW1) ──┬── TP_VBAT (TP1)
                     └── R11 160 kΩ ±1% ─┬── GPIO1 / ADC1_CH0 (pad 39)
                                          ├── R12 51 kΩ ±1% ── GND
                                          └── C10 100 nF ────── GND
```

- D32 cho `VADC = VBAT × 51/211`. Tại 5,5 V, với R11 thấp 1% và R12 cao 1%, `VADC,max = 5,5 × 51,51/(158,4+51,51) ≈ 1,34965 V`, còn khoảng 50,35 mV đến trần 1,4 V. Giữ trần này trong 5 ms đầu sau khi EN đạt 0,75×VDD ở mỗi lần khởi động. Phép tính DC giả định tải ADC và rò bằng 0, giới hạn VIN khảo sát là 5,5 V. Kiểm bằng trace VIN/ADC/EN, kể cả power-cycle và dòng chích khi MCU tắt. [Espressif mục ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc)
- Danh định `Rth = R11∥R12 ≈ 38,67 kΩ`, `τ ≈ 3,87 ms`, `fc ≈ 41,15 Hz`. Dòng cầu chia tại 5 V khoảng 23,70 µA. C10 đặt sát chân ADC. Chờ 30 ms trước lần đọc đầu theo D36. Bound bảo thủ 117,1 mV tại 4,0 V. Đo settling, lấy mẫu động và sụt ngắn với scope. [Ngân sách C07](../schematic/reset_power_notes/C07_adc_error_budget.md)
- D31 dùng VIN có tải ở LDO khi chọn AA. Dừng thu <4,0 V, cảnh báo 4,0–4,1 V (gồm hai đầu), bình thường >4,1 V. Hai mốc danh định tương ứng 0,96682 V và 0,99100 V tại ADC. D26 yêu cầu kiểm khi khởi động và giữ dừng qua rebound. Xác minh debounce, hysteresis, log, flush và cách nhận biết AA trên firmware.
- Khảo sát 6 dB (ATTEN2), curve fitting và hiệu chuẩn hai điểm quanh cửa sổ với DMM. Riêng ±10 mV tại ADC theo điều kiện hãng tương đương ±41,37 mV tại VIN. C07 cần cập nhật ngân sách tổng theo D32, gồm dung sai, tải ADC, nhiễu và settling. Ngân sách và phép đo trên mẫu vẫn **PENDING_HARDWARE**. Mốc 3,8 V thuộc kiểm nguồn có tải. [ADC-01–02](requirements.md) · [Handoff D32](../../reports/handoff/wave3_sch-divider.md)

## USB-C bench · USB-01–02

```text
CC1 (A5) ── R6 5,1 kΩ ── GND      CC2 (B5) ── R7 5,1 kΩ ── GND
DP (A6+B6) ──┬── R8 0 Ω ── GPIO20
             └── U5 pin 1/6
DM (A7+B7) ──┬── R9 0 Ω ── GPIO19
             └── U5 pin 3/4
VBUS (A4+A9+B4+B9) ── SW1.USB (3), U5 pin 5
GND ── J3 shield S1, U5 pin 2
```

U5 USBLC6-2SC6 đặt sát J3 GCT USB4105-GF-A. Dùng đường hồi GND ngắn. SBU1/SBU2 để hở, đi 90 Ω vi sai theo stackup. Kiểm inrush và backfeed ở T01, nhất là khi nối USB lúc chạy bằng pin hoặc ở OFF. Review CC và đường cấp ngược qua PHY theo điều kiện sử dụng. [GCT bản vẽ](https://gct.co/files/drawings/usb4105.pdf) · [ST USBLC6-2](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) · [Espressif USB](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#usb)

[Bảng kết quả SIM01–05 Wave 1](../../reports/handoff/wave3_hw-handoff.md)
