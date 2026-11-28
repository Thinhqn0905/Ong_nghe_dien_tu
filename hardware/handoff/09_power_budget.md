# Ngân sách nguồn

**Phiên bản** V2 draft 2 · **Owner** C / kỹ sư · **Đầu vào** D17/D25/D26/D31–D36, SIM05 Rev.B · **Điểm mở** T01 và rail pin analog và ngưỡng riêng chưa chốt · **Ngày** 2026-11-29

- Digital V1: 3×AA → Q1 AO3401A → SW1 AA/OFF/USB; đường USB vào ngả USB của SW1. VIN sau SW1 → AP2112K-3.3 → 3V3_SYS (WROOM) và 3V3_MIC. J4 chỉ GND/TX/RX; U5 bảo vệ cổng USB và shield nối GND. Dòng mic trần ở 3,3 V là 2,2 mA typ / 2,5 mA max lúc chạy, theo INMP441 Rev.1.1 tr.4 Bảng 1; dòng breakout/cụm cần đo riêng. [Mạch](reference_circuits.md)
- AP2112 **CONDITIONAL**. Tại VIN 4,95 V, TA 45 °C, θJA 184 °C/W và mục tiêu Tj 125 °C, giới hạn tính ≤191 mA liên tục dùng VOUT 3,135 V và chừa 20% công suất nhiệt. Dropout max 200 mV @300 mA và 400 mV @600 mA theo bảng hãng; VIN 3,8 V có tải là mốc khảo sát. Ghi dòng trung bình, đỉnh/duty theo boot, thu và radio phase sau; hiện PENDING_HARDWARE. [Bảng theo VIN/TA](../schematic/reset_power_notes/C06_ap2112_thermal_limits.md)
- D35 RC EN 10 kΩ/1 µF, nút reset và brownout danh định 2,98 V. SIM02 RC FAIL ramp 50 ms. D32 160 kΩ/51 kΩ + 100 nF, chờ 30 ms theo D36. D31 dừng dưới 4,0 V, cảnh báo 4,0–4,1 V, bình thường trên 4,1 V khi khởi động. C07 giữ PENDING_HARDWARE vì boot có thể lặp khi pin rebound. [Ngân sách ADC](../schematic/reset_power_notes/C07_adc_error_budget.md) · [C07 Rev.B lịch sử](../schematic/reset_power_notes/C07_battery_reference.md)
- **Analog bench · D-V2-10/16 / CONDITIONAL.** Hai kênh nguồn lab giới hạn dòng, chung GND. Rail 3,30 V cấp WROOM, ICS-40730 và PCM1808 VDD. CH2 5,00 V / 30 mA cấp qua J6 → F1 Bourns MF-NSMF020X-2 (1206) → Q2 → PCM1808 VCC và MCP6022. CH2 giới hạn dòng chập. Kiểm CH2 ≥4,75 V dưới tải tại cọc nguồn và R F1 ≤3,5 Ω ở 25 °C / ≤5 Ω ở 60 °C. Cô lập AP2112 khi cấp trực tiếp 3V3. Kiểm rail tại chân IC, ripple, inrush và mass hồi trước thu. [Power tree](../../docs/v2/power/power_tree.md) · [Setup bench](../breadboard/README.md)

| Nhánh | 3V3 ca typ / DC stress | 3V3 đỉnh kịch bản TX 0/+20 dBm | 5V_ANA typ / DC stress / bước tải | Mức |
|---|---:|---:|---:|---|
| Digital | 104,2 / 104,5 mA | 191,5 / 348,5 mA | N/A | DESIGN_ASSUMPTION · dự trù |
| Analog | 108,275 / 113,6 mA | 200,6 / 357,6 mA | 10,85 / 14,2 / 20 mA | DESIGN_ASSUMPTION · dự trù |

Ca typ lấy WROOM 100 mA và tải chung 2 mA làm giả định. Tải mic/ADC/op-amp lấy từ DS-000139 tr.3, SLES177B §6.3/6.5, DS20001685F tr.3 (SOURCE_REPORTED theo điều kiện hãng). Đo Iavg/Ipeak của boot và thu thực tế ở cả hai rail, đặc biệt PCM1808 slave 16 kHz và inrush. Giới hạn nhiệt AP2112 ở trên áp dụng cho tải liên tục tại điều kiện đã ghi. [Các thành phần tải và điều kiện](../../docs/v2/power/power_tree.md#2-dòng-tải-và-biên-ap2112)

- **Analog pin · CONDITIONAL.** MT3608 + LC có damping là ứng viên thử; MODEL_SIM ở 2 kHz còn 18,786 mVpp sau LC+RC so với mục tiêu 1 mVpp (FAIL). Nguồn standalone 5 V còn BLOCKING_MANUFACTURING. So ripple, phổ PCM, tải nhẹ/step, startup, overshoot, backfeed và hiệu suất với nguồn lab.
- **Ngưỡng pin analog · CONDITIONAL.** MODEL_SIM: 4,00 V thiếu biên trong 22/24 ca. Mốc thử 4,05 V (bước tải 150 mA) và 4,25 V (góc TX +20 dBm), tại R chung ≤1 Ω, chờ trace D-V2-10 rồi chốt ngưỡng/hysteresis. Digital dùng D31. [Handoff nguồn](../../reports/handoff/v2_w2-power.md)
