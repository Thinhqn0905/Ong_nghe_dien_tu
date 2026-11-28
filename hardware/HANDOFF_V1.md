# Bàn giao phần cứng V1 — chỉ mục

Branch `hardware`. Mức bằng chứng tối đa: CIRCUIT_SIM / DERIVED / BUILD_PASS / TOOL_CHECK. **Chưa có phép đo phần cứng nào** (T01–T07 NOT_RUN).

| Cần gì | Ở đâu |
|---|---|
| Schematic KiCad 10 (source, 8 trang A3, ERC 0, netlist 25 net PASS) | `hardware/schematic/stethoscope_v1/` · PDF `stethoscope_v1.pdf` |
| Yêu cầu điện, pin map, mạch tham khảo, test point, câu hỏi mở | `hardware/handoff/` |
| BOM ứng viên + nguồn mua Việt Nam | `hardware/handoff/bom_candidates.csv`, `bom_sourcing_vn.csv`, `sourcing_vn.md` |
| Ghi chú nguồn/ADC/nhiệt | `hardware/schematic/reset_power_notes/` (file supervisor gắn HISTORY) |
| Netlist LTspice SIM01–05, Rev.B, Rev.D | `simulation/ltspice/` |
| Bằng chứng run (manifest, metrics, đồ thị; không có `.raw`) | `hardware/evidence/runs/` |
| Firmware thu I²S + đo pin + brownout (ESP-IDF v6.1.1) | `firmware/capture_i2s/` |
| Adapter cơ khí FreeCAD (PROVISIONAL, barb Ø5 mm) + protocol phantom | `mechanical/` |
| Checklist review cho kỹ sư | `hardware/REVIEW_CHECKLIST.md` |
| Quyết định thiết kế | `decisions/DECISIONS.md` (D15–D36) |

## Thiết kế hiện hành

- **Nguồn:** 3×AA alkaline (JST-XH 2P) → **Q1 AO3401A chống lắp ngược** (cổng qua R25 10 kΩ) → SW1 MTS-103 ON-OFF-ON (AA/OFF/USB, break-before-make chặn backfeed) → AP2112K-3.3 (**CONDITIONAL**, D25). Dòng liên tục đề xuất ≤ 191 mA tại VIN 4,95 V, TA 45 °C (θJA 184 °C/W, DERIVED).
- **Reset (D35):** RC trên EN R14 10 kΩ / C6 1 µF theo Espressif + nút RESET + brownout nội ESP32-S3 **2,98 V** (firmware, BUILD_PASS). Supervisor rời TL431 + LM393 đã bỏ vì FAIL mô phỏng (Rev.D).
- **Đo pin (D32):** 160 kΩ / 51 kΩ 1 % + 100 nF → GPIO1 ADC1_CH0. V_ADC worst-case tại VIN 5,5 V ≈ 1,35 V (đạt giới hạn khởi động Espressif ≤ 1,4 V). Ngưỡng D31: dừng < 4,0 V, cảnh báo 4,0–4,1 V.
- **USB (D33/D34):** USB-C GCT USB4105, CC 5,1 kΩ, **U5 USBLC6-2SC6 ESD** D+/D−/VBUS sát J3, shield nối GND. UART0 header J4 chỉ GND/TX/RX (không có 3V3, tránh cấp ngược từ USB-TTL).
- **Pin map (D28):** I²S SCK/WS/SD = GPIO4/5/6, ADC GPIO1, USB GPIO19/20, UART0 43/44, UART1 TX GPIO17, BOOT GPIO0, INMP441 L/R → GND.
- **Footprint:** cả 62 linh kiện đã gán (R/C 0603, tụ ≥ 4,7 µF 0805, header 2,54 mm, nút 6×6, TP pad 1,5 mm) — PROVISIONAL cho layout.

## Vấn đề mở cho kỹ sư phần cứng

1. **Nguồn tăng chậm:** SIM02 RC-only FAIL ở ramp 50 ms; brownout chỉ bảo vệ khi chip đã chạy. Đo ramp VIN/3V3/EN ở T01.
2. **Breakout INMP441 HS1271V:** thứ tự chân J2 và kích thước chờ mẫu thật (review D03).
3. **USBLC6-2SC6:** STMicroelectronics DS4260 Rev. 7 (12/2021), tr. 1, sơ đồ chức năng nhìn từ trên, khớp symbol KiCad U5 ở cả sáu chân (1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS). Bản `references/datasheets/USBLC6-2_ST.pdf` ở repo chính có chữ ký `%PDF`, kiểm ngày 29/11/2026 (ICT), SHA256 `bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068`. Kiểm marking và chân 1 trên mẫu lúc nhập, `PENDING_HARDWARE`. [Datasheet ST](https://www.st.com/content/st_com/en/technical-documents/DS4260.html)
4. **AP2112:** quá độ tải, ổn định vòng, PSRR chưa kiểm (behavioral model, không có model hãng); đo nhiệt và dòng đỉnh trên PCB.
5. **Sai số đo pin (D36):** overread tĩnh 110 mV, bound bảo thủ 117 mV tại 4,0 V khi chờ 30 ms — trong biên 200 mV. Nhiệt, TCR, sag tải chưa định lượng; hiệu chuẩn 2 điểm và đo ở T01.
6. **Pin yếu:** trạng thái STOP mất khi MCU reset (C07 PENDING_HARDWARE); UVLO/latch nếu cần ngắt hẳn.
