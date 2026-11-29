# Kiểm độc lập F1 MF-NSMF020X-2 cho 5V_ANA

**CONDITIONAL · MODEL_SIM.** Giữ Bourns MF-NSMF020X-2 theo D-V2-16. Dòng giữ ở 60 °C đạt yêu cầu với biên 1,5×. Điện áp tính ở tải 20 mA qua mốc R1max là **4,66280 V**. Ở góc nóng giả định 5 Ω, điện áp còn **4,60260 V** sau dự trù 25 mV. Nghiệm thu R ở 25/60 °C và xung bật nguồn còn `PENDING_HARDWARE`. [D-V2-16](../../../decisions/DECISIONS.md) · [Hồ sơ chọn F1](../power/f1_selection.md)

## Thông số từ datasheet

Dùng bản lưu `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/Bourns_MF-NSMF_v2-w2-f1-select.pdf`, Rev. AF 09/26 (chân tr. 12). Nguồn truy cập và bản lưu kiểm ngày **2026-11-29 ICT**. Chữ ký `%PDF-`, SHA256 `1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb`. Số trang tính từ trang đầu PDF. [Bourns MF-NSMF](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)

| Hạng mục | Giá trị của MF-NSMF020X | Vị trí trong PDF |
|---|---|---|
| Mã đặt hàng | 1206, biến thể X, `-2` là tape-and-reel | Tr. 7, *How to Order* và *Packaging Quantity* |
| Rmin và R1max | **0,60 Ω** và **3,3 Ω** tại 23 °C. Chú thích R1max quy định đo **1 giờ sau reflow**. Bản này chưa công bố giới hạn R1max sau trip. | Tr. 1, *Electrical Characteristics*, hàng `MF-NSMF020X` và chú thích `***` |
| I_hold / I_trip tại 23 °C | **0,20 A / 0,40 A**. Thử hold 30 phút trong không khí tĩnh theo quy trình hãng. | Tr. 1 cùng hàng, tr. 2 *Test Procedures and Requirements* |
| Vmax / Imax | **30 V / 60 A**. Imax là định mức dòng sự cố, tr. 2 ghép Vmax và Imax trong phép thử chu kỳ trip và chịu trip. | Tr. 1 cùng hàng, tr. 2 cùng bảng |
| Thời gian trip | **Tối đa 0,6 s ở 1,0 A**, Vmax, 23 °C, không khí tĩnh. Đường A điển hình ở 23 °C cho cỡ **0,1 s** tại dòng sự cố duy trì 0,9 A, đọc xấp xỉ trên lưới log. | Tr. 1, cột *Max. Time To Trip*, tr. 2 điều kiện thử, tr. 6 đường A |

Derating dòng giữ của đúng biến thể X, từ tr. 3 *Thermal Derating Table*. Datasheet chỉ có I_trip tại 23 °C, nên I_trip ở 60 °C là `BLOCKED` do thiếu dữ liệu hãng. Hệ số derating I_hold và thông số R1max không đủ để suy ra I_trip nóng hoặc R nóng. [Bourns, tr. 1–3](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)

| Nhiệt độ môi trường cục bộ (°C) | −40 | −20 | 0 | 23 | 40 | 50 | 60 | 70 | 85 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I_hold (mA) | 300 | 270 | 240 | 200 | 180 | 160 | **140** | 120 | 100 |

- **R tại 25 °C · CONDITIONAL.** 3,3 Ω thấp hơn tiêu chí 3,5 Ω **0,2 Ω** ở phép so số. Điểm đo hãng là 23 °C sau reflow. Xác nhận bằng đo Kelvin trên mẫu ở 25 °C.
- **R tại 60 °C · PENDING_HARDWARE.** 5 Ω là trần sàng lọc D-V2-16. Bảng dòng giữ tại 60 °C cung cấp biên dòng, còn điện trở tại nhiệt độ này cần đo riêng.
- **Dòng giữ tại 60 °C · PASS theo bảng hãng.** 140 mA bằng 70% mức 23 °C, gấp **7×** tải đỉnh 20 mA (dư **120 mA**) và **4,67×** yêu cầu có biên 30 mA (dư **110 mA**). [Tiêu chí D-V2-16](../power/f1_selection.md#yêu-cầu-điện) · [Bourns, tr. 3](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)

## Inrush và nguy cơ trip giả

Đối chiếu ca lịch sử tại **5,00 V**, **C = 11,2 µF** đã xả, dây vòng **0,50 Ω**, Q2 **0,06 Ω** dẫn tức thời, tải IC ngắt trong mô hình. Với nguồn áp bước, `I(t) = (5/R) × exp(−t/(RC))`. Với nguồn giới hạn lý tưởng, dòng bằng mức CC tới khi điện áp trên tụ đạt `5 − I_CC × R`, rồi giảm theo RC. Netlist A1 xác nhận C4/C5/C9/C10 trực tiếp trên rail. [Netlist A1](../../../hardware/schematic/cartridge_a1/cartridge_a1.net) · [Handoff ca inrush lịch sử](../../../reports/handoff/v2_w2-xcheck-5v.md)

| Ca | Đỉnh | Thời gian >0,40 A (mốc I_trip tại 23 °C) | ∫I²dt (A²·s) |
|---|---:|---:|---:|
| CC 100 mA, F1 5 Ω | 0,100 A | 0 | 5,289×10⁻⁶ |
| Nguồn áp lý tưởng, F1 5 Ω | 0,899 A | 50,45 µs | 2,518×10⁻⁵ |
| Nguồn áp lý tưởng, R1max 3,3 Ω | 1,295 A | 50,80 µs | 3,627×10⁻⁵ |
| Nguồn áp lý tưởng, Rmin 0,60 Ω | 4,310 A | 30,89 µs | 1,207×10⁻⁴ |
| FT-2R CC lý tưởng 30 mA, Rmin 0,60 Ω | 0,030 A | 0 | 1,674×10⁻⁶ |

- **100 mA giới hạn lý tưởng.** Ca 5 Ω ở CC khoảng 498 µs. 100 mA thấp hơn I_hold ở 60 °C **40 mA**, nên mô hình cho nguy cơ trip giả thấp. Ở 85 °C, 100 mA bằng I_hold nên biên này về 0.
- **0,9 A từ nguồn áp lý tưởng.** Đỉnh vượt I_trip công bố tại 23 °C, nhưng thời gian trên 0,40 A chỉ khoảng 50 µs, ngắn hơn khoảng ba bậc độ lớn so với đường trip điển hình ở 0,9 A duy trì. Đây là dấu hiệu nguy cơ thấp cho một lần nạp ở điều kiện mô hình. Góc R thấp cho đỉnh lớn hơn, nên cần ghi trace cả trên mẫu R thấp. Datasheet thiếu thời gian trip tối thiểu theo nhiệt độ và giới hạn I²t xung lặp. Đường A và điểm tối đa 0,6 s không bảo đảm miễn trip. [Bourns, tr. 1–3, 6](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)
- **FT-2R thực tế.** Dùng CH2 5,00 V / 30 mA. Giới hạn dòng nguồn làm nhiệm vụ bảo vệ chập cho fixture. Xác nhận bằng trace dòng/áp từ lúc bật, gồm đỉnh do tụ ngõ ra nguồn trước khi CC đáp ứng, nhiệt độ 60 °C và các lần bật gần nhau. Mô hình bỏ qua ramp, diode/Q2 lúc mở, ESR/ESL, tải khởi động ADC và tích nhiệt. [FT-2R r2](../../../hardware/breadboard/fixture_two_rail.md)

## Điện áp tối thiểu tại VCC PCM1808

Lấy CH2 trước dây là 4,75 V dưới tải, R vòng ngoài F1/Q2 là 1,00 Ω, C = 11,2 µF, tải 14,2 → 20 mA. Dùng Q2 60 mΩ theo điểm thử 25 °C, VGS = −4,5 V của AOS và 120 mΩ làm giả định góc nóng. PCM1808 VCC khuyến nghị 4,50–5,50 V. Mục tiêu thiết kế là 4,60 V sau dự trù thêm 25 mV. [AOS Rev. 3.1 tr. 2–3](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) · [TI SLES177B tr. 4 §6.3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

Tính `V∞ = V_CH2 − I_đỉnh × (R_vòng + R_F1 + R_Q2)`. Điện áp trong xung là `V(t) = V∞ + (V_DC − V∞) × exp(−t/(R_tổng C))`, giảm đơn điệu tới đáy xác lập. [Python độc lập](../../../simulation/python/xcheck_5v/f1_verify.py)

| Ca F1 | DC 14,2 mA | 100 µs tại 20 mA | Đáy xác lập 20 mA | Đáy trừ dự trù 25 mV |
|---|---:|---:|---:|---:|
| 3,30 Ω, R1max hãng tại 23 °C | 4,68809 V | 4,66606 V | **4,66280 V** | 4,63780 V |
| 3,50 Ω, tiêu chí ở 25 °C | 4,68525 V | 4,66253 V | 4,65880 V | 4,63380 V |
| 5,00 Ω, tiêu chí ở 60 °C | 4,66310 V | 4,63585 V | **4,62760 V** | **4,60260 V** |

Chín điểm DC, xung và xác lập khớp CSV default với sai lệch tối đa **8,89×10⁻¹⁶ V**. Giá trị **4,636 V** trong D-V2-16 là xung 100 µs đã làm tròn tại góc nóng. Đáy xác lập ở góc này sau dự trù còn dư **2,6 mV** tới sàn thiết kế, tương đương **0,13 Ω** so với ngân sách R_F1 tối đa **5,13 Ω** ở cùng góc. [Run default](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json>) · [Kết quả độc lập](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225124Z_V2_W2_F1_VERIFY_a/results.json>)

Giữ `CONDITIONAL` tới khi có lô đúng mã, đo Kelvin đạt 3,5 Ω ở 25 °C và 5 Ω ở 60 °C, đồng thời trace FT-2R chứng minh biên VCC trong vận hành và xác nhận startup/CC trước A-B01. Nếu fixture có thể làm F1 trip trong sử dụng, đo lại R sau trip và hồi phục để áp dụng cùng ngưỡng. [Handoff kiểm độc lập](../../../reports/handoff/v2_w2-f1-verify.md)
