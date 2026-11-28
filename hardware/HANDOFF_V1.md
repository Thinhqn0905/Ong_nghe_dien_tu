# Bàn giao phần cứng V1 — chỉ mục

Branch `hardware`. Mức bằng chứng tối đa hiện tại: CIRCUIT_SIM / DERIVED / BUILD_PASS / TOOL_CHECK. **Chưa có phép đo phần cứng nào** (T01–T07 NOT_RUN).

| Cần gì | Ở đâu |
|---|---|
| Schematic KiCad 10 (source, 8 trang A3) | `hardware/schematic/stethoscope_v1/` · PDF `stethoscope_v1.pdf` |
| Yêu cầu điện, pin map, mạch tham khảo, test point, câu hỏi mở | `hardware/handoff/` |
| BOM ứng viên + nguồn mua Việt Nam | `hardware/handoff/bom_candidates.csv`, `bom_sourcing_vn.csv`, `sourcing_vn.md` |
| Supervisor rời TL431 + LM393 (D30) | `hardware/handoff/reset_alt_selection.md`, `reset_alt_model_params.md` |
| Ghi chú nguồn/reset/ADC/nhiệt | `hardware/schematic/reset_power_notes/` |
| Netlist LTspice SIM01–05, Rev.B | `simulation/ltspice/` |
| Bằng chứng run (manifest, metrics, đồ thị; không có `.raw`) | `hardware/evidence/runs/` |
| Firmware thu I²S + đo pin (ESP-IDF v6.1.1) | `firmware/capture_i2s/` · binary trong `hardware/evidence/runs/*fw_*` |
| Adapter cơ khí + protocol phantom | `mechanical/` |
| Quyết định thiết kế | `decisions/DECISIONS.md` (D15–D32) |

## Quyết định chính đã chốt

- Nguồn: 3×AA alkaline / USB 5 V → selector → AP2112K-3.3 (**CONDITIONAL**, D25). Dòng liên tục đề xuất ≤ 191 mA tại VIN 4.95 V, TA 45 °C (θJA 184 °C/W, chừa 20 % công suất) — DERIVED, cần đo nhiệt trên PCB.
- Đo pin: cầu chia **160 kΩ / 51 kΩ 1 %** + 100 nF → GPIO1 ADC1_CH0 (D32, thay D23). V_ADC worst-case 1 % tại VIN 5.5 V ≈ 1.35 V, đạt yêu cầu Espressif ≤ 1.4 V trong 5 ms đầu khởi động. Ngưỡng D31: dừng < 4.0 V, cảnh báo 4.0–4.1 V. Firmware đã cập nhật (BUILD_PASS).
- Reset: supervisor rời TL431ACDR + LM393DR (D30), pull-up EN 10 kΩ, nút RESET, C6 1 nF DNP; phải chỉnh trimmer RV1 từng board. Đã bỏ R13 (tàn dư MAX809T).
- Pin map D28: I²S SCK/WS/SD = GPIO4/5/6, ADC GPIO1, USB GPIO19/20, UART0 43/44, UART1 TX GPIO17, BOOT GPIO0, INMP441 L/R → GND.
- Breakout INMP441 tham chiếu Hshop HS1271V (D27), header 6 chân; thứ tự chân PROVISIONAL.

## Vấn đề mở cần kỹ sư phần cứng xử lý

1. Supervisor rời: schematic đã có (trang 02_Reset_Supervisor); mô phỏng SIM02 Rev.D bằng model TI đang chạy — kết quả và giá trị R/C chốt sẽ push bổ sung vào branch này.
2. AP2112: quá độ tải, ổn định vòng, PSRR chưa kiểm (behavioral model); đo T01.
3. USB: ESD và chống backfeed USB ↔ pin còn PROVISIONAL.
4. Firmware: trạng thái STOP pin yếu mất khi MCU reset (C07 PENDING_HARDWARE); UVLO/latch phần cứng nếu cần ngắt hẳn.
5. Sai số đo pin cần tính lại theo tỉ số 51/211 (ghi chú C07 còn tính theo 120/47); dự kiến vẫn trong biên 0.2 V của D31.
