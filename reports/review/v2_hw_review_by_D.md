# Review độc lập phần cứng V2 · Codex-D

Baseline tích hợp `a153f2b7b3a1428012634d347d50a2d9771b869b` trên `v2/dual-path`. Phạm vi là điện của cartridge A1 đã merge, giao diện V2 và regression digital V1. Đối chiếu source KiCad, PDF và netlist mới xuất với các PDF hãng địa phương, D15–D36 và D-V2-08/09/10. Bản vẽ lại dây ở worktree của C nằm ngoài baseline review.

**Kết luận `CONDITIONAL`.** A1 khớp pin IC, topology gain 10× và phân rail ở mức sơ đồ. V1 đạt ERC và kiểm netlist `rc_reset` hai lần. Có một blocker tài liệu cấp nguồn, bốn major và hai minor. Thử analog thực tế vẫn `BLOCKED` bởi mẫu ICS-40730/carrier và fixture nguồn phù hợp. Nguồn pin analog và xác nhận bench giữ `PENDING_HARDWARE`.

## Finding và tiêu chí đóng

| ID / mức | File, trang, chân | Bằng chứng và ảnh hưởng | Đề xuất |
|---|---|---|---|
| F01 · **blocker** | ICD 08, mục Đối chiếu header. A1 tr. 1, J1.1–8. `02_architecture.md`, `reference_circuits.md`, `docs/design/power/power_tree.md` | Bảng ICD và netlist đã merge trùng thứ tự circuit. Văn xuôi vẫn hướng dẫn dây chuyển vì cho rằng header A1 khác J_CART. Nếu làm adapter theo bảng A1 lịch sử ở `4913e8d`, dây 3V3 từ main.1 sang A1.2 sẽ đụng GND trên J1 mới, 5V từ main.8 sang A1.3 sẽ lên BCLK. SLES177B tr. 4 §6.1 giới hạn BCK ở VDD + 0,3 V và dưới 4 V. | Chặn cấp điện theo bộ tài liệu đang mâu thuẫn. Chốt bảng J_CART↔J1 theo số circuit 1:1, ghi revision trên harness và gỡ hướng dẫn cũ khỏi đường dẫn lắp. Dùng bảng riêng cho J2 V1. Kiểm continuity 8 đường, cách ly rail–GND/clock và điện áp từng hốc khi chưa gắn cartridge. |
| F02 · **major** | A1 tr. 4, U3.10/11/12. ICD 08 và BOM 07 dòng `ANA_R7` | KiCad nối ba chân thẳng GND, BOM và ICD chỉ 3 × 10 kΩ. Cả hai cách cho mức 000 theo SLES177B tr. 4, 16 Bảng 2/3. TI khuyến nghị 10 kΩ hoặc GPIO ở tr. 20 §8.2.2.1. Hard strap là sai khác với mạch ứng dụng khuyến nghị, không có bằng chứng lỗi chọn mode ở netlist hiện tại. | C/E thống nhất cách triển khai. Nếu giữ nối cứng cho cấu hình cố định, ghi rõ sai khác với TI, bỏ dòng điện trở khỏi BOM và cập nhật ICD. Nếu chọn pull-down theo TI, cập nhật KiCad, netlist và BOM cùng revision. Đo 000 trước khi bật nguồn. |
| F03 · **major** | ICD 08 mục Cấp nguồn và thu, `12_firmware_handoff.md`, `Kconfig.projbuild`, U3.6–9, TP1/2/3/14 | Tài liệu vẫn ghi discard firmware 1,12 s. Kconfig tích hợp min/default 3500 ms, profile làm tròn lên 219 block = 56.064 mẫu. SLES177B tr. 16–19 mô tả POR, đồng bộ clock, fade-in và settling tụ. Discard phần mềm không chứng minh AFE ổn định nếu rail lên trễ. | Đồng bộ tài liệu theo preset đã merge, ghi mốc tính từ start RX và điều kiện hai rail ổn định. Trong A-B01/A-B02, lưu trace rail, clock, VBIAS, VINL và raw qua cửa sổ startup. |
| F04 · **major** | Sơ đồ V1 tr. 4–5 U1 pad 12/J2, A1 tr. 1 J1.7/.8, ICD 08, `09_power_budget.md`, D-V2-09/10 | V1 pad 12/GPIO8 là NC có chủ đích. A1 chỉ phơi MCLK và 5V_ANA ở đầu cartridge. Baseline có ICD, sơ đồ cartridge A1 và sơ đồ V1, còn thiếu schematic/netlist main V2 nối J_CART và nguồn analog. SLES177B tr. 4, 18–19, 21 yêu cầu rail đúng, SCKI và clock slave đồng bộ. Kconfig 4000 mV vẫn là mặc định chung, chưa xác lập ngưỡng pin analog theo D-V2-10. | Giữ regression V1 và gate main V2 `PENDING_HARDWARE`. Bàn giao sơ đồ fixture/main có đường GPIO8, hai rail, cách ly nguồn và trình tự bật/tắt. Thử analog bằng rail lab 3,30 V + 5,00 V giới hạn dòng. Đo ramp, clock, backfeed và ripple trước khi xét boost hoặc ngưỡng pin analog. |
| F05 · **major** | BOM 07 dòng `ANA_C2`, `ANA_C10`, `ANA_C6`. A1 tr. 2–4 C2/C7, C10/C12/C14 | Các giá trị danh định khớp. BOM chung thiếu chỉ định không phân cực cho Cin/Cout, loại điện phân và mức ≥10 V cho bộ 10 µF của bare A1. Netlist chọn đúng cực và footprint. DS-000139 tr. 9 yêu cầu DC blocking. SLES177B tr. 19 Hình 26 và tr. 21 yêu cầu tụ bypass đúng loại. C6 10 nF C0G hoặc film phù hợp về điện, nhưng footprint 0603 hiện dành cho C0G. | Đồng bộ công nghệ, cực, điện áp và footprint theo baseline bare A1. Kiểm `Ceff ≥ 1,1 µF` từng C2/C7 với dung sai, nhiệt và điện áp DC thực tế trước khi duyệt MPN. Nếu chọn film cho C6, xác nhận footprint tương ứng. |
| F06 · **minor** | BOM 07 dòng `J_CART*` và BOM A1 J1, A1 tr. 1, ICD 08 | BOM chung có một header main, một housing và tám terminal cho phương án hàn dây trực tiếp ở đầu cartridge. Phương án hai đầu header A1 đã vẽ cần thêm J1, một XHP-8 và tám terminal ở phía A1 nếu dùng dây tháo hai đầu. JST eXH tr. 1, 3–5 cho MPN, chân đánh số circuit và dải dây. | Ghi từng biến thể cùng số lượng và nguồn BOM. Giữ lắp nguội, kiểm pin 1 trên cả hai đầu. |
| F07 · **minor** | ICD 08 và `reference_circuits.md`, A1 tr. 1–4 | Trạng thái `PENDING_SCH` và link worktree cũ đã lỗi thời với source `5e93dab` đã merge và ERC/netlist A1. SLES177B tr. 3, 19 là cơ sở đối chiếu revision hiện có. Thiếu main V2 được theo dõi ở F04. | Trỏ về source/PDF tương đối trong repo, ghi baseline analog `CONDITIONAL` và theo dõi main V2 bằng điểm mở riêng. |

### Điểm mở bench theo datasheet

| Hạng mục | Điều kiện cần xác nhận |
|---|---|
| VINR, U3.14 | C8 2,2 µF ghép AC về GND để giữ DC bias nội. SLES177B tr. 19–21 minh họa hai input ghép AC và không mô tả termination kênh không dùng. Giữ `DESIGN_ASSUMPTION` cho cấu hình này, đo bias VINR và nhiễu/ghép xuyên sang VINL ở A-B01. |
| Nguồn và trình tự bật/tắt | SLES177B tr. 4 Giới hạn tuyệt đối, tr. 16 Hình 2 theo VDD, tr. 18 clock-halt và tr. 19 Hình 26 minh họa cấp nguồn/reset. Kiểm VCC, VDD, EN, SCKI/BCK/LRCK và tín hiệu giao tiếp tại IC qua cold start/tắt/restart, bao gồm ca một rail lên trễ. Không lấy sơ đồ ví dụ làm chứng cứ thứ tự hay biên độ thực tế. |
| Cáp, ổn định vòng và nhiễu | TI đặc tả DOUT tải 20 pF ở tr. 4, 7, khuyên giảm tải và cân nhắc buffer gần ADC khi dây dài ở tr. 21. MCP6022 tr. 18 Fig. 4-4–4-7 yêu cầu xác minh đáp ứng với tải dung và ký sinh hồi tiếp. Đo tại đầu nhận với dây 50/100 mm dự kiến và tải probe đã ghi. Kiểm rung tại AMP_OUT/AA, nhiễu dải mục tiêu, vai trò của đường hồi GND và rail 5 V. |

## Đối chiếu độc lập 26 chân IC

Net thực đọc từ XML KiCad mới sinh. Số chân lấy từ bảng hãng theo package trong BOM. Tham chiếu trang sơ đồ lần lượt là tr. 2 cho U1, tr. 3 cho U2 và tr. 4 cho U3.

| IC/chân | Chức năng theo hãng | Net thực, kết quả đối chiếu | Nguồn |
|---|---|---|---|
| U1.1 | VDD | 3V3_CART, C1 100 nF về GND | DS-000139 Rev. 1.1 tr. 3, 6 Bảng 4, 9 |
| U1.2 | OUTPUT+ | MIC_P → C2 → AFE_IN | Tr. 6 Bảng 4, 8–9 |
| U1.3 | OUTPUT− | NC riêng, để hở trong SE | Tr. 6 Bảng 4, 8 |
| U1.4 | GND | GND, tham chiếu chung | Tr. 6 Bảng 4 |
| U2.1 | VOUTA | AMP_OUT → R2 hồi tiếp, → R6 ra tải | DS20001685F tr. 15 Bảng 3-1, tr. 18 |
| U2.2 | VINA− | FB, nút R2/R3 | Tr. 15 Bảng 3-1 |
| U2.3 | VINA+ | AFE_IN, phân cực qua R1 | Tr. 15 Bảng 3-1, tr. 17 |
| U2.4 | VSS | GND | Tr. 15 Bảng 3-1 |
| U2.5 | VINB+ | VMID từ R4/R5/C3 | Tr. 15 Bảng 3-1 |
| U2.6 | VINB− | VBIAS, hồi tiếp trực tiếp từ U2.7 | Tr. 15 Bảng 3-1, tr. 17 |
| U2.7 | VOUTB | VBIAS → U2.6, R1, R3 và TP1 | Tr. 15 Bảng 3-1, tr. 19 Hình 4-11 |
| U2.8 | VDD | 5V_ANA, C4 100 nF + C5 1 µF | Tr. 3, 15 Bảng 3-1, 19 §4.7 |
| U3.1 | VREF | ADC_VREF, C13 100 nF + C14 10 µF và TP3 | SLES177B tr. 3, 19 Hình 26, 21 §10.1.4 |
| U3.2 | AGND | GND, cùng net với DGND | Tr. 3, 21 §10.1.2 |
| U3.3 | VCC | 5V_ANA, C9 100 nF + C10 10 µF | Tr. 3–4, 19, 21 |
| U3.4 | VDD | 3V3_CART, C11 100 nF + C12 10 µF | Tr. 3–4, 19, 21 |
| U3.5 | DGND | GND, cùng net với AGND | Tr. 3, 21 §10.1.2 |
| U3.6 | SCKI | MCLK từ J1.7, đích GPIO8/pad 12 | Tr. 3, 14 Bảng 1 |
| U3.7 | LRCK | WS từ J1.4, đích GPIO5/pad 5 | Tr. 3, 16 Bảng 2 |
| U3.8 | BCK | BCLK từ J1.3, đích GPIO4/pad 4 | Tr. 3, 7, 16 Bảng 2 |
| U3.9 | DOUT | ADC_DOUT qua J1.6 về DIN GPIO6/pad 6 | Tr. 3–5, 7 |
| U3.10 | MD0 | GND trực tiếp, low | Tr. 3, 16 Bảng 2, 20 §8.2.2.1 |
| U3.11 | MD1 | GND trực tiếp, low | Tr. 3, 16 Bảng 2, 20 §8.2.2.1 |
| U3.12 | FMT | GND trực tiếp, I²S 24 bit | Tr. 3, 16 Bảng 3, 17 Hình 24, 20 §8.2.2.1 |
| U3.13 | VINL | ADC_L qua C7, slot trái | Tr. 3, 17 Hình 24, 19 Hình 26 |
| U3.14 | VINR | ADC_R qua C8 về GND, slot phải bỏ ở capture | Tr. 3, 17 Hình 24, 19 Hình 26 |

## Checklist điện và nhất quán

| Yêu cầu | Kết quả và căn cứ |
|---|---|
| Master §1–3, D-V2-01/02 | Nhánh digital INMP441, analog ICS-40730. ICD quy định lắp nguội, một cartridge và một DOUT nối GPIO6. Cần kiểm harness thực tế. |
| D-V2-08, DC bias và gain | R4/R5 10 kΩ/10 kΩ cho VMID danh định 2,50 V tại rail 5 V. C3 47 µF, cực dương ở VMID, `τ = (10 kΩ ∥ 10 kΩ) × 47 µF = 0,235 s` danh định. U2B buffer VMID thành VBIAS. R1 100 kΩ cho AFE_IN đường DC. R2 9 kΩ và R3 1 kΩ tạo gain `1 + 9/1 = 10` (20 dB), feedback lấy trước R6. VBIAS và ADC_VREF là hai net riêng. |
| D-V2-08, Cin/Cout, lọc và ngưỡng ADC | C2/C7 đều 2,2 µF, ≥10 V trên source. Với Ceff 1,1 µF, R1 100 kΩ, Zout SE 215 Ω điển hình theo DS-000139 tr. 3 và Rin 60 kΩ điển hình theo SLES177B tr. 19, hai pole ghép xấp xỉ 1,44/2,41 Hz. Hai pole lý tưởng cộng khoảng 0,082 dB suy hao tại 20 Hz so với 100 Hz, chưa gồm HPF nội, dung sai, leakage và đáp ứng mic. R6 100 Ω/C6 10 nF cho pole danh định 159 kHz. TI tr. 4 ghi full-scale 3 Vpp ở VCC = 5 V. Giữ các ca clipping 20×/40× theo D-V2-08. |
| D-V2-08/10, power và tụ | 5V_ANA chỉ cấp hai chân nguồn IC U2.8 và U3.3, có nhánh chia VMID, bypass và TP8. 3V3_CART cấp U1.1 (cho phép 1,5–3,63 V, DS-000139 tr. 3) và U3.4 (2,7–3,6 V). MCP6022 VDD cho phép 2,5–5,5 V (tr. 3/15), PCM1808 VCC 4,5–5,5 V (tr. 4). C10/C12/C14 cực dương lần lượt tại VCC/VDD/VREF. CAD xác nhận chung GND, kỹ sư phải thực hiện đường hồi trở kháng thấp và nối AGND/DGND dưới U3 theo TI tr. 21. |
| D-V2-09, J1/ICD/firmware | J1.1–8 theo thứ tự 3V3_CART, GND_PWR, BCLK, WS, GND_IO, DIN, MCLK, 5V_ANA. Kconfig mặc định và khóa analog GPIO4/5/6/8 theo BCLK/WS/DIN/MCLK. WROOM v1.8 tr. 11–12 Bảng 3-1 cho pad tương ứng 4/5/6/12. Firmware ESP master, stereo 32 bit/slot, 16 kHz, MCLK 256 Fs. U3 slave 000, VINL slot 0, BCLK 1,024 MHz, MCLK 4,096 MHz. Với duty 50%, BCK high/low 488,28 ns > 1,5 × 244,14 ns theo SLES177B tr. 7. Edge/setup/hold và đồng bộ sau khi SCKI chạy lại trong 4480/Fs = 280 ms tr. 18 chờ trace. |
| D-V2-09, logic DOUT | Theo SLES177B tr. 5 ở điều kiện bảng, VOH ≥2,8 V và VOL ≤0,5 V tại ±4 mA. GPIO ESP32-S3 v2.2 tr. 65 có VIH ≥0,75VDD, VIL ≤0,25VDD. Tại 3,30 V, hai ngưỡng là 2,475 V và 0,825 V, mỗi biên DC tính được 0,325 V. Chiều ESP → ADC có VOH ≥2,64 V và VOL ≤0,33 V theo bảng ESP, so với ngưỡng 2,0/0,8 V của ADC. Tương thích danh định khi hai bên cùng tham chiếu GND và được cấp nguồn. Đo slew/overshoot và tải dây, không suy timing thực từ biên DC. |
| BOM 07 ↔ netlist và ICD | Exact MPN U1/U2/U3 khớp. Các giá trị danh định R1–R6, C1–C14 khớp. BOM riêng `bom_analog.csv` khớp 38 vị trí KiCad kể cả TP và J1. BOM 07 gộp theo mua hàng nên cần đồng bộ strap, công nghệ tụ và lượng linh kiện harness theo F02/F05/F06. |
| Regression V1, D28/D31–D36 | ERC 0 lỗi/0 cảnh báo. Hai run cùng 25 net/116 đầu chân, 29 NC, 0 DNP. J2.1–6 là 3V3_MIC/GND/SCK/WS/SD/GND, WROOM GPIO4/5/6 qua R2/R3 0 Ω và SD về R4 100 kΩ. C9 100 nF, C11 4,7 µF. INMP441 DS-INMP441-00 Rev. 1.1 tr. 8 Bảng 6, 10–12 xác nhận L/R thấp lấy trái, kéo SD xuống và 64 SCK/frame. J2 là header fixture HS1271V, thứ tự trên mẫu và CHIPEN của breakout chờ continuity. GPIO8 V1 vẫn NC. R14/C6 giữ 10 kΩ/1 µF, brownout preset 2,98 V, supervisor rời HISTORY. R11/R12 160 kΩ/51 kΩ và C10 100 nF vào GPIO1. Kconfig giữ 30 ms và dừng dưới 4,0 V. Q1, U5, shield GND và J4 ba chân hiện diện. So với `42378ba`, diff KiCad V1 chỉ cập nhật chú thích D36 ở sheet VBAT và PDF. |

Lần chạy và SHA-256 đầu vào xem [handoff w4-review-sch](../handoff/v2_w4-review-sch.md). Case nguồn ramp chậm của V1, nguồn pin analog và các kết quả clipping trước đây giữ nguyên mức bằng chứng đã ghi trong repo.

## Trạng thái sau sửa

| Finding | Trạng thái và bằng chứng |
|---|---|
| F03 | **PASS đối chiếu tài liệu.** Trên `v2/dual-path`, commit `e31995a` đồng bộ ICD 08 và bàn giao 12 với D-V2-11. Tìm `1,12 s`, `1.12 s` và `1120 ms` ngoài `reports/` không có kết quả. Firmware đặt mặc định 3500 ms sau khi bắt đầu RX, làm tròn lên 219 block × 256 = 56.064 mẫu tại 16 kHz. Settling tính từ rail và clock ổn định vẫn là `DESIGN_ASSUMPTION`, chờ trace A-B01/A-B02/A-B03. |
| F02 | **PASS kết nối KiCad và tài liệu.** Tại `6f008fa`, U3.10/11/12 có ba net riêng, lần lượt qua R7/R8/R9 10 kΩ 1% xuống cùng GND/DGND. Mức 000 chọn slave Philips I²S theo SLES177B tr. 16 Bảng 2/3, cách mắc phù hợp tr. 20 §8.2.2.1. ICD draft 5 và BOM 07 tại `392632d` đã đồng bộ theo D-V2-12. Mức strap trên mẫu còn `PENDING_HARDWARE`. |
| F04 | **PASS pin/net và tài liệu J_CART.** Tám circuit main ↔ J1 ↔ ICD khớp tại `6f008fa` và ICD draft 5 tại `392632d`. J_CART.3/.4/.6/.7 đến GPIO4/5/6/8, SCK/WS đi qua R2/R3 0 Ω, MCLK đi từ WROOM pad 12 đến J_CART.7 và TP8. J_CART.8 lấy 5 V lab từ J6 qua F1 và Q2, đến PCM1808 VCC và MCP6022 VDD qua J1.8. Hai hồi GND chung và J_CART.1 lấy 3V3 qua R5. J2 chia sẻ DIN nên chỉ lắp một cartridge khi tắt nguồn. Fixture 3,30 V cách ly AP2112, backfeed, trình tự rail và trace còn `PENDING_HARDWARE`. |
| F01 | **PASS đối chiếu tài liệu.** `75fa206` và `5f189b0` ghi J_CART ↔ J1 theo số circuit 1:1, 5 V chỉ chân 8 và BCLK ở chân 3. ICD quy định kiểm continuity, cách ly và đo từng hốc khi cartridge rời. Dây mẫu vẫn `PENDING_HARDWARE`. |
| F05–F07 | **PASS cập nhật tài liệu.** `75fa206` bổ sung công nghệ, điện áp, cực và footprint tụ vào BOM, tách số lượng dây một/hai đầu và trỏ về KiCad A1 đã merge. Xác nhận MPN, C hiệu dụng và lắp mẫu còn mở. |

Đã xem A1 tr. 1–4 và main V2 tr. 1–9 từ commit C. Cổng và nhãn `ADC_L` ở A1 tr. 3 cắt khung bản vẽ bên phải. KiCad cảnh báo annotation khi xuất netlist main V2. Trên bản sao trong run kiểm, đổi reference thực thể từ `J_CART` thành `J7` làm cảnh báo biến mất. Hai điểm cần C xử lý trước khi chốt bản vẽ. [Bằng chứng và lệnh tái lập](../handoff/v2_w4-review-fix-d.md)
