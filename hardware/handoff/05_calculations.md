# Tính toán điện và timing

**Phiên bản** V2 draft 2 · **Owner** C / kỹ sư · **Đầu vào** D28/D31/D32/D35/D36, datasheet và mô hình V1 · **Điểm mở** headroom, LF noise và timing trên mẫu · **Ngày** 2026-11-29

| Khoản | Giá trị hoặc đầu ra cần giao | Nguồn và giới hạn |
|---|---|---|
| INMP441 sensitivity | −26 dBFS typ tại 94 dB SPL / 1 kHz | DS-INMP441-00 Rev.1.1 tr.4, Bảng 1. Độ nhạy tại FT-801 chờ phantom. |
| Digital clock | 16.000 × 2 × 32 = 1,024 MHz BCLK; start-up 2¹⁸ clock ≈ 256 ms, V1 bỏ 512 ms | INMP441 tr.10–12, Philips I²S. Clock/slot cần LA. [Firmware](12_firmware_handoff.md) |
| Reset EN | RC danh định 10 ms, bước áp lý tưởng đạt 75% tại −RC ln(0,25) ≈ 13,86 ms | WROOM v1.8 tr.16 Bảng 4-6, tr.27–28 và tr.41; timing mô hình ramp 50 ms FAIL. [SIM02](06_simulation_summary.md) |
| VBAT | k = 51/211, Rth ≈ 38,67 kΩ, τ ≈ 3,87 ms tại 100 nF; VADC,max ≈ 1,350 V @ VIN 5,5 V, R ±1% | D32, ADC1_CH0 WROOM Bảng 3-1. Overread tĩnh 110,4 mV và bound 117,1 mV tại VIN 4,0 V sau 30 ms theo D36. [C07](../schematic/reset_power_notes/C07_adc_error_budget.md) |
| AP2112 | P ≈ (VIN − VOUT)I + VIN·IQ; Tj ≈ TA + θJA·P | AP2112 DS39724 Rev.2-2 tr.3/8. [Envelope](09_power_budget.md) |
| ICS-40730 | −32 dBV typ vi sai (≈25,1 mV RMS), −38 dBV typ single-ended (≈12,6 mV RMS) tại 94 dB SPL / 1 kHz; VDD 1,5–3,63 V | DS-000139 Rev.1.1 tr.3 Bảng 1, quy đổi `10^(dBV/20)` V. Các mức áp áp dụng cho mic trần. |
| ICS-40730 và gain A1 | SOURCE_REPORTED · DS-000139 Rev.1.1 tr.3 Bảng 1, tr.8: OUT+ −38 dBV/Pa (12,589 mV/Pa), 180 Ω, SNR 74 dBA. MODEL_SIM: G = 1 + 9 kΩ/1 kΩ = 10, tại 110 dB SPL/1 kHz danh định khoảng 79,6 mVrms trước gain. So với ADC 1,06066 Vrms, headroom 2,49 dB danh định và 0,49 dB ở độ nhạy +2 dB. Giữ FAIL clipping G20/G40. | [Thiết kế](../../docs/design/afe/design.md) · [Đối chứng độc lập](../../reports/handoff/v2_w1-xcheck.md) |
| ADC analog | SOURCE_REPORTED · SLES177B tr.4 §6.3: 3 Vpp tại VCC 5 V, tương đương 1,5 Vpeak hoặc 1,060660 Vrms sine. D-V2-09 / DESIGN_ASSUMPTION: ESP master, PCM1808 slave, FMT/MD0/MD1 thấp, 16 kHz, 64 BCK/frame, BCLK 1,024 MHz, SCKI GPIO8 4,096 MHz = 256 Fs. | SLES177B tr.14–17 Bảng 1–3/Hình 24. Timing thật PENDING_HARDWARE. [ICD](08_pin_map_icd.md) |

## Các giới hạn của A1

| Hạng mục | Tính toán và mức bằng chứng |
|---|---|
| Coupling | D-V2-08 / DESIGN_ASSUMPTION: Cin/Cout 2,2 µF, mỗi tụ hiệu dụng ≥1,1 µF. MODEL_SIM: với Rbias 100 kΩ, Rmic 180 Ω, Riso 100 Ω và RADC typ 60 kΩ, hai cực khoảng 0,722/1,204 Hz. Thêm HPF ADC xấp xỉ 0,304 Hz tại 16 kHz, điện tử 20/100 Hz −0,02147 dB danh định, −0,25695 dB góc xấu trong sweep C. RC 100 Ω/10 nF khoảng 159 kHz, giới hạn từ bộ lọc ADC xem SLES177B tr.6/21. |
| Bias và common-mode | DESIGN_ASSUMPTION: 10 kΩ/10 kΩ + 47 µF, đệm U2B tạo 2,5 V, hằng số thời gian 0,235 s. Op-amp cần khoảng 1–4 V tại ADC full scale; kiểm margin trong cửa sổ mô hình 0,3–4,7 V. Gỡ tải khỏi VREF ADC, decouple 100 nF + 10 µF (SLES177B H.26). Sweep offset và swing thật chờ A-B02 (DS20001685F tr.3–5). |
| Noise | MODEL_SIM với giả định white/ADC ×1 tại G10, input-referred xấp xỉ 0,095/0,329/0,662 µVrms cho 20–60/20–500/50–2000 Hz. Electronics/mic khoảng 0,67 trong ca white, vượt mục tiêu 0,4; 74 dBA của hãng dùng chuẩn hóa kịch bản, PSD/nhiễu LF và PSRR thật còn PENDING_HARDWARE. |
| Nguồn và nhiệt | MODEL_SIM / DESIGN_ASSUMPTION: ngân sách A1 và góc boost theo D-V2-10 ở [mục 09](09_power_budget.md). |

Đối chứng độc lập xác nhận đơn vị, clock và rủi ro clipping. Kết quả sweep tụ giả định của đối chứng dùng mạng RC khác; tra các thông số ghép và tiêu chí của cấu hình A1 tại Gate C1. [Đối chiếu C](../../docs/design/xcheck/doi_chieu_C.md) · [Nguồn PDF và SHA256](../../docs/design/afe/sources.json)
