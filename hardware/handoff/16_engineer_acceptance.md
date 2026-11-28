# Phiếu xác nhận tiếp nhận bàn giao phần cứng V2

**Phiên bản** 1.0 · **Owner** Kỹ sư tiếp nhận / Coordinator · **Đầu vào** [Handoff V2](../HANDOFF_V2.md) · **Điểm mở** [Mục 14](14_OPEN_ISSUES.md) · **Ngày** `2026-11-29`

## Người tiếp nhận

- Họ và tên: ........................................................
- Vai trò: ..........................................................
- Ngày xác nhận (YYYY-MM-DD): .......................................
- SHA commit tích hợp được review (đủ 40 ký tự, trên `v2/dual-path`): ........................................................
- Phạm vi tiếp nhận (main, nhánh INMP441, nhánh ICS-40730/A1, fixture và các điều kiện kèm theo): ........................................................

## Tài liệu đã đọc trên SHA tiếp nhận

Đánh dấu từng dòng đã đọc theo [thứ tự bàn giao](../HANDOFF_V2.md).

1. [ ] [Yêu cầu](requirements.md), [kiến trúc](02_architecture.md) và [ICD](08_pin_map_icd.md).
2. [ ] Main V2 [project KiCad](../schematic/stethoscope_v1/stethoscope_v1.kicad_pro), [PDF](../schematic/stethoscope_v1/stethoscope_v1.pdf) và A1 [project KiCad](../schematic/analog_v2/analog_v2.kicad_pro), [PDF](../schematic/analog_v2/analog_v2.pdf).
   - [ ] [BOM V2](07_bom.csv), [mạch và netlist](reference_circuits.md), [ràng buộc PCB](10_pcb_constraints.md).
3. [ ] [Ngân sách nguồn](09_power_budget.md), [D-V2-16](../../decisions/DECISIONS.md) và [cơ sở chọn F1](../../docs/v2/power/f1_selection.md).
4. [ ] [FT-2R r2](../breadboard/fixture_two_rail.md) và [wiring](../breadboard/wiring.md), sau đó [bench/phantom](13_bench_phantom_test.md).
   - [ ] [Preset thu FT-2R](../breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r), [bàn giao firmware](12_firmware_handoff.md) và [phiếu đo](../breadboard/phieu_do.md).

## Checklist review kỹ thuật

Đánh dấu một lựa chọn trên mỗi dòng. Ghi điều kiện chấp nhận, điểm cần sửa hoặc câu hỏi cùng tham chiếu trang/net/test nếu có.

| Điểm review | Chấp nhận | Cần sửa | Câu hỏi | Ghi chú |
|---|:---:|:---:|:---:|---|
| **5V_ANA**. MAIN.J6 → F1 Bourns MF-NSMF020X-2 → Q2 AO3401A chống ngược cực. FT-2R cấp 5,00 V, giới hạn 30 mA. Đo R F1 và VCC PCM1808 dưới tải trước A-B01. [Nguồn](09_power_budget.md) | ☐ | ☐ | ☐ | ............ |
| **Harness MAIN.J7 ↔ A1.J1**. Nối 1:1 đủ tám chân, 5 V chỉ ở chân 8. Kiểm thông mạch, cách ly và điện áp từng hốc trước khi gắn cartridge. Dùng một nhánh mỗi lần và tắt mọi nguồn trước khi thay cartridge. [ICD](08_pin_map_icd.md) | ☐ | ☐ | ☐ | ............ |
| **Strap PCM1808**. MD0/MD1/FMT qua R7/R8/R9, mỗi điện trở 10 kΩ xuống DGND. Strap 000 chọn slave, định dạng Philips I²S. [ICD](08_pin_map_icd.md) | ☐ | ☐ | ☐ | ............ |
| **MCLK**. GPIO8 qua MAIN.R27 0 Ω mặc định đến A1.U3 SCKI. R27 sát nguồn phát, 256 × Fs = 4,096 MHz ở 16 kHz. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **AGND/DGND**. Chân 2/5 PCM1808 nối trực tiếp trở kháng thấp dưới IC. Giữ hồi clock liên tục và tránh đường mic/bias. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **Keep-out anten**. Đối chiếu module WROOM, mép board và vỏ. Giữ vùng anten trống đồng, đường mạch, via và linh kiện theo hướng dẫn hãng. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **Footprint chưa chốt**. Đối chiếu footprint tham chiếu với package và mẫu thật, gồm pin 1, lỗ âm, gioăng, land pattern, stencil và bao đầu nối. [Ràng buộc PCB](10_pcb_constraints.md) · [Cơ khí](11_connector_mechanical.md) | ☐ | ☐ | ☐ | ............ |
| **Tụ A1 và mã thay thế**. So mã với BOM. Với C2/C7, kiểm tụ không phân cực và Ceff ≥ 1,1 µF tại bias làm việc. Với C10/C12/C14, kiểm dung lượng, định mức, cực tính và footprint. Ghi mã thay thế dự kiến và căn cứ duyệt. [Chọn tụ](../../docs/v2/afe/cap_selection.md) · [BOM](07_bom.csv) | ☐ | ☐ | ☐ | ............ |
| **Chống cắm nhầm MAIN.J1/J6**. Hai đầu JST XH 2P cùng loại, cần nhãn `AA` / `5 V LAB` và màu dây riêng. Ghi kết luận về nhu cầu chặn cơ khí. [Đầu nối](11_connector_mechanical.md) | ☐ | ☐ | ☐ | ............ |
| **VBAT**. D32 dùng 160 kΩ/51 kΩ + 100 nF. D36 chờ 30 ms. D31 dừng thu digital khi dưới 4,0 V. Ngưỡng analog còn mở. [Ngân sách nguồn](09_power_budget.md) | ☐ | ☐ | ☐ | ............ |
| **Reset**. D35 dùng RC EN 10 kΩ/1 µF và brownout nội danh định 2,98 V. Supervisor rời thuộc lịch sử thiết kế. Giữ ca ramp 50 ms `FAIL` và xác nhận trên mẫu ở T01. [Ngân sách nguồn](09_power_budget.md) · [Mô phỏng](06_simulation_summary.md) | ☐ | ☐ | ☐ | ............ |

## Câu hỏi mở cho kỹ sư

Ghi phản hồi, người xử lý và đầu vào hoặc phép đo cần để đóng từng điểm. ID và trạng thái gốc nằm trong [mục 14](14_OPEN_ISSUES.md).

| ID | Câu hỏi | Phản hồi / việc tiếp theo |
|---|---|---|
| V2-03 / CR04 | Phạm vi tiếp nhận biến thể lab qua MAIN.J6 là gì? Cần đầu vào và phép đo nào để chốt 5 V standalone, ripple/sụt tải và ngưỡng pin analog? | ................................ |
| V2-04 | Kết quả T01 nào quyết định phương án nguồn/reset cuối và nhu cầu UVLO/latch? Bao gồm ramp VIN/3V3/EN, nhiệt, sụt tải và rebound. | ................................ |
| V2-08 | Kỹ sư tiếp nhận phạm vi nào trên SHA tích hợp cuối? Ai kiểm fixture hai rail trên mẫu trước A-B01? | ................................ |
| CR11 | Sau G0, chốt tâm lỗ âm, mặt ép gioăng, bao hai mặt PCB, keep-out, stencil và hướng pin 1 thế nào? A1.J1 dùng header hay hàn dây trực tiếp? | ................................ |
| CR12 | Pad và stencil cho C2/C7 có phù hợp khuyến nghị TDK? Kế hoạch kiểm Ceff, cực tụ UWT và khả năng tiếp cận 14 pad đo là gì? | ................................ |
| CR15 | Nhãn và màu dây MAIN.J1/J6 có đủ cho cách sử dụng dự kiến? Nếu cần khóa cơ khí, chọn kiểu giắc nào và kiểm lắp/cực tính ra sao? | ................................ |
| D-V2-16 · F1 | Ai đo R F1 ở 25/60 °C, kiểm giới hạn dòng CH2, inrush và VCC PCM1808 tại chân IC dưới tải trước A-B01? | ................................ |
| Q10 | Xác minh marking, chân 1 và hướng lắp U5 USBLC6-2SC6 trên mẫu ra sao? Bố trí ESD và đường hồi được duyệt theo tiêu chí nào? | ................................ |

## Xác nhận và điều kiện cập nhật checklist 15

- Kết luận: ☐ Xác nhận tiếp nhận hồ sơ theo phạm vi trên  ☐ Chờ xử lý trước khi tiếp nhận
- Điều kiện kèm theo và các mục cần sửa/câu hỏi còn ảnh hưởng tiếp nhận: ........................................................
- Chữ ký hoặc tham chiếu xác nhận của kỹ sư: ........................................................

Coordinator chỉ chuyển [checklist 15](15_release_checklist.md) sang `HANDOFF_READY` khi các tiêu chí phát hành đã đủ và kỹ sư đã điền phiếu với kết luận xác nhận, người nhận, ngày, phạm vi và SHA khớp đúng commit tích hợp cuối của hồ sơ được review. Lưu phiếu đã điền với bản ghi phát hành, dẫn chiếu đúng SHA của hồ sơ được review.

Xác nhận này chỉ áp dụng cho việc tiếp nhận hồ sơ. Bằng chứng đo bench, phantom và nghiệm thu phần cứng tiếp tục theo dõi ở các gate tương ứng. Phiếu này không xác lập `HARDWARE_VALIDATED`.
