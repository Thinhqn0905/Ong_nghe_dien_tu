# SIM2-A: chuỗi analog Cartridge_board v1, mô phỏng sát thực (model hãng + datasheet + ký sinh PCB)

Ngày 2026-12-16. Nguồn sự thật kết nối: `Cartridge_board/Cartridge_board.net` (như HV-C). Snapshot KiCad chỉ đọc, không sửa KiCad/firmware, không commit.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T121909Z_HWV1_SIM2-A/` (RUN) gồm `manifest.json` (sha256 input/model/script/output, phiên bản, lệnh), JSON/CSV/NPZ/PNG, `.cir/.log/.raw` LTspice, wrdata ngspice. Deck/script: `hardware/pcb_v1/review/sim2/SIM2-A/`.
Công cụ: LTspice 24.0.12 (`-b`), ngspice-46 (ngspice.dll của KiCad 10), Python 3.10 (numpy 2.0.2, scipy 1.15.3).
Mức bằng chứng theo `Instruction/Evidence_Integrity.md`: CIRCUIT_SIM (LTspice/ngspice với model hãng), MODEL_SIM (Python/behavioral), SOURCE_REPORTED, DERIVED. Không có BENCH_MEASURED. Không dùng nhãn PASS (chưa có giá trị expected độc lập).

## 0. Kết luận ngắn

| Câu hỏi | Kết quả (CIRCUIT_SIM + giả định nêu ở mục 2) |
|---|---|
| (a) Bỏ bao nhiêu giây, R1 = 100k | **18 s** (đuôi |VINL−VREF| < 5 mV, worst-case 15.0 s × 1.15); < 50 mV: 10 s. 14 s hiện tại đủ cho 50 mV, đủ cho 5 mV ở mọi mẫu MC (max 12.8 s) nhưng **không đủ ở góc xấu nhất không suy giảm DC-bias (15.0 s)** |
| (a) R1 = 10k | **5 s** (tính cả bộ lọc số HPF của PCM1808, 5 mV: 4.1 s) hoặc 3.5 s nếu chỉ xét đuôi analog tại ADC < 5 mV (2.8 s) |
| (b) SNR / headroom | SNR 74.1 dBA (20 Hz–7.26 kHz, 94 dB SPL), EIN 19.9 dBA SPL; clip ADC 112.5 dB SPL (109.9 dB worst-case DERIVED), clip op-amp 116.9 dB SPL |
| (c) Nhiễu xuyên clock | Không gập vào băng 0–8 kHz đáng kể: BCLK/MCLK/WS đồng bộ nên rơi DC (≤ 65 µV); phần không DC do jitter ≤ 3.1 µV, do DOUT ngẫu nhiên ≤ 0.92 µV, so với sàn 24.8 µV A |
| Rủi ro lớn nhất | Gợn 5V_ANA tần thấp: PSRR 5V→ADC chỉ −18 dB @50 Hz, −31 dB @217 Hz; gợn 50 mVpp kiểu BLE gây tương đương 33–37 dBA SPL, trên sàn 19.9 dBA. Cần đo gợn thực |

Tin cậy thời gian khởi động: **trung bình**. Phần vật lý (hằng số thời gian R1·C2, thoát clip) khớp chéo giữa hai engine; điểm chưa chắc là mức giảm dung C2 theo DC-bias (không có part number), tham số VREF của PCM1808 và mốc t = 0 so với lúc bật I²S.

## 1. Model dùng và giới hạn

| Khối | Model | Nguồn / mức |
|---|---|---|
| MCP6022 (2× MCP6021) | **Model hãng Microchip MCP6021 Rev B** (`MCP6021_MM_B_Microchip.zip`, giải nén vào `temp/scratch/SIM2-A/models/`). Cú pháp PSpice được chuyển bằng `conv_model.py`: sửa 2 lỗi ngoặc ở G35/G36, `G..TABLE` → `B..I=table()` (LTspice) hoặc `pwl()` (ngspice), `POLY` bậc 1 → B tuyến tính. LTspice giữ giá trị cuối ngoài khoảng bảng, PSpice/ngspice nội suy tuyến tính, nên bản LTspice thêm điểm ngoại suy tuyến tính: thiếu bước này `.op` không hội tụ (đã thử, log giữ). Không đổi tham số | CIRCUIT_SIM. Kiểm: nhiễu en 8.80 nV/√Hz @10 kHz (datasheet 8.7), gain mạch 19.97 dB |
| ICS-40730 OUTPUT+ | Behavioral: offset 0.72 V, Zout 180 Ω, độ nhạy SE −38 dBV @94 dB SPL (DS-000139 Rev1.1 tr.3). Đáp ứng tần số fit **Fig.3 (tr.7)** đọc bằng mắt từ hình (sai số đọc ~0.3 dB, ±1 dB trên 12 kHz): HP bậc 1 fc = 17.8 Hz × cộng hưởng bậc 2 f0 = 20.9 kHz, Q = 4.6, RMSE 0.28 dB. PSRR mic −45 dB phẳng (Fig.5 tr.7, 100 Hz–10 kHz; dưới 100 Hz giả định phẳng). Nhiễu mic trắng 22.5 nV/√Hz, chọn để SNR 74 dBA SE (−112 dBV A) | SOURCE_REPORTED + MODEL_SIM. **DC bias OUTPUT+ chỉ có giá trị typ 0.72 V, không có min/max trong datasheet**: MC lấy ±15 % (giả định) |
| PCM1808 | Zin 60 kΩ về VREF, VREF = 0.5·VCC sau Rref (log-đều 1k–10k, giả định: datasheet không nêu), FS = 0.6·VCC p-p, S/N 99 dB A, AA 1.3 MHz, bộ lọc số: pass 0.454 fs ±0.05 dB, stop 0.583 fs −65 dB, HPF 0.019·fs/1000 (SLES177B tr.6; HPF 0.304 Hz @16 kHz). Decimation mô hình Python: equiripple 81 tap ở 2fs, ngoài băng chắn giữ phẳng −65 dB (cận trên bảo thủ). Nhiễu ADC trắng 106.6 nV/√Hz (A-wt 11.9 µV ở 48 kHz), giả định giữ nguyên ở fs 16 kHz. Lượng tử 24 bit (0.18 µV) bỏ qua | SOURCE_REPORTED + MODEL_SIM |
| C2 22 µF 0603 | Suy giảm DC-bias: C(V) = C0/(1+(V/V0)²), Q(V) = C0·V0·atan(V/V0) (tụ phi tuyến theo điện tích). V0 = 1.8 V cho nominal (C giảm 50 % ở 1.8 V); MC: V0 ~ U(1.5, 3.5) V; góc xấu: không suy giảm (+20 %). Dạng Murata GRM X5R 6.3–10 V điển hình, **không có part number trong BOM** | GIẢ ĐỊNH |
| C7 2.2 µF, C14 | ±20 %. DC bias C7 ≈ 0 V (cả hai phía ≈ 2.5 V), bỏ suy giảm | GIẢ ĐỊNH |
| C5 47 µF, C12 10 µF điện phân | ±20 %, ESR C5 0.5–2 Ω, C12 1.5–5 Ω, ×(1+0.04·(25−T)) khi lạnh | GIẢ ĐỊNH |
| Tụ 100 nF, C6 | Ideal, C6 ±10 % | |

Ký hiệu: nominal dùng V0 = 1.8 V; "góc không suy giảm" = C2 = 22 µF×1.2 không DC-bias, R1×1.05, mic offset 0.61 V, 5V_ANA 5.25 V (tất cả cùng chiều chậm).

**LTspice + model hãng**: `.op`, `.ac`, `.noise` chạy tốt (kết quả trùng ngspice < 0.001 dB). `.tran` khởi động từ 0 V **thất bại hoặc quá chậm** (log `ltspice_vendor_tran_FAIL/`: "Time step too small ... node u2a:30" lúc thoát clip ở 4.67 s; chế độ mặc định hàng trăm nghìn điểm trong 1 ms). Vì vậy `.tran` và Monte Carlo chạy bằng **ngspice-46 + model hãng** (khởi động: `reltol=1e-2 abstol=1e-9 vntol=1e-4 gmin=1e-9 cshunt=1p method=gear`, hội tụ 1204/1204 lần). Đối chứng LTspice cho khởi động dùng op-amp giả định của repo (`opamp_assumed.lib`, KHÔNG phải model hãng), kết quả trùng (mục 3.1).

## 2. Giả định chính (ảnh hưởng kết luận)

1. t = 0 là lúc 5V_ANA và 3V3_CART được cấp, tụ phóng hết, ADC (HPF số) chạy từ t = 0. Firmware đếm `CAPTURE_PCM1808_SETTLING_MS` từ lúc bật I²S; nếu cartridge đã được cấp nguồn trước lúc bật I²S thì cần bỏ ít hơn (trừ đi thời gian đó). Mốc này chưa được kiểm trong firmware (ngoài phạm vi).
2. Dung sai MC: R 1 % hoặc 5 % (đều trong dải, quần thể tách riêng), C2 ±20 %, V0, C5/C7/C12 ±20 %, Zin ADC 48–72 kΩ, mic offset 0.61–0.83 V, 5V_ANA 4.75–5.25 V, 3V3 3.2–3.4 V, ramp nguồn 0.2–5 ms (log), trễ 3V3 0–20 ms, nhiệt 0/25/45 °C (luân phiên). Vos MCP6022 (±0.5 mV) không MC (không ảnh hưởng đuôi, chỉ DC cuối).
3. Độ lệch AMP_OUT tính so với giá trị cuối (t = 45 s); độ lệch ADC tính tuyệt đối |VINL−VREF| (cuối = 0 do C7).
4. Cột "mã số" (HPF PCM1808): dòng vào bị cắt ở ±0.3·VCC rồi qua HP bậc 1 0.304 Hz, bắt đầu từ t = 0.

## 3. Kết quả

### 3.1 Khởi động (CIRCUIT_SIM; `startup_mc.json/csv`, `startup_summary.json/png`)

MC: 300 mẫu × 2 R1 × 2 cấp R = 1200 + nominal + góc (1204 lần chạy, 0 lỗi), seed 20261216. Thời gian (s) từ lúc cấp nguồn tới lần cuối vượt ngưỡng; trong ngoặc: trung vị / p99 / max.

| Ngưỡng, điểm đo | R1 = 100k, R 1 % | R1 = 100k, R 5 % | R1 = 10k, R 1 % | R1 = 10k, R 5 % | Nominal 100k / 10k | Góc không suy giảm 100k / 10k |
|---|---|---|---|---|---|---|
| < 50 mV, AMP_OUT | 9.7 / 12.9 / 13.2 | 9.5 / 13.0 / 13.6 | 1.59 / 1.93 / 2.01 | 1.59 / 1.93 / 2.04 | 8.12 / 1.48 | 16.96 / 2.19 |
| < 5 mV, AMP_OUT | 13.0 / 17.5 / 17.9 | 12.7 / 17.6 / 18.7 | 2.12 / 2.54 / 2.65 | 2.11 / 2.56 / 2.68 | 10.69 / 2.01 | 23.36 / 2.86 |
| < 50 mV, ADC (VINL−VREF) | 6.3 / 7.9 / 8.1 | 6.2 / 7.9 / 8.2 | 1.67 / 2.02 / 2.07 | 1.68 / 2.00 / 2.10 | 5.84 / 1.57 | 8.64 / 2.11 |
| < 5 mV, ADC | 9.7 / 12.3 / 12.8 | 9.5 / 12.6 / 12.8 | 2.21 / 2.65 / 2.72 | 2.22 / 2.63 / 2.75 | 8.42 / 2.08 | 14.96 / 2.80 |
| < 50 mV, mã số (sau HPF ADC) | 4.6 / 5.6 / 5.7 | 4.6 / 5.7 / 5.7 | 2.34 / 2.73 / 2.77 | 2.33 / 2.71 / 2.84 | 4.26 / 2.25 | 6.47 / 2.76 |
| < 5 mV, mã số | 8.8 / 10.5 / 10.6 | 8.7 / 10.5 / 10.8 | 3.59 / 3.99 / 4.05 | 3.59 / 3.99 / 4.12 | 8.26 / 3.50 | 10.98 / 4.08 |
| Hết clip rail (|AMP_OUT−2.5| < 2.3 V) | 4.0 / 5.1 / 5.3 | 4.1 / 5.2 / 5.3 | 0.73 / 0.88 / 0.90 | 0.72 / 0.87 / 0.92 | 3.71 / 0.69 | 6.19 / 0.95 |

Hệ số tương quan Spearman của t(AMP_OUT < 5 mV) với tham số (R1 = 100k): V0 0.76, C2 0.62–0.64, R1 ≈ 0 (±0.07 do R1 dung sai nhỏ), nhiệt/ramp/nguồn/mic offset nhỏ (|ρ| < 0.13). Tức là kết quả do R1·C2 và mức suy giảm DC-bias của C2 quyết định, các thứ khác thứ yếu.

Nhận xét:
- Suy giảm DC-bias làm khởi động **nhanh hơn** (C tăng gia tăng nhỏ lại ở 1.8 V). HV-C (không DC-bias) báo 13.3 s cho < 50 mV AMP_OUT, khớp với góc không suy giảm của SIM2-A (16.96 s với C2 +20 %, R1 +5 %); nominal có suy giảm là 8.1 s. Vì không biết part number C2, **đề xuất dựa trên góc không suy giảm** (cận trên).
- Đuôi tại ADC ngắn hơn AMP_OUT vì C7·Zin (0.13 s) chặn DC; AMP_OUT không đi vào dữ liệu firmware, chỉ ADC.
- Với R1 = 10k, đuôi số (sau HPF PCM1808) dài hơn analog vì HPF còn nhớ bước clip: 5 mV ở 4.1 s (analog 2.8 s).
- Đối chứng chéo **LTspice (op-amp giả định repo, tụ Q=atan) vs ngspice (model hãng)** nominal R1 = 100k có DC-bias: AMP_OUT 50 mV/5 mV 8.12/10.69 s vs 8.12/10.69 s; ADC 5.84/8.46 s vs 5.84/8.42 s; không DC-bias 13.29/18.36 vs (ngspice góc tương đương nominal không bias, từ log) 13.28/18.36 s; R1 = 10k: 1.48/2.01 vs 1.48/2.01 s (`lt_startup_assumed.json`, `ngspice_nom_*`). Khớp ≤ 0.05 s, xác nhận phần vật lý không phụ thuộc engine/model.

**Giá trị `CAPTURE_PCM1808_SETTLING_MS` đề xuất** (= 1.15 × max(MC max, góc không suy giảm), làm tròn lên 0.5 s):

| R1 | Mục tiêu | Max MC | Góc xấu | Đề xuất |
|---|---|---|---|---|
| 100k | ADC < 50 mV | 8.2 s | 8.6 s | 10 000 ms |
| 100k | ADC < 5 mV (**khuyến nghị**) | 12.8 s | 15.0 s | **18 000 ms** |
| 100k | mã số < 5 mV | 10.8 s | 11.0 s | 13 000 ms |
| 100k | AMP_OUT < 50 mV / < 5 mV (nếu cần đo trực tiếp) | 13.6 / 18.7 s | 17.0 / 23.4 s | 20 000 / 27 000 ms |
| 10k | ADC < 50 mV / < 5 mV | 2.1 / 2.75 s | 2.1 / 2.8 s | 2 500 / 3 500 ms |
| 10k | mã số < 5 mV (**khuyến nghị**) | 4.1 s | 4.1 s | **5 000 ms** |

14 000 ms hiện tại: đủ cho mọi ngưỡng 50 mV tại ADC và cho 5 mV tại ADC trong mọi mẫu MC, nhưng thiếu 1 s ở góc không suy giảm (15.0 s). Chọn 18 s nếu không biết loại C2; nếu BOM chốt MLCC suy giảm mạnh (≥ 40 % ở 1.8 V) thì 14 s đủ. Phương án R1 = 10k rút xuống 5 s (HP của R1·C2 ≈ 1.9 Hz, tải mic −0.14 dB, SNR 74.03 dBA, không đáng kể).

### 3.2 AC và nhiễu (LTspice + model hãng; `ac_results.json`, `ac_summary.png`)

Đáp ứng end-to-end (mic fit × AFE LTspice × bộ lọc PCM1808 fs 16 kHz × HPF 0.304 Hz), R1 = 100k, tương đối 1 kHz:

| f (Hz) | 10 | 20 | 50 | 100 | 200 | 500 | 1k | 2k | 4k | 6k | 7k | 7.26k | 8k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dB | −6.4 | −2.6 | −0.54 | −0.16 | −0.05 | −0.02 | 0 | +0.06 | +0.30 | +0.72 | +0.99 | +1.07 | −1.4 |

−3 dB phía thấp 18.3 Hz (mic 17.8 Hz + AFE 1.3 Hz + ADC HPF); phía cao không có điểm −3 dB dưới 8 kHz (bộ lọc số −2.7 dB tại 0.5 fs, mic cộng thêm +1.1…+1.4 dB). Gain AFE 19.97 dB (9.96×) ở 1 kHz; R1 = 10k: 19.83 dB. R1 = 10k không đổi dạng đáp ứng trong 20 Hz–8 kHz (khác < 0.06 dB).

| Chỉ tiêu (R1 = 100k, 94 dB SPL, 1 kHz) | Giá trị |
|---|---|
| Tín hiệu tại ADC | 125.4 mV rms (177 mV đỉnh, −18.5 dBFS) |
| Nhiễu A-wt 20 Hz–7.26 kHz tại ADC | mic 19.7 µV, AFE 11.8 µV, ADC 9.4 µV, gập thêm 0.8 µV, tổng **24.8 µV** |
| **SNR** | **74.07 dBA**, EIN 19.9 dBA SPL (HV-C: 73.8 dBA cùng băng, 72.1 dBA 20 Hz–20 kHz) |
| Băng tim 20–200 Hz, không trọng số | nhiễu 5.5 µV rms; SNR 87.2 dB so với 94 dB SPL; EIN 6.8 dB SPL (6.8 phẳng; 7.4 nếu tính độ nhạy mic giảm tại f) |
| R1 = 10k | SNR 74.03 dBA, tín hiệu 123.4 mV |

Phổ nhiễu có nhiễu 1/f của model MCP6021 (en 199 nV/√Hz @1 Hz, 21.7 @100 Hz, 8.8 @10 kHz) nhưng **nhiễu mic giả định trắng**; nhiễu 1/f thực của MEMS (datasheet không nêu) có thể làm xấu băng tim. Băng 20–200 Hz hiện bị chi phối bởi ADC và op-amp; đây là chỗ cần đo thật (T).

Headroom (tran ngspice + model hãng, `tran_ng_raw.json`; mic tuyến tính; ADC phân tích):

| SPL (1 kHz) | ADC đỉnh (V) | dBFS (FS đỉnh 1.5 V) | AMP_OUT | THD AFE (sim) |
|---|---|---|---|---|
| 94 | 0.177 | −18.5 | 2.33–2.68 V | < 0.0001 % |
| 110 | 1.119 | −2.5 | 1.38–3.63 V | < 0.0001 % |
| 112 | 1.409 | −0.5 | 1.09–3.92 V | < 0.0001 % |
| 117 | 2.49 (op-amp clip) | clip ADC | 0.008–4.994 V (rail) | 0.12 % |
| 120 | 3.54 chưa clip / 2.50 sau clip op-amp | **clip ADC +7.5 dB** | rail | 14.5 % |

Clip ADC 112.5 dB SPL (VCC 4.75/5.25 V: 112.1/113.0), worst-case (mic +2 dB, gain +0.2 dB, VCC 4.75 V) 109.9 dB SPL (DERIVED). Clip op-amp 116.9 dB SPL. Mic: quá tải 10 % THD ở 123 dB SPL, THD+N 1 % tại ~117 dB SPL (DS-000139 Fig.4 tr.7), nên tại 120 dB SPL cả mic cũng méo vài % (không mô phỏng). Dải động ≈ 112.5 − 19.9 = 92.6 dB (A). 94/110 dB SPL không clip, 120 dB SPL clip ADC (chuẩn bị xử lý clip trong DSP).

### 3.3 Nhiễu xuyên clock (PCB trích + CIRCUIT_SIM; `crosstalk_pcb.json`, `xtalk_results.json`)

PCB `Cartridge_board.kicad_pcb` (sha256 trong manifest): 2 lớp F.Cu/B.Cu, dielectric 1.51 mm εr 4.5, mọi trace 0.2 mm. Độ dài mạng: BCLK 30.5, MCLK 35.6, WS 39.4, ADC_DOUT 22.9, ADC_L 15.8, ADC_VREF 19.8, AFE_IN 17.1, AMP_OUT 9.3 mm. `crosstalk_extract.py` (chỉ đọc) tích phân dọc tuyến theo mẫu 0.05 mm, khe hở = khoảng cách mép-mép tới đoạn nạn nhân gần nhất cùng lớp, cắt 5 mm.

Công thức (2 dây tròn song song trên mặt đất, ảnh gương, môi trường đồng nhất ε = ε0·(εr+1)/2 = ε0·2.75): bán kính tương đương a = w/4, chiều cao tâm dây h = 1.51 + 0.0175 mm (mặt đất đối diện B.Cu), khoảng cách tâm–tâm s:
p_ii = ln(2h/a_i)/(2πε), p_ij = ln(√(s²+4h²)/s)/(2πε), C = P⁻¹ → **Cm' = p_ij/(p_ii·p_jj − p_ij²)** (F/m), Cm = ∫ Cm'(s(l)) dl.
Giới hạn: không tính pour GND bên cạnh (che chắn, thực tế nhỏ hơn: **Cm là cận trên**), không tính ghép cảm ứng, pad/via.

| Cặp | Cm (fF) | Đoạn khe < 1 mm (mm) | Khe min (mm) | Lớp (dài ≤ 5 mm, mm) |
|---|---|---|---|---|
| BCLK → ADC_L | 165.8 | 8.1 | 0.59 | B.Cu 21.5, F.Cu 1.5 |
| BCLK → ADC_VREF | 133.6 | 5.2 | 0.48 | B.Cu 18.2, F.Cu 1.5 |
| BCLK → AFE_IN | 43.8 | 0 | 1.57 | B.Cu 12.4 |
| MCLK → ADC_VREF | 106.7 | 3.2 | 0.84 | B.Cu 23.0, F.Cu 3.3 |
| MCLK → ADC_L | 4.8 | 0 | 4.0 | F.Cu 2.8 |
| MCLK → AFE_IN | 1.8 | 0 | 4.0 | B.Cu 1.1 |
| WS → ADC_VREF | 97.1 | 1.7 | 0.71 | F.Cu 11.1, B.Cu 8.8 |
| WS → ADC_L | 46.2 | 0.7 | 0.95 | F.Cu 4.6, B.Cu 6.0 |
| ADC_DOUT → ADC_L (kịch bản thêm) | 54.4 | 1.9 | 0.86 | F.Cu 4.0, B.Cu 5.8 |
| AMP_OUT, nút AA với BCLK/MCLK/WS | 0 (không có đoạn < 5 mm) | | | |

Mô phỏng ngspice + model hãng (tolerance chặt `reltol=1e-4 vntol=1e-9`): xung 0–3.3 V, cạnh 2 hoặc 5 ns, MCLK 4.096 MHz, BCLK 1.024 MHz, WS 16 kHz (cạnh căn thẳng hàng, xấu nhất), qua Cm vào ADC_L, VREF, AFE_IN (đo trên node), ADC_DOUT 512 kHz xen kẽ (mọi bit đều chuyển).

| Nguồn | ADC (VINL−VREF) pk-pk / rms | AMP_OUT pk-pk | AFE_IN pk-pk | VREF pk-pk |
|---|---|---|---|---|
| BCLK+MCLK, cạnh 2 ns | 137 / 40 µV | 1.93 mV | 21.8 mV | 10 µV |
| BCLK+MCLK, cạnh 5 ns | 136 / 40 µV | 1.81 mV | 10.3 mV | 10 µV |
| WS, cạnh 2 ns | 25.6 / 2.3 µV | 25 µV | 0 | 6.4 µV |
| ADC_DOUT 512 kHz, 2 ns | 22.6 / 10.2 µV | 90 µV | 0.73 mV | 1 µV |

Đánh giá aliasing (PCM1808 lấy mẫu ΔΣ 64·fs = 1.024 MHz, MCLK/BCLK/WS cùng một cây xung đồng bộ):
1. **Phần đồng bộ rơi DC**: chuỗi mẫu 1.024 MHz của nhiễu BCLK/MCLK/WS tuần hoàn đúng 1 chu kỳ fs, sau decimation thành hằng số. Độ lệch DC tối đa theo pha lấy mẫu: **65 µV** (BCLK+MCLK), < 0.1 µV (WS), 0.06 µV (DOUT). HPF PCM1808 (0.304 Hz) và C7 loại bỏ. Hài của WS 16 kHz cũng rơi DC (k·fs) và bị lọc −65 dB.
2. **Phần không đồng bộ** (jitter tương đối giữa cạnh gây nhiễu và cạnh lấy mẫu σ_j = 50 ps/200 ps/1 ns; sai số = dV/dt tại mẫu × σ_j, phổ trắng 0–512 kHz, lọc về 0–7.26 kHz nhân √(7260/512 000) = 0.119): BCLK+MCLK cạnh 2 ns: pha xấu nhất 0.16 / 0.63 / 3.1 µV, pha trung vị 0.001 / 0.004 / 0.018 µV; WS ≤ 0.13 µV; so với sàn 24.8 µV A. Cộng căn bậc hai với 3.1 µV: +0.08 dB, tức SNR giảm < 0.1 dB trong trường hợp cực đoan.
3. **ADC_DOUT** (mẫu ngẫu nhiên, đúng loại gập vào băng, mọi bit chuyển, xác suất chuyển 0.5): **≈ 0.92 µV** trong băng (−28.6 dB so với sàn), +0.03 dB. Cặp ADC_DOUT–ADC_L 54 fF (khe 0.86 mm) là đường gập thật, nhỏ.
4. Không mô hình: chỉnh lưu EMI ở đầu vào op-amp (AFE_IN có xung 10–22 mV rộng vài ns), kickback tụ lấy mẫu của PCM1808, cảm ứng, kẹp ESD của ADC. Nhiễu BCLK ở AFE_IN lớn nhất (21.8 mV pk-pk tại 2 ns) là điểm đáng quan sát khi đo thật.
Kết luận: ở mức Cm cận trên và cạnh 2 ns, crosstalk clock **không làm giảm SNR đo được** (< 0.1 dB); rủi ro còn lại là chỉnh lưu EMI và jitter lớn hơn (> 1 ns) chưa mô hình. Khuyến nghị HV-D (khe ≥ 1.5 mm hoặc guard GND, điện trở nối tiếp 22–47 Ω ở BCLK/MCLK) vẫn hợp lý nhưng không cấp bách theo SIM này.

### 3.4 PSRR và gợn thực (LTspice + model hãng; `psrr_profiles.json`)

PSRR (V/V, R1 = 100k, tại đầu vào ADC; LTspice = ngspice ≤ 0.001 dB): 5V_ANA: −10.6 dB @20 Hz, −18.2 @50 Hz, −24.2 @100 Hz, −30.9 @217 Hz, −43.9 @1 kHz, −53.1 @4 kHz; tại AMP_OUT thấp hơn 6 dB (−16.4/−24.3/−30.4/−37.1/−49.9). 3V3_CART: −25.0 dB phẳng (mic PSRR −45 dB × gain 10) tại cả ADC và AMP_OUT. Phần PSRR VCC → mã của PCM1808 (ngoài đường VREF) không có trong datasheet: không mô hình.

Profile gợn **giả định** (không đo): sự kiện BLE = xung chữ nhật rộng 2 ms, chu kỳ 7.5/20/50 ms (133/50/20 Hz); biên 20 mVpp trên 3V3_CART, 50 mVpp trên 5V_ANA; USB 1 kHz 10 mVpp, 8 kHz 5 mVpp; SMPS 100 kHz 50 mVpp. Kết quả (dB SPL tương đương tại 1 kHz, 94 dB SPL = 125.4 mV; sàn nhiễu 24.8 µV A = 19.9 dBA SPL):

| Profile | 3V3_CART: ADC rms (phẳng / A) | dB SPL tương đương (phẳng / A) | 5V_ANA: ADC rms (phẳng / A) | dB SPL tương đương (phẳng / A) |
|---|---|---|---|---|
| BLE 7.5 ms | 493 / 215 µV | 45.9 / 38.7 | 821 / 178 µV | 50.3 / 37.0 |
| BLE 20 ms | 335 / 132 µV | 42.5 / 34.4 | 1003 / 109 µV | 52.1 / 32.8 |
| BLE 50 ms | 219 / 83 µV | 38.8 / 30.4 | 1046 / 69 µV | 52.4 / 28.8 |
| USB 1 kHz 10 mVpp (5V) | | | 22.5 µV | 19.1 phẳng |
| USB 8 kHz 5 mVpp (5V, tại biên băng, đã nhân đáp ứng bộ lọc số) | | | 2.3 µV | −0.7 phẳng |
| SMPS 100 kHz 50 mVpp (5V) | | | 0.03 µV sau lọc −65 dB | không đáng kể |

Độ nhạy theo đơn vị (rms hình sin tại rail → dB SPL tương đương): 5V_ANA 1 mVrms: 41.5 dB SPL @20 Hz, 33.8 @50 Hz, 27.8 @100 Hz, 21.1 @217 Hz, 8.1 @1 kHz; 3V3_CART 1 mVrms: 27.0 dB SPL mọi tần số. Ripple rms cho phép để đóng góp ≤ 1/3 sàn nhiễu (24.8 µV): 5V_ANA 0.03 mV @20 Hz, 0.13 mV @100 Hz, 0.29 mV @217 Hz, 1.3 mV @1 kHz; 3V3_CART 0.15 mV mọi tần số.
Hệ quả: nếu gợn thực ở mức giả định, **gợn tần thấp (BLE) là nguồn nhiễu chủ đạo** (trên sàn mic 15–30 dB) cho băng tim 20–200 Hz. Cả hai đường đều cần gợn thực đo bằng scope (T) trước khi kết luận. Đề xuất HV-C F2/F3 (lọc 5V_ANA, tách nhánh mic 3V3) được xác nhận về hướng. 3V3: lọc RC 22–100 Ω + 10 µF trước mic chỉ giảm ≈ 1.3 lần tại 133 Hz với R = 100 Ω, C = 10 µF (fc 160 Hz, DERIVED) nên cần C lớn hơn hoặc lọc 2 tầng (R 100 Ω còn rơi 35 mV ở 0.35 mA).

## 4. Bảng so sánh

| Chỉ tiêu | Model cũ (HV-C, ngspice macro tự viết) | LTspice model hãng | ngspice model hãng | Kết luận |
|---|---|---|---|---|
| Gain mic→ADC 1 kHz | 19.97 dB | 19.969 dB | 19.969 dB | Trùng |
| −3 dB thấp AFE (R1 100k) | 1.18 Hz | 1.29 Hz (C2 suy giảm) | n/a | Khác nhẹ do C2 14 µF và R1 |
| Gain 1 MHz | LP 175 kHz | −10.0 dB | −10.0 dB | Trùng giữa hai engine |
| PSRR 5V→ADC @100 Hz / 217 Hz / 1 kHz | −24 / −31 / −44 dB | −24.2 / −30.9 / −43.9 | −24.2 / −30.9 / −43.9 | HV-C trùng (PSRR op-amp hãng ~ hằng ở dải này) |
| Nhiễu op-amp en | 8.7 nV/√Hz phẳng, bỏ 1/f | 8.80 @10 kHz, 21.7 @100 Hz, 199 @1 Hz | 125 nV/√Hz tại ADC @10 kHz = LTspice | Model hãng có 1/f; HV-C bỏ qua |
| SNR hệ thống | 72.1 dBA (20 Hz–20 kHz); 73.8 (20 Hz–7.26 kHz) | 74.07 dBA (20 Hz–7.26 kHz, gồm gập) | — | Khớp trong 0.3 dB |
| Clip ADC / op-amp | 112.5 / ~117 dB SPL | 112.54 / 116.91 (tính) | 112.5 / 117 (tran, op-amp rail 0.008–4.994 V) | Trùng |
| Khởi động R1 100k, AMP_OUT < 50 mV | 13.3 s (không DC-bias) | FAIL (.tran không hội tụ với model hãng) | 8.1 s nominal có DC-bias; 13.3 s không DC-bias nominal; 16.96 s góc; MC max 13.6 s | Model không đổi kết quả (LTspice op-amp giả định = ngspice hãng); chênh lệch do DC-bias C2 |
| Khởi động R1 100k, AMP_OUT < 5 mV | không báo | FAIL | 10.7 s nominal; 23.4 s góc; MC max 18.7 s | |
| Khởi động R1 10k, < 50 mV / < 5 mV | 1.90 / 2.50 s | FAIL | 1.48 / 2.01 nominal; MC max 2.04 / 2.68 | HV-C bi quan nhẹ |
| ADC < 5 mV R1 100k / 10k | không báo | FAIL | MC max 12.8 / 2.75 s | |
| Crosstalk clock | HV-C: nhiễu k·1.024 MHz gập vào băng 2.3 µV (nhiễu tự thân, không có crosstalk) | n/a | DC ≤ 65 µV; jitter ≤ 3.1 µV; DOUT ≤ 0.92 µV | Không đáng kể; rủi ro chỉnh lưu EMI chưa mô hình |
| Gợn 5V→ dB SPL tương đương | PSRR phẳng giả định | −31 dB @217 Hz | trùng | Gợn BLE giả định 50 mVpp ≈ 33–37 dBA SPL |
| Dung sai (Monte Carlo) | không | n/a | 1200 mẫu | Mới |

"FAIL" cho LTspice + model hãng ở `.tran`: xem mục 1. Đối chứng LTspice bằng op-amp giả định: nominal trùng ngspice hãng ≤ 0.05 s.

## 5. Giới hạn, NOT_RUN và việc cần bench

- Mọi con số là CIRCUIT_SIM/MODEL_SIM; không thay đo bench. NOT_RUN: BENCH_MEASURED (gợn 5V_ANA/3V3, thời gian khởi động thật, sàn nhiễu im lặng 20–200 Hz).
- Mức giảm dung C2 theo DC-bias là yếu tố lớn nhất (Spearman 0.76 với thời gian đuôi): chốt part number C2 (hoặc đo C ở 1.8 V). Giá trị đề xuất 18 s dựa trên góc không suy giảm nên an toàn.
- DC bias mic ±15 % và dung sai Zin ADC ±20 % là giả định (datasheet chỉ typ). Rref và PSRR VCC→mã của PCM1808 không có trong datasheet.
- Nhiễu mic trắng (không 1/f); nhiễu ADC giữ mật độ ở fs 16 kHz; bộ lọc decimation mô hình Python (không phải IP TI); fit mic Fig.3 đọc từ hình.
- MCP6021 Rev B mô hình tuyến tính/khoảng gần tín hiệu, không có THD chi tiết, không MC Vos/Ib (model ghi rõ "Not Supported"). Model hãng khởi động từ 0 V rất cứng số: dùng tolerance nới lỏng ở bước khởi động (đã đối chứng với LTspice + op-amp giả định). Đừng dùng tolerance nới lỏng cho crosstalk (đã loại: cho dao động giả 10–200 mV).
- Cm cận trên (không pour GND); không có ghép cảm ứng; jitter σ_j là tham số quét, không phải số đo của ESP32.
- Mốc t = 0 và việc firmware bật I²S sau khi cấp nguồn cartridge: chưa kiểm firmware (ngoài phạm vi).
- Gợn nguồn (mục 3.4) là profile giả định để tính độ nhạy, không phải dữ liệu đo.
- Một file khác `SIM2-S_end_to_end.md` cùng thư mục không thuộc báo cáo này.

## 6. Tệp

- Báo cáo: `hardware/pcb_v1/review/SIM2-A_afe_realistic.md`
- Deck/script: `hardware/pcb_v1/review/sim2/SIM2-A/` (`conv_model.py`, `afe_ng.py`, `afe_lt.py`, `ltraw.py`, `dsp.py`, `crosstalk_extract.py`, `run_mc_startup.py`, `summarize_startup.py`, `run_ac.py`, `analyze_ac.py`, `analyze_psrr.py`, `run_tran_ng.py`, `analyze_xtalk.py`, `run_ac_ng.py`, `run_lt_startup.py`, `make_manifest.py`)
- Run/dữ liệu/manifest: `E:/PROJECTS/ongnghe/temp/runs/20261216T121909Z_HWV1_SIM2-A/`
- Model đã chuyển: `E:/PROJECTS/ongnghe/temp/scratch/SIM2-A/models/` (bản sao `RUN/models/`)
