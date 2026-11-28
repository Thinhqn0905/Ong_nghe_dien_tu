# Phần cứng V1

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`handoff/`](handoff/README.md) | Điểm vào cho kỹ sư phần cứng. Gồm [yêu cầu](handoff/requirements.md), [pin map](handoff/pinmap.md), [mạch tham khảo](handoff/reference_circuits.md), [BOM ứng viên](handoff/bom_candidates.csv), [test point](handoff/test_points_bringup.md) và [điểm cần duyệt](handoff/open_questions.md). |
| [`schematic/stethoscope_v1/`](schematic/stethoscope_v1/README.md) | Dự án KiCad 10, PDF tham chiếu, generator và kiểm ERC/netlist |
| [`schematic/reset_power_notes/`](schematic/reset_power_notes) | Tài liệu reset, giám sát pin, sai số ADC và giới hạn nhiệt AP2112 |

Mở [project KiCad](schematic/stethoscope_v1/stethoscope_v1.kicad_pro) bằng KiCad 10 hoặc đọc [PDF](schematic/stethoscope_v1/stethoscope_v1.pdf). Lệnh tái lập trong [README schematic](schematic/stethoscope_v1/README.md) cần Python 3.10, KiCad CLI và `pdftoppm`. Đầu vào là source KiCad, thư viện symbol và quy tắc đối chiếu. Đầu ra gồm ERC, netlist, PDF, ảnh trang và manifest. Gói phần cứng cũng có trên branch `hardware/v1-handoff`.

ERC/netlist của mốc `sch-redraw` đạt `TOOL_CHECK`, với vị trí supervisor TBD/DNP trong bản đó. D30 chọn TL431 + LM393. Đọc D23/D25/D28/D30/D31 để đối chiếu divider, tải/nhiệt, pin map, reset và ngưỡng pin với revision đang dùng. Mô phỏng reset/nguồn có phạm vi model riêng. T01–T03, C07 và review PCB còn mở. [Handoff schematic](../reports/handoff/wave3_sch-redraw.md) · [Handoff nguồn/reset](../reports/handoff/wave3_power-reset.md) · [Quyết định](../decisions/DECISIONS.md)
