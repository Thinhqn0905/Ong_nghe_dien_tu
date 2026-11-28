# Changelog V1 → V2

**Mốc đối chiếu** V1 `42378ba` → V2 tại `2a35771`, 29/11/2026. Các SHA trong cột cuối dẫn về thay đổi trên nhánh tích hợp. [Quyết định hiện hành](../../decisions/DECISIONS.md) · [Bàn giao V1](../../hardware/HANDOFF_V1.md) · [Trang vào V2 cho kỹ sư](../../hardware/HANDOFF_V2.md)

| Nhóm | Thay đổi và trạng thái | Quyết định | Merge |
|---|---|---|---|
| Kiến trúc dual-path | Từ capture INMP441 sang hai đường thử trên ESP32-S3-WROOM-1-N8R8 và đầu nghe FT-801. Thay cartridge khi tắt mọi nguồn, thu một nhánh mỗi lần. [Kiến trúc](01_architecture.md) | D-V2-01/02 | `1faa7dc`, `a1b8ef8` |
| AFE/ADC A1 | Thêm ICS-40730 OUT+ → MCP6022-I/SN gain 10× → PCM1808PWR. ADC dùng VCC 5 V, VDD 3,3 V, slave Philips I²S 000. A1 `CONDITIONAL` theo mô hình và KiCad. Mic và carrier `PENDING_PROCUREMENT` do EOL và chờ xác nhận lô/lắp. [Tính toán AFE](../../hardware/handoff/05_calculations.md) · [Sourcing](sourcing/procurement_decision.md) | D-V2-04/08/09/12 | `3f546ba`, `46da3c8`, `5e93dab`, `72f3a93` |
| Main V2 | Thêm J7/J_CART JST XH 8 chân, MCLK trên GPIO8/TP8, 5V_ANA trên TP9. J6 nhận 5 V lab qua F1 và Q2 AO3401A chống đảo cực. CAD/PDF/BOM dùng F1 Bourns MF-NSMF020X-2. J1 và J6 cùng MPN B2B-XH-A(LF)(SN), phân biệt theo nhãn và màu dây. J2 dành cho fixture V1, chỉ dùng khi J_CART rời. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [F1](power/f1_selection.md) | D-V2-09/12/15/16/18 (`f209fee` ghi D-V2-16, `2c08dc0` ghi D-V2-18) | `72f3a93`, `392632d`, `1020ff4`, `91c84ac` |
| Điện trở nối tiếp | MAIN.R27 trên MCLK từ GPIO8, A1.R28 trên DOUT từ PCM1808 chân 9. Mặc định lắp 0 Ω, 0603. Thử 22–33 Ω khi có trace, DNP để cách ly. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Kiểm netlist](../../reports/handoff/v2_w4-series-r.md) | D-V2-20 | `467696a` |
| Firmware | Hai backend chung hợp đồng capture. Preset PCM1808 dùng VINL/slot 0, bật MCLK trước RX và bỏ mặc định 3,5 s từ RX, làm tròn 56.064 mẫu, ghi số mẫu bỏ trong header I2S3. Có build và host-test. [Hợp đồng capture](fw/capture_contract.md) · [Review sau sửa](../../reports/handoff/v2_w4-review-fix-d.md) | D-V2-03/09/11 (`e31995a` ghi D-V2-11) | `043d577`, `a153f2b`, `e643e6e` |
| Firmware bench bypass | Preset `bench_ft2r` cho CH1 3,30 V cấp thẳng TP2 sau khi cách ly pin/VOUT U2. Luồng I2S4 mang `vbat_bypass=1` và `vbat_mv`. Có build/replay, thu trên mẫu `PENDING_HARDWARE`. [Build và bằng chứng](../../reports/handoff/v2_w4-fw-bench-bypass.md) | D-V2-10/15/17 (`2481a92` ghi D-V2-17) | `9438fde` (fixture), `0058493` (firmware) |
| Điểm vào tài liệu | Năm README cấp thư mục và trang vào bàn giao phần cứng cho kỹ sư. [Trang vào V2](../../hardware/HANDOFF_V2.md) | D-V2-19 (`2a35771`) | `9ea169b` |
| Tụ A1 | MPN TDK cho C2/C7 và Nichicon cho C10/C12/C14 đã áp vào schematic và BOM. Nguồn mua LCSC và duyệt land/stencil 0805 còn mở. [Lựa chọn tụ](afe/cap_selection.md) · [Kiểm sau áp](../../reports/handoff/v2_w4-cap-apply.md) | D-V2-21 (`7421132`), D-V2-22 (`2a35771`) | `2e58084` |
| DSP A/B | Raw native có metadata → mono 16 kHz → DSP tim/phổi → PCM16. Dùng cùng chuẩn hiệu chuẩn, sửa full scale PCM1808 và nạp profile A1 cho ANA_DSP03. Kết quả `MODEL_SIM`, kiểm hợp đồng `SYNTHETIC_TEST`. [Hợp đồng hồi quy](dsp/regression_contract.md) · [S05](../../reports/handoff/v2_w2-fix-s05.md) | D-V2-03/08/11 | `6e89bce`, `3b93c89`, `ac8e8b5`, `5624e21` |
| Cơ khí | Từ adapter V1 sang đế chung và hai cartridge, cập nhật concept cho JST XH 8 chân. Fit, tâm lỗ âm và độ kín chờ G0 trên mẫu. [Cơ khí và đầu nối](../../hardware/handoff/11_connector_mechanical.md) · [Phiếu G0](../../mechanical/measurement_checklist.md) | D-V2-02/07/12 | `c93f479`, `9a6272c` |
| Nguồn và reset | Kế thừa AP2112 và D31–D36 cho digital. Analog tách 3,30 V và 5,00 V khi thử lab. 5 V standalone còn chặn phát hành chế tạo. Boost và ngưỡng pin analog `CONDITIONAL`, chờ trace. Giữ FAIL SIM02 ramp chậm và ca ripple boost trong hồ sơ. [Ngân sách nguồn](../../hardware/handoff/09_power_budget.md) · [Mô phỏng](../../hardware/handoff/06_simulation_summary.md) | D-V2-06/10/16 | `83eb733`, `3448329`, `527cd42` |
| Bench và phantom | Bổ sung A-B01 ADC → A-B02 AFE → A-B03 chuỗi mic, công cụ thu và fixture FT-2R. J7 ↔ J1 nối 1:1, continuity/cách ly và đo từng hốc trước khi lắp, 5 V chỉ hốc 8. G0–G4 và phép đo phần cứng `PENDING_HARDWARE`. [Bench/phantom](../../hardware/handoff/13_bench_phantom_test.md) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md) | D-V2-03/10/11/12/15 | `1c17ced`, `a456b0e`, `9438fde` |
| Handoff | Mở rộng hồ sơ V1 thành gói V2 có hai project, PDF, BOM, ICD và checklist 11 mục. Có review F02/F03/F04 ở revision trước. Checklist tại mốc này giữ `HANDOFF_DRAFT`, chờ tiếp nhận theo SHA bàn giao. [Checklist](../../hardware/handoff/15_release_checklist.md) · [Review D](../../reports/review/v2_hw_review_by_D.md) | D21, D-V2-12/15/16 | `d14d22b`, `6beab20`, `e643e6e` |

## Superseded

| Mốc cũ | Áp dụng hiện hành | Quyết định | Merge liên quan |
|---|---|---|---|
| Đề xuất MCLK GPIO7 | GPIO8 (WROOM pad 12), 256 × Fs = 4,096 MHz ở 16 kHz. GPIO7 dành cho LED tùy chọn. | D-V2-09 (`40abf84`) | `46da3c8`, `a153f2b`, `72f3a93` |
| VBAT 120 kΩ/47 kΩ, chờ 20 ms | 160 kΩ/51 kΩ (1%) + 100 nF, chờ 30 ms. Đây là baseline V1 đã cập nhật, V2 kế thừa. | D32/D36, D-V2-06 (baseline `42378ba`) | `1faa7dc`, `83eb733` |
| Digital dừng dưới 3,9 V, cảnh báo đến 4,0 V | Dừng dưới 4,0 V, cảnh báo 4,0–4,1 V. Ngưỡng pin analog chờ đo theo D-V2-10. | D31, D-V2-06/10 | `1faa7dc`, `83eb733` |
| Supervisor rời MAX809T rồi TL431 + LM393 | RC EN 10 kΩ/1 µF + brownout nội danh định 2,98 V. Hồ sơ supervisor rời là HISTORY, giữ các ca FAIL. | D35, D-V2-06 | `1277b30`, `1faa7dc` |
| F1 PTC 100 mA (~15 Ω) | Bourns MF-NSMF020X-2, 1206, hold 200 mA. Giới hạn R thiết kế ≤3,5 Ω ở 25 °C và ≤5 Ω ở 60 °C. CAD/PDF/BOM đã đồng bộ, chờ đo trên mẫu. [Lựa chọn F1](power/f1_selection.md) | D-V2-16 (`f209fee`) | `3448329`, `527cd42`, `91c84ac` |
| Discard PCM1808 1,12 s trong preset đầu | Mặc định 3,5 s từ RX, 219 block = 56.064 mẫu. Settling AFE còn chờ trace trên mẫu. | D-V2-11 (`e31995a`) | `043d577`, `a153f2b`, `e643e6e` |
| Reference KiCad `J_CART` | Reference `J7`, Value `J_CART`. Tên giao diện J_CART và pinout ICD giữ nguyên, J1 ở phía A1. | D-V2-12/15 | `1020ff4` |
| Strap A1 từng nối cứng xuống GND | MD0/MD1/FMT qua R7/R8/R9, mỗi chân 10 kΩ xuống DGND, mode 000. | D-V2-09/12 | `5e93dab`, `72f3a93`, `9438fde` |
