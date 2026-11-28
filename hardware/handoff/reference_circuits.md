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
3V3_SYS ── MAX809TEUR+T VCC (pad 3)
     └── 100 nF ── GND ── MAX809T GND (pad 1)

MAX809T /RESET (pad 2) ── RESET_N ── R1 8,2 kΩ ── EN WROOM (pad 3), TP_EN
                             │                     ├── nút RESET ── GND
                         R13 100 kΩ                └── C6 DNP ────── GND
                             │
                            GND

3V3_SYS ── 10 kΩ ── GPIO0 ── nút BOOT ── GND
```

- **Ngưỡng và rail:** SOT-23 suffix T có ngưỡng 3,04/3,08/3,11 V (min/typ/max ở 25 °C) và 3,00–3,15 V ở −40…+85 °C. Đáy mục tiêu 3,135 V thấp hơn corner 3,15 V 15 mV trước ripple. Ở +85…+105 °C, dùng 2,92–3,23 V làm bao kiểm bảo thủ từ dòng SOT-23 −40…+125 °C của datasheet, trong giới hạn vận hành của mã EUR. Yêu cầu startup là vượt ngưỡng max theo nhiệt độ và đủ guard band cho ripple/drop, rồi giữ qua timeout. Timeout 140/240/560 ms ở −40…+85 °C, 100–840 ms ở +85…+105 °C. Xem điều kiện và sweep trong [tham số model](max809t_model_params.md).
- **Xung đột:** U3 lái HIGH trong vận hành. Nối trực tiếp RESET_N và EN sẽ đặt ngõ ra HIGH xuống mass khi SW2 hoặc mạch nạp UART kéo EN thấp. R1 8,2 kΩ ±1% giới hạn dòng qua nút khi giữ lâu. Với R13 100 kΩ ±1% tại RESET_N, giả thiết HIGH DC ≤VCC và VCC ≤3,6 V, tải U3 khi EN nối mass ≤`3,6/8118 + 3,6/99000 ≈ 480 µA` (462 µA tại 3,465 V). Dữ liệu VOH ≥0,8×VCC tại 500 µA là mốc thiết kế. Mức 20 mA ở bảng Absolute Maximum là giới hạn stress. R13 xả dòng rò ở vùng VCC thấp theo Fig. 2. Bỏ pull-up 10 kΩ của mạch TLV để tránh cầu chia kéo EN lên khi U3 assert.
- **EN khi nút nhấn:** với điện trở đường kéo xuống ≤100 Ω (giả thiết kiểm T01), `V_EN ≤ VCC×100/(8118+100) + 10 µA×100 Ω` ≈45 mV tại 3,6 V, dưới 0,25×VDD. Mạch kéo xuống bổ sung, nếu về sau cần, phải chịu dòng qua R1 và có `V_EN ≤0,25×VDD` ở tải thực, kể cả thời gian giữ ≥50 µs.
- **EN do supervisor điều khiển:** dùng ngân sách rò EN và fixture ±10 µA để screening. Khi nhả, tải DC ước tính ≤46,4 µA từ R13 và rò. Với cùng rail tại U3 và WROOM, `V_EN,H ≥ 0,8×VCC − 10 µA×8282 Ω` theo điều kiện VOH, với VCC tiến tới ngưỡng 3,15 V từ phía trên cho 2,437 V, cao hơn VIH 2,363 V khoảng 75 mV. Khi assert, `V_EN,L ≤ 0,30 V + 10 µA×8282 Ω = 0,383 V` ở vùng áp có điều kiện VOL phù hợp; tại VDD=3,0 V biên đến VIL 0,75 V là 0,367 V. Ở gần/mất nguồn, đo thực mức RESET_N và EN với rò, tải và probe. Khi VCC <1 V, ADI mô tả MAX809 ngừng kéo xuống và R13 tạo đường xả.
- **C6 DNP:** nếu thử 1 nF, `τ=R1×C6≈8,2 µs`. Với bước VOH lý tưởng 3,3 V và EN từ 0 V, mốc 0,75×VDD khoảng 11,4 µs. Với bước bảo thủ `V∞=0,8×3,15−10 µA×8282 Ω`, R1 max và 1 nF danh định, mốc khoảng 29 µs. Các phép tính giả định ngõ ra chuyển bậc và chưa gồm đáp ứng, dung sai C, ký sinh hoặc source impedance của U3. Trong sụt sâu, dòng xả tụ qua R1 có thể vượt điều kiện sink 50 µA ở vùng áp thấp, nên khảo sát tụ, độ sâu/thời lượng sụt và hồi phục bằng model rồi đo.
- **Nạp:** USB-Serial/JTAG của ESP32-S3 có thể tự vào download mode qua USB gốc. V1 dùng GPIO19/20 và bỏ mạch DTR/RTS UART. BOOT/RESET tay vẫn dùng để khôi phục khi USB mất enumerate hoặc cần vào ROM thủ công, UART0 là dự phòng. Giữ BOOT, nhấn/thả RESET, giữ BOOT tới sau khi EN đã lên và strap được lấy mẫu, sau đó thả BOOT. [ADI Rev.11 tr.2–6](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [Espressif USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html) · [esptool](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/esptool/advanced-options.html)

SIM02 RC-only và SIM02 Rev.B TLV803 thuộc lịch sử đối chứng. SIM02 Rev.B TLV đạt tiêu chí timing nhả 75/75 case và FAIL `settled_vil_margin` ở 3/3 case với tụ EN 1 µF. MAX809T chờ Codex-C mô phỏng push-pull và T01. [Run và giới hạn](../../reports/handoff/wave3_hw-handoff.md#đồng-bộ-với-power-reset)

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
