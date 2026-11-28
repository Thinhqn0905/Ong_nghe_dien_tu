# HISTORY — không dùng

D35 áp dụng RC R14/C6 + SW2 và brownout nội. Hồ sơ dưới đây ghi phương án cũ theo revision đã thử. [Phương án hiện hành](reference_circuits.md)

Dùng tham số này cho nhánh thử **TL431ACDR + LM393DR** và nhánh dự phòng **LM385B-1.2 + LM393DR**. Nguồn cấp và nguồn được giám sát là **3V3 tại WROOM**. Tính toán dùng mô hình tĩnh `DERIVED` và ước lượng RC. Đánh dấu mô hình LTspice tự xây là behavioral khi dùng các giả định dưới đây. Chưa có bao đặc tính bảo đảm cho cả mạch, đặc biệt lúc nguồn thấp và khi sụt ngắn. [Lựa chọn và nguồn mua](reset_alt_selection.md)

## Đấu nối mẫu thử

| Nút | Kết nối |
|---|---|
| Nguồn | LM393DR TI chân 8 VCC → 3V3, chân 4 GND, bypass 100 nF sát IC. TL431ACDR SOIC-8 có cathode 1 nối REF 8 thành nút K, anode 2/3/6/7 → GND, 4/5 NC. Rbias 220 Ω ±1% từ 3V3 → K. Chừa K và VREF cho probe trở kháng cao. |
| Chuẩn áp dự phòng | Đổi shunt sang TI LM385BLPR-1-2, LP TO-92. Hình package và tên chân chỉ ra pin 1 anode → GND, pin 2 cathode → K và pin 3 NC. Mô tả chức năng ở cột Description tr.3 của TI đảo vai trò anode/cathode so với chế độ shunt tr.7. Xác nhận cực bằng fixture giới hạn dòng và đo K≈1,235 V trước khi ghép mẫu. Rbias đổi thành 1,50 kΩ ±1%. |
| VREF | Ở nhánh chính, K → RA=2,00 kΩ (hai 1 kΩ nối tiếp) → VREF → RB=1,00 kΩ → GND. Nhánh dự phòng dùng RA=500 Ω (hai 1 kΩ song song), RB giữ 1,00 kΩ. Điện trở nhánh chuẩn ±1%. VREF danh định xấp xỉ 0,832 V chính hoặc 0,823 V dự phòng. |
| S và GOOD | 3V3 → RT → S → Rbot=3,30 kΩ → GND. RT mẫu thử là 7,5 kΩ + trimmer 5 kΩ mắc kiểu rheostat, nối wiper vào một đầu. Kênh A của LM393 nhận S ở pin 3 IN+, VREF ở pin 2 IN− và đưa GOOD ra pin 1 OUT. Rg=4,70 kΩ kéo GOOD lên 3V3. Rh=1,00 MΩ từ GOOD về S tạo hồi tiếp dương. GOOD kéo thấp khi rail dưới ngưỡng. Mặc định các R cố định trong mô hình ±1% trừ điện trở fixture được chỉnh. |
| TD và xả | GOOD → 47 kΩ → TD, TD → 1 µF → GND. Song song đường 47 kΩ, nối TD → 1,2 kΩ → anode BAT54S diode 1, cathode → GOOD. Pin 1 anode, 3 cathode của diode 1, 2 NC. Khi GOOD hạ, diode dẫn để xả TD. Khi GOOD lên, diode phân cực ngược và TD nạp qua 47 kΩ. |
| RESET_N/EN | Kênh B của LM393 nhận TD ở pin 5 IN+, VREF ở pin 6 IN− và đưa EN ra pin 7 OUT. Kéo EN lên 3V3 bằng 10 kΩ ±1%. Không dùng R13 (đã bỏ khỏi schematic), C_EN DNP ban đầu. Nút RESET và ngõ drain/collector hở kéo trực tiếp EN xuống GND. Nút tay hoạt động độc lập với bộ định thời, nhả nút có thể nhả EN ngay nếu B đã nhả. |

Nguồn sơ đồ chân và đặc tính. [TI TL431 tr.4, 9](https://www.ti.com/lit/ds/symlink/tl431.pdf) · [TI LM385B tr.3, 5, 7](https://www.ti.com/lit/ds/symlink/lm385-1.2.pdf) · [TI LM393 tr.3, 8, 10](https://www.ti.com/lit/ds/symlink/lm393.pdf) · [Diodes BAT54S tr.1–2](https://www.diodes.com/datasheet/download/BAT54S.pdf) · [Nexperia BAT54S tr.1, kiểm chéo số chân](https://assets.nexperia.com/documents/data-sheet/BAT54S.pdf?215=)

## Ngưỡng, hysteresis và dòng

| Tham số | Chính TL431ACDR | Dự phòng LM385B-1.2 | Căn cứ và giới hạn |
|---|---:|---:|---|
| Điện áp K min/typ/max tại 25 °C | 2,470 / 2,495 / 2,520 V | 1,223 / 1,235 / 1,247 V | `SOURCE_REPORTED`. TL431AC đo tại IKA=10 mA, VKA=Vref. IC mẫu chạy dòng thấp hơn. LM385B tại IZ(min)–20 mA. |
| Dòng shunt tối thiểu để ổn áp | 0,6 mA max của Imin | 15 µA max của IZ(min) | `SOURCE_REPORTED`, TL431 tr.9 và LM385B tr.5. Cận dòng tính tại rail 3,0 V là 1,167 mA (chính) / 0,315 mA (dự phòng). Đây là dự trữ dòng shunt, xem giới hạn VCC reset bên dưới. |
| Ngưỡng rơi chưa chỉnh min/typ/max ở 25 °C | 2,9078 / 3,0474 / 3,1912 V | 2,9316 / 3,0487 / 3,1679 V | `DERIVED / FAIL` với bộ R ±1%, RT hiệu dụng 8,87/9,00 kΩ. Chỉ dùng để sàng lọc sai số. |
| Ngưỡng tăng chưa chỉnh min/typ/max ở 25 °C | 2,9299 / 3,0732 / 3,2195 V | 2,9542 / 3,0749 / 3,1964 V | `DERIVED / FAIL` theo tiêu chí 3,135 V max. Hồi tiếp từ GOOD, độc lập khỏi nút EN. |
| Hysteresis chưa chỉnh min/typ/max ở 25 °C | 21,7 / 25,8 / 28,8 mV | 22,2 / 26,2 / 29,0 mV | `DERIVED`, chênh Vrise−Vfall trên cùng corner. |
| RT cho chỉnh lý tưởng Vfall=3,045 V tại 25 °C | 8,393–9,360 kΩ | 8,606–9,390 kΩ | `DERIVED`. Quét lại sau khi đo mẫu. Dải trimmer có dự trữ cho sai số R 7,5 kΩ. |
| Vrise sau chỉnh lý tưởng | 3,0669–3,0737 V | 3,0674–3,0738 V | `DERIVED / PROVISIONAL`. Còn ≥61 mV đến 3,135 V trên phép tính tại 25 °C. Vfall đặt 3,045 V có 45 mV so với sàn MCU. Chưa trừ sai số đo/PDN và trôi nhiệt. |
| Biên trường hợp chưa chỉnh khi thêm offset toàn dải | Vfall 2,862–3,238 V, Vrise 2,881–3,267 V | Vfall 2,916–3,183 V, Vrise 2,936–3,212 V | `DERIVED / FAIL`. Dải IC 0…70 °C. Giá trị dự phòng chưa cộng trôi nhiệt chuẩn áp vì datasheet chỉ cho typ, nên không dùng làm bao đảm bảo. |
| Dòng tĩnh 3V3 lúc EN nhả | ~4,38 mA typ | ~2,09 mA typ | `DERIVED / PROVISIONAL`. Kể Rbias, LM393 0,45 mA typ tại 5 V và dòng cầu chia S. Stress 8,12/4,40 mA dùng rail 3,6 V và 2,5 mA LM393 max tại 30 V, không phải spec 3,6 V. Khi kéo thấp cả GOOD và EN, cộng gần 1,0 mA tại 3,3 V. |
| Kiểu RESET_N và VCC tối thiểu hợp lệ | Open-collector active-low. VCC tối thiểu bảo đảm của toàn mạch **BLOCKED**. | Như nhánh chính. | LM393 TI tr.8 có VOL điển hình 130 mV và max 400 mV (25 °C), 700 mV (toàn dải) với IOL=4 mA, VID=−1 V, bảng ở VCC=5 V. Tải EN ≤0,364 mA tại 3,6 V/Rmin, vẫn cần kiểm VOL ở 3,0–3,6 V và overdrive thấp. |

Giả định độ nhạy cho LM393DR là VOS ±5 mV/±9 mV, dòng bias mỗi input 0–250/400 nA đi ra khỏi chân vào nút. VREF chịu dòng hai ngõ IN−. Bảng LM393 tr.8 lấy 5 V, riêng hàng offset ghi 5–30 V, nên các cận dùng ở 3V3 là cận khảo sát. TL431 dùng thêm ngân sách ±5 mV cho dòng vận hành khác 10 mA và ±25 mV khi thêm độ lệch nhiệt tr.9. LM385B cộng ±1,5 mV do thay đổi dòng theo tr.5, hệ số nhiệt ±20 ppm/°C chỉ là typ. Dòng rò hiệu dụng ở GOOD quét ±1 µA. Không thay bằng thông số của LM393B hoặc LM393A. [TI LM393](https://www.ti.com/lit/ds/symlink/lm393.pdf) · [TI TL431](https://www.ti.com/lit/ds/symlink/tl431.pdf) · [TI LM385B](https://www.ti.com/lit/ds/symlink/lm385-1.2.pdf)

Sau khi chỉnh ở 25 °C, riêng phép bao độ nhạy của sai khác offset ±(5+9) mV quy đổi qua gain khoảng 3,7 có thể tạo dịch chuyển 52 mV. Mức này đã lớn hơn biên 45 mV ở cạnh rơi, trước khi cộng drift chuẩn áp hoặc điện trở. Cần đo trôi trên mẫu chạy 3V3 để thu hẹp bao, dù mẫu qua sàng lọc ở 25 °C.

Tại điểm chuyển, đặt `s = VREF + VOS` với VREF đã gồm tải bias. KCL là `(VDD−s)/RT+(GOOD−s)/Rh+Ibias = s/Rbot`. Khi tăng, `GOOD=VOL_A`. Khi rơi, GOOD bị kéo về cùng rail qua Rg và chịu tải Rh, vì vậy giải thêm KCL tại GOOD thay vì coi GOOD là nguồn lý tưởng. Dòng chuẩn tính theo `(VDD−VK)/Rbias−VK/(RA+RB)`. Điện áp hiệu lực của LM393 phụ thuộc common-mode. Theo điều kiện bảo thủ `VCC−2 V`, cần ít nhất xấp xỉ 2,9 V để VREF nằm trong vùng này nếu chuẩn áp đã ổn định. Dùng mốc này để đặt điểm sweep. Mạch có thể nhả sớm lúc khởi động khi cả hai đầu vào mất common-mode hoặc VREF chưa ổn định.

## Thời gian giữ và các tình huống Codex-C cần quét

- Khi GOOD đã nhả và TD bắt đầu thấp, dùng `t = τ ln[(V∞−VTD,0)/(V∞−VREF)]` với `τ ≈ (47 kΩ+4,7 kΩ) × Ceff`. Mô hình trên plateau 3,135–3,6 V, R ±1%, Ceff 0,8–1,2 µF, ngưỡng B 0,79–0,87 V và TD ban đầu 0,13 V cho **8,64 / 12,94 / 17,71 ms** (min/typ/max của sweep). TD còn 0,70 V cho **1,29 / 2,69 / 4,53 ms**. Dùng điện áp đầu cuối thực trong LTspice để tính, vì Rh và dòng rò diode làm đổi V∞. Cố định TD ở giá trị thấp trong mỗi lần khởi động chỉ là trường hợp đối chứng.
- Khi rail tụt, A kéo GOOD xuống, D xả TD, B chỉ kéo EN thấp khi TD qua ngưỡng. D có Vf max 0,32 V tại 1 mA và 0,40 V tại 10 mA ở 25 °C cho linh kiện Diodes. Nếu GOOD ở 0,70 V, đoạn xả nhanh qua diode có thể kết thúc trên ngưỡng B. Cần tính cả phần đuôi xả qua 47 kΩ. Dòng xả qua R 1,2 kΩ và dòng Rg cho ước lượng tổng dưới 4 mA ngay cả khi TD=3,6 V và dùng Rmin ±1%, trước khi tính dòng phụ rất nhỏ của Rh và 47 kΩ. Giới hạn tassert vẫn **BLOCKED** theo quá trình xả, overdrive, nguồn thấp và nhiệt độ. Thời gian comparator 1,3 µs typ của TI tr.10 tại 5 V, bước 100 mV/overdrive 5 mV, không dùng thay thời gian toàn nhánh.
- Giữ RC-only và MAX809T làm đối chứng của SIM02. Quét ramp 0,1/1/10/50/100/500 ms, ramp phi tuyến, giữ plateau 2,2–2,99 V lâu hơn thời gian nạp, dừng ở 3,135 V, power cycle nhanh, sụt tải và brownout nhiều biên độ/độ rộng, nhiễu quanh hai ngưỡng. Tách nguồn thực tại WROOM khỏi node cấp comparator nếu có sụt trace. Bắt buộc thử trạng thái mất kiểm soát ở VCC thấp theo cả hai khả năng OUT Hi-Z hoặc kéo thấp, và tắt diode trong một đối chứng. Ghi `V(3V3_WROOM)`, `V(K)`, `V(VREF)`, `V(S)`, `V(GOOD)`, `V(TD)`, `V(EN)`, dòng sink/xả và thời điểm các cạnh. Quét C_EN DNP có ký sinh, thêm 1 nF nếu cần lọc. Dùng EN ≤0,25×VDD, EN ≥0,75×VDD và chỉ tiêu timing 50 µs. Khảo sát ưu tiên phát hiện nhả EN trước 3,0 V, không nhả ở 3,135 V hoặc không tái reset sau sụt đủ lâu. [WROOM tr.27–28](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Timing Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing)

## Đối chứng monolithic TPS389001DSER

Để so với mạch rời trong mô phỏng, TPS389001DSER có SENSE/GND/MR/VDD/CT/RESET ở pad 1/2/3/4/5/6. Dùng MR nối VDD nếu không đưa nút vào MR, VDD bypass 100 nF, RESET open-drain → EN qua jumper 0 Ω, pull-up EN 10 kΩ, không có R13. Nút kéo trực tiếp EN sẽ không kích timer, nút nối MR sẽ kích timer. DSE WSON-6 và nguồn mua ngoài D29, giữ cấu hình đối chứng. [TI tr.3, 5, 11, 13](https://www.ti.com/lit/ds/symlink/tps3890.pdf)

| Đại lượng | Tham số |
|---|---|
| SENSE và cầu chia | 1,15 V danh định chiều xuống ±1%, hysteresis 0,325 / 0,575 / 0,825% của Vfall. R trên 16,6 kΩ và R dưới 10 kΩ, đều ±0,1%. Quét ±100 nA SENSE như budget khảo sát theo điểm đo 5 V. Cộng sai số dòng bằng `±Rtrên×ISENSE`. |
| Ngưỡng quy đổi rail min/typ/max | Vfall **3,0230 / 3,0590 / 3,0951 V**. Vrise **3,0328 / 3,0766 / 3,1206 V** với bao bảo thủ cộng hysteresis vào Vfall. Biên 23,0 mV trên VDD min và 14,4 mV dưới đáy rail, chưa trừ sụt trace hay ngân sách nhiễu. |
| Timing | CT 10 nF ±10% tới GND. Thành phần nạp **7,80–15,77 ms**, danh định tổng **10,72 ms** có tPD(r)=25 µs typ. tPD(f)=18 µs typ tại 3,3 V với 5% overdrive và CT hở. Bảng chỉ cho typ. Ngưỡng CT 1,17/1,23/1,29 V và dòng nạp 0,90/1,15/1,35 µA. |
| Dòng và ngõ ra | IDD 2,09 µA typ, max 3,72 µA (−40…+85 °C) hoặc 5,8 µA toàn dải tại 3,3 V, không tải RESET. Thêm ~124 µA cầu chia tại 3,3 V. Rò open-drain ≤250 nA ở điều kiện TI. VPOR 0,8 V tại sink 15 µA, VOL≤0,2 V. Kiểm riêng tải pull-up 10 kΩ ở 0,8–1,5 V. Từ 1,5 V có VOL≤0,25 V tại 0,4 mA theo bảng. |
