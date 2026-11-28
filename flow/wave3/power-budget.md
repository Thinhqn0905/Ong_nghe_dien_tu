# Gói `power-budget` — profile codex-C — Ngân sách sai số ADC pin + giới hạn dòng/nhiệt AP2112 (D23–D25)

Đọc `decisions/DECISIONS.md` D23–D26 và handoff Rev.B của bạn `reports/handoff/wave3_power-reset.md`. Không làm supervisor (đang chọn IC thay MAX809T; sẽ giao riêng). Tái sử dụng netlist/parser `simulation/ltspice/`.

1. **Sai số đo VBAT (D23/D24):** cầu chia 120 kΩ/47 kΩ 1% + 100 nF → ADC1 GPIO1, atten 6 dB.
   - Settling: mô hình tụ lấy mẫu ADC ESP32-S3 (tra datasheet/TRM ESP32-S3 trong references hoặc tải bản chính hãng; ghi trang) với trở kháng Thévenin ~33.8 kΩ và 100 nF; tính sai số do charge sharing và thời gian chờ 20 ms sau cấp nguồn (τ ≈ 3.38 ms). LTspice nếu cần.
   - Ngân sách sai số tổng tại ngưỡng 3.9 V và 4.0 V: dung sai R 1% (worst-case + RSS), sai số ADC sau calibration (theo tài liệu Espressif, ghi nguồn), nhiệt độ, dòng rò chân ADC, sụt áp tải giữa điểm đo và chân VIN AP2112, sai số do sag tải xung. Kết luận theo D24: tổng ≤ 0.1 V hay không; nếu không, đề xuất biên mới hoặc hiệu chuẩn từng board.
2. **Giới hạn dòng liên tục AP2112K-3.3 SOT-25 (D25):** θJA 184 °C/W (trang datasheet `references/datasheets/AP2112.pdf`), T_J max theo datasheet; bảng I_out liên tục tối đa theo VIN (3.8–4.8 V và VIN pin mới tối đa của 3×AA) × T_A (25/35/45 °C), kèm biên. Kiểm lại 7 case FAIL nhiệt của SIM05 Rev.B dưới góc nhìn bảng này (không xóa FAIL). Ước lượng dòng ESP32-S3 khi chỉ I²S + UART (Wi-Fi tắt) và khi BLE (phase sau) từ datasheet Espressif, ghi nguồn, để so với giới hạn. Ghi danh sách phép đo bàn giao kỹ sư phần cứng: dòng đỉnh, dòng trung bình, nhiệt độ LDO trên PCB.
3. Đầu ra: run `<ts>_SIM05_power_budget` có manifest; `hardware/schematic/reset_power_notes/C07_adc_error_budget.md` và `C06_ap2112_thermal_limits.md` (bảng + công thức + nguồn). Mức: DERIVED/CIRCUIT_SIM.

Phạm vi ghi: `simulation/ltspice/`, `hardware/schematic/reset_power_notes/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_power-budget.md`.
