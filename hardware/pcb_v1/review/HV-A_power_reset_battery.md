# HV-A — Main_board: nguồn, reset/EN, theo dõi pin

Snapshot: `hardware/pcb_v1/Main_board/` (netlist `Main_board.net` ngày 2026-12-16, sha256 `f000066d…0743`). Chỉ đọc, không sửa file KiCad.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T110718Z_HWV1_HV-A/` (manifest.json, 85 deck `.cir` + `.out.txt`, `results.json`, `derived.json`). Deck/script: `hardware/pcb_v1/review/sim/HV-A/run_hva.py`, `derived_hva.py`.
Công cụ: kicad-cli 10.0.8, ngspice-46 (ngspice.dll của KiCad). Model là behavioral, kết quả không thay cho bench.

## 0. Topology thực tế (đọc từ netlist) — khác giả định đề bài

| Điểm | Netlist |
|---|---|
| Pin | `CN1` (B2B-XH) pin1 → `BAT_RAW` → `Q1.D`; `Q1.S` → `VBAT+` → `J1.1`; `Q1.G` → R1 10k → GND. **Q1 = chống ngược cực pin** (PMOS, D phía pin, S phía tải, gate về GND), không phải mạch chuyển nguồn |
| Chọn nguồn | `J1` 3-pin: 1=`VBAT+`, 2=`VBAT` (rail hệ thống), 3=`VBUS`. Schematic ghi "Jumper connect VBAT to VBAT+ or VBUS": **chọn tay bằng jumper 1-2 (pin) hoặc 2-3 (USB)**, không có OR-ing tự động, không có charger |
| USB-C | `USB1` VBUS (A4/A9/B4/B9) → `/VBUS` → `J1.3`, `D1.5` (USBLC6). **Không có F1 trên VBUS** |
| F1 | `CN2.1` → `5V_RAW` → `F1` (0ZCJ0020FF2E) → `5V_LAB_FUSED` → `Q2.D`; `Q2.S` → `5V_ANA` → `CN3.8`, TP8. Đây là **đầu vào 5 V lab riêng cho cartridge**, không liên quan USB. Q2 cũng là chống ngược cực (gate R16 10k → GND) |
| LDO | `U1` AP2112K-3.3: IN (1) và EN (3) cùng nối `VBAT`; OUT (5) → `3V3_SYS`; NC (4) hở. Cin = C1 1 µF; Cout = C2 1 µF + C4 100 nF + C5 22 µF (+ C6 10 µF, C7 100 nF qua R10 0R sang `3V3_MIC`) |
| EN | `3V3_SYS` → R2 45k → `EN` (U2.3, SW1, TP3, C3 1 µF → GND) |
| BOOT | `3V3_SYS` → R3 10k → `BOOT` (U2.27 IO0, SW2 → GND) |
| Pin monitor | `VBAT` → R14 160k → `VBAT_ADC` (U2.39 IO1 = ADC1_CH0) → R15 51k → GND; C8 100 nF song song R15 |
| Pin dự án | 3×AA alkaline (D17, `docs/design/power/power_tree.md`), không phải Li-ion. Các ca 4,2/3,7/3,0 V của đề bài vẫn chạy, thêm ca 3×AA (4,8 V tươi, Ri 0,45–0,9 Ω) |

Pinout đối chiếu datasheet: AO3401A SOT-23 (G=1, S=2, D=3) khớp Q1/Q2; AP2112 SOT25 (1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT, DS39724 Rev.2-2) khớp U1; WROOM-1 EN=pin 3, IO0=pin 27 khớp U2.

## 1. Bảng phát hiện

Mức bằng chứng theo `Instruction/Evidence_Integrity.md`. "Run" = thư mục run ở trên. Giá trị datasheet: AP2112 DS39724 Rev.2-2 (June 2017, tr.3, 8); AO3401A (aosmd); ESP32-S3-WROOM-1 Datasheet v1.8; ESP32-S3 Series Datasheet v2.2. Các file nằm trong `references/datasheets/` (sha256 trong manifest).

| # | Mức | Vị trí | Phát hiện | Bằng chứng | Đề xuất |
|---|---|---|---|---|---|
| A1 | RISK (cao, do thao tác sai) | `J1`, `Q1` | Nếu cắm cả hai jumper (1-2 và 2-3) khi có USB, 5 V vào `VBAT+` làm Q1 dẫn **ngược** (Vgs ≈ −5 V, Rds ~65 mΩ) và nạp thẳng vào pin không giới hạn dòng: 1,15 A vào Li-ion 4,2 V (ESR 0,15 Ω), 0,10 A vào 3×AA 4,8 V (nạp alkaline là nguy cơ rò/phồng); nếu pin cắm ngược cùng lúc: ~6,7 A. Cắm một jumper thì không rò: pin 4,2 V + jumper 2-3 → dòng pin = 0; USB 5 V + jumper 1-2 không có đường VBUS→VBAT | CIRCUIT_SIM: `PP_BOTHJ_usb5_bat4.2` (ib=+1,146 A), `PP_BOTHJ_usb5_aa4.8` (+0,098 A), `PP_BOTHJ_usb5_rev4.2` (+6,74 A), `PP_usb5_j23_bat4.2` (ib=0) | Dùng công tắc trượt SPDT / header có chốt thay J1, hoặc thêm diode lý tưởng (ví dụ LM66100 đã có trong references) trên nhánh VBUS và diode/Schottky từ `VBAT+`; tối thiểu in silkscreen "chỉ 1 jumper" |
| A2 | RISK | `VBUS` → `J1.3` → `VBAT` → `U1.IN`, C1 | Hot-plug USB (chế độ jumper 2-3): chỉ có C1 1 µF + D1 trên đường VBUS. Mô phỏng nguồn 5,25 V, cáp L 0,5–2 µH, R 0,1–0,5 Ω cho đỉnh `VBAT` 6,7–9,7 V (chỉ ca L=0,5 µH, R=0,5 Ω ≈ 6,67 V) so với AP2112 VIN abs-max 6,5 V (hoạt động ≤ 6,0 V). Chưa tính kẹp nội của D1 (USBLC6, chưa có datasheet trong repo) | CIRCUIT_SIM: `HOT_L*_R*` (vpk). SOURCE_REPORTED: DS39724 tr.3 (6,5 V), tr.4 (VIN ≤ 6,0 V) | Thêm TVS ~5,6–6 V (ví dụ SMF5.0A/SMAJ5.0A) trên `VBUS`/`VBAT`, hoặc tụ 10 µF + điện trở nối tiếp; đo bench bằng scope khi cắm cáp thật |
| A3 | RISK | `Q2`, `F1`, `5V_ANA` | Q2 chỉ chặn ngược cực, **không giới hạn quá áp**. Nguồn lab đặt >6 V đi thẳng ra `5V_ANA`/CN3.8 (sim 12 V → 11,9 V, 16 V → 15,9 V), và Vgs của Q2 vượt ±12 V ở >12 V. PCM1808 / MCP6022 chịu tối đa ~6–7 V. Ngược cực 5 V: bị chặn (`ana` = −7 mV) | CIRCUIT_SIM: `Q2_lab12`, `Q2_lab16`, `Q2_labrev5`, `Q2_lab5` (4,897 V với F1 giả định 2 Ω, 50 mA) | Zener/TVS 5,6–6,2 V sau F1 (hoặc ghi rõ cảnh báo lab ≤ 5,5 V trên silkscreen/handoff) |
| A4 | NOT_VERIFIED | `F1` 0ZCJ0020FF2E | Datasheet (LCSC C6964258) không có trong repo, nên không kiểm được Ihold/Itrip/Rmax/Vmax/nhiệt. Theo tên mã tôi *kỳ vọng* Ihold ≈ 0,2 A, nhưng đây không phải giá trị đã kiểm. Tải cartridge (HV-C) cần so với Ihold đã giảm theo nhiệt. Bản đề bài nói "VBUS → F1": netlist **không** có F1 trên VBUS | NOT_RUN | Tải datasheet vào references và so với dòng 5V_ANA do HV-C tính. Hỏi owner: USB-only thì cartridge không có 5V_ANA — có chủ đích không? |
| A5 | RISK | `U1` AP2112, 5 V vào | Thermal ở chế độ USB (VBAT ≈ 5 V): P = (VIN−3,3)·I + VIN·80 µA, θJA SOT25 = 184 °C/W ("No heatsink", DS39724 tr.3). 150 mA: ΔTj 47 °C (Tj 87 °C @TA 40 °C); 355 mA liên tục (Wi-Fi TX): ΔTj 111 °C → Tj 136–151 °C, sát abs-max 150 °C. Pin 3×AA tươi 4,8 V ở 355 mA: ΔTj ≈ 99 °C. 4,2 V/355 mA: 59 °C. θJA thật phụ thuộc copper PCB (HV-D). Khớp kết luận C06 sẵn có (CONDITIONAL, ~191 mA liên tục) | DERIVED: `derived.json` (thermal) | Giữ tải trung bình < ~190 mA ở 5 V; đổ đồng thermal quanh U1 (pin 2/5); firmware giới hạn TX/duty khi chạy USB |
| A6 | NOTE | `U1`, pin yếu | Headroom: để 3V3 ≥ 3,0 V (VDD min module) cần OCV pin tối thiểu (Rq1 = Rds 60 mΩ + jumper 20 mΩ + dây 50 mΩ giả định; dropout max): 355 mA: 3,35 V (Ri 0,2 Ω) / 3,44 V (0,45 Ω) / 3,60 V (0,9 Ω); 500 mA: 3,50 / 3,62 / 3,85 V. Sim tran xác nhận: OCV 3,4 V, Ri 0,2 Ω, 355 mA → 3V3 = 3,05 V; 500 mA → 2,91 V (<3,0). 3×AA không nên chạy tới 3,0 V/cell-cut; ngưỡng STOP 3,9 V (D28) còn dư biên. Li-ion 1S cắt 3,0 V sẽ brown-out ở đỉnh TX (cần ≥3,35–3,5 V). Mô-đun yêu cầu IVDD ≥ 0,5 A; LDO max 0,6 A: đủ nhưng biên 20 % | DERIVED: `derived.json`; CIRCUIT_SIM: `LDO_ocv*_ri*_i*` (vout_late); SOURCE_REPORTED: DS39724 tr.8 (Vdrop 200/400 mV @300/600 mA max), WROOM-1 v1.8 Table 6-2 (VDD 3,0–3,6 V, IVDD ≥ 0,5 A), Table 6-4 (TX peak 355 mA) | Giữ STOP ≥ 3,9 V với 3×AA; nếu dùng Li-ion cần cutoff ≥ 3,5 V và/hoặc input cap lớn hơn |
| A7 | NOTE | `U1` C1 | Cin chỉ 1 µF (tài liệu C07 nháp dùng 10 µF). Với nguồn có Ri 0,45–0,9 Ω và đỉnh 355 mA vẫn ổn trong sim, nhưng mạch dễ rung/ring hơn (xem A2). C2 1 µF + C5 22 µF ổn định theo DS39724 ("Stable with 1.0 µF ceramic", X5R/X7R); BOM thiếu điện áp định mức/dielectric của C5 22 µF 0603 (suy giảm DC-bias ở 3,3 V có thể còn ~10 µF) | CIRCUIT_SIM: `LDO_*_c16u/c33u/c1u2` (3V3 min 3,26–3,28 V ở 3,7 V/355 mA, mô hình loop giả định, MODEL_SIM mức thấp) | Thêm 10 µF X5R ≥10 V tại VBAT; ghi rõ dielectric/điện áp trong BOM (chuyển HV-E) |
| A8 | NOTE | `U1.EN` | EN nối VIN: hợp lệ (VIH 1,5 V, VIL 0,4 V, EN ≤ 6 V). Không có công tắc/UVLO nguồn: thiết bị luôn bật khi có pin; không bảo vệ xả sâu ngoài firmware. Foldback (Ishort 50 mA) không làm khó khởi động vì ESP32 chưa lên (EN trễ 62 ms), sim 3V3 đạt 3,135 V sau 0,12 ms (cap 16 µF), 0,23 ms (33 µF) | CIRCUIT_SIM: `LDO_startup_*` (chỉ lấy t3135, overshoot của deck là artefact mô hình) | Cân nhắc công tắc nguồn/ngắt UVLO |
| A9 | NOTE | `R2` 45k, `C3` | RC EN: 45 kΩ·1 µF → EN đạt 0,75·VDD sau **62 ms** kể từ khi 3V3 lên 2,8 V (ramp 0,1 ms; 2 ms: 62 ms; 20 ms: 56 ms; 100 ms: 37 ms), ≫ tSTBL 50 µs. Datasheet khuyến nghị 10 kΩ/1 µF (14 ms) và cho phép chỉnh theo timing nguồn. Giá trị 45k không thuộc E24 (có 45,3k trong E96): kiểm mua; hoặc 47k (τ 47 ms). Hệ quả: mất nguồn <~60 ms (không diode kẹp) hoặc <~10 ms (có diode kẹp nội) không kéo EN dưới VIL_nRST (0,25·VDD = 0,83 V), nên ESP32 có thể khởi động lại không qua reset sạch, phụ thuộc brown-out nội (D35, 2,98 V). Với 10k: 14 ms | CIRCUIT_SIM: `EN_45k_*`, `EN_10k_*` (delay, en_min) | Giữ 45k nếu muốn; hoặc đổi 10k/1 µF theo khuyến nghị. Bench: power-cycle nhanh |
| A10 | PASS | `SW1`, `SW2`, `R3` | SW1 nối EN–GND, SW2 nối IO0–GND (qua BOOT, pull-up R3 10k), đúng chức năng reset/boot. Không có mạch auto-reset (DTR/RTS): nạp firmware qua USB gốc phải giữ BOOT rồi nhấn RESET. SW1 song song trực tiếp C3 (không R nối tiếp) chấp nhận được | Phân tích netlist | — |
| A11 | PASS | `R12`, `R13`, `USB1` | CC1 (A5) → R13 5,1k → GND; CC2 (B5) → R12 5,1k → GND: đúng cho sink (đúng 5,1 k mỗi chân, không chung điện trở). SBU để hở; shell EH nối GND. Host cấp 5 V default current (500/900 mA), không có mạch PD. **VBUS không có cầu chì/PTC**, chỉ có jumper J1 → AP2112 | Phân tích netlist, GCT USB4105 | Cân nhắc PTC trên VBUS (NOTE) |
| A12 | PASS | `Q1` | Cắm ngược pin được chặn: BAT_RAW −4,2 V / −4,8 V (jumper 1-2) → `VBAT` = −2 mV, Vgs ≈ 0; Vgd 4,8 V < ±12 V. Ca chạy bình thường: sụt Q1 + dây ≈ 23 mV ở 0,35 A, Vgs −4,1…−4,6 V đủ bão hòa. Ca 3,0 V: tải 0,35 A cạn do 'BL' bám theo điện áp (không phải lỗi) | CIRCUIT_SIM: `PP_rev4.2_j12`, `PP_rev4.8_j12`, `PP_bat4.2/3.7/3.0_j12`, `PP_aa4.8_j12` | — |
| A13 | PASS (có ghi chú) | `R14`,`R15`,`C8` | Ratio 51/211 = 0,2417: 3,0 V → 0,725 V; 3,9 V (STOP) → 0,943 V; 4,2 V → 1,015 V; 4,8 V (AA tươi) → 1,160 V; USB 5,0–5,25 V → 1,21–1,27 V. **ATTEN0/1 (≤0,85 / ≤1,1 V) không đủ**; cần ATTEN2 (0–1,6 V, sai số tổng ±10 mV theo thứ tự bảng v2.2 tr.66, thứ tự cột do trích PDF — kiểm lại bằng mắt) = ±41 mV ở VBAT, khớp D24/D28 "6 dB". Trở kháng nguồn 38,7 kΩ + C8 100 nF (điểm −3 dB 41 Hz) phù hợp: datasheet đo ADC với 100 nF. Rò chia áp 14–24 µA (3,0–5,0 V). Sai số điện trở 1 % cho ±1,5 % ratio (VBAT ±0,07 V ở 4,8 V): BOM không ghi dung sai, cần ghi 1 %. Ở chế độ USB số đọc là 5 V, không phải pin | DERIVED: `derived.json` (adc, divider_uA); CIRCUIT_SIM: `ADC_*` (op khớp) | Ghi 1 % vào BOM; firmware dùng hệ số 0,2417 (khác bản nháp 120k/47k), nhận biết nguồn đang dùng |
| A14 | NOTE | `R4`–`R10` 0R | R4/R5 nối tiếp D+/D−, R6/R7/R8/R9 nối tiếp SCK/DIN_ANA/WS/MCLK, R10 cấp `3V3_MIC` từ `3V3_SYS` — jumper/điểm cắt hợp lý. R11 100k kéo xuống `I2S_SD`. Không có điểm cắt thứ hai để đo dòng riêng cartridge (R10 vừa là đường cấp 3V3 cartridge CN3.1) | Phân tích netlist | — |
| A15 | NOTE | Ngân sách dòng tĩnh | AP2112 55 µA typ / 80 µA max; chia áp 14–24 µA; ESP32-S3-WROOM deep-sleep 7–8 µA (Table 6-7) chưa kể SPI PSRAM; còn lại nguồn mic/cartridge nối thẳng `3V3_SYS` qua R10 0R (không công tắc) nên dòng ngủ bị chi phối bởi mic ICS-43434 + cartridge. Ước tính phần nguồn chung ≈ 80–110 µA (DERIVED) | DERIVED | Nếu cần chạy pin lâu: công tắc/ngắt 3V3_MIC khi ngủ |

## 2. Đã kiểm

- Netlist: topology 01/02/06 và 07/08/05 liên quan; pinout Q1/Q2/U1/U2 so datasheet.
- DC `.op` (ngspice): power-path 13 ca (USB 5 V, pin 4,2/3,7/3,0, 3×AA 4,8/3,0, hai jumper, pin ngược, kết hợp), Q2/F1 5 ca.
- Tran: LDO macro (dropout + bước tải 50→355/500 mA, nhiều OCV/Ri/Cout), khởi động, EN (RC 45k và 10k, ramp 0,1–100 ms, dip nguồn 10–300 ms có/không diode kẹp), hot-plug USB (9 ca L/R).
- DERIVED: OCV tối thiểu, nhiệt AP2112, ADC (kể cả dung sai 1 %).

## 3. Chưa kiểm / NOT_RUN

- F1 0ZCJ0020FF2E: không có datasheet trong repo (A4). Rf = 2 Ω trong deck Q2 là giả định, không phải spec.
- Kẹp VBUS nội của USBLC6-2SC6 (D1) và hiệu ứng lên hot-plug; không có datasheet.
- Model LDO động (gm 7 S, cực 0,16 µs, trim 2 kHz) và Rds Q1 (KP 4,63, đúng ở −4,5 V, bi quan ở −2,5 V) là giả định/ghi trong deck, không xuất xứ datasheet; tran droop ~27 mV chỉ là chỉ báo.
- Foldback current limit thật của AP2112 khi khởi động có tải; overshoot trong deck startup là artefact mô hình.
- ESD diode thực tế của chân EN ESP32 (hai ca có/không diode).
- Bench: sụt/đỉnh VBAT dưới Wi-Fi TX thật, power-cycle nhanh, nhiệt U1, đọc ADC, hot-plug bằng scope.
- DRC/bố trí (đường rộng, decoupling gần U1): thuộc HV-D.
- Các tài liệu cũ (hardware/handoff) không dùng làm chuẩn so sánh.
