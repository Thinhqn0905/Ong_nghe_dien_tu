# Hồ sơ bàn giao phần cứng

**HANDOFF_DRAFT.** Thiết kế V3 gồm main ESP32-S3 cố định, INMP441 và cartridge ICS-40730/A1. B2 là manifold của cấu hình B. Hồ sơ main/ICD ở mức CONDITIONAL_ELECTRICAL. Kỹ sư ghi nhận phạm vi và SHA tích hợp trên phiếu 16. [Thứ tự bàn giao](../HANDOFF.md) · [Quyết định](../../decisions/DECISIONS.md)

| Mục | Tài liệu | Phụ trách |
|---|---|---|
| 01–02 | [Yêu cầu](requirements.md), [kiến trúc A-D/A-A/B](02_architecture.md) | Owner / C / D / E |
| 03–04 | [Mạch tham chiếu](reference_circuits.md), [main](../schematic/main/README.md), [A1](../schematic/cartridge_a1/README.md) | C / kỹ sư |
| 05–07 | [Tính toán](05_calculations.md), [mô phỏng và run](06_simulation_summary.md), [BOM](07_bom.csv) | C / A |
| 08–10 | [ICD, port và điểm đo](08_pin_map_icd.md), [nguồn](09_power_budget.md), [ngân sách nguồn dual](../../docs/design/electrical/power_dual.md), [ràng buộc PCB](10_pcb_constraints.md) | C / D / kỹ sư |
| 11 | [Đầu nối và hai bó dây](11_connector_mechanical.md), [giao diện adapter](../../mechanical/adapter/interface_control.md), [G0](../../mechanical/adapter/measurement_guide.md) | E / owner |
| 12 | [Firmware và raw USB](12_firmware_handoff.md) | D |
| 13 | [Bench từng khối](../breadboard/README.md), [phiếu đo](../breadboard/phieu_do.md), [giao thức phantom](../../mechanical/acoustic_test_protocol.md) | Owner / E / D |
| 14–16 | [Điểm mở](14_OPEN_ISSUES.md), [gate phát hành](15_release_checklist.md), [phiếu tiếp nhận](16_engineer_acceptance.md) | Coordinator / kỹ sư |

G0, nguồn và tín hiệu trên mẫu, USB raw trên board và phép đo phantom còn PENDING_HARDWARE. Mic/carrier, đầu nối và linh kiện chưa có nguồn duyệt theo dõi trong BOM và mục 14.
