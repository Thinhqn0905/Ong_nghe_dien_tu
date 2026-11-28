# Phần cứng V1

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`handoff/`](handoff/README.md) | Điểm vào cho kỹ sư phần cứng. Gồm [yêu cầu](handoff/requirements.md), [pin map](handoff/pinmap.md), [mạch tham khảo](handoff/reference_circuits.md), [BOM ứng viên](handoff/bom_candidates.csv), [test point](handoff/test_points_bringup.md) và [điểm cần duyệt](handoff/open_questions.md). |
| [`schematic/stethoscope_v1/`](schematic/stethoscope_v1/README.md) | Dự án KiCad 10, PDF tham chiếu, generator và kiểm ERC/netlist |
| [`schematic/reset_power_notes/`](schematic/reset_power_notes) | Tài liệu reset, giám sát pin, sai số ADC và giới hạn nhiệt AP2112 |

Mở [project KiCad](schematic/stethoscope_v1/stethoscope_v1.kicad_pro) bằng KiCad 10 hoặc đọc [PDF](schematic/stethoscope_v1/stethoscope_v1.pdf). Lệnh tái lập trong [README schematic](schematic/stethoscope_v1/README.md) cần Python 3.10, KiCad CLI và `pdftoppm`. Đầu vào là source KiCad, thư viện symbol và quy tắc đối chiếu. Đầu ra gồm ERC, netlist, PDF, ảnh trang và manifest. Gói phần cứng cũng có trên branch `hardware`.

Schematic hiện hành: ERC 0, netlist 25 net PASS (`TOOL_CHECK`). Reset = RC 10k/1 µF + brownout 2,98 V (D35, thay supervisor rời D30 đã FAIL mô phỏng). Đọc D25/D28/D31–D35 để đối chiếu tải/nhiệt, pin map, ngưỡng pin, cầu chia, bảo vệ đầu vào và reset. Mô phỏng reset/nguồn có phạm vi model riêng. T01–T03, C07 và review PCB còn mở. [Handoff schematic](../reports/handoff/wave3_sch-redraw.md) · [Handoff nguồn/reset](../reports/handoff/wave3_power-reset.md) · [Quyết định](../decisions/DECISIONS.md)

## V2 dual-path

- Main V2 giữ tên project KiCad `stethoscope_v1/` và thêm sheet `08_Cartridge_V2` cho đầu nối `J_CART`. [Project main](schematic/stethoscope_v1/stethoscope_v1.kicad_pro) · [Sheet cartridge](schematic/stethoscope_v1/08_Cartridge_V2.kicad_sch)
- Cartridge analog A1 dùng ICS-40730 qua AFE MCP6022 và ADC PCM1808. Nhánh số dùng INMP441 I²S. [Project analog_v2](schematic/analog_v2/analog_v2.kicad_pro)
- Hồ sơ ở trạng thái `HANDOFF_DRAFT`. Dùng fixture FT-2R để chuẩn bị bench hai rail và thử từng nhánh khi thay cartridge lúc đã tắt nguồn. [HANDOFF_V2.md](HANDOFF_V2.md) · [Breadboard](breadboard/README.md) · [Fixture FT-2R](breadboard/fixture_two_rail.md)
