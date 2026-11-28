# Bàn giao phần cứng V2

**Phiên bản** V2 draft 2 · **Owner** Codex-E / w5-handoff-fill · **Đầu vào** master §13/16, D15–D36, D-V2-08/09/10 · **Điểm mở** schematic analog, procurement, review và G0–G4 · **Ngày** 2026-11-29

**HANDOFF_DRAFT.** Baseline V1 `42378ba969256e5a70ddf48c8a8b28420fd80c0c`, đặc tả V2 `4d4ab228670fd5f9d9f0939013f9f76e0811011b`, đầu vào V2 `2992aae69c6fc94c1531a0a14c49ae4c42b02446`. Khung gồm INMP441 digital và ICS-40730 analog, từng nhánh qua ESP32-S3-WROOM-1-N8R8. [Bàn giao V1](../HANDOFF_V1.md) · [Quyết định](../../decisions/DECISIONS.md) · [Master V2](../../docs/v2/MASTER_PROMPT_V2.md)

Đọc theo thứ tự 01–04 để nắm scope và sơ đồ, 05–10 để thiết kế/review điện, 11–13 để chuẩn bị fixture và đo, 14–15 để biết điều kiện phát hành. Bảng có 15 mục đánh số và README.

| Mục §13 | Tệp nguồn và đối chiếu | Phụ trách |
|---|---|---|
| README.md | Trang này và [chỉ mục V1](../HANDOFF_V1.md) | E / coordinator |
| 01_requirements.md | [requirements.md](requirements.md) | E / owner |
| 02_architecture.md | [02_architecture.md](02_architecture.md) | E / C / D |
| 03_component_selection.md | [Lựa chọn và sourcing](sourcing_vn.md) | A / C |
| 04_reference_schematic/ | [reference_circuits.md](reference_circuits.md), [source KiCad digital](../schematic/stethoscope_v1/README.md), [review độc lập V1](../../reports/handoff/wave3_sch-review.md) | C / kỹ sư |
| 05_calculations.md | [05_calculations.md](05_calculations.md) | C / kỹ sư |
| 06_simulation_summary.md | [06_simulation_summary.md](06_simulation_summary.md) | C / reviewer |
| 07_bom.csv | [BOM hai nhánh](07_bom.csv), [nguồn giá V1](bom_v1_summary.csv), [giỏ G0](../../docs/v2/sourcing/g0_shopping_list.md) | A / E |
| 08_pin_map_icd.md | [ICD và pin map](08_pin_map_icd.md), [test point](test_points_bringup.md) | C / D / E |
| 09_power_budget.md | [09_power_budget.md](09_power_budget.md) | C / kỹ sư |
| 10_pcb_constraints.md | [10_pcb_constraints.md](10_pcb_constraints.md), [checklist kỹ sư](../REVIEW_CHECKLIST.md) | C / kỹ sư |
| 11_mechanical_interface/ | [Đầu nối và khe dây](11_connector_mechanical.md), [handoff CAD V2](../../reports/handoff/v2_w1-mech.md), [G0](../../mechanical/measurement_checklist.md), [lắp](../../mechanical/assembly_guide.md), [chế thử](../../mechanical/print_specification.md) | E / owner |
| 12_firmware_handoff.md | [12_firmware_handoff.md](12_firmware_handoff.md) | D / coordinator |
| 13_bench_phantom_test.md | [13_bench_phantom_test.md](13_bench_phantom_test.md), [test_points_bringup.md](test_points_bringup.md), [bench V2](../breadboard/README.md) | Owner / E |
| 14_OPEN_ISSUES.md | [14_OPEN_ISSUES.md](14_OPEN_ISSUES.md), [dẫn đường tên V1](open_questions.md), [vấn đề V1](../HANDOFF_V1.md) | Owner theo từng mục |
| 15_release_checklist.md | [15_release_checklist.md](15_release_checklist.md), [checklist review](../REVIEW_CHECKLIST.md) | Coordinator / kỹ sư |

Analog A1 **CONDITIONAL** theo D-V2-08/09/10. Schematic cartridge A1 đã merge với ERC 0 và 17 net đối chiếu. Schematic main V2 đang làm (F04). Mic và carrier ở **PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH**. Nguồn pin analog, xác nhận capture trên mẫu và G0–G4 còn mở. [Schematic A1](../schematic/analog_v2/) · [Điểm mở và người phụ trách](14_OPEN_ISSUES.md)

## HISTORY

Giữ hồ sơ đối chứng reset tại [lựa chọn](reset_alt_selection.md), [model mạch rời](reset_alt_model_params.md) và [model push-pull](max809t_model_params.md). D35 và các rủi ro được ghi tại mục 06 và 09.
