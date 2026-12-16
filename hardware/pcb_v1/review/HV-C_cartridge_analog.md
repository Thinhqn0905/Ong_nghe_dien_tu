# HV-C: Cartridge_board, chuỗi analog (01_Mic_coupling → 02_Bias_gain → 03_PCM1808)

Ngày 2026-12-16. Nguồn sự thật kết nối/giá trị: `Cartridge_board/Cartridge_board.net` + `.csv` (sha256 trong manifest). Snapshot KiCad chỉ đọc.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T110531Z_HWV1_HV-C/` (RUN) gồm `manifest.json`, `results.json`, log ngspice. File wrdata lớn: `E:/PROJECTS/ongnghe/temp/scratch/HV-C/`. Deck/script: `hardware/pcb_v1/review/sim/HV-C/` (`run_hvc.py`, `hvc_models.py`, `ng.py`, `*.cir`). Công cụ: ngspice-46 (ngspice.dll của KiCad 10), Python 3.10.
Đổi IC không tính là bug; chỉ xét ICS-40730 + MCP6022 + PCM1808 có đấu đúng datasheet và chạy được hay không.

## 1. Mạch thực tế (từ netlist)

- U1 ICS-40730: VDD(1)=3V3_CART, OUTPUT+(2)=MIC_P, OUTPUT−(3)=NC, GND(4). Lọc nguồn: C1 100n, C11 100n, C10 10µ (điện phân).
- MIC_P → C2 22µ → AFE_IN; R1 100k kéo AFE_IN về VBIAS.
- U2A (MCP6022, +5V_ANA): không đảo, + = AFE_IN, − = FB; R5 9k (AMP_OUT→FB), R6 1k (FB→VBIAS). Gain = 1+9k/1k = 10 (+20 dB), tham chiếu VBIAS.
- U2B: buffer đơn vị (VINB+ = VMID, VINB− = VOUTB = VBIAS). Không có chân op-amp bỏ trống. VMID = R2 10k/R3 10k từ 5V_ANA, C5 47µ + C15 100n → 2.5 V, pole 0.68 Hz.
- AMP_OUT → R4 100R → nút AA (C6 10n xuống GND) → C7 2.2µ → ADC_L (VINL, U3.13).
- U3 PCM1808: VCC(3)=5V_ANA, VDD(4)=3V3_CART, VREF(1) = C12 10µ + C13 100n, VINR(14) = C14 2.2µ xuống GND, MD0/MD1/FMT = 10k xuống GND (slave 256/384/512 fs auto, I²S 24-bit), SCKI=MCLK, BCK, LRCK, DOUT qua R7 0R.
- Nguồn: 5V_ANA và 3V3_CART đến từ CN3 (pin 8 và 1). Trên Main: 5V_ANA = 5V_RAW(CN2) → F1 → Q2 AO3401A (không có regulator, tức 5 V ngoài); 3V3_MIC = 3V3_SYS (đầu ra AP2112K, chung ESP32) qua R10 0R. Chi tiết CN3/nguồn thuộc HV-A/HV-E.
- Firmware (`capture_i2s`): fs = 16 kHz, MCLK = 256·fs = 4.096 MHz (GPIO8), I²S Philips 32-bit stereo (64 BCLK/frame), đọc slot 0 (VINL), `CAPTURE_PCM1808_SETTLING_MS` mặc định 3500 ms.

## 2. Bảng phát hiện

| # | Mức | Vị trí | Phát hiện | Bằng chứng | Đề xuất |
|---|---|---|---|---|---|
| F1 | **BUG** | 02_Bias_gain/01_Mic_coupling: R1 100k, C2 22µ, net AFE_IN | Hằng số thời gian R1·C2 = 2.2 s. Sau cấp nguồn C2 phải nạp 1.78 V (VBIAS 2.5 V − mic 0.72 V) qua R1; AFE_IN lệch ×10 nên AMP_OUT bão hoà ray đến 4.73 s, còn lệch >500 mV đến 8.2 s, >50 mV đến 13.3 s (đuôi DC giảm mũ). Firmware chỉ bỏ 3.5 s (`CAPTURE_PCM1808_SETTLING_MS`, bắt đầu từ lúc bật I²S), nên dữ liệu sau 3.5 s vẫn bão hoà/đuôi DC lớn. Cùng hằng số này quyết định phục hồi sau quá tải (C2 mất cân bằng điện tích sau clip). Công thức không phụ thuộc model. C2 22µ 0603 MLCC bị giảm dung ở 1.8 V DC bias, có thể còn ~11µ, khi đó vẫn 2.5 s clip, 6.8 s đến <50 mV: sai lệch lớn và không kiểm soát được | DERIVED: τ = R1·C2 = 2.2 s. CIRCUIT_SIM: RUN `start_as_built.log`, `results.json` → startup.as_built (t_last_rail_clip 4.73 s, within_500mV 8.23 s, within_50mV 13.31 s); `C2_derated_11u` (2.55/4.30/6.84 s) | Giảm R1 xuống 10k: sim cho clip hết 0.80 s, <50 mV tại 1.90 s, <5 mV tại 2.50 s (`R1_10k`). Giá trị: HP của R1·C2 = 0.72 Hz, tải mic −0.14 dB (gain 19.83 dB, `ac_mic20_R1_10k`). R1=22k vẫn 3.3 s đến 50 mV, 4.4 s đến 5 mV (chưa đạt 3.5 s). Hoặc giữ R1, giảm C2 xuống ~4.7µ. Nếu không đổi phần cứng, tăng discard firmware ≥ 15 s |
| F2 | RISK | 02_Bias_gain: R2/R3/C5/C15 (VMID), U2B, R6; 03_PCM1808: VREF | Gợn 5V_ANA đi thẳng vào tín hiệu ở tần số thấp. VMID chỉ lọc bậc 1 (0.68 Hz); VBIAS vào chân đảo qua R6 với hệ số −9 (AMP_OUT = 10·V+ − 9·VBIAS khi V+ bị mic giữ), nên gợn VMID bị nhân 9. Còn VREF của ADC theo VCC/2 với hằng số thời gian khác (Rref không có trong datasheet, giả định 2.5k·10µ ≈ 6 Hz), nên VINL − VREF còn gợn. PSRR đo ở ADC (AMP_OUT − VREF): 50 Hz −18 dB, 100 Hz −24 dB, 217 Hz −31 dB, 1 kHz −44 dB, 10 kHz −64 dB. Ví dụ gợn 5 mVrms tại 100 Hz ≈ 0.3 mV tại ADC, lớn hơn nhiễu AFE (~29 µV A) hàng chục lần. 5V_ANA lại là 5 V ngoài không có regulator trên cartridge. PSRR bên trong PCM1808 (VCC → code) datasheet không nêu, chưa mô hình | CIRCUIT_SIM RUN `ac_psrr.log`/`results.json` → psrr_5vana_dB (amp_out, vmid, vref, adc_minus_vref). Model PSRR op-amp hằng 90 dB, Rref giả định | Thêm lọc nguồn ngay tại cartridge (LDO 5V thấp nhiễu hoặc RC/LC lớn trước 5V_ANA; phần dùng cho mic/AFE tách khỏi nhánh số). Cân nhắc nối R6 và R1 về một nguồn tham chiếu lọc mạnh hơn (C5 lớn hơn, hoặc RC 2 tầng sau chia áp). Đo bench: gợn thực của 5V và phổ ADC khi im lặng (T) |
| F3 | RISK | 3V3_CART (U1.1, C1, C10, C11); Main R10 0R | Mic dùng chung 3V3 với ESP32 qua R10 0R (Main) và với PCM1808.VDD trên cartridge. Datasheet ICS-40730: PSR −77 dBV (A) với gợn 100 mVp-p 217 Hz, PSRR −45 dB tại 1 kHz; so với độ nhạy SE −38 dBV thì 100 mVp-p 217 Hz ≈ buzz 49 dB SPL tương đương (EIN mic 20 dBA SPL). Mức gợn thực trên 3V3_SYS khi ESP32 phát RF/PSRAM chưa đo | SOURCE_REPORTED (DS-000139 Rev1.1 trang 3) + DERIVED: (−77 dBV) − (−32 dBV diff) = −45 dB so với 94 dB SPL → 49 dB SPL. Mức gợn thực: NOT_RUN | Tách nhánh mic: R 22–100 Ω (mic ~0.3–0.4 mA, rơi 7–40 mV) + C 10µ gốm ngay tại U1.1, hoặc ferrite; VDD mic 1.5–3.63 V nên còn dư. Tối ưu: chỉ nối mic vào nhánh lọc này, PCM1808.VDD giữ nhánh cũ. Đo bench 217 Hz/100 Hz |
| F4 | RISK | PCB: lỗ âm U1 (np_thru_hole drill 1.5 mm tại offset +0.52 mm) | Lỗ khoan đúng bằng đường kính cổng âm tối thiểu 1.5 mm; datasheet khuyến nghị 2.0 mm (lỗ không được nhỏ hơn cổng âm, lệch tâm làm che một phần) | SOURCE_REPORTED: DS-000139 Rev1.1 trang 11 (Figure 8). TOOL_CHECK: `Cartridge_board.kicad_pcb` pad `""` drill 1.5 | Sửa drill 2.0 mm (khoảng cách đến các pad 0.9 mm và vòng GND ø2.3/ø2.9 cần kiểm tra lại với footprint). Kiểm lại với phần cơ khí ghép ống nghe |
| F5 | NOTE | U1 footprint EasyEDA | Pad 1/2/3 theo cột x = −1.81, y = −1.2/0/+1.2; tâm lỗ cách cột 2.33 mm (datasheet 2.34), vòng GND (pin 4) hai bên. Thứ tự VDD/OUT+/OUT− khớp Figure 2/8 theo suy luận hình học (pad 1 = góc tham chiếu). Chưa có bằng chứng lật gương; nếu lật thì VDD chạm pad OUT− | TOOL_CHECK: pad tọa độ từ `.kicad_pcb` so Figure 2/8/10 | Kiểm dấu chấm pin 1 so với lụa/ảnh 3D trước khi hàn; đo VDD tại pad khi bring-up |
| F6 | NOTE | U1.3 OUTPUT− | Để hở đúng yêu cầu datasheet (không nối GND). Hệ quả: độ nhạy SE −38 dBV (thấp hơn −32 dBV vi sai 6 dB), SNR vẫn 74 dBA | SOURCE_REPORTED: DS-000139 trang 8 | Không cần sửa |
| F7 | NOTE | Headroom | Với OUTPUT+ (−38 dBV/Pa, 17.8 mV đỉnh tại 94 dB SPL) gain 9.97× → ADC thấy 177 mV đỉnh (125 mVrms) = −18.5 dBFS ở 94 dB SPL. ADC (3 Vp-p = ±1.5 V tại VCC 5 V) clip ở 112.5 dB SPL. Op-amp (ray 0.015…4.98 V quanh 2.5 V) clip ở ~117 dB SPL; ADC clip trước. 120/123 dB SPL: ADC clip 12–15 dB, mic còn tuyến tính đến 123 dB SPL (0.40 Vrms SE) | CIRCUIT_SIM RUN `tran_spl94…123.log`, `results.json`→tran_spl (1 kHz: ADC đỉnh 0.177/0.354/0.629/1.119/1.409/1.774 V tại 94/100/105/110/112/114 dB; 2.45 V clip tại ≥117). DERIVED: SPL_clip = 94+20·log10(1.5/0.1774) = 112.5 dB | Đủ cho tim phổi. Trường hợp xấu (mic +2 dB, VCC 4.5 V → FS 2.7 Vp-p, gain ADC +3 %): clip ≈ 109 dB SPL (DERIVED). Nếu cần dự phòng hơn, giảm gain còn ~7× (R5 ≈ 6k) |
| F8 | NOTE | Nhiễu/SNR | Tại 94 dB SPL, dải 20 Hz–20 kHz A-wt: mic 25.0 µV (đối chiếu 74.0 dBA SNR), op-amp+R sau gain 13.9 µV, ADC 11.9 µV (99 dB A so với FS) → hệ thống 31.0 µV → **SNR 72.1 dBA**, EIN hệ thống ≈ 21.9 dBA SPL, dải động ≈ 90.6 dB. Dải 20 Hz–7.26 kHz (fs 16 kHz) SNR 73.8 dBA. Op-amp thêm ~1.2 dB nhiễu: U2A ≈ 87 nV/√Hz, U2B ×9 (VBIAS vào R6) ≈ 78 nV, R5‖R6 ≈ 39 nV; tổng 124 nV/√Hz tại ra. Nhiễu quanh k·1.024 MHz gập vào băng: 2.3 µV (không đáng kể) | CIRCUIT_SIM RUN `noise_mic1nV.log`, `noise_nomic.log` + xử lý trong `run_hvc.py` (A-weight IEC 61672, mic chuẩn hoá để khớp −112 dBV A). Giả định: nhiễu mic phẳng 22.5 nV/√Hz, ADC nhiễu quy đổi 11.9 µV, bỏ nhiễu 1/f MCP6022 (Eni 2.9 µVp-p 0.1–10 Hz, không đáng kể), bỏ nhiễu nguồn | Không cần sửa; muốn giảm 1 dB, lọc thêm VBIAS (RC sau buffer) |
| F9 | NOTE | AFE băng thông | Gain dải giữa 19.97 dB (9.97×) tại 1 kHz. Trong 20 Hz–2 kHz phẳng ±0.02 dB (phần AFE), pha +3.6° tại 20 Hz. HP của AFE: fc ≈ 1.2 Hz (C7 2.2µ với 60 kΩ của PCM1808; R1·C2 0.07 Hz). LP: −3 dB tại 175 kHz (R4·C6 159 kHz, đúng khuyến nghị 100 Ω/0.01 µF của TI). Không đỉnh đáp ứng (0.00 dB). Giới hạn băng thực là mic (−3 dB ở 20 Hz theo datasheet) và bộ lọc số ADC (băng thông 0.454·fs = 7.26 kHz tại fs 16 kHz): tại 20 Hz tổng −3.0 dB (mic) | CIRCUIT_SIM RUN `ac_afe.log`, `ac_mic20.log`; MODEL: op-amp PM 65° và Ro 100 Ω là giả định | Không cần sửa. Lưu ý biên 20 Hz của tim đã bị mic giảm 3 dB |
| F10 | NOTE | DC giữa VMID và VREF của PCM1808 | Không xung đột: VMID = 2.5 V (chia 10k/10k) và VREF nội = 0.5·VCC = 2.5 V; C7 chặn lệch DC (sim 0 V trên C7; R 1 % → ±~12 mV, 5 % → ±~62 mV, vẫn chặn được). Op-amp đặt DC ở VMID nên headroom đối xứng. C7 bắt buộc, đã có. Zin ADC = 60 kΩ theo datasheet (không phải ~30 kΩ) | CIRCUIT_SIM op point `ac_afe.log` (V(vmid)=2.500, V(adc_l)=V(vref)=2.500, V(amp_out)=2.4999). SOURCE_REPORTED: PCM1808_SLES177B trang 6 (Zin 60 kΩ), trang 19 | Không cần sửa |
| F11 | NOTE | U3 chân/cấu hình | Khớp datasheet: pin 1 VREF, 2 AGND, 3 VCC 5 V, 4 VDD 3.3 V, 5 DGND, 6 SCKI, 7 LRCK, 8 BCK, 9 DOUT, 10 MD0, 11 MD1, 12 FMT, 13 VINL, 14 VINR. MD1=MD0=L: slave 256/384/512 fs tự dò (đặt trước khi cấp nguồn: pulldown 10k đảm bảo); FMT=L: I²S 24-bit. Firmware: MCLK 4.096 MHz = 256·16 kHz, BCK 64·fs. VINR không dùng: nối C14 2.2µ xuống GND (kênh bị DC bias nội 60 kΩ, ổn định ~0.13 s); không có yêu cầu riêng trong datasheet. VREF có 10µ + 100n, đúng khuyến nghị. Nguồn: VCC 4.5–5.5 V, VDD 2.7–3.6 V thoả với 5 V ngoài và 3V3. Thời gian khởi động nội: reset đến VDD>2.2 V, 1024 SCKI, dữ liệu hợp lệ sau 8960/fs = 0.56 s + fade-in | SOURCE_REPORTED: PCM1808_SLES177B trang 3, 4, 14–19; TOOL_CHECK: net/pin `Cartridge_board.net`; Kconfig/capture_dual.c | Không cần sửa |
| F12 | NOTE | Tụ điện phân C5, C8, C10, C12 | Cực tính đúng: pin 1 (dấu "+" trên lụa) nối net dương (C5 VMID, C8 5V_ANA, C10 3V3_CART, C12 VREF), pin 2 GND. Kiểm silk '+' bên pad 1 cho C5 và C8; C10/C12 cùng footprint với C8. C12 cách chân VREF ~10 mm (C13 100n chỉ 1.9 mm); datasheet yêu cầu gần chân. C2/C14/C7 là MLCC 0603; C2 chịu DC 1.8 V (giảm dung, xem F1) | TOOL_CHECK: `Cartridge_board.net` + `.kicad_pcb` | Không bắt buộc sửa; xét đưa C12 sát U3 hơn ở lần layout tới |
| F13 | NOTE | Ổn định | U2B buffer VBIAS không tải tụ (chỉ R1, R6, TP1), unity-gain stable; U2A có R4 100 Ω + 10 nF cách ly tải ADC. Closed-loop không đỉnh trong sim; Ro, cực 2 là giả định | CIRCUIT_SIM `ac_afe.log` | Đo bench AMP_OUT bằng probe điện dung thấp (TP2) |

PASS: kết nối ICS-40730 (VDD/OUT+/GND, OUT− hở), MCP6022 kênh A/B cấu hình, gain 10×, nguồn 5V_ANA/3V3 vào đúng chân PCM1808, mode FMT/MD, cực tính C5/C8/C10/C12, DC bias VMID↔VREF, headroom ADC ≥ 18 dB tại 94 dB SPL.

## 3. Số liệu chính (RUN = `E:/PROJECTS/ongnghe/temp/runs/20261216T110531Z_HWV1_HV-C/results.json`)

| Đại lượng | Giá trị | Điều kiện |
|---|---|---|
| Gain mic EMF → VINL | 19.97 dB (9.97×) | 1 kHz, mic Zout 180 Ω, R1 100k |
| HP −3 dB (AFE) | 1.18 Hz | C7 + 60 kΩ |
| HP −3 dB (kèm mic) | 20.1 Hz | mic LF theo datasheet |
| LP −3 dB | 175 kHz | R4/C6 + GBW 10 MHz |
| ADC thấy tại 94 dB SPL | 177 mV đỉnh (−18.5 dBFS) | −38 dBV/Pa SE |
| Clip ADC / op-amp | 112.5 / ~117 dB SPL | FS ±1.5 V, ray 0.015–4.98 V |
| SNR (A-wt, 94 dB SPL) | mic 74.0 / AFE 72.8 / hệ thống 72.1 dBA | 20 Hz–20 kHz |
| VMID, VREF ổn định 1 % | 1.09 s; 0.23–0.89 s (Rref 1k–10k, giả định) | nguồn 0→5 V trong 1 ms |
| PSRR 5V_ANA → AMP_OUT | −30 dB @100 Hz, −37 dB @217 Hz, −50 dB @1 kHz | AC 1 V |
| Settling AMP_OUT | as-built: hết clip 4.73 s, <50 mV 13.3 s; R1=10k: 0.80 s, 1.90 s | như F1 |

## 4. Đã kiểm

- Netlist ↔ datasheet ICS-40730, MCP6022, PCM1808 (chân, cấu hình, mode, cực tính tụ điện phân qua `.net` + silk `.kicad_pcb`).
- AC 0.01 Hz–10 MHz (gain, fc, pha, đỉnh), tran headroom 9 mức SPL, noise 10 Hz–10 MHz, PSRR 5V_ANA, startup tran 14 s (6 biến thể: as-built, C2 11µ, R1 22k/10k, Rref 1k/10k).
- Vị trí tụ tách nguồn U1/U2/U3 (khoảng cách ≤ 2 mm trừ C12 10 mm).

## 5. Chưa kiểm / NOT_RUN

- Dải điện thế thực của 3V3_SYS và 5V (gợn, sụt khi ESP32 phát): NOT_RUN, cần bench (T).
- THD/méo của op-amp, 1/f, PSRR phụ thuộc tần số của MCP6022 (model hằng 90 dB), Ro/phase margin: giả định, MODEL.
- Điện trở nguồn VREF nội và PSRR VCC → code của PCM1808: datasheet không có; Rref 1k–10k chỉ để thấy độ nhạy.
- Phản hồi âm học (cổng âm, buồng ống nghe, SPL thực ở ngực), vi âm (microphonics) của MLCC trong đường tín hiệu: NOT_RUN.
- Dung sai (R 1 %, C, mic ±2 dB, ADC gain ±3–6 %) chỉ ước lượng DERIVED, chưa Monte Carlo.
- Thời gian MCLK/BCK/LRCK đồng bộ, jitter ESP32 → PCM1808; tín hiệu số, EMI/layout (thuộc HV-D/HV-B).
- Mọi kết quả CIRCUIT_SIM là macro-model: không thay đo bench.
