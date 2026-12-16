# SIM3-PWR — mô phỏng cấp hệ thống: pin 3×AA → Q1 → AP2112 → 3V3, nhiệt LDO, FSM pin

Mức bằng chứng theo `Instruction/Evidence_Integrity.md`: **MODEL_SIM / CIRCUIT_SIM** (Simscape, Stateflow, MATLAB) và **DERIVED**. Không thay cho bench. Owner đổi IC so với định hướng đầu: không phải bug.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T171330Z_HWV1_SIM3-PWR/` (`manifest.json` có sha256 đầu vào/đầu ra, MATLAB 25.1.0.2973910 R2025a Update 1, lệnh). Script nhỏ: `hardware/pcb_v1/review/sim3/SIM3-PWR/` (`sim3pwr_*.m`, `sim3pwr_drv.c`). Mạch lấy từ `Main_board.net` (xem HV-A §0). Tên model `sim3pwr_*`, 1 phiên MATLAB một lúc, parfor 4 worker.

## 1. Trả lời nhanh

| Câu hỏi | Kết quả (nominal 25 °C, pin mới, Monte Carlo 400 mẫu/chế độ) |
|---|---|
| Pin chạy được bao lâu **đến khi firmware STOP** | BLE stream liên tục (Iavg 109 mA): trung vị **2,27 h**, p5 **1,23 h**, p95 3,53 h. BLE quảng bá chờ (47 mA): 7,71 h (p5 4,64). USB capture chạy bằng pin, J1 1-2 (65 mA): 7,26 h (p5 4,79). WARN đến ~0,6 h trước STOP (stream) |
| Pin còn bao lâu nếu **không có** STOP (đến 3V3 <2,9 V, Simscape) | stream 21,0 h, adv 55,2 h, USB capture 38,7 h. Lúc STOP mới dùng **~10 % dung lượng** (249 mAh; cell ≈1,37 V) |
| Firmware STOP đúng lúc? | Đúng theo nghĩa an toàn: STOP xảy ra khi VBAT trung bình ~4,09 V, LDO còn dư ~0,6 V. Nhưng quá sớm cho 3×AA (§5) |
| LDO quá nhiệt? | Chạy pin: Tj max 53,7 °C (Ta 25) / 69,1 °C (Ta 40), stream. Chạy USB không pin ở 5,0 V: 45–74 °C tùy tải. **355 mA liên tục từ USB 5,25 V: 147 °C (Ta 25) / 162 °C (Ta 40) > 150 °C** (cận trên, tải này không liên tục trong firmware) |
| Brownout ngoài ý muốn? | **P(brownout trước STOP) = 0/400** ở cả ba chế độ (cận trên 95 % ≈ 0,75 %). 3V3 đỉnh dòng tại điểm STOP ≥ 3,233 V (MC, Rdo max). Brownout 2,98 V chỉ xuất hiện ở DoD ≈80 % (~18,8 h) |

## 2. Sơ đồ khối và mô hình

```
CN1 pin 3×AA ─ R_hold 50 mΩ ─ Q1 AO3401A (Rds 60 mΩ) ─ J1 20 mΩ ─ VBAT ─┬─ C1 1 µF
 (Battery Table-Based:                                                    ├─ Iq+Iload (nguồn dòng điều khiển)
  OCV/Ri theo SOC,T; AH(I,T))          USB 5 V + 0,3 Ω (J1 2-3 / cả hai)  └─ LDO behavioral: V3V3 = min(3,3 ; VBAT−Rdo·I) − Rs·I, cực 2 µs
3V3_SYS ─ C5 22 µF, C4 100 nF ─ tải ESP32+mic theo profile dòng ;  Nhiệt: P=(Vin−Vout)·I+Vin·Iq → Thermal Mass (Cth) → θJA → Tamb
VBAT → R14 160k/R15 51k (±1 %) → ADC GPIO1 ATTEN 6 dB (±10 mV) → 16 mẫu TB → FSM battery_state (Stateflow / C)
```
Khối dùng (đã tra bằng `get_param`, không đoán): `ee_lib/Sources/Battery (Table-Based)`, `ee_lib/Semiconductors & Converters/P-Channel MOSFET`, Controlled Voltage/Current Source, Voltage Sensor, `Thermal Mass`, `Thermal Resistor`, `Temperature Source`, `Controlled Heat Flow Rate Source`, `Solver Configuration` (hai mạng: điện, nhiệt), Stateflow Chart.

**Hai thang thời gian** (theo yêu cầu): (a) mô hình dòng **trung bình** cho xả nhiều giờ (Simscape, ode23t, ~15–25 s/ca); (b) cửa sổ **0,5–0,6 s, bước ≤20 µs** với profile dòng thật (BLE connection event, boot, adv) cho đỉnh/brownout. Burst trong lúc đọc ADC của firmware được mô hình giải tích (pha ngẫu nhiên). Mô hình giải tích dùng cho Monte Carlo cùng các bảng với khối Battery; so với Simscape: **|ΔVBAT| ≤ 9,6 mV** trên 5 ca (trung vị 1,1–1,8 mV), t_STOP lệch ≤ 0,05 h (`runE`).

## 3. Tham số và nguồn

| Nhóm | Giá trị | Nguồn / trạng thái |
|---|---|---|
| Pin 3×AA | OCV theo DoD từ đường xả 100 mA @21 °C: CCV 1,58→1,45 (1 h)→1,31 (5 h)→1,20 (15 h)→0,80 V (24,5 h); OCV = CCV + 0,1 A·Ri | Energizer Alkaline Handbook hình 12 tr.11 (**số hóa tay, ±0,02 V**) |
| Dung lượng đến 0,8 V | 2850/2470/1900/1400 mAh tại 25/100/250/500 mA; AH đặt theo dòng TB của ca | E91 tr.1, Handbook hình 13 tr.11 (đọc cột bằng mắt ±100 mAh) |
| Hệ số theo nhiệt độ | 0/20/40 °C: ×0,98/1,0/1,10 (25 mA) và ×0,42/1,0/1,13 (250 mA), nội suy log theo dòng | Handbook hình 6, 8 tr.5–6 (số hóa) |
| Ri cell | 0,20 Ω @21 °C lúc mới (E91: 150–300 mΩ); × (1…4,3) theo DoD (hình 10 tr.9); × f(T) (hình 11 tr.10: −40 °C 0,90, 0 °C 0,23, 20 °C 0,15, 40 °C 0,09 Ω) ; MC ×U(0,75;1,5) | E91 tr.1, Handbook tr.9–10 |
| Holder+dây, J1 | 50 mΩ, 20 mΩ | ASSUME (theo HV-A) |
| Q1 AO3401A | Rds 60 mΩ @Vgs −4,5 V, Vth −0,9 V; ID −4 A | AO3401A datasheet (RDS(ON) <60 mΩ @−4,5 V). Không mô hình diode thân (kênh đối xứng) |
| AP2112K-3.3 | Vout 3,3 V ±1,5 %; dropout 125/200 mV @300 mA, 250/400 mV @600 mA → Rdo 0,417 (typ)/0,667 Ω (max); Iq 55/80 µA; Imax 600 mA; Ishort 50 mA; θJA SOT25 **184 °C/W** (không tản nhiệt); Tj abs max 150 °C | DS39724 Rev.2-2 tr.3 (θJA), bảng 3,3 V tr.7–8 (theo HV-A: tr.8). Rs ngõ ra 80 mΩ, cực 2 µs, Cth 0,05 J/K: **ASSUME** |
| ESP32-S3-WROOM-1 | VDD 3,0–3,6 V, IVDD ≥0,5 A (tr.27, Bảng 6-2). BLE TX 9 dBm **202 mA**, 20 dBm 344 mA, RX 93 mA (tr.28, Bảng 6-5). Wi-Fi TX peak **355 mA** (tr.28, Bảng 6-4, chỉ dùng làm cận trên cho boot/stress). Modem-sleep 160 MHz: WAITI 42,3 mA, 2 lõi chạy 64,1 mA (Typ2, ngoại vi bật), Typ1 49,6; 240 MHz 81,3 (tr.29, Bảng 6-6). Deep-sleep 7–8 µA (tr.30) không dùng (firmware chưa ngủ sâu) | Espressif v1.8. PSRAM N8R8 chạy: datasheet không cho dòng → **chưa tính** |
| Mic | 0,65 mA (đề bài 0,3–1) | ASSUME giữa dải |
| 3V3_CART | 0 mA (không có số liệu); độ nhạy +10 mA ở §6 | Chưa biết |
| BLE stream | PCM16 16 kHz = 32 kB/s, MTU 247 (payload 244), PHY 1M: 131 gói/s, mỗi gói TX 2,09 ms + IFS + ACK RX 0,08 ms; CI 30 ms (MC 7,5–50). TX duty ≈27 %. Iavg **109,1 mA**, đỉnh **224,5 mA** (=202 + (64,1−42,3) + mic) | Cấu hình `sdkconfig.defaults.ble`; chuỗi gói và TX 9 dBm: **ASSUME** (công suất TX mặc định NimBLE không kiểm trong repo) |
| BLE adv | chu kỳ 100 ms, sự kiện 3 ms; Iavg 47,2 mA | ASSUME chu kỳ adv |
| USB capture | CPU 64,1 mA + mic → 64,8 mA (không đo dòng PHY USB) | Bảng 6-6; ASSUME |
| USB | 5,0 V (±0,25), 0,3 Ω cáp | ASSUME (HV-A 0,1–0,5 Ω) |
| Firmware | STOP <4000 mV, WARN ≤4100, phục hồi ≥4150, debounce 3, 100 ms, 16 mẫu, chia áp 160k/51k, brownout 2,98 V | `battery_state.c`, `Kconfig.projbuild`, `sdkconfig.defaults` (D35) |
| ADC | ±10 mV tại chân (ATTEN2, 0–1600 mV) ⇒ ±41 mV ở VBAT; nhiễu 3 mV RMS (ASSUME); R14/R15 ±1 % (BOM chưa ghi) | ESP32-S3 datasheet Bảng 5-6 tr.66 (**thứ tự cột trích PDF, nên kiểm bằng mắt**); HV-A A13 |

## 4. Kết quả

### 4.1 Xả pin từng chế độ (Simscape trung bình dòng + FSM đọc ADC mô phỏng)
Ca nominal (Rdo typ, không lệch), thời gian là giờ kể từ pin mới:

| Chế độ | Iavg / Ipk (mA) | WARN | STOP | VBAT TB lúc STOP | mAh dùng | 3V3 min đỉnh lúc STOP | 3V3 mất ổn áp (đỉnh / TB) | Brownout 2,98 V (Rdo max) |
|---|---|---|---|---|---|---|---|---|
| BLE stream, 25 °C | 109,1 / 224,5 | 1,71 | 2,28 | 4,085 V | 249 | 3,282 V | 15,2 h / 18,5 h | 18,8 h |
| BLE stream, 40 °C | idem | 2,10 | 3,02 | 4,070 V | 329 | 3,282 V | 18,1 h / 20,9 h | 21,6 h |
| BLE stream, 0 °C | idem | 0,75 | 1,04 | 4,138 V | 113 | 3,282 V | 7,4 h / 10,2 h | 10,1 h |
| BLE adv chờ, 25 °C | 47,2 / 224,5 | 5,68 | 7,67 | 4,078 V | 362 | 3,282 V | 38,8 h / 50,7 h | 48,1 h |
| USB capture trên pin, 25 °C | 64,8 / 64,8 | 4,10 | 6,51 | 4,022 V | 421 | 3,295 V | 35,3 h | 38,1 h |

(Đồ thị: `png/fig1_discharge_stream.png`, `png/fig2_modes.png`, `png/fig3_fsm_zoom.png` trong thư mục run.) Chế độ "USB không pin" (J1 2-3): không xả; VBAT = 4,97–5,22 V, 3V3 = 3,27–3,295 V; FSM đọc ~5 V nên luôn NORMAL (không có ý nghĩa STOP). Kết quả nhiệt ở §4.3.

### 4.2 Đỉnh dòng và brownout (cửa sổ ms, Rdo max, 25 °C, Simscape)
3V3 thấp nhất theo mức đã xả (DoD), tải BLE stream 224 mA đỉnh: DoD 0/10/15/20/40 % → **3,282 V** (LDO còn điều áp), 80 % → **2,991 V**, 90 % → 2,654 V, 95 % → 2,312 V. VBAT đáy trong burst: 4,646/3,999/3,914/3,830/3,638/3,158 V. Điểm STOP (DoD ≈10–12 %) có VBAT đáy ~3,95–4,0 V, LDO cần ≥ ~3,47 V (Rdo max, 224 mA): **biên ≈ 0,45–0,5 V (≈ 85 % dung lượng còn lại trước khi 3V3 chạm 2,98 V)**. Ca boot (đỉnh 355 mA, 4 xung 5 ms, DoD 15 %): 3V3 min 3,272 V; stress 355 mA đều: 3,272 V ở DoD 15 %, **2,649 V ở DoD 80 %**. Độ dài chu kỳ CI 7,5/30/50 ms và dòng quảng bá không đổi 3V3 min (do chỉ phụ thuộc đỉnh, không phụ thuộc độ rộng; xem giới hạn LDO động). `png/fig5_fast_window.png`.

### 4.3 Nhiệt AP2112 (Simscape thermal, θJA 184 °C/W, Cth 0,05 J/K, 60 s đến ổn định)
| Điều kiện | P (W) | Tj (°C) Ta 25 | Tj (°C) Ta 40 |
|---|---|---|---|
| Pin mới (4,7–4,9 V), BLE stream, trong xả | 0,171 | **53,7** | **69,1** |
| Pin mới, adv / USB capture (Ta 25) | — | 37,8 / 42,4 | — |
| USB 5,0 V, 65 mA (USB capture) | 0,110 | 45,1 | 60,1 |
| USB 5,0 V, 109 mA (BLE stream tương đương) | 0,183 | 58,6 | 73,6 |
| USB 5,25 V, 109 mA | 0,210 | — | 78,6 |
| USB 5,25 V, 355 mA liên tục (cận trên, không có trong firmware) | 0,665 | **147,2** | **162,2** |
| cùng ca, θJA 120 °C/W (giả định đồng PCB tốt hơn) | 0,665 | — | 119,8 |
Tj giảm theo xả (VBAT hạ). Tải liên tục an toàn từ USB 5 V ≈ <190 mA (khớp HV-A A5). θJA thực phụ thuộc đồng PCB (HV-D, chưa có số).

### 4.4 Firmware FSM: Stateflow so với C
- Dựng lại `battery_state.c` bằng **Stateflow chart** (`sim3pwr_chart.m`; 4 state NORMAL/WARN/STOP/BYPASS, junction + condition action giữ đúng thứ tự "đếm trước, xét sau" của C; model lưu `sim3pwr_fsm_sf.slx`) và bản MATLAB (`sim3pwr_fsm.m`).
- C biên dịch gcc host với `sdkconfig.h` giả (4000/4100/50/3): `tests/check_battery_state.c` **54 PASS, 0 FAIL**. Driver `sim3pwr_drv.c` gọi trực tiếp `battery_start/battery_update`.
- So 1:1 cùng chuỗi mV (40 chuỗi random-walk quanh ngưỡng + 260 chuỗi biên 3999/4000/4001/4099/4100/4101/4149/4150/4151/invalid): **C vs MATLAB 58 932 bước, 0 lệch**; **C vs Stateflow 12 chuỗi, 4 800 bước, 0 lệch**. Phủ: NORMAL 9 824, WARN 2 825, STOP 46 283 bước; **BYPASS không kiểm** (chart không có nhánh bypass; C có `#ifdef`).
- Hành vi đã thấy khi đọc ADC mô phỏng: ngưỡng 4000 mV tương ứng **VBAT TB ≈ 4,09 V** vì đỉnh TX (ΔI≈115 mA × Rpath 0,7–0,9 Ω ≈ 0,09 V) kéo các lần đọc xuống; chuỗi 3 lần đọc liên tiếp <4000 đủ để STOP. Sai số ADC/chia áp (±41 mV, ±1,5 % tỉ lệ) nhỏ hơn sag này.

## 5. Điểm STOP so với điểm LDO mất ổn áp
Biên là **rất lớn (≈ 13–19 h với stream 25 °C, ≈16 h trung vị MC, tối thiểu 8,95 h)**, tức STOP xảy ra khi pin còn ≈90 % dung lượng; điểm STOP không bị giới hạn bởi LDO mà bởi ngưỡng 4000 mV. Độ nhạy ngưỡng (stream, Rdo max, giải tích; `fig6_stop_threshold.png`):

| STOP (mV) | t_STOP 0/25/40 °C (h) | mAh dùng @25 °C | biên đến brownout @25 °C (h) |
|---|---|---|---|
| 3800 | 2,10 / 4,98 / 6,36 | 543 | 13,4 |
| 3900 | 1,40 / 3,51 / 4,55 | 383 | 14,9 |
| 4000 (hiện tại) | 1,03 / 2,25 / 3,07 | 245 | 16,2 |
| 4100 | 0,75 / 1,70 / 2,14 | 185 | 16,7 |
| 4200 | 0,55 / 1,20 / 1,47 | 131 | 17,2 |
Độ nhạy khác (STOP 4000): CPU 240 MHz → t_STOP 1,84 h; +10 mA cartridge → 2,03 h. D17 (dừng 3,8 V) và D31 (4,0 V vì ngân sách sai số ADC 127–130 mV) là quyết định của owner: mô phỏng cho thấy sag burst ~0,09 V và sai số ADC ±41 mV, đều thấp hơn mức dư ~0,5 V trước khi LDO mất ổn áp, nên hạ ngưỡng xuống ~3,8 V vẫn còn biên 13 h; **không đổi thiết kế ở đây**, chỉ báo số liệu.

## 6. Monte Carlo (≥200: 400 mẫu/chế độ, `parfor` 4 worker; 53–101 s/chế độ)
Biến: Ri cell ×U(0,75;1,5), nhiệt pin 0–40 °C, CI 7,5–50 ms, I_cpu 49,6–64,1 mA, mic 0,3–1 mA, Rdo U(0,417;0,667), Vreg ±1,5 %, R14/R15 ±1 % đều, offset ADC ±10 mV (cộng nhiễu 3 mV), pha burst ngẫu nhiên mỗi lần đọc. Không chạy lệch Simscape mỗi mẫu (Battery có tham số compile-time, ~15–25 s/mẫu); dùng mô hình giải tích đã đối chiếu (§2).

| Chế độ | t_STOP trung vị / p5 / p95 (h) | t_STOP min–max | WARN trung vị (h) | % dung lượng dùng lúc STOP (trung vị) | Brownout trung vị / p5 (h) | Biên brownout−STOP min / p5 (h) | P(brownout trước STOP) |
|---|---|---|---|---|---|---|---|
| BLE stream | **2,27 / 1,23 / 3,53** | 0,80–4,38 | 1,66 | 9,4 % | 18,96 / 11,85 | 8,95 / 10,47 | **0/400** |
| BLE adv | 7,71 / 4,64 / 11,73 | 3,37–13,71 | 5,48 (31 mẫu không qua WARN) | 13,9 % | 45,2 / 34,7 | 23,7 / 28,5 | 0/400 |
| USB capture/pin | 7,26 / 4,79 / 10,23 | 3,57–13,17 | 4,62 | 16,3 % | 41,4 / 31,9 | 23,1 / 26,7 | 0/400 |
Theo nhiệt (stream): 0–15 °C t_STOP trung vị 1,53 h (p5 1,07); 15–30 °C 2,35 h (p5 1,88); tương quan t_STOP–T = 0,86. VBAT TB lúc STOP: 4,107 V trung vị (p5 4,048; p95 4,172). `png/fig4_montecarlo.png`.

## 7. Kịch bản người dùng
| Ca | Kết quả (Simscape, USB 5,0 V, 0,3 Ω; dương = dòng vào pin) |
|---|---|
| Cắm USB khi chạy pin, J1 1-2 (đúng) | Netlist: VBUS chỉ vào D1 và J1.3; không có đường VBUS→VBAT ⇒ không ảnh hưởng, vẫn chạy pin (suy theo topology, không mô phỏng thêm). Muốn chuyển 2-3 khi đang chạy: mất nguồn tức thời, C5 22 µF giữ 3V3 từ 3,3 V xuống 2,98 V chỉ ≈ **65 µs** ở 109 mA (DERIVED) ⇒ reset/brownout chắc chắn, chấp nhận được nhưng phải tắt máy trước khi đổi jumper |
| **J1 nối cả 3 chân** (USB 5 V + pin) | Q1 dẫn ngược, **nạp vào alkaline**: pin mới (SOC 100 %, 4,9 V): 0,17 A; **SOC 80 %: 0,90 A; 50 %: 0,96 A; 30 %: 0,86 A; 15 %: 0,63 A** (USB 5,0 V). USB 5,25 V pin mới: 0,43 A; USB 4,75 V pin 15 %: 0,52 A. Công suất tiêu trong pack ≈ I²·Rpack ≈ 0,3–0,5 W. Mức này **cao hơn nhiều** con số HV-A A1 (0,098 A, chỉ cho pin 4,8 V mới) vì pin đã dùng có OCV 4,0–4,3 V. Alkaline không sạc được: rủi ro khí/rò/nổ. Mô hình khối Battery coi nạp là thuận nghịch; chưa có mô hình hư hỏng. Hạn chế thực tế chỉ còn là giới hạn dòng của cổng USB |
| Pin cắm ngược | Q1 chặn: dòng pin ≈ 0, VBAT ≈ 0, 3V3 ≈ 0 (giá trị VBAT −5,5·10⁵ V trong log là **artefact số** của nguồn dòng lý tưởng không có nguồn cấp; không phải kết quả) |
| Pin ngược **và** J1 cả 3 chân | **7,4 A** qua Q1 (HV-A: 6,74 A với điện trở khác), Vbat nút 2,74 V; vượt ID −4 A của AO3401A. Thực tế bị giới hạn bởi nguồn USB (500/900 mA host, hoặc chập nếu adapter mạnh) |
Khuyến nghị (đã có ở HV-A A1, được xác nhận mạnh hơn): công tắc trượt/jumper có chốt hoặc diode lý tưởng trên nhánh VBUS; ghi "chỉ 1 jumper" trên silkscreen.

## 8. Kết luận
1. Không có brownout/reset ngoài ý muốn trước STOP trong dải tham số đã quét (0/1200 mẫu); LDO không mất ổn áp trước STOP, biên ≥ ~9 h (stream).
2. Với 3×AA, ngưỡng STOP 4000 mV (1,33 V/cell, tải 109 mA) làm firmware dừng khi pin còn ≈90 % dung lượng: chạy stream chỉ ≈2,3 h (p5 1,2 h; ở 0 °C ≈1 h). Nếu bắt buộc chỉ dừng để bảo vệ LDO thì ngưỡng ≈3,6–3,8 V (3,8 V: 4,98 h) vẫn cách brownout ≥ 13 h; owner quyết định (D17/D31).
3. Nhiệt: an toàn khi chạy pin và USB tải bình thường (≤74 °C). Chỉ **tải liên tục ~355 mA từ USB** vượt Tj 150 °C; giữ tải TB <~190 mA hoặc tăng đồng PCB.
4. Rủi ro mới: nạp ngược pin alkaline đã dùng (0,6–0,96 A) khi J1 cả 3 chân, lớn hơn HV-A đã báo.
5. FSM tương đương C (0 lệch, 58 932 bước) và Stateflow (0 lệch, 4 800 bước) ngoài BYPASS.

## 9. Giới hạn / chưa kiểm
- Đường xả 100 mA @21 °C số hóa tay; hình dạng đường theo dòng, sụt điện áp phụ thuộc dòng ngoài Ri·I, hiệu ứng hồi phục xung (duty) chưa mô hình. Ri theo DoD từ hình 10 (50 mA). Giá trị E91 là điển hình, không bảo đảm. **Kết luận "~10 % dung lượng" phụ thuộc vị trí 1,33–1,37 V trên đường xả (ở ~2–3 h/24,5 h); sai số số hóa vài phần trăm.**
- Dung lượng dùng AH cố định theo dòng TB của ca (Battery Table-Based không có Peukert); khi đổi dòng (sau STOP) đã dùng cùng AH.
- LDO là behavioral (Rs 80 mΩ, cực 2 µs) — không có droop động theo C5, ESR, foldback Ishort 50 mA, PSRR, ổn định; Cout không suy giảm DC-bias. 3V3 min động chưa đại diện đáy thật (HV-A: ~27 mV, MODEL_SIM thấp).
- Dòng ESP32: profile TX/RX/CPU là giả định từ bảng datasheet (cận trên TX 9 dBm), thiếu PSRAM, 3V3_CART, USB PHY, flash write, boot thật; dòng sau STOP chưa mô hình (chuyển adv, không dùng cho kết luận). `post_stop_h` trong kết quả thô vô hạn/không xác định: bỏ qua.
- Nhiệt: Cth 0,05 J/K giả định; θJA 184 °C/W không tính đồng PCB (HV-D); pin ở nhiệt độ môi trường, không tự nóng.
- ADC: bảng 5-6 trích PDF, thứ tự cột phải xác nhận; nhiễu 3 mV và lệch chia áp ±1 % giả định; chưa mô hình sai số hiệu chuẩn eFuse chi tiết; không mô hình bộ lọc C8 100 nF với burst; không có hysteresis ADC theo nhiệt.
- Stateflow: không kiểm nhánh BYPASS; kiểm 12 chuỗi cho Stateflow (đủ biên) và 300 chuỗi cho bản MATLAB.
- Nạp ngược pin: không mô hình rò/nổ, giới hạn nguồn USB (ideal 5 V + 0,3 Ω), diode thân Q1.
- Một số lần chạy đầu lỗi do tên model trùng tên hàm, NaN trong Stateflow, ghi log khi không có pin; đã sửa và chạy lại (manifest ghi). Mọi giá trị trong báo cáo lấy từ lần chạy cuối.
- Thời gian chạy từng ca (giây, từ log): Stateflow/C equiv 252 (nhiều lần khởi động), slow stream25 240 (gồm biên dịch lần đầu), stream40 21, stream0 16, adv 51, usbcap 16, 15 ca cửa sổ ms 9–19 s, 8 ca nhiệt USB 3–10 s, 9 ca người dùng, MC 53/101/72 s.

Hình (PNG): `E:/PROJECTS/ongnghe/temp/runs/20261216T171330Z_HWV1_SIM3-PWR/png/` — `fig1_discharge_stream.png`, `fig2_modes.png`, `fig3_fsm_zoom.png`, `fig4_montecarlo.png`, `fig5_fast_window.png`, `fig6_stop_threshold.png`. Dữ liệu: `runA.mat`, `runB.mat`, `runB2.mat`, `runC.mat`, `runE.mat`, `runFSM.mat`, `summary.txt`; model `.slx`: `sim3pwr_mdl.slx`, `sim3pwr_thm.slx`, `sim3pwr_fsm_sf.slx`.
