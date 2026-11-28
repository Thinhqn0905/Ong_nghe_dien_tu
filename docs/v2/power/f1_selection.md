# Chọn F1 cho đường 5V_ANA của FT-2R

**CONDITIONAL · MODEL_SIM.** D-V2-16 chọn **Bourns MF-NSMF020X-2**, PTC 1206, cho main V2. Với đường hồi và cấp cộng lại 1 Ω, F1 đạt tiêu chí nóng 5 Ω và nguồn thực tại cọc CH2 là 4,75 V dưới tải, VCC PCM1808 tối thiểu **4,66310 V ở 14,2 mA** và **4,62760 V ở tải đỉnh 20 mA xác lập**. Giữ FT-2R đặt **5,00 V / 30 mA**. Mô hình đạt biên thiết kế tại 4,75 V nên chưa cần thêm yêu cầu tối thiểu 4,90 V. Nguồn lab thực hiện bảo vệ ngắn mạch trên fixture. Mua linh kiện cho main còn **PENDING_PROCUREMENT**, phép đo trên mẫu còn **PENDING_HARDWARE**. [FT-2R r2](../../../hardware/breadboard/fixture_two_rail.md) · [Quyết định D-V2-10/12/15/16](../../../decisions/DECISIONS.md)

## Yêu cầu điện

Mạch được kiểm từ netlist là J6.1 → F1 → drain Q2 AO3401A → source Q2 (TP9/J_CART.8) → J1.8 → VCC của PCM1808. Đo VCC/AGND tại chân ADC. Lấy `V_lab` tại cọc CH2 dưới tải, trước dây cấp/hồi. Giá trị setpoint và giá trị đo tại J6 dùng để đối chiếu khi ghi trace. Tải tổng 14,2 mA DC theo ngân sách V2 và bước lên 20 mA theo FT-2R. Tụ C4/C5/C9/C10 trực tiếp trên rail cộng **11,2 µF**. C3 ở VMID được cách ly qua R4, C14 thuộc ADC_VREF. [Đối chứng netlist](../xcheck/5v_ana.md#đầu-vào-và-vị-trí-đo) · [Ngân sách tải](power_tree.md)

| Tiêu chí | Giới hạn và cơ sở |
|---|---|
| PCM1808 VCC | Dải khuyến nghị **4,50–5,50 V**, TI SLES177B tr. 4 §6.3. MCP6022 VDD **2,50–5,50 V**, Microchip DS20001685F tr. 3 §1. |
| Sàn thiết kế | **4,60 V tại ADC** (+100 mV so đáy) và dự trù riêng **25 mV** cho sụt thêm chưa mô hình hóa. 25 mV là ngân sách điện áp, chưa xác nhận ripple thực hoặc noise floor của AFE. |
| Dây và Q2 | R vòng tối đa **1 Ω** gồm dây, mạch, tiếp xúc và GND ngoài F1/Q2. Q2 **60 mΩ** từ điểm thử AOS ở VGS = −4,5 V và 25 °C. Mô hình nóng dùng **120 mΩ** làm dự trù, giá trị lấy theo giả định của đối chứng. |
| R F1 ở nhiệt độ làm việc | **≤3,5 Ω tại 25 °C**, **≤5,0 Ω tại 60 °C**, tiêu chí sàng lọc **DESIGN_ASSUMPTION**. Tách hai điểm nhiệt để kiểm chênh giữa datasheet và mẫu, gồm ảnh hưởng hàn/chu kỳ nhiệt. Phép tính nóng dùng 5,0 Ω và chạy với tải đến 20 mA. |
| Dòng giữ | **I_hold ≥30 mA** ở 60 °C, gấp 1,5 lần đỉnh tải 20 mA. 60 °C là nhiệt độ môi trường cục bộ đề xuất để sàng lọc fixture. Dòng lúc nạp và khả năng nguồn duy trì CV khi đã ổn định cần trace riêng. |
| Dòng trip | CH2 vào CC ở khoảng **30 mA** khi chập theo mô hình. Một PTC có I_hold ≥30 mA tại nhiệt độ thử không thể được giao nhiệm vụ ngắt tại ngưỡng CC đó. Nếu yêu cầu ngắt vật lý ở 30 mA, cần cơ chế ngắt phía nguồn và thử lại. |

Nguồn giới hạn linh kiện. [TI PCM1808 SLES177B tr. 4 §6.3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Microchip MCP6022 DS20001685F tr. 3 §1](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf) · [AOS AO3401A Rev. 3.1 tr. 2–3](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)

Tại 20 mA xác lập, `V_CC = V_lab − I × (R_F1 + R_Q2 + R_vòng)`. Mốc cũ **11,44 Ω** dùng đáy 4,50 V, biên 0 mV và Q2 60 mΩ. Với mục tiêu 4,60 V, Q2 120 mΩ, dự trù thêm 25 mV và dây 1 Ω, mốc là **(4,75 − 4,60 − 0,025)/0,020 − 1 − 0,120 = 5,13 Ω**. Chọn ngưỡng sàng lọc nóng 5,0 Ω. Ở ngưỡng này nguồn thực cần ít nhất **4,7474 V** theo mô hình kể cả 25 mV dự trù. 4,75 V là góc kiểm sát yêu cầu. 5,00 V là mức đặt FT-2R, còn tại 4,90 V đo được dưới tải thì mô hình cho 4,77760 V ở 20 mA. Ở đầu cao, 5,25 V là trần đầu vào đã quét trong CV. Đo overshoot để đánh giá dải VCC đến 5,50 V. [Ngân sách CSV/JSON](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/budget.json>)

## Ứng viên và hành vi khi chập

| Ứng viên | Điện trở hãng | I_hold | I_trip và điều kiện thử hãng | Sử dụng |
|---|---|---|---|---|
| **Bourns MF-NSMF020X-2**, 1206 | Rmin 0,60 Ω, R1max **3,3 Ω tại 23 °C**, đo 1 h sau reflow | 200 mA ở 23 °C, 140 mA ở 60 °C, 100 mA ở 85 °C | **400 mA ở 23 °C**. Thời gian trip tối đa 0,6 s tại điểm thử **1 A**, 23 °C, Vmax 30 V theo điều kiện bảng. | Đã gán cho main. Pad KiCad 1,25 × 1,75 mm, cách mép trong 1,55 mm. Bourns Style 2 khuyến nghị 1,0 × 1,6 mm, cách mép trong 2,0 mm (tr. 8). CAD dùng footprint tham chiếu và kỹ sư duyệt land pattern trước layout. [Bourns, tr. 1–3, 6–8, 10](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf) |
| **Littelfuse RXEF050** (RF2567-000), THT radial | Rmax ban đầu 0,77 Ω, R1max **1,17 Ω tại 20 °C**, đo 1 h sau trip | 500 mA ở 20 °C, 480 mA ở 25 °C, 320 mA ở 60 °C, 200 mA ở 85 °C | **1 A ở 20 °C**. Thời gian trip tối đa 4,0 s tại điểm thử **2,5 A**. Vmax 72 V. | Dự phòng cho fixture rời với đúng hãng/marking X50 và F1 duy nhất trong đường cấp mô hình. Đo lại R vòng của dây gá. [Littelfuse, tr. 2–3, 5, 7](https://media.digikey.com/pdf/Data%20Sheets/Littelfuse%20PDFs/RXEF_Series_DS.pdf) |
| **Jumper 0 Ω / ferrite** | Ca đối chứng dùng R DC tổng của phần tử **≤0,10 Ω** kể cả góc nóng | Chọn định mức dòng làm việc trên 30 mA và kiểm quá độ bật nguồn thực tế | Dòng chập dựa vào CC của CH2. | Jumper đơn giản, sụt DC thấp. Ferrite có thể giảm nhiễu cao tần nếu chọn đúng Z(f), DCR và dòng định mức. Ferrite với tụ 5V_ANA có thể tạo ringing, cần kiểm đáp ứng trước khi chọn. |

Datasheet Bourns tr. 3 và Littelfuse tr. 3 cung cấp **derating I_hold**. Hai ngưỡng R ở 25 °C và 60 °C là tiêu chí nghiệm thu của phép tính, cần đo trên mẫu. Riêng Bourns 3,3 Ω là mốc ở 23 °C sau reflow. Giá trị 5 Ω nóng chưa có bảo đảm từ bảng hãng.

- **Chập với FT-2R ở CC 30 mA.** Dòng chỉ bằng **7,5%** I_trip danh định của Bourns và **3%** của RXEF050. Cả hai thấp hơn I_hold ngay tại 85 °C theo bảng. Ở góc F1 5 Ω, công suất F1 với 30 mA là **4,5 mW**. Kỳ vọng nguồn hạ áp để giữ dòng, F1 vẫn ở trạng thái dẫn. CC duy trì dòng đến khi nguồn tắt hoặc khi ngắt phía nguồn nếu fixture có cấu hình này.
- **Chập với nguồn trở kháng thấp hoặc CC lỗi.** PTC có thể hạn chế dòng sau khi đủ tự gia nhiệt. Cần dòng, thời gian, nhiệt độ, trở kháng nguồn và khả năng chịu xung của Q2/đường cấp để đánh giá. Ngưỡng I_trip là điểm dòng, còn 0,6 s và 4,0 s thuộc các điểm thử riêng ở bảng. I_max của PTC là định mức chịu dòng sự cố ở Vmax, không phải ngưỡng cắt. Jumper/ferrite bỏ lớp PTC này, được xem xét riêng cho fixture đã kiểm CC.
- **Xung đầu cấp và phóng tụ.** Ca CC lý tưởng không tải IC ở 4,75 V, 13,44 µF và F1 5 Ω, nếu kênh Q2 dẫn ngay, cho 30 mA, khoảng **2,016 ms** tới 4,50 V và **1,879×10⁻⁶ A²·s**. Ca diode cố định 0,7 V chỉ tiệm cận 4,05 V. Tụ ngõ ra CH2 có thể tạo đỉnh vượt mức cài trước khi vòng CC đáp ứng. Khi chập sau TP9, tụ địa phương phóng qua đường chập phía tải. Điều kiện quá độ thực và tuổi thọ xung lặp của F1/Q2 chờ đo. [Inrush CSV](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/inrush.csv>)

## Nguồn mua và tài liệu

Kiểm ngày **2026-11-29 ICT**. Giá và trạng thái dưới đây là những gì trang hiển thị tại thời điểm kiểm.

| Nguồn theo thứ tự | MPN hoặc mặt hàng | Giá và tồn quan sát được |
|---|---|---|
| Hshop | Tìm chính xác MF-NSMF020X-2 và tìm cầu chì tự phục hồi. Truy vấn rộng ra các module, chưa thấy PTC rời phù hợp. | Giá và tồn của MPN chưa xác nhận. [Hshop theo MPN](https://hshop.vn/search?query=MF-NSMF020X-2) · [Truy vấn rộng](https://hshop.vn/search?query=c%E1%BA%A7u+ch%C3%AC+t%E1%BB%B1+ph%E1%BB%A5c+h%E1%BB%93i) |
| Linh Kiện Đây Rồi | Tại linhkiendayroi.com, hai truy vấn trên không có kết quả. Tại icdayroi.com, tên miền được dẫn trong D22/D33, có **RXEF050 72 V 0,5 A THT**. Trang ghi PolySwitch và mã RXEF050. Hãng/lô trên mẫu chờ xác minh. | **4.000 ₫/gói 5**, widget tồn trả **Còn hàng**, không có số lượng. [Linh Kiện Đây Rồi](https://linhkiendayroi.com/search?query=MF-NSMF020X-2) · [IC Đây Rồi RXEF050](https://icdayroi.com/cau-chi-tu-phuc-hoi-rxef050-72v-0-5a) · [Widget tồn](https://quanly.icdayroi.com/numstock?id=17851969) |
| Shopee VN | Hai listing theo cỡ/dòng. Bản lập chỉ mục không ghi MPN Bourns xác định được. Phản hồi trực tiếp chỉ có HTML ứng dụng. | **MANUAL_CHECK**. Bản lập chỉ mục hiển thị **45.000 ₫/5** (shop tạm nghỉ) và **30.598–54.703 ₫/20** (dải giá theo tùy chọn). Giá/tồn hiện tại của biến thể 1206 200 mA và hãng/lô chưa xác nhận. [Gói 5](https://shopee.vn/product/1069619218/44313544272) · [Gói 20](https://shopee.vn/product/832347222/18630390384) |
| LCSC, nguồn dự phòng ngoài thứ tự ưu tiên | Chính xác **Bourns MF-NSMF020X-2**, mã C210358. Số đọc từ dữ liệu sản phẩm trên trang tại thời điểm truy cập. | **9.410 cái hiển thị gửi ngay**, **0,0424 USD/cái từ 10 cái**, MOQ/bội số 10. Phí, giao tới địa chỉ VN và ngoại lệ nguồn mua chờ owner. [LCSC C210358](https://www.lcsc.com/product-detail/C210358.html) |

| PDF hãng lưu tại `references/datasheets/` của repo chính | Revision, nguồn tải | SHA256 |
|---|---|---|
| `Bourns_MF-NSMF_v2-w2-f1-select.pdf` | Rev. AF 09/26, lấy 2026-11-29 ICT. [Bourns](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf) | `1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb` |
| `Littelfuse_RXEF_v2-w2-f1-select.pdf` | Tài liệu do Littelfuse phát hành, revision 10/22/18, lấy 2026-11-29 ICT từ bản hãng trên DigiKey sau HTTP 403 ở URL assetdocs. [Bản lưu DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Littelfuse%20PDFs/RXEF_Series_DS.pdf) · [Tài liệu hãng trên Littelfuse](https://www.littelfuse.com/assetdocs/littelfuse-ptc-radial-leaded-rxef-datasheet?assetguid=e9a7b6b3-79ce-478c-a39a-0a70ee48ccec) | `9eea7468226301ca836c4e9466c25ebc2686dc226928a40a626ae59a8e269962` |

Hai file đều có chữ ký `%PDF-`. Manifest ghi hash, URL, vị trí trang và ngày truy cập. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json>)

## Kết quả chạy lại 5V_ANA

Mô hình RC ở tải bước dùng `I_cấp(t) = I_DC + (I_đỉnh − I_DC) × [1 − exp(−t/(R_tổng C))]` rồi trừ sụt qua đường cấp từ V_lab. Quét V_lab 4,75/4,90/5,00/5,25 V, R vòng 0,5/1 Ω, C 5,6/11,2/13,44 µF, xung 10/100/1.000/10.000 µs. Giữ 14 mA nền riêng cho xung lịch sử của F1 15 Ω. Bảng lấy **4,75 V, R vòng 1 Ω, C 11,2 µF** và giá trị ở chân IC. [Script](../../../simulation/python/xcheck_5v/f1_selection.py) · [DC CSV](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/dc.csv>) · [Xung CSV](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/pulse.csv>)

| Ca | R F1 | DC 14,2 mA | Xung 100 µs | 20 mA xác lập | Biên 20 mA so 4,50 V |
|---|---:|---:|---:|---:|---:|
| Bourns, proxy R1max tại 23 °C | 3,30 Ω | 4,68809 V | 4,66606 V | 4,66280 V | +162,8 mV |
| Bourns, tiêu chí 25 °C | 3,50 Ω | 4,68525 V | 4,66253 V | 4,65880 V | +158,8 mV |
| Bourns hoặc RXEF050, bao 60 °C | 5,00 Ω | 4,66310 V | 4,63585 V | **4,62760 V** | +127,6 mV |
| RXEF050, proxy R1max tại 20 °C | 1,17 Ω | 4,71833 V | 4,70564 V | 4,70540 V | +205,4 mV |
| Jumper/ferrite, bao DCR nóng | 0,10 Ω | 4,73268 V | 4,72560 V | 4,72560 V | +225,6 mV |
| F1 cũ, ca 15 Ω giả định | 15,00 Ω | 4,52195 V | **4,48370 V** | **4,42830 V** | −71,7 mV · FAIL |

Với C thấp nhất 5,6 µF, ca Bourns nóng có các đáy 4,65411 / 4,62952 / 4,62760 / 4,62760 V cho bốn độ rộng. Cảm độ nhiệt Q2 và điện trở F1 được đưa vào bằng các giá trị DC cố định. Giới hạn 20 mA kéo dài bao hết xung RC đã quét. Sau khi trừ thêm 25 mV dự trù, ca nóng còn **4,60260 V**, cao hơn mục tiêu 4,60 V **2,6 mV**. [Đồ thị một trang](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/f1_selection.pdf>)

<a id="đề-xuất-d-v2-16"></a>

## Áp dụng D-V2-16

Dùng **MF-NSMF020X-2 1206** làm F1 main cho FT-2R theo D-V2-10/12/15/16. Giữ CH2 5,00 V / 30 mA. Tiêu chí kiểm gồm điện áp thực trước dây **≥4,75 V dưới tải**, R vòng ≤1 Ω và F1 đạt 3,5 Ω ở 25 °C / 5 Ω ở 60 °C. Giữ RXEF050 làm ứng viên THT trên fixture khi xác minh được hãng/lô. Nếu xác minh CC và điện áp dưới tải đạt, có thể dùng jumper 0 Ω trên fixture chuyên dùng lab khi thiếu PTC, theo quyết định coordinator về đường cấp. Ứng dụng ngoài FT-2R cần đánh giá lại nguồn sự cố.

Trước A-B01, kiểm lô/mã và đo Kelvin điện trở F1 sau hàn ở 25 °C và sau ổn nhiệt 60 °C. Đo ở 14,2 mA và 20 mA, ghi chênh áp tại F1, điện trở vòng và lặp lại sau chu kỳ nguồn. Với tải giả đã biết, ghi CH2/J6/TP9/VCC, I_CH2, trạng thái CV/CC và dạng xung bật nguồn. Kiểm CC trên tải giả khi cartridge rời, ghi đỉnh và thời gian giới hạn bằng scope. Với cartridge, đối chiếu đáy thiết kế 4,60 V khi vận hành, dải 4,50–5,50 V sau khi ổn áp và trước khi nhả EN, cùng ripple/backfeed theo FT-2R. Schematic/BOM do coordinator giao C/E cập nhật sau review.
