# HISTORY — không dùng

D35 áp dụng RC R14/C6 + SW2 và brownout nội. Hồ sơ dưới đây ghi phương án cũ theo revision đã thử. [Phương án hiện hành](reference_circuits.md)

**Chính cho mẫu thử** là TL431ACDR + LM393DR, có chỉnh ngưỡng tại 25 °C. **Dự phòng cho mẫu thử** là LM385B-1.2 + LM393DR, cần xác nhận đúng grade B từ listing LM385B12. Cả hai ở trạng thái **PROVISIONAL**. Chốt BOM **BLOCKED** cho đến khi có số đo ngưỡng theo nhiệt độ, power-up chậm và tái kích hoạt reset sau sụt ngắn. Qua tra cứu ngày 28/11/2026, chưa xác minh được supervisor nguyên khối vừa đạt ngưỡng vừa có hàng tại các shop D29. [Tham số mô hình](reset_alt_model_params.md) · [Bằng chứng và tái lập](../../reports/handoff/wave3_reset-alt.md)

## Tiêu chí và ứng viên IC

WROOM-1 v1.8 tr.27, Bảng 6-2 quy định VDD33 **3,0–3,6 V**. Sàng lọc dùng `Vfall,min > 3,000 V`, `Vfall,max < 3,135 V` và `Vrise,max < 3,135 V`, trong đó `Vrise` là ngưỡng bắt đầu đếm timeout khi rail tăng. Đáy 3,135 V là yêu cầu design envelope 3,3 V −5% của dự án. Cần timeout ít nhất vài ms, RESET active-low, ưu tiên open-drain và package SOT-23/SOT-89/TO-92 đối với IC nguyên khối. Giữ ≥50 µs ổn định rail trước khi EN lên và ≥50 µs EN ở mức thấp khi reset. [Datasheet WROOM](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Timing Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing) · [PWR-02/RST-02](requirements.md)

| Hãng, mã | Ngưỡng rơi min/typ/max (V) | Đánh giá |
|---|---:|---|
| ADI MAX809TEUR+T | 3,00 / 3,08 / 3,15 ở −40…+85 °C | **FAIL**. Cực đại cao hơn đáy rail 15 mV, cực tiểu bằng giới hạn MCU. Hãng có bao rộng hơn khi xét phần nhiệt độ cao của mã EUR. Push-pull, SOT-23, 140–560 ms ở −40…+85 °C. Listing JLC thuộc kênh ngoài D29. [ADI tr.2–3, 5, 7](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [Sourcing Wave 3](../../reports/handoff/wave3_bom-vn.md) |
| ADI MAX803/MAX809 suffix S, ví dụ MAX803SEXR/V+T | 2,85 / 2,93 / 3,00 với SOT ở −40…+85 °C | **FAIL** do ngưỡng rơi. Mã MAX803SEXR/V+T dùng SC70, có cùng ngưỡng danh định 2,93 V và biên 2,85–3,00 V ở −40…+85 °C. Dòng 803 open-drain, 809 push-pull, 810 active-high. [ADI tr.2–3, 7](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) |
| TI TLV803EA29DBZR | 2,8714 / 2,93 / 2,9886 | **FAIL** do ngưỡng rơi. Open-drain, SOT-23. [TI tr.4, 8–9, 26](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) |
| TI TLV803EA30DBZR | 3,0184 / 3,08 / 3,1416 | **FAIL**. Vfall,max vượt đáy rail 6,6 mV, Vrise,max = 3,188724 V với hysteresis 1,5%. Open-drain, SOT-23, 130–270 ms. Mã này là phương án Rev.B từng dùng trong mô phỏng. [TI tr.4, 8–9, 26](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) · [Handoff Rev.B](../../reports/handoff/wave3_power-reset.md) |
| TI TPS3839G33DBZR | 3,003 / 3,08 / 3,126 | **BLOCKED**. Vfall chỉ còn 3 mV và 9 mV ở hai biên. Hysteresis 31 mV typ, thiếu max để bảo đảm nhả ở 3,135 V. Phép tính độ nhạy với 3,126 V max và 31 mV typ cho 3,157 V. Push-pull, SOT-23, 120–350 ms. Mã TPS3839K33DBZR ngưỡng 2,93 V bị loại. [TI tr.4–5, 7–8](https://www.ti.com/lit/ds/symlink/tps3839.pdf) |
| Microchip MCP130T-315I/TT | 3,000 / 3,075 / 3,150 | **FAIL** ở cả hai điều kiện biên nghiêm ngặt. Open-drain có pull-up nội 5 kΩ, SOT-23, 150–700 ms. [Microchip tr.2–3](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf) |
| TI TPS3808G01DBVR | SENSE chỉnh được, sai số ±2% | **FAIL** biên đảm bảo kể cả trước khi xét dung sai điện trở. Muốn Vfall,min >3,0 V thì ngưỡng danh định quy đổi >3,0612 V. Nhân 1,02 và thêm hysteresis max 3% cho Vrise,max >3,216 V. Open-drain, SOT-23-6, CT hở 12–28 ms. [TI Rev.N tr.4, 6–7](https://www.ti.com/lit/ds/symlink/tps3808.pdf) |
| TI TPS389001DSER | 3,0230 / 3,0590 / 3,0951 với cầu chia | **Đối chứng kỹ thuật**, chốt mua **BLOCKED**. Cầu chia 16,6 kΩ/10 kΩ ±0,1%, Vrise,max 3,1206 V và CT 10 nF cho khoảng 7,8–15,8 ms phần nạp. Đạt ngưỡng theo phép tính. Package WSON-6 1,5×1,5 mm ngoài nhóm mục tiêu và chưa có listing D29. [TI tr.3, 5, 11, 13](https://www.ti.com/lit/ds/symlink/tps3890.pdf) · [Listing Mouser](https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS389001DSER?qs=dSktwyqbRaVzajqGyLNKAA%3D%3D) |

## Tra cửa hàng ngày 28/11/2026

Tìm bằng ô tìm kiếm của từng shop và tìm theo tên miền. Phủ MAX803/MAX809/MAX810, STM809, ADM809, APX803/APX809, CAT809, IMP809, TPS3823/TPS3808/TPS3839/TPS3890, TLV803, MCP100/MCP112/MCP130, BD48/BD52, HT70, XC61, TCM809, SGM809, ME2805, S-1000 và tên chức năng. **NO_EXACT_LISTING** nghĩa là phiên tra cứu chưa thấy trang bán đúng mã/grade. Giá, tồn và thời gian gửi của các mã này chưa xác minh. [Hshop](https://hshop.vn/search?query=MAX809) · [IC Đây Rồi](https://icdayroi.com/search?query=MAX809) · [Thế Giới IC](https://www.thegioiic.com/tim-kiem?q=MAX809) · [Danh sách truy vấn và raw](../../reports/handoff/wave3_reset-alt.md#tái-lập)

| Shop | Kết quả |
|---|---|
| Hshop | **NO_EXACT_LISTING** cho supervisor. Thấy LM393 trong module cảm biến và kit. IC rời chưa có listing xác minh. [Kết quả LM393](https://hshop.vn/search?query=LM393) |
| IC Đây Rồi | **NO_EXACT_LISTING** cho supervisor nguyên khối. Có trang bán TL431ACDR, LM393DR và LM385B12. Tồn bên dưới lấy từ trạng thái hiển thị của trang sản phẩm. [Tìm TLV803](https://icdayroi.com/search?query=TLV803) · [Tìm TL431](https://icdayroi.com/search?query=TL431) |
| Thế Giới IC | **NO_EXACT_LISTING** cho supervisor nguyên khối. Có hai mã LM393 khác hãng cho phương án rời. Trang PDF TL431 trong chỉ mục chưa xác lập giá/tồn của SKU TL431. [Tìm LM393](https://www.thegioiic.com/tim-kiem?q=LM393) · [Tìm TL431](https://www.thegioiic.com/tim-kiem?q=TL431) |
| Shopee | **MANUAL_CHECK**. Trang tìm kiếm trả HTML khung, phiên truy xuất không lấy được listing đúng biến thể/giá/tồn. Nguồn này nằm ngoài D29. [Tìm MAX809S](https://shopee.vn/search?keyword=MAX809S) |

## Mua linh kiện mẫu rời

Giá dưới đây là giá trang hiển thị tại thời điểm tra, chưa có xác nhận thời gian giao theo địa chỉ. Tồn “Còn hàng” của IC Đây Rồi không kèm số lượng. BOM thử nghiệm dùng các nguồn trong danh sách D29.

| Vai trò | Mã, hãng theo trang | Giá hiển thị | Tồn ngày tra và link |
|---|---|---:|---|
| Chuẩn áp chính | TL431ACDR, Texas Instruments, SOIC-8 | 3.000 đ/cái | Còn hàng. [IC Đây Rồi](https://icdayroi.com/tl431acdr) |
| So sánh hai kênh | LM393DR, Texas Instruments, SOIC-8 | 5.130 đ/cái | Hiển thị còn 390 cái. [Thế Giới IC](https://www.thegioiic.com/lm393dr-ic-dual-comparator-open-collector-8-soic) |
| Nguồn LM393DR thứ hai | LM393DR, SOIC-8, hãng chưa xác minh trên listing | 2.000 đ/cái | Còn hàng. Xác nhận hãng trước khi áp bảng TI. [IC Đây Rồi](https://icdayroi.com/lm393dr) |
| Comparator khác hãng | LM393DT, STMicroelectronics, SOIC-8 | 4.560 đ/cái | Hiển thị còn 1.053 cái. Đổi sang ST cần chạy lại corner theo datasheet ST. [Thế Giới IC](https://www.thegioiic.com/lm393dt-ic-dual-comparator-open-collector-8-soic) |
| Chuẩn áp dự phòng | LM385B12 ghi TO-92, hãng và suffix chưa xác minh. Đích mô hình TI LM385BLPR-1-2 | 8.000 đ/cái | Còn hàng. Xác minh grade B trước khi dùng. Listing riêng LM385Z-1.2 có dung sai rộng hơn. [IC Đây Rồi](https://icdayroi.com/lm385b12) · [MPN TI](https://www.ti.com/product/LM385B-1.2/part-details/LM385BLPR-1-2) |
| D xả thời gian | BAT54S, SOT-23, hãng/suffix chưa xác minh. Mô hình tham chiếu Diodes BAT54S-7-F | 4.000 đ/gói 5 | Còn hàng. Đo chiều pin, Vf và tốc độ xả của mẫu. [IC Đây Rồi](https://icdayroi.com/bat54s) · [Diodes tr.1–2](https://www.diodes.com/datasheet/download/BAT54S.pdf) |
| Chỉnh ngưỡng | 7,5 kΩ ±5% + biến trở 3266W-502 5 kΩ, hãng chưa xác minh | 5.000 đ/gói R và 4.000 đ/biến trở | Còn hàng. Biến trở chỉ dùng fixture/mẫu thử và nối wiper về một đầu. [R 7,5 kΩ](https://icdayroi.com/dien-tro-7-5k-1-2w-5-goi-10-con) · [Trimmer 5 kΩ](https://icdayroi.com/bien-tro-3266w-502-5k) |
| R_EN | 10 kΩ ±1% 1206, hãng chưa xác minh | 6.000 đ/gói | Bản 1206 còn hàng, bản 0603 lẻ hết hàng. [10 kΩ 1206](https://icdayroi.com/dien-tro-10k-1206-1-goi-25-con) · [10 kΩ 0603](https://icdayroi.com/dien-tro-10k-0603-1-goi-50-con) |
| R cố định khác | Hãng chưa xác minh, các listing đều ghi ±1%. Dùng 1 kΩ lập 2 kΩ, 500 Ω hoặc 1,50 kΩ bằng nối tiếp/song song. | 4.000–7.000 đ/gói | Các giá trị này còn hàng với package nêu trên trang. [220 Ω](https://icdayroi.com/dien-tro-220-ohm-1-4w-1-goi-50-con) · [1 kΩ](https://icdayroi.com/dien-tro-1k-0603-1-goi-50-con) · [1,2 kΩ](https://icdayroi.com/dien-tro-1-2k-0603-1-goi-50-con) · [3,3 kΩ](https://icdayroi.com/dien-tro-3k3-1-4w-1-goi-50-con) · [4,7 kΩ](https://icdayroi.com/dien-tro-4k7-1-4w-1-goi-50-con) · [47 kΩ](https://icdayroi.com/dien-tro-47k-1-4w-1-goi-50-con) · [1 MΩ](https://icdayroi.com/dien-tro-1m-1-4w-1-goi-10-con) |
| C thời gian và bypass | 1 µF 100 V mã 105J để thử, 100 nF/50 V 0603 bypass, hãng chưa xác minh | 2.500 đ/cái và 2.000 đ/gói 10 | Còn hàng. Kiểm dung sai, điện dung hiệu dụng và footprint trước dùng. [1 µF](https://icdayroi.com/tu-1uf-100v-100v105j) · [100 nF](https://icdayroi.com/tu-dien-100nf-50v-0603) |

TL431ACDR có hãng và grade ghi rõ. Chọn phương án này để thử trước dù dòng ước tính cao hơn. LM385B12 có lợi về dòng, xếp dự phòng vì cần xác minh grade/MPN trên bao bì. Cả hai dùng comparator open-collector SOIC-8 ở nhánh rời và cần chỉnh mỗi mẫu. Ngưỡng tính với bộ điện trở cố định ±1% có thể vượt cả hai biên. Mẫu thử ban đầu chỉnh Vfall về 3,045 V rồi đo độc lập Vrise và timeout. Kiểm lại ở nhiệt độ/rail thực và xét sai số đo trước khi chốt phiên bản dùng chung. [Cấu hình và góc mô phỏng](reset_alt_model_params.md)

## Nối EN ở bản thử

- Đầu ra open-collector của LM393 kênh B nối trực tiếp EN. Đã bỏ R13 100 kΩ khỏi schematic vì điện trở kéo xuống này chỉ phục vụ ngõ ra push-pull MAX809T khi mất drive. Kéo EN lên 3V3 tại WROOM bằng **10 kΩ ±1%**, ~0,33 mA khi kéo thấp ở 3,3 V.
- Đặt 100 nF cạnh LM393 và giữ C_EN DNP ở bản thử đầu tiên. Tụ 1 µF của bộ định thời nằm ở nút TD. Nút RESET tay hoặc ngõ kéo xuống open-drain/open-collector cùng nối EN, dùng chung GND. Kiểm nạp USB-Serial/JTAG, BOOT/RESET tay và UART0 theo thiết kế hiện tại. Nút tay chỉ kéo EN, timer rời chỉ tái kích khi mạch phát hiện rail tụt đủ lâu.
- D30 đã được đưa vào schematic draft với giá trị **PROVISIONAL**. Chốt BOM/PCB sau khi có bằng chứng ngưỡng, nhiệt và timing. Trình tự mô phỏng và phép đo T01 nằm trong handoff. [Mạch tham khảo hiện tại](reference_circuits.md) · [Điều kiện kiểm](../../reports/handoff/wave3_reset-alt.md#tự-kiểm)
