# Bàn giao phần cứng V2

**HANDOFF_DRAFT · 29/11/2026.** Baseline = commit merge cuối trên `v2/dual-path` tại thời điểm release, xem `git log`. INMP441 (I²S) và ICS-40730 (A1 analog) dùng chung main ESP32-S3 và đầu nghe FT-801. Thay một cartridge mỗi lần khi đã tắt mọi nguồn. Kỹ sư phụ trách layout, DFM và nghiệm thu PCB. [Changelog V1 → V2](../docs/v2/CHANGELOG_V2.md) · [Hồ sơ đầy đủ](handoff/README.md)

## Đọc theo thứ tự

1. [Yêu cầu](handoff/requirements.md) và [kiến trúc](handoff/02_architecture.md). Xem [ICD](handoff/08_pin_map_icd.md) trước khi làm harness. Main J7 có Value J_CART, nối 1:1 với J1 của A1. BCLK/WS/DIN/MCLK dùng GPIO4/5/6/8, 5 V chỉ ở chân 8. Dùng J2 khi J7 rời.
2. Schematic KiCad 10. Main V2 giữ tên project cũ [stethoscope_v1.kicad_pro](schematic/stethoscope_v1/stethoscope_v1.kicad_pro) · [PDF main, 9 trang](schematic/stethoscope_v1/stethoscope_v1.pdf). Cartridge A1 [analog_v2.kicad_pro](schematic/analog_v2/analog_v2.kicad_pro) · [PDF A1, 4 trang](schematic/analog_v2/analog_v2.pdf). Xem [BOM V2](handoff/07_bom.csv) · [Mạch và netlist](handoff/reference_circuits.md) · [Ràng buộc PCB](handoff/10_pcb_constraints.md).
3. [Ngân sách nguồn](handoff/09_power_budget.md) và [D-V2-16/24/25](../decisions/DECISIONS.md). F1 Bourns MF-NSMF020X-2 (1206, hold 200 mA tại 23 °C) cho đáy 4,628 V tại PCM1808 trong mô hình LTspice góc nóng/xung 1 ms. Đo R F1 và VCC dưới tải trước A-B01. **D-V2-25. Cắm ngược J6 khi tụ 5V_ANA còn điện có thể làm Q2 dẫn ngược.** Dùng giắc XH có khóa, nhãn và màu dây riêng, nguồn lab giới hạn 30 mA. Tắt nguồn, chờ xả và đo MAIN.TP9 < 0,5 V so với GND trước khi rút hoặc cắm J6. [Kiểm độc lập F1](../docs/v2/xcheck/f1_verify.md) · [Quy trình FT-2R](breadboard/fixture_two_rail.md#bật-thu-và-tắt)
4. [FT-2R r2](breadboard/fixture_two_rail.md) và [wiring](breadboard/wiring.md) trước [bench/phantom](handoff/13_bench_phantom_test.md). Cách ly AP2112 VOUT trước khi cấp 3,30 V vào TP2. Cấp 5,00 V qua J6, giới hạn 30 mA. Theo D-V2-15, kiểm continuity/cách ly khi tắt nguồn, đo từng hốc với cartridge rời trước A-B01. Thử ADC (A-B01) rồi AFE (A-B02). A-B03 chờ mic/carrier. Đo điện trước khi thu. Cấu hình cấp thẳng TP2 dùng preset `bench_ft2r` theo D-V2-17, với lệnh build và dấu vết I2S4 ở mục firmware FT-2R. Thu thật `PENDING_HARDWARE`. [Firmware FT-2R](breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r) · [Bàn giao firmware](handoff/12_firmware_handoff.md) · [Phiếu đo](breadboard/phieu_do.md)
5. [Checklist phát hành](handoff/15_release_checklist.md), sau đó điền [Phiếu 16 xác nhận tiếp nhận](handoff/16_engineer_acceptance.md) trên SHA tích hợp cuối.

## Gate bàn giao

| Trạng thái | Tiêu chí §16 theo [checklist phát hành](handoff/15_release_checklist.md) |
|---|---|
| `DONE` | 01 đúng hai mic, 02 regression V1, 05 build/host-test, 06 DSP A/B mô hình, 07 CAD/G0 checklist, 11 phạm vi |
| `CONDITIONAL` | 03 sourcing/EOL, 04 A1 và mô phỏng, 08 gói bench/phantom |
| `PENDING_HARDWARE` | 09 kết quả đo T01–T07 và G0–G4 |
| `BLOCKED` | 10 chờ kỹ sư điền [Phiếu 16](handoff/16_engineer_acceptance.md) với họ tên, ngày, SHA tích hợp cuối và phạm vi tiếp nhận. PR01–PR07 đã được xử lý trong tài liệu và BOM. [Review độc lập](../reports/review/v2_prerelease_by_D.md) |

## Việc mở trước khi chốt thiết kế

- **PENDING_PROCUREMENT.** ICS-40730 và carrier bottom-port chờ nguồn, lô và phương án lắp. A-B03 chờ các mẫu này. F1 mới chờ xác nhận nguồn và lô. [Tờ trình mua](../docs/v2/sourcing/procurement_decision.md) · [F1](../docs/v2/power/f1_selection.md)
- **PENDING_HARDWARE.** Đo F1 nóng, rail/inrush/backfeed, nhiệt và ramp AP2112, VBAT/reset, clock/raw, gain/noise/settling A1, fit/kín/đồng tâm và phantom A/B. [Điểm mở](handoff/14_OPEN_ISSUES.md) · [Phiếu G0](../mechanical/measurement_checklist.md)
- **Kỹ sư cần chốt.** Giải pháp 5 V standalone (`BLOCKING_MANUFACTURING`), ngưỡng pin analog và nhu cầu UVLO/latch sau đo. Duyệt bố trí hồi dòng, port/keep-out, đầu nối và dung sai gá theo mẫu, rồi xác nhận phạm vi review trên SHA bàn giao. [Nguồn](handoff/09_power_budget.md) · [Cơ khí](handoff/11_connector_mechanical.md) · [Điều kiện tiếp nhận](handoff/15_release_checklist.md)

**Bằng chứng nhẹ V2 (chỉ trên nhánh `hardware`):** [hardware/evidence/v2/INDEX.md](evidence/v2/INDEX.md) — manifest, metrics và hình của các run mô phỏng/kiểm tra; run đầy đủ nằm ở máy của nhóm. Cắm ngược J6: xem thêm D-V2-26 (ứng viên LM66100, chờ kỹ sư).
