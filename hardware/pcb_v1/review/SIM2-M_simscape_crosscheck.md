# SIM2-M: kiểm chéo độc lập bằng MATLAB R2025a + Simscape Electrical (chuỗi analog Cartridge_board PCB v1)

Ngày 2026-12-17. Mức bằng chứng: **CIRCUIT_SIM** (macro-model, không thay đo bench; Instruction/Evidence_Integrity.md).
Làm độc lập, không đọc kết quả SIM2-A; chỉ so với HV-C (ngspice) ở mục 5.
RUN: `E:/PROJECTS/ongnghe/temp/runs/20261216T165550Z_HWV1_SIM2-M/` (manifest.json có sha256 netlist, script, đầu ra; log từng lệnh; CSV; 56 file `.mat` tín hiệu 10 ms).
Script: `hardware/pcb_v1/review/sim2/SIM2-M/` (`build_afe.m` dựng model bằng add_block/add_line; `run_cases.m` chạy ca; `sanity.m`; `go.sh`, `go2.sh`). Model: `afe_sim2m.slx`.

## 1. Kết luận

| | R1 = 100k (as-built) | R1 = 10k (đề xuất sửa) |
|---|---|---|
| Danh định (C2 22µ, Rref 2.5k, 5 V): AMP_OUT hết clip / <50 mV / <5 mV | 4.76 / 13.29 / 18.35 s | 0.81 / 1.90 / 2.50 s |
| Danh định: ADC (VINL−VREF) <50 mV / <5 mV | 7.23 / 12.30 s | 1.90 / 2.52 s |
| Worst-case (28 ca): AMP_OUT hết clip / <50 mV / <5 mV | 5.68 / 16.03 / 22.01 s | 0.91 / 2.12 / 2.78 s |
| Worst-case ADC <50 mV / <5 mV | 8.28 / **14.36 s** | 2.10 / **2.80 s** |
| Gain mic→VINL−VREF, 1 kHz | 19.97 dB | 19.83 dB |
| fc thấp (−3 dB so với 1 kHz) | ≈1.3 Hz | ≈1.7 Hz |
| **CAPTURE_PCM1808_SETTLING_MS đề xuất** | **17500 ms** (14.36 s ×1.2 = 17.2 s) | **3500 ms** (2.80 s ×1.2 = 3.4 s) |

Tiêu chí chọn: **t5 của ADC (VINL−VREF), worst-case, cộng 20 %**. Lý do: firmware đọc mã ADC, không đọc AMP_OUT (C7 chặn DC nên ADC xả nhanh hơn AMP_OUT); 5 mV = 0.33 % FS (±1.5 V), so với tín hiệu tim phổi nhỏ (vài chục mV tại ADC, 94 dB SPL cho 177 mV đỉnh) thì đuôi 50 mV là quá lớn còn 5 mV chấp nhận được. Nếu chỉ cần <50 mV thì 100k cần 8.28×1.2 ≈ 10 s, 10k cần 2.5 s.
Hệ quả: giá trị hiện đặt **14000 ms không đủ cho R1 = 100k** theo tiêu chí t5 (worst-case 14.36 s, chưa có biên; thoả tiêu chí 50 mV với biên 69 %). Với R1 = 10k, mặc định 3500 ms vừa đủ (biên 25 % so với worst-case t5). Giả định thời điểm 0 là lúc cấp 5V_ANA/3V3; nếu I²S bật muộn hơn thì thời gian trừ tương ứng, nhưng không nên trừ khi chưa đo.

## 2. Mô hình

Nguồn sự thật: `Cartridge_board/Cartridge_board.net` (sha256 trong manifest). Đúng topo mô tả: mic → C2 22µ → AFE_IN; R1 → VBIAS; U2A không đảo gain 1+R5/R6 = 10 quanh VBIAS; U2B buffer VMID→VBIAS; VMID = R2/R3 10k + C5 47µ + C15 100n; R4 100 Ω, C6 10n, C7 2.2µ; PCM1808 VINL: 60 kΩ tới VREF; VREF = nguồn VCC/2 qua Rref + C12 10µ + C13 100n.

Khối Simscape (tra bằng find_system/get_param): `ee_lib/Passive/Resistor` (tham số `R`), `ee_lib/Passive/Capacitor` (`c`), `ee_lib/Sources/Piecewise Linear Voltage Source` (TIMElist/VOLTlist), `ee_lib/Integrated Circuits/Band-Limited Op-Amp` (A, Rin, Rout, Vmin, Vmax, Vdotmax, f, V0), `ee_lib/Sensors & Transducers/Voltage Sensor` (cổng ra PS là RConn1, +/− là LConn1/RConn2), `fl_lib/.../Controlled Voltage Source` (EMF AC), `nesl_utility` Solver Configuration và PS-Simulink Converter, `ee_lib/Connectors & References/Electrical Reference`.

| Phần tử | Tham số | Nguồn/ghi chú |
|---|---|---|
| Mic ICS-40730 OUTPUT+ | nguồn DC 0 → 0.72 V (PWL, 1 ms) nối tiếp 180 Ω; EMF AC nối tiếp | DS-000139 Rev1.1 trang 3, bảng OUTPUT CHARACTERISTICS: Zout SE OUTPUT+ = 180 Ω, Output DC offset OUTPUT+ = 0.72 V (trùng giá trị HV-C). OUTPUT− hở. Giả định mic lên 0.72 V cùng lúc 1 ms với 3V3_CART |
| 5V_ANA | PWL 0 → Vcc trong 1 ms; Vcc = 4.75/5/5.25 | |
| Op-amp U2A/U2B (MCP6022) | A = 10^(110/20) = 316 228, Rin = 1e12 Ω, Vmin = 0.025 V, Vmax = Vcc − 0.025 V, Vdotmax = 7e6 V/s, V0 = 0.025 V, **f = 31.6 Hz** (cực hở, = GBW 10 MHz / A), Rout = 100 Ω | Số liệu theo yêu cầu (GBW 10 MHz, Aol 110 dB, swing 25 mV, slew 7 V/µs). Rout 100 Ω là giả định (giống HV-C). Ý nghĩa của tham số `f` được suy ra: tại 1 kHz và 10 kHz gain AMP_OUT phẳng 19.8–20.0 dB (chưa kiểm GBW ở >100 kHz; HV-C F9 đã có phần đó) |
| Điện trở/tụ | đúng giá trị netlist; ESR, rò, dung sai = 0 | C2 quét 22µ/17.6µ/26.4µ/11µ; C5 lý tưởng |
| VREF nội PCM1808 | nguồn Vcc/2 qua Rref 1k/2.5k/10k | datasheet không cho Rref (giả định, như HV-C) |
| Zin ADC | 60 kΩ VINL → VREF | PCM1808_SLES177B trang 6 |

Giả định / giới hạn mô hình:
1. Khối op-amp Simscape không có chân nguồn; Vmax cố định (= Vcc − 25 mV) nên trong 1 ms đầu op-amp có thể xuất ra cao hơn nguồn đang tăng. Ảnh hưởng đến thời gian xác lập (hàng giây) là không đáng kể (tại t = 10 ms AMP_OUT đã ở ray trên 4.92 V theo `sanity.log`).
2. Trong bão hoà, ray thấp quan sát 0.049 V (= 25 mV + Rout 100 Ω × 0.25 mA tải 10k); thực tế MCP6022 swing 25 mV tại 10 kΩ: Rout bão hoà của model là giả định, nên tiêu chí "hết clip" đặt ngưỡng 0.1 V quanh ray (HV-C đặt ray 0.015–4.98 V). Chênh ngưỡng ảnh hưởng t_clip cỡ ±0.03 s.
3. Bão hoà ngõ vào/pha đảo, PSRR op-amp, nhiễu: không mô hình. Khởi tạo 0 V mọi nút (tụ chưa tích điện), nguồn bật theo PWL.
4. Mọi giá trị là macro-model, không phải đo bench; thời gian thực phụ thuộc rò/ESR/hiệu ứng điện áp DC của MLCC (chỉ xét bằng ca C2 11µ).

## 3. Cấu hình solver và hội tụ

ode23t, RelTol 1e-6, AbsTol 1e-9, MaxStep 1e-2 (tran), 0–30 s, ~4 000 bước, 3.5–14.5 s mỗi ca (tổng 150 s cho 28 ca R1 100k, 170 s cho 28 ca R1 10k; từng ca ghi trong `results_tran100.csv`/`results_tran10.csv`, cột runtime_s). Không ca nào đứng, không cần giảm băng thông op-amp (giữ f = 31.6 Hz, tức GBW 10 MHz).
Kiểm hội tụ (`results_conv.csv`): MaxStep 1e-2 → 2.5e-3 trên 4 ca (R1 100k danh định; 100k C2 11µ/10k/4.75 V; 10k danh định; 10k C2 26.4µ/10k/5.25 V): chênh t_clip, t50, t5 ≤ 0.001 s.
Thời gian xác lập được lấy từ lưới nội suy 1 ms, ca nào "|x − giá trị tại 30 s|" vượt ngưỡng lần cuối; τ = 2.2 s (100k) nên sai số giá trị cuối tại 30 s ≈ e^(−13.6) ≈ 1e-6 (không ảnh hưởng ngưỡng 5 mV).

## 4. Kết quả

Lưới: R1 {100k, 10k} × C2 {22µ, 17.6µ, 26.4µ, 11µ} × Rref {1k, 2.5k, 10k} × Vcc 5 V (24 ca) + Vcc 4.75/5.25 V với Rref {1k, 10k} (32 ca) = 56 ca. Giây. Dữ liệu đầy đủ: `results_tran100.csv`, `results_tran10.csv`.

Cột: clip = AMP_OUT hết ray; A50/A5 = AMP_OUT trong 50/5 mV vĩnh viễn; D50/D5 = ADC (VINL−VREF).

R1 = 100k, Vcc 5 V, Rref 2.5k (Rref 1k–10k thay đổi < 0.03 s với AMP_OUT, < 0.1 s với D5):

| C2 | clip | A50 | A5 | D50 | D5 |
|---|---|---|---|---|---|
| 22µ | 4.76 | 13.29 | 18.35 | 7.23 | 12.30 |
| 17.6µ (−20 %) | 3.88 | 10.70 | 14.76 | 6.28 | 10.34 |
| 26.4µ (+20 %) | 5.64 | 15.86 | 21.84 | 8.09 | 14.17 |
| 11µ (DC bias) | 2.56 | 6.83 | 9.37 | 4.64 | 7.18 |

Ảnh hưởng nguồn (R1 100k, C2 22µ, Rref 1k): Vcc 4.75 V: clip 4.72 / A50 13.13 / D5 12.14; Vcc 5.25 V: 4.79 / 13.43 / 12.44.

R1 = 10k, Vcc 5 V, Rref 2.5k:

| C2 | clip | A50 | A5 | D50 | D5 |
|---|---|---|---|---|---|
| 22µ | 0.81 | 1.90 | 2.50 | 1.90 | 2.52 |
| 17.6µ | 0.70 | 1.71 | 2.27 | 1.75 | 2.33 |
| 26.4µ | 0.91 | 2.11 | 2.76 | 2.05 | 2.73 |
| 11µ | 0.53 | 1.46 | 2.00 | 1.52 | 2.07 |

Worst-case (toàn lưới 28 ca/R1), cả hai tại C2 26.4µ, Vcc 5.25 V:

| R1 | clip | A50 | A5 | D50 | D5 | ca |
|---|---|---|---|---|---|---|
| 100k | 5.68 | 16.03 | 22.01 | 8.28 | 14.36 | A*: Rref 1k; D*: Rref 10k |
| 10k | 0.91 | 2.12 | 2.78 | 2.10 | 2.80 | A*: Rref 1k; D*: Rref 10k |

Nhận xét: ADC xác lập nhanh hơn AMP_OUT khi R1 100k (C7 + 60 kΩ chặn thành phần DC chậm), gần bằng khi R1 10k. Chênh Rref chỉ ≤ 0.1 s ở D5. Thời gian tỉ lệ gần tuyến tính với C2 và R1·C2; −20 % C2 rút ngắn ~20 %, ±5 % nguồn thay đổi ~±1 %. Thời gian của ca nhiều hơn nhiễu cột D500 (cột `adc_t500mV` không đơn điệu, bỏ qua).

### AC (tran tone, mic EMF → ADC = VINL − VREF; Rmic 180 Ω, C2 22µ, Rref 2.5k)

Không có Simulink Control Design (linearize/linio báo lỗi, xem `log_ac_failed_linio_no_SCD.txt`), nên dùng tổng các tone 1–2 mV bắt đầu sau khi ổn định (30 s cho 100k, 10 s cho 10k) và fit bình phương tối thiểu (`results_ac10.csv`, `results_ac100.csv`). Sai số fit ước tính vài 0.01 dB.

| f (Hz) | 0.1 | 0.2 | 0.5 | 1 | 2 | 5 | 10 | 20 | 50 | 100 | 1000 | 10000 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 100k, ADC (dB) | −3.61 | 3.69 | 11.48 | 15.89 | 18.34 | 19.48 | 19.79 | 19.91 | 19.96 | 19.97 | **19.97** | 19.96 |
| R1 10k, ADC (dB) | −18.97 | −7.31 | 6.53 | 13.97 | 17.70 | 19.25 | 19.63 | 19.77 | 19.82 | 19.83 | **19.83** | 19.82 |

- Gain 1 kHz: 19.97 dB (9.97×) cho R1 100k, 19.83 dB cho R1 10k (R1 10k tải mic thêm −0.14 dB).
- fc thấp −3 dB (so với 1 kHz, nội suy log f): 1.36 Hz (R1 100k; fit cực bậc 1 tại 1 và 2 Hz cho 1.25–1.35 Hz) và 1.70 Hz (R1 10k). Với R1 10k, R1·C2 (0.72 Hz) cộng với C7·60k (1.2 Hz) nên fc cao hơn. Tại 20 Hz (biên tim): −0.06 dB (100k), −0.06 dB (10k); suy giảm do bộ lọc AFE không đáng kể.
- LP: không kiểm tra >10 kHz trong SIM2-M (chỉ 1 điểm 10 kHz, phẳng); R4·C6 = 159 kHz theo tính toán, đã có trong HV-C.

## 5. So sánh với HV-C (ngspice)

| Đại lượng | HV-C (ngspice) | SIM2-M (Simscape) | Chênh |
|---|---|---|---|
| as-built hết clip | 4.73 s | 4.76 s (ngưỡng 0.1 V quanh ray) | +0.03 s |
| as-built AMP_OUT <500 mV | 8.23 s | 8.22 s (`.mat`) | −0.01 s |
| as-built AMP_OUT <50 mV | 13.31 s | 13.29 s (Rref 2.5k) | −0.02 s |
| C2 11µ: hết clip / <500 mV / <50 mV | 2.55 / 4.30 / 6.84 s | 2.56 / 4.30 / 6.83 s | ≤ 0.01 s |
| R1 10k: hết clip / <50 mV / <5 mV | 0.80 / 1.90 / 2.50 s | 0.81 / 1.90 / 2.50 s | ≤ 0.01 s |
| Gain 1 kHz (R1 100k) | 19.97 dB | 19.97 dB | 0.00 |
| Gain 1 kHz (R1 10k) | 19.83 dB | 19.83 dB | 0.00 |
| HP −3 dB AFE (R1 100k) | 1.18 Hz | ≈1.3 Hz | ≈ +0.1–0.2 Hz (khác phương pháp: AC tuyến tính vs. fit tone; tone thấp có sai số) |

Hai công cụ độc lập (SPICE/ngspice và Simscape DAE) cùng cho thời gian xác lập khớp trong 0.03 s; điều này chủ yếu xác nhận phần giải tích (τ = R1·C2 = 2.2 s với tụ nạp 1.78 V) hơn là kiểm chứng tham số mô hình (Rout, GBW, rail được giả định giống nhau ở cả hai). Đóng góp mới của SIM2-M: lưới worst-case (±20 % C2, 4.75/5.25 V, Rref) và t5 của ADC.

## 6. Giới hạn, NOT_RUN

- CIRCUIT_SIM macro-model; không bench. Rref, Rout, ESR, rò, độ dốc nguồn thực 5V_ANA/3V3_CART (1 ms giả định), thời điểm bật mic: giả định.
- Không mô hình hoá phản hồi VREF bên trong PCM1808 theo VCC (chỉ Rref giả định) và thời gian khởi động nội của chip (HV-C: dữ liệu hợp lệ sau ~0.56 s + fade-in) — cộng thêm vào firmware nếu I²S bật ngay từ lúc cấp nguồn.
- Không có Monte Carlo cho R1/R5/R6/R2/R3 (dung sai 1 %/5 %); chỉ ±20 % C2 và ±5 % nguồn. Dung sai R1 5 % cộng thẳng ~5 % vào thời gian (nằm trong biên 20 %).
- AC chỉ bằng tone (không linearize); GBW/phase margin ở > 100 kHz chưa kiểm. `f` của khối Band-Limited Op-Amp là suy luận (xem mục 2).
- Cần đo bench (T): thời gian xác lập thực của AMP_OUT (TP2) khi cấp nguồn, và C2 thực (hệ số DC-bias của MLCC).
