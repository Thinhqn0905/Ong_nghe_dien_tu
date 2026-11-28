# Đối chứng độc lập đường 5V_ANA của main V2

**Superseded cho cấu hình F1 và giới hạn dòng bench bởi D-V2-16.** Kết quả quét dưới đây giữ theo baseline `fab47cc55d2432fd7a60feff0c9974de44c625c3` để đối chiếu lịch sử. Tái lập script `simulation/python/xcheck_5v/run.py` với BOM/netlist của baseline đó. Cấu hình main và giới hạn CH2 hiện hành theo [D-V2-16](../power/f1_selection.md).

**CONDITIONAL · MODEL_SIM.** PCM1808 quyết định đáy nguồn 4,50 V tại chân IC. Nếu nguồn lab đặt 4,75 V trước dây, điện trở vòng dây 1 Ω và dự trù Q2 60 mΩ, F1 phải ≤16,80 Ω ở 14 mA hoặc ≤11,44 Ω khi tải 20 mA kéo dài. Đây là ngân sách ở biên 0 mV. Dùng điện trở F1 lớn nhất ở điều kiện làm việc và trừ thêm biên nguồn, tiếp xúc và gợn thực tế trước khi chốt MPN. MCP6022 nằm trong dải áp ở mọi ca vận hành bình thường đã quét.

## Đầu vào và vị trí đo

- D-V2-12 và netlist main xác nhận J6.1 → F1 → **D** của Q2 (chân 3). **S** (chân 2) → TP9/J_CART.8, nối 1:1 với J1.8 trên cartridge. **G** (chân 1) về GND qua R26 10 kΩ. Diode thân có anode D và cathode S. J6.2 và J_CART.2/.5 về GND. [Netlist main](../../../hardware/schematic/stethoscope_v1/stethoscope_v1.net) · [Netlist cartridge](../../../hardware/schematic/analog_v2/analog_v2.net) · [AOS AO3401A, Rev. 3.1, tr. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)
- Dòng 14 mA DC theo brief. Run còn lưu 14,2 mA theo ngân sách D-V2-10. Xung dòng tổng 14 → 20 mA (bước **+6 mA**) có độ rộng 10 µs, 100 µs, 1 ms và 10 ms do worker chọn để thăm dò. Đây là tải mô hình, kể cả với ADC slave 16 kHz. [Ngân sách nguồn](../../../hardware/handoff/09_power_budget.md) · [TI SLES177B, tr. 6 §6.5](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Microchip DS20001685F, tr. 3 §1](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf)
- BOM tại baseline ghi `MAIN_F1` 1206 với định mức giữ 0,10 A và MPN chờ chọn. Quét **0,5 / 2 / 5 / 10 / 15 / 20 Ω**, nhãn `DESIGN_ASSUMPTION`. Nguồn trước dây 4,75 / 5,00 / 5,25 V. Quét điện trở nối tiếp ngoài F1/Q2 **0,1 / 0,5 / 1 Ω** gồm dây cấp/hồi, tiếp xúc và mạch, chia đều trước J6 và sau TP9 để báo các nút riêng. Khi đo được 4,75 V ngay tại J6 dưới tải, dùng mức đó cho J6 và chỉ trừ phần điện trở sau J6. [Handoff lần quét](../../../reports/handoff/v2_w2-xcheck-5v.md)
- R26 giữ gate xấp xỉ 0 V ở DC, nên `V_GS = −V_S = −V_TP9`, xấp xỉ −VIN khi sụt áp nhỏ. AOS tr. 2 cho 47 mΩ typ / 60 mΩ max tại −4,5 V, −3,5 A, Tj = 25 °C. Dùng 60 mΩ khi độ lớn VGS ≥4,5 V và 85 mΩ từ điểm −2,5 V (−2,5 A) cho các ca thấp hơn trong miền đã quét. Đây là dự trù từ bảng hãng ở điều kiện thử khác tải 14–20 mA. Tr. 3 Hình 5 là đường điển hình. 120 mΩ là ca nhạy nhiệt giả định, vì số max 75 mΩ tại 125 °C của bảng hãng ứng với −10 V. [AO3401A tr. 2–3](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)

## DC và xung sau khi đã lên nguồn

Với dòng đường cấp I, `V_IC = V_lab − I(R_F1 + R_Q2 + R_vòng)`. Mỗi linh kiện có `ΔV = I·R` và `P = I²R`. Trong xung, tụ cấp phần chênh ban đầu. Với giả định R cố định cho từng ca, dòng đường cấp cuối xung là `14 mA + 6 mA × [1 − exp(−t/(R_tổng C))]`. Điện áp giảm đơn điệu đến cuối xung trong mô hình RC. Miền vận hành chung tại chân IC **4,50–5,50 V** lấy từ PCM1808 VCC 4,50–5,50 V và MCP6022 VDD 2,50–5,50 V. Kiểm dải này chỉ xét mức áp nguồn. [TI SLES177B tr. 4 §6.3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Microchip DS20001685F tr. 3 §1, bảng Power Supply](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf)

| R F1 / dây vòng | Tải tại nguồn lab 4,75 V | Sụt F1 / Q2 | TP9/J_CART.8 | Chân IC | PCM1808 |
|---|---|---:|---:|---:|---|
| 5 / 0,5 Ω | 14 mA DC | 70,000 / 0,840 mV | 4,67566 V | 4,67216 V | PASS |
| 5 / 0,5 Ω | 20 mA xác lập | 100,000 / 1,200 mV | 4,64380 V | 4,63880 V | PASS |
| 15 / 1 Ω | 14 mA DC | 210,000 / 0,840 mV | 4,53216 V | 4,52516 V | PASS |
| 15 / 1 Ω | 20 mA xác lập | 300,000 / 1,700 mV | 4,43830 V | 4,42830 V | FAIL |
| 20 / 1 Ω | 14 mA DC | 280,000 / 1,190 mV | 4,46181 V | 4,45481 V | FAIL |
| 20 / 1 Ω | 20 mA xác lập | 400,000 / 1,700 mV | 4,33830 V | 4,32830 V | FAIL |

Ca 5 Ω / 0,5 Ω cho `V_GS = −4,67566 V` ở 14 mA. Công suất F1/Q2 là 0,980 mW/11,76 µW ở DC và 2,000 mW/24,00 µW ở 20 mA xác lập. Với 11,2 µF, xung 10/100/1000 µs ở ca này cho đáy lần lượt 4,66721/4,64550/4,63880 V. Với F1 15 Ω và dây 1 Ω, 10 µs cho 4,51960 V và 100 µs cho 4,48370 V. Góc 20 Ω/1 Ω với RQ2 giả định 120 mΩ cho đáy 4,45432 V DC và 4,32760 V khi xung đủ dài. Mốc trần trong mô hình RC tại VIN lớn nhất là 5,25 V khi không tải. [CSV DC, run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/dc.csv>) · [CSV xung, run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/pulse.csv>)

## Cắm J6 khi tụ đã xả

C4 0,1 µF, C5 1 µF, C9 0,1 µF và C10 10 µF đều nối trực tiếp từ 5V_ANA về GND, tổng **11,2 µF danh định** (56 µC và 140 µJ tại 5 V). Sweep 5,6/11,2/13,44 µF để kiểm độ nhạy. C3 47 µF ở VMID sau R4 10 kΩ, với R5 10 kΩ về GND. C3 thêm khoảng 0,50 mA ban đầu, giảm về 0,25 mA theo hằng số thời gian 235 ms với nguồn 5 V lý tưởng. C14 10 µF thuộc ADC_VREF và C11/C12 thuộc 3V3_CART. Dòng nạp nội và dòng khởi động ADC/op-amp cần đo. [Netlist cartridge](../../../hardware/schematic/analog_v2/analog_v2.net)

Mô hình dùng nguồn bước áp và bỏ tải IC khi nạp. Kịch bản kênh Q2 đóng ngay dùng RQ = 60 mΩ. Kịch bản chỉ qua diode dùng Vf = 0,7 V cố định, dựa vào điểm typ ở 1 A của AOS. Trạng thái thật bắt đầu qua diode rồi chuyển sang kênh theo điện áp S/G và động học cổng. Hai kịch bản dùng để ước lượng độ nhạy, chưa xác lập bao đỉnh thực tế. Với `V′ = VIN − Vf` và R tương ứng kịch bản, `I0 = V′/R`. Nếu đặt CC lý tưởng, `Ipk = min(I0, I_CC)`. Tụ nạp tuyến tính đến khi `Vc = V′ − Ipk·R`, sau đó chuyển sang đuôi hàm mũ. Tích phân `I²t = Ipk²(t_CC + RC/2)` qua toàn bộ xung nạp. Công suất tức thời kênh Q2 và F1 lấy I²R, công suất qua diode lấy Vf·I. [AOS tr. 2, tr. 3 Hình 6, tr. 4 Hình 9–11](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)

| 5,00 V · 11,2 µF · R F1 / dây | Kịch bản | Đỉnh I | Đỉnh F1 / Q2 | I²t (A²·s) | Tới 4,50 V |
|---|---|---:|---:|---:|---:|
| 5 / 0,5 Ω | Kênh, nguồn áp lý tưởng | 0,899 A | 4,04 W / 48,5 mW | 2,52×10⁻⁵ | 143 µs |
| 5 / 0,5 Ω | Diode, nguồn áp lý tưởng | 0,782 A | 3,06 W / 0,547 W | 1,88×10⁻⁵ | Tiệm cận 4,30 V |
| 5 / 0,5 Ω | Kênh, CC 100 mA | 0,100 A | 50,0 mW / 0,60 mW | 5,29×10⁻⁶ | 504 µs |
| 5 / 0,5 Ω | Diode, CC 100 mA | 0,100 A | 50,0 mW / 70,0 mW | 4,51×10⁻⁶ | Tiệm cận 4,30 V |
| 5 / 0,5 Ω | Kênh, CC 50 mA | 0,050 A | 12,5 mW / 0,15 mW | 2,72×10⁻⁶ | 1,008 ms |
| 0,5 / 0,1 Ω | Kênh, nguồn áp lý tưởng | 7,58 A | 28,7 W / 3,44 W | 2,12×10⁻⁴ | 17,0 µs |
| 20 / 1 Ω | Kênh, nguồn áp lý tưởng | 0,237 A | 1,13 W / 3,38 mW | 6,65×10⁻⁶ | 543 µs |

Giới hạn dòng lab ngoài đời phụ thuộc tụ ngõ ra, băng thông CC, dây, độ dốc nguồn và bounce đầu cắm. RLC/ESR, vòng gate và trạng thái tuyến tính Q2 có thể đổi cả đỉnh lẫn thời gian. Việc F1 sống qua xung lặp và Q2 nằm trong SOA chờ MPN, dạng xung và điều kiện nhiệt. Các mức CC trong bảng là giả định nguồn lab của lần đối chứng lịch sử. [CSV inrush, run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/inrush.csv>) · [PDF một trang](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/xcheck_5v.pdf>)

## Cắm ngược J6

| Ca tại nguồn −5,00 V | VG / VS (thân) / VD | VGS / VGD / VDS | Dòng ngược |
|---|---|---|---|
| Tụ xả, ngay sau bước lý tưởng, bỏ ký sinh | 0 / 0 / −5,00 V | 0 / +5,00 / −5,00 V | Diode thân phân cực ngược, kênh tắt |
| Tụ xả, proxy sau xác lập, chỉ có đường hồi R4+R5 20 kΩ | 0 / −0,02 đến −0,10 / ≈−5,00 V | +0,02 đến +0,10 / ≈+5,00 / ≈−4,98 đến −4,90 V | 1 µA @25 °C hoặc 5 µA @55 °C dùng làm dòng thử proxy |
| Tụ giữ +5,00 V, mốc điện áp hở trước khi dòng ổn định | 0 / +5,00 / −5,00 V | −5,00 / +5,00 / −10,00 V | Kênh có thể mở dù diode ngược. Proxy thuần R 1,80 A với F1 5 Ω và dây 0,5 Ω nếu nguồn đảo hấp thụ dòng. |

Trong ca nguội, `VD − VS < 0`, VGS xấp xỉ 0 hoặc hơi dương. Ứng suất tĩnh mô hình thấp hơn giới hạn 12 V ở gate-source và 30 V ở drain-source. AOS công bố IDSS max ở VGS = 0 V và VDS = −30 V. Các giá trị 1/5 µA là dòng thử cho mô hình, lấy từ thông số tại điểm đo hãng. Điện áp rail âm trong bảng là kết quả proxy 20 kΩ. Clamp IC và cấp 3V3/I²S có thể thay đường hồi. Nếu đảo cực khi tụ còn điện hoặc khi rail bị giữ dương qua nguồn khác, dòng có thể đi **S→D** qua kênh. Proxy 1,80 A dùng chênh áp hở chia tổng R trong giả định nguồn đảo hấp thụ dòng. Dòng thực, điện áp trên kênh và thời gian xả phụ thuộc mạch. [AOS AO3401A tr. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) · [CSV đảo cực](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/reverse.csv>)

## Đối chiếu với Codex-C

`BLOCKED` chờ báo cáo cuối có điều kiện và kết quả kiểm được. Các số Python dưới đây là mốc đối chiếu, tính trước khi đọc kết quả của C. Khi có bản cuối, dùng cùng vị trí VIN/TP9/IC, điện trở, tải, tụ hiệu dụng, cạnh nguồn, cửa sổ đo và điểm CC trước khi tính chênh lệch.

| Đại lượng / điều kiện mốc | Python | C | Sai lệch | Kết luận |
|---|---:|---|---|---|
| C trực tiếp của cartridge trần | 11,2 µF | PENDING | — | Chờ bản cuối |
| DC 14 mA, 4,75 V, F1 5 Ω, dây 0,5 Ω, tại TP9 / IC | 4,67566 / 4,67216 V | PENDING | — | Chờ bản cuối |
| Xung 100 µs 14→20 mA, cùng cấu hình, tại IC | 4,64550 V | PENDING | — | Chờ bản cuối |
| Inrush 5,00 V, F1 5 Ω, dây 0,5 Ω, kênh dẫn ngay, không CC | 0,899 A | PENDING | — | Chờ bản cuối |
| Inrush cùng cấu hình, CC 100 mA, đỉnh / I²t | 0,100 A / 5,29×10⁻⁶ A²·s | PENDING | — | Chờ bản cuối |
| Đảo −5 V nguội, proxy AOS 25/55 °C | 1/5 µA theo điều kiện test hãng | PENDING | — | Chờ bản cuối |
