# Tính toán điện và timing

**Phiên bản** V2 draft 1 · **Owner** C / kỹ sư · **Đầu vào** D28/D31/D32/D35/D36, datasheet và mô hình V1 · **Điểm mở** transfer/noise/headroom analog `PENDING_C1` · **Ngày** 2026-11-29

| Khoản | Giá trị hoặc đầu ra cần giao | Nguồn và giới hạn |
|---|---|---|
| INMP441 sensitivity | −26 dBFS typ tại 94 dB SPL / 1 kHz | DS-INMP441-00 Rev.1.1 tr.4, Bảng 1. Độ nhạy tại FT-801 chờ phantom. |
| Digital clock | 16.000 × 2 × 32 = 1,024 MHz BCLK; start-up 2¹⁸ clock ≈ 256 ms, V1 bỏ 512 ms | INMP441 tr.10–12, Philips I²S. Clock/slot cần LA. [Firmware](12_firmware_handoff.md) |
| Reset EN | RC danh định 10 ms, bước áp lý tưởng đạt 75% tại −RC ln(0,25) ≈ 13,86 ms | WROOM v1.8 tr.16 Bảng 4-6, tr.27–28 và tr.41; timing mô hình ramp 50 ms FAIL. [SIM02](06_simulation_summary.md) |
| VBAT | k = 51/211, Rth ≈ 38,67 kΩ, τ ≈ 3,87 ms tại 100 nF; VADC,max ≈ 1,350 V @ VIN 5,5 V, R ±1% | D32, ADC1_CH0 WROOM Bảng 3-1. Overread tĩnh 110,4 mV và bound 117,1 mV tại VIN 4,0 V sau 30 ms theo D36. [C07](../schematic/reset_power_notes/C07_adc_error_budget.md) |
| AP2112 | P ≈ (VIN − VOUT)I + VIN·IQ; Tj ≈ TA + θJA·P | AP2112 DS39724 Rev.2-2 tr.3/8. [Envelope](09_power_budget.md) |
| ICS-40730 | −32 dBV typ vi sai (≈25,1 mV RMS), −38 dBV typ single-ended (≈12,6 mV RMS) tại 94 dB SPL / 1 kHz; VDD 1,5–3,63 V | DS-000139 Rev.1.1 tr.3 Bảng 1, quy đổi `10^(dBV/20)` V. Các mức áp áp dụng cho mic trần. |
| AFE | `PENDING_C1` gain tổng từng tầng, ghép AC và trở nguồn/tải, bias/common-mode, swing và clipping, nhiễu quy đầu vào theo băng đo | Chờ chọn topology, rail, linh kiện exact và corner sweep. |
| ADC analog | `PENDING_C1` / `PENDING_FW` Fs, MCLK/BCLK/LRCK, role, full scale, timing/fade-in theo ứng viên đã review | Preset PCM1808 phục vụ thử build, xem [firmware](12_firmware_handoff.md). |
