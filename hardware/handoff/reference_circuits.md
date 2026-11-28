# Mạch kết nối tham khảo

Tên net theo [requirements](requirements.md) và [pin map](pinmap.md). Giá trị dưới đây phục vụ schematic review và thử mẫu. Kỹ sư phần cứng chọn linh kiện, footprint, giá trị lắp và bố trí theo mẫu thực tế.

## Nguồn, tách USB và pin · PWR-01–06

```text
AA+  ── J_BAT / bảo vệ ── SW_PWR.AA
VBUS ── bảo vệ/inrush ─── SW_PWR.USB

SW_PWR.COM ── VIN ─── AP2112K-3.3 ─── 3V3_SYS
               │      EN=VIN, NC hở      │
        10 µF + 100 nF            10 µF + 100 nF
               │                         │
AA−, USB GND, WROOM GND ──────────────────┴── GND chung
```

- AP2112K-3.3TRG1 SOT25: pad 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT. Kiểm 10 µF danh định theo đường (C(V,T)) để điện dung hiệu dụng đạt ≥1 µF theo datasheet. Tụ đặt sát từng chân nguồn, đường về GND ngắn. Xác nhận inrush ở đầu cắm USB khi chốt tụ/bảo vệ. [AP2112 tr.1–3, 8, 12](https://www.diodes.com/datasheet/download/AP2112.pdf)
- `VIN_load ≈ OCV_pack − IIN×(R_pack+R_contact+R_switch+R_wire) − V_drop_protection`. Lấy OCV và nội trở theo mẫu AA mới/yếu, nhiệt và tải. Nội trở điển hình 150–300 mΩ/cell mới của E91 thuộc điều kiện hãng. Đo sụt trong xung trên pack ba viên thật.
- Tại 600 mA, dùng 0,400 V dropout max trong bảng để rà sơ bộ. `3,3×1,015 + 0,400 = 3,7495 V`, cách mốc VIN 3,8 V khoảng 50,5 mV. Bảng ±1,5% ở 1–30 mA, nên phép cộng này chỉ là screening. Cần thêm sai lệch line/load/nhiệt, ripple và dynamic sag. Không ngoại suy đặc tính dropout 500 mA từ đường điển hình để bảo đảm.
- `P≈(VIN−VOUT)×IOUT`. Với VIN 5,0 V và VOUT 3,3 V, 100/500 mA liên tục tương ứng 0,17/0,85 W. Theo θJA tham chiếu 184 °C/W, tăng nhiệt ước lượng lần lượt 31/156 °C ở steady-state. Con số này minh họa rủi ro 500 mA liên tục và chưa dự đoán junction của board. Kỹ sư chốt copper area, nhiệt độ vỏ/môi trường, duty của xung và derating đo được. S1 case025 ghi xung 500 mA dài 1 ms.
- Ở OFF cả hai đường hở. Chuyển nguồn sau khi kết thúc thu, ghi lại power cycle. Chỉ dùng USB để nạp/đo ở vị trí USB. Khi có cả pin và USB tại fixture, đo đường dương chưa chọn với tải/SMU phù hợp để phân biệt điện áp do rò và năng lượng cấp ngược. Kiểm backfeed khi board OFF qua ADC, USB D±, UART và I²S. Chốt việc khóa/che cổng USB khi chạy pin hoặc cách ngăn kết nối dữ liệu ngoài chế độ USB trong review.
- S5 Wave 1 mô phỏng gián đoạn selector 100 µs, rail xuống 1,52227 V. Nếu khảo sát tụ giữ áp, giới hạn lý tưởng `C ≥ I×Δt/ΔV`; ví dụ 500 mA, 100 µs, 0,165 V cho khoảng 303 µF trước khi tính ESR, DC bias, sai số và inrush. 100 µs là stimulus mô phỏng, thời gian ngắt cơ khí thực có thể dài hơn. V1 dự kiến cho phép reset khi chuyển nguồn. **Chờ SIM05 Rev.B** và T01 để xác minh envelope.

## Reset và nạp · RST-01–03, MCU-01

```text
3V3_SYS ────────── TLV803EA30DBZR VDD (pad 3)
     ├── 100 nF ── GND ──── supervisor GND (pad 1)
     └── 10 kΩ ──┬──── EN WROOM (pad 3), TP_EN
                 ├──── /RESET supervisor (pad 2, open-drain)
                 ├──── nút RESET ─── GND
                 └──── C_EN DNP ──── GND

3V3_SYS ── 10 kΩ ── GPIO0 ── nút BOOT ── GND
```

- TLV803EA30DBZR, DBZ không chỉ thị R/V, có pinout 1 GND, 2 RESET, 3 VDD. Ngưỡng rơi 3,08 V ±2% → 3,0184–3,1416 V. Hysteresis 0,9–1,5% của ngưỡng rơi → ngưỡng nhả ước tính 3,0456–3,1887 V. Timeout A 130–270 ms (200 ms typ). Mục tiêu rail ±5% có đáy 3,135 V, thấp hơn nhả worst case khoảng 54 mV. Tách tiêu chí rail hợp lệ khi chạy và điện áp tối thiểu để chắc chắn khởi động. Giữ guard band cho PDN và dung sai trước khi duyệt.
- `I_pull ≈ 3,3 V/10 kΩ = 0,33 mA`. So với VOL max 0,3 V ở điều kiện bảng TI (0,5 mA tại VDD=1,7 V, 2 mA tại VDD=3,3 V, VDD dưới ngưỡng theo điều kiện thử), kiểm thêm tổng tải của nút, adapter nạp và C_EN. TI đặc tả V_POR 0,7 V với sink 15 µA và VOL ≤0,3 V. 10 kΩ pull-up cùng rail có thể đòi nhiều hơn 15 µA ở vùng này. Xác minh EN ở ramp chậm bằng scope ở tải thực.
- C_EN để DNP ban đầu. Nếu cần khảo sát, lắp 1 nF và so với DNP. Khi nhả, `t(0,75×VDD)≈1,386×R_EN×C_EN` cho bước áp lý tưởng, khoảng 13,9 µs với 1 nF. Khi assert, kiểm (I_C=C×dV/dt) và ngưỡng EN thấp. R/C 10 kΩ/1 µF của Wave 1 dành cho đối chứng. `tPD_HL` 30 µs typ/50 µs max chỉ theo overdrive quy định. Vùng glitch cận ngưỡng và sụt áp sâu cần scope. Supervisor giữ reset theo điều kiện rail, firmware xử lý dừng thu do pin yếu.
- Nạp tay: giữ BOOT, nhấn RESET, thả RESET, chờ EN lên rồi thả BOOT. V1 ưu tiên native USB và header UART0. Nếu thêm DTR/RTS, dùng mạch kéo xuống tương thích wired-OR và test upload với supervisor đang giữ EN. [TI TLV tr.3–4, 8–9, 17–19, 26](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) · [Espressif hardware checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)

Run SIM02 Rev.B dùng model behavioral. Tiêu chí nhả EN sau rail ổn định đạt 75/75 case, và `settled_vil_margin` FAIL ở 3/3 case khảo sát tụ EN danh định 1 µF. Giữ footprint DNP cho lần đầu, kiểm T01 từ VDD=0 V và khi sụt áp. [Run và giới hạn](../../reports/handoff/wave3_hw-handoff.md#đồng-bộ-với-power-reset)

MAX803TEXR+T là phương án dự phòng SC70-3 với footprint riêng. MCP130T-315I/TT là SOT-23-3 với pull-up nội 5 kΩ, cần tính lại tổng dòng kéo khi giữ RESET. Dùng đúng datasheet theo mã hàng và review lại pinout, ngưỡng và timing khi thay. [ADI Rev.11](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [Microchip DS11184D](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf)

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
BAT+ ─── TP_VBAT                           VIN (chân AP2112) ── 36 kΩ ─┬── GPIO1 / ADC1_CH0
                                                                       ├── 10 kΩ ── GND
                                                                       └── 100 nF ─ GND
```

- `VADC = VIN × 10/(36+10)`. 3,8/3,9 V tại VIN cho 0,8261/0,8478 V tại ADC, cách nhau 21,7 mV. Ở VIN 6,0 V, với R ±0,1% độc lập, ngõ vào max khoảng 1,3064 V. Điều này thấp hơn 1,4 V trong điều kiện startup nêu ở yêu cầu ADC-01. 6,0 V là biên kiểm phép tính theo max recommended VIN của AP2112, ngoài mốc bench USB 5 V danh định.
- `Rth=36 kΩ∥10 kΩ≈7,83 kΩ`. Với 100 nF, `τ≈0,783 ms`, `fc≈203 Hz`, `5τ≈3,91 ms`. Đây là settling của RC ngoài. Kiểm ADC acquisition/load của tụ lấy mẫu theo tốc độ sử dụng, bỏ mẫu đầu sau khi bật/mux nếu cần. Cầu chia lấy khoảng 109 µA ở 5 V khi VIN cấp, tách khỏi pack qua selector ở OFF. Kiểm ADC pin injection khi VIN còn mà 3V3 chưa có hoặc vừa mất.
- Trong chế độ AA, ADC VIN đọc điện áp pin thực cấp tới LDO. Nếu cần đo cả VBAT ở đầu pack bằng firmware, đề xuất nhánh chia tương tự trên ADC1_CH1/GPIO2, có ngắt khi OFF để hạn dòng chờ và tránh cấp qua ADC. Khi có hai kênh, hiệu chuẩn từng kênh và lấy `VBAT−VIN` dưới cùng tải. Phép dừng 3,8 V vẫn dựa vào VIN tại LDO.
- Khởi đầu khảo sát 6 dB để phủ đủ vùng lên đến 6,0 V tại VIN. Mức sai số ±10 mV ở chân ADC theo ESP-HW tương đương khoảng ±46 mV tại VIN, trước sai số divider và nhiễu. Hiệu chuẩn hai điểm bằng DMM quanh cửa sổ, xác nhận sai số còn lại đủ tách mốc cảnh báo/dừng, kiểm bộ lọc có bỏ sót sụt xung. Dùng scope để đo VINmin; giá trị ADC lọc phục vụ chính sách firmware.
- Worker power-reset khảo sát 120 kΩ/47 kΩ ±1%. Với biên trên theo dung sai, phương án đó cho khoảng 1,413 V tại VIN 4,95 V và 1,499 V tại VIN 5,25 V, nằm trong vùng 1,4–2,0 V hãng yêu cầu tránh khi ADC đã nối trong 5 ms đầu sau EN. Giữ 36 kΩ/10 kΩ làm đề xuất cho đầu ADC nối liên tục. Nếu chọn cầu chia dòng thấp hơn, review trình tự cấp, acquisition và hiệu chuẩn. [Nguồn và snapshot](../../reports/handoff/wave3_hw-handoff.md#đồng-bộ-với-power-reset)
- Đề xuất chốt debounce theo thời gian ghi/flush và hysteresis qua thực nghiệm. Khi dừng, ghi nguyên nhân, flush và giữ trạng thái dừng qua rebound trong phiên; kiểm cả mất nguồn và reboot khi pin hồi áp trước khi chốt cách resume. Nêu rõ bất kỳ lưu trữ/latch bổ sung như một đề xuất nếu chính sách firmware chưa đủ. **Chờ SIM05 Rev.B** cho ngưỡng và cách xử lý rebound. [Espressif mục ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc)

## USB-C bench · USB-01–02

```text
CC1 (A5) ──5,1 kΩ──GND          CC2 (B5) ──5,1 kΩ──GND
DP (A6+B6) ──┬────── R_DP ───────── GPIO20
             └────── ESD kênh 1 ─── GND
DM (A7+B7) ──┬────── R_DM ───────── GPIO19
             └────── ESD kênh 2 ─── GND
VBUS (A4+A9+B4+B9) ── bảo vệ dòng/ESD theo review ── nhánh USB của SW_PWR
```

SBU1/SBU2 để hở theo ứng dụng USB 2.0. Chốt nối shield và dòng về ESD với kỹ sư. TI TPD2EUSB30DRTR là ứng viên hai kênh, 0,7 pF typ theo datasheet, dùng trên D±, xem net và pinout package trước khi đặt. Dành footprint R series gần WROOM theo hướng dẫn Espressif và C shunt DNP, dùng 90 Ω vi sai theo stackup. VBUS/CC cần đánh giá bảo vệ riêng. Với USB bench, kiểm 5 V và nguồn cấp cho cổng trước khi dùng tải. Chế độ USB self-powered cần review nhận biết VBUS, attach/disconnect và đường cấp ngược tại PHY nếu nhóm muốn vận hành khi vẫn dùng pin. [GCT bản vẽ](https://gct.co/files/drawings/usb4105.pdf) · [TI ESD](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) · [Espressif USB](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#usb) · [USB self-powered](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/usb_device.html#self-powered-device)

[Bảng kết quả, đường dẫn S1–S5 và trạng thái Rev.B](../../reports/handoff/wave3_hw-handoff.md)
