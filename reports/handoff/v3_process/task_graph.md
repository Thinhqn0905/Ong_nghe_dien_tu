# Task graph Mechanical V3

Mỗi gói một worktree `E:/PROJECTS/ong_nghe_wt/<gói>`, branch `m3w/<gói>` từ `mech/v3-modular-dual`. Coordinator merge, cấp số quyết định D-V3M-xx. Không dùng profile default.

| Wave | Gói | Profile | Đầu ra | Phụ thuộc |
|---|---|---|---|---|
| M-W0 | — | Claude | [Audit](audit_baseline.md), task graph, [D-V3M-01…03](design_decisions.md), regression CAD V2 | — |
| M-W1 | `m1-source` | A | Nguồn/license, sourcing vật tư cơ khí VN, phiếu G0 M0-01…10 + CSV + hướng dẫn ảnh, kiểm lead robotbit | M-W0 |
| M-W1 | `m1-concept` | E | concept_tradeoff B1/B2, interface_control, parameters.csv, builder V3 dựng part nominal | M-W0 |
| M-W1 | `m1-dual-icd` | C | Dual ICD provisional, GPIO/resource, connector J_DIG/J_ANA MPN, budget nguồn dual, delta main cho kỹ sư | M-W0 |
| M-W1 | `m1-dual-fw` | D | Khả thi clock/I²S hai RX, chế độ DIGITAL_ONLY/ANALOG_ONLY/DUAL_CAPTURE, transport, build thử | M-W0 |
| M-W2 | `m2-cad` | E | 3 assembly loại trừ nhau, verify + negative controls, export, hình, air-domain L/A/V | m1-concept |
| M-W2 | `m2-acoustic` | B | Mô hình lumped/1D A/B từ L/A/V CAD, sweep, sensitivity | m1-concept (tham số), m2-cad (L/A/V cuối) |
| M-W3 | `m3-print` | A | Review hình học/export/in, coupon, RFQ xưởng, mechanical_bom (đúng 2 mic) | m2-cad |
| M-W3 | `m3-xreview` | C ↔ D | Review chéo ICD ↔ firmware, đồng bộ GPIO DIN2, regression | m1-dual-icd, m1-dual-fw |
| M-W3 | `m3-numcheck` | B hoặc D | Kiểm độc lập số liệu CAD/âm học (thay vai default) | m2-cad, m2-acoustic |
| M-W4 | — | Claude | Tích hợp, gói preview, báo cáo, blocker | M-W3 |
| M-W5/6 | — | Owner + kỹ sư/xưởng | G0, coupon, in, phantom | vật tư thật |

Vấn đề khó cần owner quyết: coordinator hỏi trực tiếp owner (29/11), worker ghi câu hỏi trong handoff và tiếp tục với phương án PROVISIONAL.
