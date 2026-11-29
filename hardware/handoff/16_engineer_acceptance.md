# Phiếu xác nhận tiếp nhận bàn giao phần cứng

**Phiên bản** 1.0 · **Owner** Kỹ sư tiếp nhận / Coordinator · **Đầu vào** [Bàn giao phần cứng](../HANDOFF.md) · **Điểm mở** [Mục 14](14_OPEN_ISSUES.md) · **Ngày** `2026-11-29`

## Người tiếp nhận

- Họ và tên: ........................................................
- Vai trò: ..........................................................
- Ngày xác nhận (YYYY-MM-DD): .......................................
- SHA commit tích hợp được review (đủ 40 ký tự): ........................................................
- Phạm vi tiếp nhận (main, nhánh INMP441, nhánh ICS-40730/A1, fixture và các điều kiện kèm theo): ........................................................

## Tài liệu đã đọc trên SHA tiếp nhận

Đánh dấu từng dòng đã đọc theo [thứ tự bàn giao](../HANDOFF.md).

1. [ ] [Yêu cầu](requirements.md), [kiến trúc](02_architecture.md) và [ICD](08_pin_map_icd.md).
2. [ ] Main [project KiCad](../schematic/main/main.kicad_pro), [PDF](../schematic/main/main.pdf) và A1 [project KiCad](../schematic/cartridge_a1/cartridge_a1.kicad_pro), [PDF](../schematic/cartridge_a1/cartridge_a1.pdf).
   - [ ] [BOM](07_bom.csv), [mạch và netlist](reference_circuits.md), [ràng buộc PCB](10_pcb_constraints.md).
3. [ ] [Ngân sách nguồn](09_power_budget.md), [D-V2-16](../../decisions/DECISIONS.md) và [cơ sở chọn F1](../../docs/design/power/f1_selection.md).
4. [ ] [FT-2R r2](../breadboard/fixture_two_rail.md) và [wiring](../breadboard/wiring.md), sau đó [bench/phantom](13_bench_phantom_test.md).
   - [ ] [Preset thu FT-2R](../breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r), [bàn giao firmware](12_firmware_handoff.md) và [phiếu đo](../breadboard/phieu_do.md).

## Checklist review kỹ thuật

Đánh dấu một lựa chọn trên mỗi dòng. Ghi điều kiện chấp nhận, điểm cần sửa hoặc câu hỏi cùng tham chiếu trang/net/test nếu có.

| Điểm review | Chấp nhận | Cần sửa | Câu hỏi | Ghi chú |
|---|:---:|:---:|:---:|---|
| **5V_ANA**. MAIN.J6 → F1 Bourns MF-NSMF020X-2 → Q2 AO3401A chống ngược cực. FT-2R cấp 5,00 V, giới hạn 30 mA. Đo R F1 và VCC PCM1808 dưới tải trước A-B01. [Nguồn](09_power_budget.md) | ☐ | ☐ | ☐ | ............ |
| **Harness MAIN.J7 ↔ A1.J1**. Nối 1:1 đủ tám chân, 5 V chỉ ở chân 8. Kiểm thông mạch, cách ly và điện áp từng hốc trước khi gắn cartridge. Cấu hình B dùng cả J2/J7; tắt mọi nguồn trước khi thay dây. [ICD](08_pin_map_icd.md) | ☐ | ☐ | ☐ | ............ |
| **DIN analog GPIO21**. Đo J7.6 → MAIN.R28 → U1.23/TP10, độc lập với J2.5/GPIO6/TP7. Kiểm reset khi A1 có nguồn. [ICD](08_pin_map_icd.md) | ☐ | ☐ | ☐ | ............ |
| **Fan-out BCLK/WS**. Một nguồn GPIO4/5 qua R2/R3 tới cả hai cổng. Đo cạnh, skew/ringing, setup/hold ở hai tải và clock I²S1 nhận qua GPIO matrix. [PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **Hai bó dây**. J2 XH6P và J7 XH8P, giữ hai strain relief ngoài buồng âm. Đo bán kính uốn, khoảng rút phích và kiểm rò từng port của B2. [Cơ khí](11_connector_mechanical.md) | ☐ | ☐ | ☐ | ............ |
| **USB raw**. J3 CDC-ACM, I2S5 giữ hai stream riêng, cùng epoch. Kiểm CRC, sequence, END, drop/overflow, marker alignment và throughput. [Firmware](12_firmware_handoff.md) | ☐ | ☐ | ☐ | ............ |
| **Strap PCM1808**. MD0/MD1/FMT qua R7/R8/R9, mỗi điện trở 10 kΩ xuống DGND. Strap 000 chọn slave, định dạng Philips I²S. [ICD](08_pin_map_icd.md) | ☐ | ☐ | ☐ | ............ |
| **MCLK**. GPIO8 qua MAIN.R27 0 Ω mặc định đến A1.U3 SCKI. R27 sát nguồn phát, 256 × Fs = 4,096 MHz ở 16 kHz. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **AGND/DGND**. Chân 2/5 PCM1808 nối trực tiếp trở kháng thấp dưới IC. Giữ hồi clock liên tục và tránh đường mic/bias. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **Keep-out anten**. Đối chiếu module WROOM, mép board và vỏ. Giữ vùng anten trống đồng, đường mạch, via và linh kiện theo hướng dẫn hãng. [Ràng buộc PCB](10_pcb_constraints.md) | ☐ | ☐ | ☐ | ............ |
| **Footprint chưa chốt**. Đối chiếu footprint tham chiếu với package và mẫu thật, gồm pin 1, lỗ âm, gioăng, land pattern, stencil và bao đầu nối. [Ràng buộc PCB](10_pcb_constraints.md) · [Cơ khí](11_connector_mechanical.md) | ☐ | ☐ | ☐ | ............ |
| **Tụ A1 và mã thay thế**. So mã với BOM. Với C2/C7, kiểm tụ không phân cực và Ceff ≥ 1,1 µF tại bias làm việc. Với C10/C12/C14, kiểm dung lượng, định mức, cực tính và footprint. Ghi mã thay thế dự kiến và căn cứ duyệt. [Chọn tụ](../../docs/design/afe/cap_selection.md) · [BOM](07_bom.csv) | ☐ | ☐ | ☐ | ............ |
| **Chống cắm nhầm MAIN.J1/J6**. Hai đầu JST XH 2P cùng loại, cần nhãn `AA` / `5 V LAB` và màu dây riêng. Ghi kết luận về nhu cầu chặn cơ khí. [Đầu nối](11_connector_mechanical.md) | ☐ | ☐ | ☐ | ............ |
| **VBAT**. D32 dùng 160 kΩ/51 kΩ + 100 nF. D36 chờ 30 ms. D31 dừng thu digital khi dưới 4,0 V. Ngưỡng analog còn mở. [Ngân sách nguồn](09_power_budget.md) | ☐ | ☐ | ☐ | ............ |
| **Reset**. D35 dùng RC EN 10 kΩ/1 µF và brownout nội danh định 2,98 V. Giữ ca ramp 50 ms `FAIL` và xác nhận trên mẫu ở T01. [Ngân sách nguồn](09_power_budget.md) · [Mô phỏng](06_simulation_summary.md) | ☐ | ☐ | ☐ | ............ |

## Tổng hợp việc giao kỹ sư

Ghi người nhận, hạn và kết quả OK / NG / N/A. Các phép đo nguồn/reset/VBAT/ESD trên main tra ở mục 14 và ràng buộc bố trí tra ở mục 10. [Điểm mở](14_OPEN_ISSUES.md) · [PCB](10_pcb_constraints.md)

### Mức 1 — có thể làm board không chạy hoặc hỏng

| # | Điểm review | Vì sao quan trọng | Cách kiểm | Tham chiếu | Người nhận / hạn | KQ |
|---|---|---|---|---|---|---|
| 1 | **Cắm ngược J6 khi tụ 5V_ANA còn điện** | Q2 AO3401A có gate về GND nên vẫn dẫn khi phía board còn ~5 V. Mô hình cho dòng xả ngược ~1,6 A qua Q2/F1 vào tụ ra nguồn lab. Giới hạn 30 mA của nguồn không chặn được. Schottky nối tiếp làm 5V_ANA còn 4,373 V (< 4,5 V, loại) | Chọn bảo vệ cuối: ideal-diode TI LM66100 (ứng viên) hoặc phương án khác; mô phỏng lại ca PWR_SIM05V_05. Trước khi có thiết kế cuối: tắt nguồn, đo MAIN.TP9 < 0,5 V rồi mới rút/cắm J6 | D-V2-25, D-V2-26 | | |
| 2 | **Nguồn 5 V chạy pin cho analog** (`BLOCKING_MANUFACTURING`) | Hiện 5V_ANA chỉ có từ nguồn lab qua J6. Bộ boost MT3608 thử nghiệm FAIL ripple 2 kHz trong mô hình lọc. Không có rail này thì A1 không chạy độc lập | Chọn topology (boost + LDO, bộ lọc…), mô phỏng ripple trong dải 20–2000 Hz, đo trên mẫu | 09_power_budget, PWR_SIM01–03 | | |
| 3 | **Harness MAIN.J7 ↔ A1.J1** | Nối 1:1 tám chân, 5 V chỉ ở chân 8. Hai mặt phích phản chiếu nhau, bấm sai hốc là đưa 5 V vào chân I²S 3,3 V | Continuity và cách ly từng hốc khi tắt nguồn, đo điện áp từng hốc khi rời cartridge, rồi mới cắm A1 | D-V2-15, [ICD](08_pin_map_icd.md) | | |
| 4 | **Chống cắm nhầm MAIN.J1 (pin) / J6 (5 V lab)** | Cùng JST XH 2P. Cắm 5 V lab vào J1 hoặc pin vào J6 là sai rail | Hiện dùng nhãn `AA` / `5 V LAB` + màu dây. Kết luận có cần giắc khác loại/khác số chân | D-V2-18, CR15 | | |
| 5 | **F1 MF-NSMF020X-2 và VCC PCM1808** | Đáy 4,628 V chỉ là mô hình góc nóng. R F1 thực cao hơn là PCM1808 xuống dưới 4,5 V | Đo R F1 ở 25/60 °C, VCC tại chân PCM1808 dưới tải và inrush trước A-B01 | D-V2-16, D-V2-24 | | |
| 6 | **FT-2R: cách ly AP2112 trước khi cấp 3,30 V vào TP2** | Cấp ngược vào ngõ ra LDO đang nối có thể làm hỏng AP2112 | Tháo/cắt VOUT AP2112 theo hướng dẫn, đo cách ly, đối chiếu phạm vi preset fixture và điều kiện VBAT main | D-V2-17, [FT-2R](../breadboard/fixture_two_rail.md) | | |

### Mức 2 — ảnh hưởng chức năng hoặc độ bền

| # | Điểm review | Cách kiểm | Tham chiếu | Người nhận / hạn | KQ |
|---|---|---|---|---|---|
| 7 | **Nhiễu AFE**: mô hình cho nhiễu điện tử ≈ 0,67 × nhiễu mic, chưa đạt mục tiêu 0,4× | A-B01 (ADC ngắn mạch/terminated) và A-B02 (AFE) đo PSD 20–60 / 20–500 / 50–2000 Hz; quyết có đổi op-amp/giá trị R | design.md §Noise, Gate C1 | | |
| 8 | **Ổn định MCP6022** (tải C, phase margin): model hãng không hội tụ, chỉ dùng model giả định | Đo bước/xung trên A-B02, quan sát dao động trên A1.TP2 (AMP_OUT) | ANA_SIM vendor_recheck BLOCKED | | |
| 9 | **Headroom gain**: G10 dư +2,5 dB ở 110 dB SPL (+0,5 dB nếu mic +2 dB); G20/G40 clip | Giữ G10, chỉ tăng gain sau khi đo handling/offset thực | Gate C1 headroom | | |
| 10 | **Strap PCM1808** MD0/MD1/FMT = 000 qua R7/R8/R9 10 kΩ | Đo mức chân khi cấp nguồn và xác nhận slave + I²S Philips bằng LA | D-V2-12 | | |
| 11 | **MCLK 4,096 MHz** từ GPIO8 qua MAIN.R27 → A1.U3 SCKI; DOUT qua A1.R28 | Đường ngắn, GND liên tục; chừa thay R27/R28 22–33 Ω nếu ringing; đo LA/scope | D-V2-20 | | |
| 12 | **AGND/DGND PCM1808** chân 2/5 | Nối trở kháng thấp dưới IC, hồi clock không đi qua vùng mic/VBIAS | 10_pcb_constraints | | |
| 13 | **Tụ coupling C2/C7**: cần Ceff ≥ 1,1 µF tại bias | Chỉ dùng X7R đúng MPN (TDK / Samsung / Yageo); không dùng tụ Y5V/không rõ mã. Đo C tại 2,5 V DC | D-V2-21, D-V2-23 | | |
| 14 | **Ổn định VBIAS sau bật nguồn** (τ ≈ 0,235 s, đề xuất bỏ 3,5 s đầu) | Đo thời gian settle trên A1.TP1 và offset ADC | design.md | | |
| 15 | **Ngưỡng pin cho nhánh analog**, UVLO/latch | Chốt sau T01 và sau khi có rail 5 V pin (mục 2) | HW-03, HW-04 | | |
| 24 | **DIN_ANA GPIO21/pad 23** qua MAIN.R28 và TP10 | So netlist, đo continuity/cách ly so với DIN_DIG, scope lúc bật/reset | D-V3M-10, [ICD](08_pin_map_icd.md) | | |
| 25 | **BCLK/WS fan-out** | Đo cạnh ở hai tải với hai bó dây, xác nhận một clock master và setup/hold | [PCB](10_pcb_constraints.md) | | |
| 26 | **Thu raw USB I2S5** | Lưu raw riêng, đo marker, alignment và stall/drop ở chế độ B | [Firmware](12_firmware_handoff.md) | | |

### Mức 3 — chốt trước layout

| # | Điểm review | Cách kiểm | Tham chiếu | Người nhận / hạn | KQ |
|---|---|---|---|---|---|
| 16 | **MPN passive A1 còn `PENDING_PROCUREMENT`** (R1–R9, C1/C3–C6/C8/C9/C11/C13) | Giá trị đã chốt; chọn MPN theo nguồn mua, R2/R3 0,1 %, C6 C0G | [bom_analog.csv](../../docs/design/afe/bom_analog.csv) | | |
| 17 | **Footprint/carrier ICS-40730** (LGA bottom-port) | Lỗ âm PCB, gioăng, stencil, hướng pin 1, cách hàn (reflow/hot air) | CR11, mic-footprint | | |
| 18 | **A1.J1**: header hay hàn dây | Theo G0 và gá | CR11 | | |
| 19 | **14 TP trên A1** chạm được bằng probe | Đặt TP cạnh mép, ghi nhãn silkscreen | CR12 | | |
| 20 | **ESD U5 USBLC6-2SC6**: marking, pin 1 | Đối chiếu PDF ST với mẫu | Q10 | | |
| 27 | **Hai bó dây với B2** | Đo bao dây, lực giữ, khoảng cắm/rút và strain relief ngoài buồng âm | [Cơ khí](11_connector_mechanical.md) | | |

### Mua và đo (chủ dự án / kỹ sư)

| # | Việc | Ghi chú | Người nhận / hạn | KQ |
|---|---|---|---|---|
| 21 | Xác minh nguồn ICS-40730 | Lead Shopee VN (robotbit.vn, ~81.000 đ trong snapshot 29/11/2026). Kiểm tồn, marking, lô và carrier; dự phòng ghi ngoài BOM lắp máy. [Tờ trình](../../docs/design/sourcing/procurement_decision.md) | | |
| 22 | Mua F1, C2/C7, C10/C12/C14, PCM1808, MCP6022 | Nội địa hoặc ngoại lệ LCSC. [OWNER_DECISIONS](../../docs/design/OWNER_DECISIONS.md) | | |
| 23 | Chạy A-B01 → A-B02 → A-B03, rồi G0–G4 | A-B01/A-B02 không cần mic. [Bench](../breadboard/README.md) · [Phantom](../../mechanical/acoustic_test_protocol.md) · [Phiếu đo](../breadboard/phieu_do.md) | | |

## Câu hỏi mở cho kỹ sư

Ghi phản hồi, người xử lý và đầu vào hoặc phép đo cần để đóng từng điểm. ID và trạng thái gốc nằm trong [mục 14](14_OPEN_ISSUES.md).

| ID | Câu hỏi | Phản hồi / việc tiếp theo |
|---|---|---|
| HW-03 / CR04 | Phạm vi tiếp nhận biến thể lab qua MAIN.J6 là gì? Cần đầu vào và phép đo nào để chốt 5 V standalone, ripple/sụt tải và ngưỡng pin analog? | ................................ |
| HW-04 | Kết quả T01 nào quyết định phương án nguồn/reset cuối và nhu cầu UVLO/latch? Bao gồm ramp VIN/3V3/EN, nhiệt, sụt tải và rebound. | ................................ |
| HW-08 | Kỹ sư tiếp nhận phạm vi nào trên SHA tích hợp cuối? Ai kiểm fixture hai rail trên mẫu trước A-B01? | ................................ |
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

Xác nhận này chỉ áp dụng cho việc tiếp nhận hồ sơ. Bằng chứng đo bench, phantom và nghiệm thu phần cứng tiếp tục theo dõi ở các gate tương ứng.
