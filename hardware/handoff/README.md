# Bàn giao phần cứng V2

**Phiên bản** V2 draft 4 · **Owner** Codex-E / coordinator · **Đầu vào** master §13/16, D15–D36, review main/A1 tại `467696a` · **Điểm mở** tiếp nhận, fixture, procurement và G0–G4 · **Ngày** 2026-11-29

**HANDOFF_DRAFT.** Baseline = commit merge cuối trên `v2/dual-path` tại thời điểm release, xem `git log`. D-V2-12 áp dụng cho main/strap và D-V2-15 cho fixture 1:1. Main hiện hành áp dụng D-V2-16 cho F1, xem [mạch tham chiếu](reference_circuits.md) và [BOM](07_bom.csv). Baseline V1 là `42378ba969256e5a70ddf48c8a8b28420fd80c0c`. V2 dùng INMP441 digital và ICS-40730 analog qua ESP32-S3-WROOM-1-N8R8, chọn một cartridge mỗi lần khi tắt nguồn. [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Quyết định](../../decisions/DECISIONS.md) · [Master V2](../../docs/design/MASTER_PROMPT_V2.md)

Đọc mục 15 và 14 trước để biết điều kiện tiếp nhận. Sau đó đọc 01–04 để nắm yêu cầu, cấu hình và revision schematic, 05–10 để đối chiếu mô hình, BOM, pin/rail và các ràng buộc điện, rồi 11–13 để chuẩn bị fixture và phép đo. Dùng mục 08 cùng mục 13 trước khi đấu dây hoặc cấp nguồn.

| Mục §13 | Tệp nguồn và đối chiếu | Phụ trách |
|---|---|---|
| README.md | Trang này và [chỉ mục V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) | E / coordinator |
| 01_requirements.md | [requirements.md](requirements.md) | E / owner |
| 02_architecture.md | [02_architecture.md](02_architecture.md) | E / C / D |
| 03_component_selection.md | [Lựa chọn và sourcing](sourcing_vn.md) | A / C |
| 04_reference_schematic/ | Đọc [mạch tham chiếu](reference_circuits.md), [KiCad main V2 và cách tái tạo V1](../schematic/main/README.md), [KiCad cartridge A1](../schematic/cartridge_a1/) và [review độc lập trước release](../../reports/review/v2_prerelease_by_D.md). | Codex-C (source) / Codex-D (review) |
| 05_calculations.md | [05_calculations.md](05_calculations.md) | C / kỹ sư |
| 06_simulation_summary.md | [06_simulation_summary.md](06_simulation_summary.md) | C / reviewer |
| 07_bom.csv | [BOM hai nhánh](07_bom.csv), [bảng lắp main và cách lọc](08_pin_map_icd.md#lắp-main-theo-nhánh), [nguồn giá V1](bom_v1_summary.csv), [giỏ G0](../../docs/design/sourcing/g0_shopping_list.md) | A / E |
| 08_pin_map_icd.md | [ICD và pin map](08_pin_map_icd.md), [test point](test_points_bringup.md) | C / D / E |
| 09_power_budget.md | [09_power_budget.md](09_power_budget.md) | C / kỹ sư |
| 10_pcb_constraints.md | [10_pcb_constraints.md](10_pcb_constraints.md), [checklist kỹ sư](../REVIEW_CHECKLIST.md) | C / kỹ sư |
| 11_mechanical_interface/ | [Đầu nối và khe dây](11_connector_mechanical.md), [handoff CAD V2](../../reports/handoff/v2_w1-mech.md), [G0](../../mechanical/measurement_checklist.md), [lắp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md), [chế thử](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/print_specification.md) | E / owner |
| 12_firmware_handoff.md | [12_firmware_handoff.md](12_firmware_handoff.md) | D / coordinator |
| 13_bench_phantom_test.md | [13_bench_phantom_test.md](13_bench_phantom_test.md), [test_points_bringup.md](test_points_bringup.md), [bench V2](../breadboard/README.md) | Owner / E |
| 14_OPEN_ISSUES.md | [14_OPEN_ISSUES.md](14_OPEN_ISSUES.md), [dẫn đường tên V1](open_questions.md), [vấn đề V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) | Owner theo từng mục |
| 15_release_checklist.md | [15_release_checklist.md](15_release_checklist.md), [checklist review](../REVIEW_CHECKLIST.md) | Codex-E (đối chiếu) / coordinator (chốt release) / kỹ sư (tiếp nhận) |

Codex-D đã review main/A1 tại `467696a`. ERC 0/0 ở cả hai board, main có 31 net và A1 có 21 net. A1 **CONDITIONAL**. Mic/carrier ở **PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH**. Codex-A phụ trách nguồn, Codex-B phụ trách DSP và A/B, Codex-E phụ trách CAD/ICD/fixture cùng C/D, owner phụ trách mua và đo, kỹ sư phụ trách PCB, DFM và nghiệm thu. [Review](../../reports/review/v2_prerelease_by_D.md) · [Điểm mở](14_OPEN_ISSUES.md) · [Checklist release](15_release_checklist.md)

## HISTORY

Giữ hồ sơ đối chứng reset tại [lựa chọn](reset_alt_selection.md), [model mạch rời](reset_alt_model_params.md) và [model push-pull](max809t_model_params.md). D35 và các rủi ro được ghi tại mục 06 và 09.
