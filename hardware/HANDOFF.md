# Bàn giao phần cứng

**HANDOFF_DRAFT · CONDITIONAL_ELECTRICAL · PENDING_HARDWARE.**

> Cập nhật 2026-12-17: board hiện hành là [PCB v1](pcb_v1/review/SUMMARY.md) (mic số ICS-43434 trên U3, cartridge qua CN3, 5 V lab qua CN2, R1 cartridge = 10k). Các bước dưới đây mô tả thiết kế trước PCB v1 (INMP441 qua J2, J6/J7) và giữ làm lịch sử.

Một main hỗ trợ A-D, A-A và B với đúng hai mic dùng chung bộ A/B. Ghi SHA tích hợp đủ 40 ký tự khi kỹ sư tiếp nhận hồ sơ. [Quyết định D-V3M-01…12](../decisions/DECISIONS.md)

1. Đọc [yêu cầu](handoff/requirements.md), [kiến trúc](handoff/02_architecture.md) và [ICD](handoff/08_pin_map_icd.md). J2/J_DIG XH6P nhận INMP441 vào GPIO6. J7/J_ANA XH8P nối 1:1 với A1.J1, nhận DOUT ở J7.6 qua MAIN.R28 đến GPIO21/pad 23 và TP10. BCLK/WS dùng chung GPIO4/5. MCLK từ GPIO8 tới PCM1808.
2. Mở [main KiCad](schematic/main/main.kicad_pro) và [PDF 9 trang](schematic/main/main.pdf), rồi [cartridge A1 KiCad](schematic/cartridge_a1/cartridge_a1.kicad_pro) và [PDF 4 trang](schematic/cartridge_a1/cartridge_a1.pdf). Đối chiếu [BOM](handoff/07_bom.csv), [mạch tham chiếu](handoff/reference_circuits.md) và [ràng buộc PCB](handoff/10_pcb_constraints.md).
3. Đọc [ngân sách nguồn](handoff/09_power_budget.md), [wiring](breadboard/wiring.md) và [FT-2R](breadboard/fixture_two_rail.md) trước khi chuẩn bị bench. CH2 cấp 5,00 V qua J6, giới hạn 30 mA. F1 MF-NSMF020X-2 và Q2 cho đáy 4,628 V ở góc nóng/xung 1 ms trong mô hình. Cắm ngược J6 khi tụ còn điện vẫn FAIL. Tắt nguồn, đợi xả và đo MAIN.TP9 < 0,5 V trước khi thao tác J6. Cách ly VOUT AP2112 nếu cấp thẳng 3,30 V vào TP2. [Run nguồn](../reports/handoff/v2_w2-pwr-5v-sim.md) · [Điểm mở](handoff/14_OPEN_ISSUES.md)
4. A-B01 kiểm ADC, A-B02 kiểm AFE, A-B03 chờ mẫu mic/carrier. Fixture DevKit thu từng nhánh qua UART với GPIO6. Main dùng preset `dual` với DIN riêng và USB CDC-ACM (I2S5). Đo rail và clock trước khi thu. [Firmware](handoff/12_firmware_handoff.md) · [Phiếu đo](breadboard/phieu_do.md)
5. Với B2, kiểm hai bó dây và strain relief, độ kín từng port và G0 trên mẫu thật. [Đầu nối và cơ khí](handoff/11_connector_mechanical.md) · [Hồ sơ adapter](../mechanical/adapter/README.md) · [Phiếu G0](../mechanical/adapter/measurement_guide.md)

Theo dõi [gate phát hành](handoff/15_release_checklist.md) và [phiếu tiếp nhận](handoff/16_engineer_acceptance.md). Kỹ sư phụ trách layout, DFM và nghiệm thu trên mẫu; kết quả thu thật, nguồn standalone analog, coupon và G0 còn chờ. [Chỉ mục](handoff/README.md)
