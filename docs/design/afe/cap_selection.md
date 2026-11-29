# Chọn tụ ghép và tụ bypass A1 (CR12)

**Áp dụng D-V2-21.** C2/C7 dùng TDK `C2012X7R1E225K125AB`. C10/C12/C14 dùng Nichicon `UWT1C100MCL1GB`. Cả năm vị trí giữ `PENDING_PROCUREMENT`. Tụ TDK đạt sàng lọc Ceff với biên 0,50 µF và đúng cỡ 0805. Kỹ sư cần duyệt kích thước land reflow cho mã này. Tụ Nichicon khớp cỡ vỏ, land và cực tính hiện hành. [D-V2-04, D-V2-08 và D-V2-21](../../../decisions/DECISIONS.md) · [BOM KiCad A1](../../../hardware/schematic/cartridge_a1/bom_analog.csv)

## Điện áp DC và mã ứng viên

Điện áp ghi theo **pad 1 − pad 2**, với nguồn bench 5,00 V và 3,30 V, gain 10×, 25 °C. A1 dùng OUT+ của ICS-40730 ở 0,72 V điển hình, VBIAS bằng VCC/2 và tâm đầu vào PCM1808 bằng 0,5 × VCC điển hình. Các nguồn `v5`, `v33`, `adc_ref` của mô hình cho điểm DC tương ứng của C10, C12, C14. Mô hình A1 giản lược phần bên trong PCM1808 và mạng bypass. [Netlist A1](../../../simulation/ltspice/analog/a1.cir) · [Sơ đồ kết nối](reference_netlist.md) · [TI SLES177B, tr. 6](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

| Ref | Chức năng và hai pad | V_DC mô hình bench | C danh định | Ceff ước tính tại V_DC | MPN, vật liệu và vỏ | Nguồn kỹ thuật | Trạng thái | Thay thế được duyệt |
|---|---|---:|---|---|---|---|---|---|
| C2 | Ghép mic vào AFE. MIC_P → AFE_IN | −1,780 V | 2,2 µF ±10% | ≈2,22 µF điển hình, 1,60 µF khi sàng lọc | `C2012X7R1E225K125AB`, X7R 25 V, không phân cực, 0805 | TDK tr. 1–2 | `PENDING_PROCUREMENT` | [Samsung / Yageo](#mã-thay-thế-c2c7), có điều kiện |
| C7 | Ghép AFE vào ADC. AA → ADC_L | ≈0 V | 2,2 µF ±10% | ≈2,20 µF điển hình, 1,60 µF khi sàng lọc | `C2012X7R1E225K125AB`, X7R 25 V, không phân cực, 0805 | TDK tr. 1–2 | `PENDING_PROCUREMENT` | [Samsung / Yageo](#mã-thay-thế-c2c7), có điều kiện |
| C10 | Bypass VCC analog PCM1808. 5V_ANA (+) → GND (−) | +5,00 V | 10 µF ±20% | ≈10 µF, ước tính danh định¹ | `UWT1C100MCL1GB`, nhôm điện phân 16 V, SMD Ø4 × 5,4 mm | Nichicon UWT tr. 1–2, TI tr. 19/21 | `PENDING_PROCUREMENT` | — |
| C12 | Bypass VDD digital PCM1808. 3V3_CART (+) → GND (−) | +3,30 V | 10 µF ±20% | ≈10 µF, ước tính danh định¹ | `UWT1C100MCL1GB`, nhôm điện phân 16 V, SMD Ø4 × 5,4 mm | Nichicon UWT tr. 1–2, TI tr. 19/21 | `PENDING_PROCUREMENT` | — |
| C14 | Bypass VREF PCM1808. ADC_VREF (+) → GND (−) | +2,50 V | 10 µF ±20% | ≈10 µF, ước tính danh định¹ | `UWT1C100MCL1GB`, nhôm điện phân 16 V, SMD Ø4 × 5,4 mm | Nichicon UWT tr. 1–2, TI tr. 19/21 | `PENDING_PROCUREMENT` | — |

¹ Nichicon công bố 8–12 µF lúc ban đầu theo dung sai ở 120 Hz, 20 °C. Datasheet UWT thiếu đường C theo bias cho ba điểm làm việc, nên ≈10 µF là giả định theo danh định. Dòng 16 V/10 µF công bố tan δ tối đa 0,20, rò tối đa 3 µA ở 20 °C sau 2 phút đặt điện áp định mức, ripple 18 mArms tại 105 °C/120 Hz. TI yêu cầu 10 µF điện phân song song 100 nF ceramic tại các vị trí này. [Nichicon UWT, tr. 1–2](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uwt.pdf) · [TI SLES177B, tr. 19 H. 26 và tr. 21 §10.1.1, §10.1.4](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

`.op` tại VCC 4,50/5,00/5,50 V cho |V_DC| C2 từ 1,530 đến 2,030 V. C7 có |V_DC| ≈ 0 V danh định và 25,0 mV khi đặt offset đầu vào op-amp ±2,5 mV tại 5 V. C10 theo VCC, C12 giữ 3,30 V trong mô hình và C14 từ 2,25 đến 2,75 V. Biên định mức nhỏ nhất 16/5,5 ≈ 2,9 lần ở C10 tại góc VCC cao. Khi chọn C2/C7, lấy trị tuyệt đối điện áp **giữa hai pad**. Sai khác offset mic, tâm ADC và nguồn khi bật/tắt cần xác minh trên mẫu. [Bằng chứng chạy và giới hạn](../../../reports/handoff/v2_w2-cap-mpn.md)

## Sàng lọc Ceff và kiểm land

- Số hóa đường **DC-Bias Characteristic** của đúng mã TDK, PDF tr. 2, trục ngang 0–27 V và trục dọc 0,6–2,4 µF. Đọc vệt đỏ tại 0/1,53/1,78/2,03/3,00 V được xấp xỉ 2,20/2,23/2,22/2,21/2,18 µF. Lấy hệ số giữ dung lượng do bias **0,95** cho cửa sổ 0–3 V. Hệ số này bao gồm biên đọc đồ thị khoảng ±0,02 µF. Ceff sàng lọc = 2,2 × 0,95 × 0,90 × 0,85 = **1,60 µF**, gồm dung sai ban đầu −10% và biên nhiệt X7R −15%. Dư 0,50 µF (45%) so với 1,10 µF. Khi giả sử suy giảm thêm 20% còn 1,28 µF. Đây là phép sàng lọc bằng đặc tuyến điển hình và hệ số kỹ thuật. Ceff ở kích thích nhỏ, lão hóa, phụ thuộc nhiệt độ khi có bias và biến thiên giữa lô cần xác minh bằng phép đo. [PDF TDK, bản sao Octopart](https://datasheet.octopart.com/C2012X7R1E225K125AB-TDK-datasheet-20749776.pdf) · [Đặc tuyến TDK 2016](https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c2012x7r1e225k125ab.pdf)
- C2/C7 đúng cỡ thân 2,00 × 1,25 mm, dày danh định 1,25 mm, cho `Capacitor_SMD:C_0805_2012Metric`. KiCad 10 dùng hai pad 1,00 × 1,45 mm, khe 0,90 mm. Mẫu land reflow của TDK có PA/PB/PC lần lượt 0,90–1,20 / 0,70–0,90 / 0,90–1,20 mm. Pad KiCad dài hơn giới hạn PB 0,10 mm, rộng hơn giới hạn PC 0,25 mm. Đánh dấu land và stencil cần kỹ sư duyệt trước khi áp mã cho layout. [TDK Product Center, bảng Size](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C2012X7R1E225K125AB)
- C10/C12/C14 đúng `Capacitor_SMD:CP_Elec_4x5.4`. KiCad và Nichicon đều dùng hai pad rộng 1,60 mm, dài 2,60 mm dọc trục chân, khe 1,00 mm. Pad 1 của KiCad mang dấu `+` và nối nút dương như bảng. Dấu cực âm trên vỏ tụ phải về pad 2. Chừa chiều cao vỏ tới 5,5 mm theo kích thước 5,4 mm +0,1/−0,2 của UWT cỡ Ø4 mm. [Nichicon UWT, tr. 1, hình Chip Type](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uwt.pdf) · [Nichicon Recommended Land Size, tr. 1, dòng Ø4](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-soldering.pdf)

## Nguồn mua theo D-V2-04

Khảo sát **29/11/2026 ICT**. Gate mua cần đúng MPN, biến thể, giá, số lượng mua tối thiểu và khả năng giao. Số lượng thiết kế là 2 tụ TDK và 3 tụ Nichicon mỗi A1.

| Ưu tiên | Đầu mối và kết quả | Bằng chứng |
|---|---|---|
| 1. Hshop | Hai truy vấn exact MPN trả trang tìm kiếm với thông báo không có sản phẩm. | [TDK](https://hshop.vn/search?query=C2012X7R1E225K125AB) · [Nichicon](https://hshop.vn/search?query=UWT1C100MCL1GB) |
| 2. Linh Kiện Đây Rồi | Hai truy vấn exact MPN trả trang tìm kiếm với thông báo không có kết quả. Đã tra thêm `icdayroi.com`. | [TDK](https://linhkiendayroi.com/search?query=C2012X7R1E225K125AB) · [Nichicon](https://linhkiendayroi.com/search?query=UWT1C100MCL1GB) |
| 3. Shopee VN | Peterele hiển thị gói 20 chiếc nhiều biến thể X5R/X7R/Y5V, thiếu MPN và nguồn gốc lô. Listing HCM cũng thiếu MPN. Avesta Hà Nội hiển thị 10 µF/16 V, 4 × 5,4 mm, gói 5/10, thiếu MPN của hãng và chưa xác nhận giao. Giá hiển thị là khoảng giá cho các biến thể, chưa có báo giá cho hai mã đề xuất. | [Peterele](https://shopee.vn/product/1834388203/45164671652) · [Listing HCM](https://shopee.vn/product/298106917/49050590444) · [Avesta](https://shopee.vn/product/1075228382/16999105844) |
| Ngoại lệ chờ duyệt | LCSC có trang đúng mã TDK `C2170308` và Nichicon `C445074`. Giá, MOQ, tồn và giao về Việt Nam cho đơn thực tế chưa xác nhận. | [C2170308](https://www.lcsc.com/zh-TW/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c2012x7r1e225k125ab_C2170308.html) · [C445074](https://www.lcsc.com/fr/product-detail/C445074.html) |

## Mã thay thế C2/C7

Hai mã dưới đây đạt sàng lọc kỹ thuật ở mức **CONDITIONAL** cho cả C2 và C7. Cả hai là MLCC không phân cực, 2,2 µF ±10%, X7R, 25 V, thân 0805 (2012). Chọn Samsung nếu cần đầu mối báo giá VN và Yageo nếu ưu tiên mã dự phòng qua LCSC. Samsung ghi vòng đời **NRND**. Mã Murata A73L đã khảo sát có tồn LCSC 0 nên dừng ở bước nguồn mua. [Samsung Product Center](https://product.samsungsem.com/mlcc/CL21B225KAFNNN.do) · [Yageo spec sheet, tr. 1–4](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225) · [Murata C469542](https://www.lcsc.com/product-detail/C469542.html)

| MPN | C2 tại 1,78 / 2,03 V | C7 tại 0 / 0,025 V | Ceff sàng lọc 0–3 V | Nguồn đặc tuyến điển hình |
|---|---:|---:|---:|---|
| Samsung `CL21B225KAFNNNE` | 2,183 / 2,169 µF | 2,200 / 2,200 µF | **1,515 µF** (dư 0,415 µF) | [Samsung Product Center, DC Bias Characteristics](https://product.samsungsem.com/mlcc/CL21B225KAFNNN.do), 25 °C, 1 kHz, 1 Vrms |
| Yageo `CC0805KKX7R8BB225` | ≈2,17 / 2,16 µF | ≈2,20 / 2,20 µF | **1,599 µF** (dư 0,499 µF) | [Yageo spec sheet, tr. 2, Capacitance Change vs. DC Voltage Bias](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225) |

Các cột C2 và C7 là Ceff điển hình suy từ ΔC của hãng. Với cùng cửa sổ 0–3 V như TDK, ΔC thấp nhất là −5,23% (Samsung, nội suy dãy số hãng) và ≈−3,9% (Yageo, số hóa đường xanh với biên đọc ±0,5 điểm phần trăm). Làm tròn hệ số giữ C xuống bậc 0,05 cho kết quả lần lượt 0,90 và 0,95. Ceff sàng lọc = 2,2 µF × hệ số giữ C × 0,90 (dung sai) × 0,85 (biên nhiệt X7R). Với giả định giảm thêm 20%, hai mã còn 1,212 và 1,279 µF. Đặc tuyến Yageo là mô hình hãng. Hình DC-bias thiếu điều kiện nhiệt, tần số và mức kích thích. Ceff tín hiệu nhỏ, lão hóa, tương tác nhiệt–bias, sai khác lô và quá độ cấp nguồn cần kiểm trên mẫu. [Run và phương pháp](../../../reports/handoff/v2_w2-cap-alt.md)

**Footprint.** Dùng cùng `Capacitor_SMD:C_0805_2012Metric` trong BOM. Samsung có L × W × T = (2,00 × 1,25 × 1,25) mm, mỗi chiều ±0,10 mm. Yageo có cùng kích thước danh định, mỗi chiều ±0,20 mm. Min chân theo trục thân lần lượt 0,20 và 0,25 mm, cả hai nằm trên pad với giả định đặt đúng tâm. Pad KiCad có khe/dài/rộng 0,90/1,00/1,45 mm, vượt giới hạn trên Samsung (0,89/0,98/1,35 mm) lần lượt 0,01/0,02/0,10 mm. Với Yageo, kiểm khớp hình học theo hình Dimensions. Kỹ sư duyệt land và stencil cho mã sẽ lắp. [Samsung Reference Sheet, tr. 1 và 34 §5-4](https://atta.szlcsc.com/upload/public/pdf/source/20230905/19223CF6CCAD7669DE904C0A86BE3BAD.pdf) · [Yageo spec sheet, tr. 1, Dimensions](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225)

### Tồn và giá mã thay thế

Ảnh chụp dữ liệu trang sản phẩm ngày **29/11/2026 ICT**. Giá là tiền linh kiện theo MOQ. Xác nhận kho, nguồn gốc lô, phí và ngày giao trước khi mua. LCSC và các kênh đặt hàng từ kho ngoại thuộc diện xin ngoại lệ theo D-V2-04.

| MPN | Nguồn theo mã | Tồn hiển thị | Đơn giá · MOQ · thời gian |
|---|---|---:|---|
| Samsung `CL21B225KAFNNNE` | [LCSC C19110](https://www.lcsc.com/product-detail/C19110.html) | 700.840 | 0,0238 USD/cái · 10 · trang ghi có thể xuất kho ngay, giao VN chờ xác nhận |
| Samsung `CL21B225KAFNNNE` | [JLC Việt Nam JLC4868209](https://jlc.com.vn/linh-kien/multilayer-ceramic-capacitors-mlcc-smd-smt/cl21b225kafnnne-samsung-electro-mechanics/) | 767.489 | 1.300 đ/cái · 1 · niêm yết 2–3 tuần, vị trí kho chờ xác nhận |
| Yageo `CC0805KKX7R8BB225` | [LCSC C277470](https://www.lcsc.com/product-detail/C277470.html) | 417.650 | 0,0556 USD/cái · 10 · trang ghi có thể xuất kho ngay, giao VN chờ xác nhận |
| Yageo `CC0805KKX7R8BB225` | [element14 Việt Nam 1458904](https://vn.element14.com/yageo/cc0805kkx7r8bb225/cap-2-2-f-25v-10-x7r-0805/dp/1458904) | 27.788 (Singapore 15, Anh 27.773) | 0,461 USD/cái · 5 (cắt băng) · trang báo 2 / 4–6 ngày làm việc theo kho |
| TDK `C2012X7R1E225K125AB` | [LCSC C2170308](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c2012x7r1e225k125ab_C2170308.html) | 0 | 0,0441 USD/cái · 1 · chờ lịch bổ sung |

Hshop và Linh Kiện Đây Rồi trả trang tìm kiếm rỗng cho đúng hai MPN. Khảo sát Shopee VN chưa xác minh được listing đúng mã. JLC Việt Nam và element14 Việt Nam là đầu mối đặt hàng giao về VN. Trạng thái cả hai vị trí vẫn là **PENDING_PROCUREMENT**. [Tìm Samsung tại Hshop](https://hshop.vn/search?query=CL21B225KAFNNNE) · [Tìm Yageo tại Hshop](https://hshop.vn/search?query=CC0805KKX7R8BB225) · [Tìm Samsung tại Linh Kiện Đây Rồi](https://linhkiendayroi.com/search?query=CL21B225KAFNNNE) · [Tìm Yageo tại Linh Kiện Đây Rồi](https://linhkiendayroi.com/search?query=CC0805KKX7R8BB225)

## Tài liệu tải về

Các tệp ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, truy cập 29/11/2026 ICT (28/11/2026 UTC), kiểm chữ ký `%PDF-`, đọc và render đủ trang.

| Tệp | Bản và nguồn tải | SHA256 |
|---|---|---|
| `TDK_C2012X7R1E225K125AB_CR12.pdf` | TDK 2013-10-30, 2 trang. Máy tải nhận HTTP 403 từ miền TDK, dùng bản PDF do TDK phát hành lưu tại Octopart. [Bản đã tải](https://datasheet.octopart.com/C2012X7R1E225K125AB-TDK-datasheet-20749776.pdf) | `22b272c3b4f030d7e521e06f09b4980eff3908a9ac113b1d428db878f05b3472` |
| `Nichicon_UWT_UWT1C100MCL1GB_CR12.pdf` | CAT.8100N, 3 trang. [Bản hãng](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uwt.pdf) | `10dd3d365042b0eb1dcd8edb4e5daf6799e289a4b66cd2122ff79418d4aabce9` |
| `Nichicon_SMD_reflow_land_CR12.pdf` | Hướng dẫn land và reflow, 4 trang. [Bản hãng](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-soldering.pdf) | `767148356465372f4a06f1bd2a51c22eb2b7fb8fcfaa13830bb91dad68abc2a2` |
| `Samsung_CL21B225KAFNNNE_V2_ALT.pdf` | Samsung Reference Sheet, 17/07/2020, kèm MLCC Product Manual, 38 trang. [PDF do Samsung phát hành qua LCSC](https://atta.szlcsc.com/upload/public/pdf/source/20230905/19223CF6CCAD7669DE904C0A86BE3BAD.pdf) | `a7b5c6befe7c8589fe6c26c099b151ca48eea04cf166e10edaa64f257f365cdc` |
| `Yageo_CC0805KKX7R8BB225_V2_ALT.pdf` | Yageo spec sheet sinh 28/11/2026, 4 trang. [PDF hãng](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225) | `0e12be8b1347696eb673d331d8e502a27e836e83d9359706d73de303ae80fd55` |
