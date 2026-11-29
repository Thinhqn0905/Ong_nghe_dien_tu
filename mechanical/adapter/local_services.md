# Dịch vụ địa phương cho mẫu FT-801

**M-W3 sớm · tra 29/11/2026 · PROVISIONAL.** Giá, vật liệu và khả năng dưới đây là công bố trên trang nguồn. Giá theo biến thể, stock, MOQ, tiến độ thực và khả năng nhận đúng mẫu cần **MANUAL_CHECK**. Trạng thái chung là PENDING_PROCUREMENT, PENDING_COUPON và PENDING_HARDWARE.

## In FDM chi tiết nhỏ

[Bảng người nhận RFQ](print_shop_rfq.md#người-nhận-dự-kiến) có 3 ứng viên TP.HCM và 3 Hà Nội, kèm kênh gửi file, giá và mốc thời gian. Good Gearz là ứng viên hỏi trước vì công bố dải layer bao gồm cả 0,12 và 0,16 mm. CT3D là ứng viên đối chiếu tại TP.HCM vì có chế độ lớp mỏng và nhiều điểm nhận. 3D Minion là lựa chọn hỏi lô một mẫu ở Hà Nội.

Khi owner duyệt hỏi giá, lấy cùng một bộ coupon và yêu cầu cùng vật liệu/lịch thử để so tổng tiền, gồm phí tối thiểu, thiết lập, support, hậu xử lý, VAT và vận chuyển. Đề nghị xưởng xác nhận nozzle Ø0,4 mm cho chính layer 0,12–0,16 mm, preview đường đùn tại hai tip 0,625/0,900 mm, đường âm không có support trong lòng và khả năng đo thông bore, cữ và mặt kín. Giữ hai bore đối chứng, G0 → coupon → A → B2 và điều kiện duyệt từng đợt trong [đặc tả in](print_specification.md). B1 chỉ được xem lại khi dữ liệu âm học hoặc khả năng in cho kết quả tốt hơn rõ. Khi hỏi giá, ghi SHA và hash từng file preview theo RFQ.

## Gioăng silicone

| Lead · nơi công bố | Quy cách và cách hỏi | Giá/thời gian và phần cần xác nhận |
|---|---|---|
| Tâm Thiên Phú · TP.HCM, Thạnh Xuân | Tấm silicone 1,5 mm, danh mục có 1,0 mm và cắt lẻ theo kích thước. Hỏi qua số/email trên trang về tấm dư gần 1,25 mm và khả năng cắt vòng nhỏ. | Giá, MOQ, độ dày thực và ETA **MANUAL_CHECK**. [Nguồn](https://tamthienphu.vn/san-pham/234-tam-silicon-chiu-nhiet-day-15mm) |
| Khonhua.net · kênh Hà Nội và TP.HCM | Silicone đặc 1,0 mm, 65 ± 5 Shore A theo trang, nhận cắt theo kích thước/bản vẽ. Hỏi cắt phôi nhỏ hoặc vòng đệm. | Dải 415.000–1.950.000 đ trên trang là theo quy cách, chưa có đơn vị áp dụng riêng cho miếng cắt lẻ. Giá lẻ và ETA **MANUAL_CHECK**. [Nguồn](https://khonhua.net/san-pham/tam-silicone-day-1-ly-1000x1mm/) |
| Vật tư ESANA · Shopee, listing ghi Hà Nội | Tấm 25 × 25 cm, tiêu đề có 1,0 và 1,5 mm. Chọn đúng phân loại, hỏi vật liệu đặc và độ cứng. | Giá cấp listing 28.000–80.000 đ. Giá biến thể, lô, kho, độ dày và giao hàng **MANUAL_CHECK**. [Listing](https://shopee.vn/T%E1%BA%A5m-silicon-M%C3%80U-%C4%90EN-ch%E1%BB%8Bu-nhi%E1%BB%87t-%C4%91%E1%BB%99-cao-25cm-x-25cm-d%C3%A0y-1mm-1.5mm-2mm-3mm-ch%E1%BB%91ng-s%E1%BB%91c-l%C3%A0m-%C4%91%E1%BB%87m-gio%C4%83ng-i.690501860.13699886135) |
| Cao Thanh · Hà Nội, Phúc Xá | Cung cấp O-ring silicone theo mẫu/kích thước, dải 40–80 Shore A công bố cho nhóm gioăng. Hỏi ID/OD, tiết diện, độ cứng và MOQ theo quy cách thật. | Công bố 7–10 ngày tùy loại và số lượng. Giá, nhận lô lẻ và ETA cho seed **MANUAL_CHECK**. [Nguồn](https://caothanh.vn/san-pham/gioang-cao-su-tron-oring/) |
| Oring Cao Su · Shopee | Shop công bố mã VMQ đỏ và quy ước OD × tiết diện. Lead VMQ đỏ tiết diện 1,0 mm, có OD 5 mm. | Shop hiển thị 14.000 đ ở nhóm VMQ 1,0 mm. Giá, tồn, kho và quy cách của biến thể **MANUAL_CHECK**. [Trang shop](https://shopee.vn/oringcaosu?entryPoint=ShopByPDP) |

[ICD](interface_control.md) ghi **ID/OD 2,8/5,4 mm sau ép**, dày tự do/ép 1,25/1,00 mm, hốc nominal Ø5,6 mm. Đây là seed **PROVISIONAL**. Xưởng cắt cần dung sai và kích thước phôi ở trạng thái tự do do kỹ sư chốt sau G0/coupon. Giữ profile gioăng mặt ghép theo `face_seal_template` revision dùng để thử.

| Phương án | Lợi ích | Điều cần kiểm |
|---|---|---|
| Cắt vòng phẳng từ tấm silicone đặc | Cùng cấu hình với seed, có thể hỏi cắt cả gioăng mặt ghép bằng profile. | Với bề rộng vòng sau ép danh nghĩa 1,30 mm, hỏi khả năng giữ đồng tâm, mép sạch và ít biến dạng. So chi phí thiết lập với số vòng thật. |
| Tự đột tấm bằng punch | Hợp thử ít vòng nếu đã có tấm/punch. Đột ID trước rồi căn bằng dưỡng để đột OD trên đế phẳng. | Dùng cỡ punch theo kích thước tự do đã chốt. Đo ở trạng thái tự do và trong gá ép, soi mép rách, bavia và lệch tâm. Đo dày/hồi phục sau ≥3 lượt, kiểm vòng tỳ 360°, lỗ thông và rò. Gioăng mặt ghép không tròn cần dưỡng theo profile hoặc dịch vụ cắt. |
| O-ring tiết diện tròn | Có thể tìm hàng sẵn hoặc hỏi gia công theo bản vẽ. | **DERIVED:** nếu lấy 2,8/5,4 mm làm kích thước tự do giả định, tiết diện tròn cần (5,4 − 2,8)/2 = 1,30 mm. VMQ OD 5 × tiết diện 1,0 mm cho ID 3,0 mm tự do. Khác biên dạng, khe và đường tỳ so với gioăng phẳng. Chỉ thử với cữ/rãnh phù hợp, sau khi kiểm chèn port, nén, rò và hồi phục. Chưa thấy vòng đúng seed xác minh được. |

Với cửa sổ nén 15–25% **DESIGN_ASSUMPTION**, công thức `(dày tự do − khe ép) / dày tự do` cho khe coupon danh nghĩa 0,75–0,85 mm với tấm 1,0 mm và 1,125–1,275 mm với tấm 1,5 mm. Khe seed 1,00 mm cho tương ứng 0% và 33,3% (**DERIVED**), nên hai tấm thử cần cữ riêng. Dùng dày đo thực tế để tính khe thử. Ca nén 8,33% đã ghi **FAIL** ở ME-03 vẫn là đầu vào khi kiểm tolerance. [Điểm mở](OPEN_ISSUES.md)

## Hàn ICS-40730 LGA bottom-port

| Lead · khu vực | Dịch vụ công bố và kênh hỏi | Phần cần xác nhận |
|---|---|---|
| EPARTS · TP.HCM, Thạnh Lộc | Lắp ráp SMT/DIP từ lô mẫu. Email support@eparts.vn. | Một carrier đã có phôi, khả năng nhận LGA bottom-port và kiểm port sau hàn **MANUAL_CHECK**. [Dịch vụ PCBA](https://eparts.vn/dich-vu/dich-vu-gia-cong-lap-rap-mach-dien-tu-pcba-40.html) |
| Linh Kiện 1993 / SVHB · TP.HCM | Hàn/lắp ráp SMT/DIP từ prototype. Hotline/Zalo trên trang. | Trang quảng bá báo giá nhanh. Phí, số lượng tối thiểu, hot-air/rework và lịch giao đúng ca LGA **MANUAL_CHECK**. [Dịch vụ hàn](https://linhkien1993.com/dich-vu-nhan-han-linh-kien-dien-tu-uy-tin-chuan-xac-tai-tp-hcm) |
| Meka · Hà Nội, Dương Nội | Dịch vụ SMT số lượng nhỏ, hướng dẫn hỏi từ một board. Hotline/Zalo 0981.464.189. | Bảng 2–3 ngày áp dụng tham khảo cho 5–10 board. Nhận một LGA do nhóm cấp, phí stencil và ETA **MANUAL_CHECK**. [Dịch vụ lô mẫu](https://meka.vn/gia-cong-smt-so-luong-nho-huong-dan-dat-hang-tu-1-board-mau/) |
| DeviceLab · Hà Nội | PCBA mẫu từ 5 bo, có stencil cắt laser, dùng kênh gửi yêu cầu trên trang. | Hỏi ngoại lệ một carrier hoặc ghép ca với A1 nếu kỹ sư duyệt. Giá, lịch và kiểm port cụ thể **MANUAL_CHECK**. [Dịch vụ PCBA](https://devicelab.vn/gia-cong-pcb/) |

**Hồ sơ kỹ sư đối chiếu trước khi nhận hàn.** TDK/InvenSense DS-000139 Rev. 1.1 (19/05/2020), **DATASHEET**. Bản lưu được nhận diện ở [S04](source_references.md#nguồn-kỹ-thuật-3), SHA-256 `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901`. [DS-000139 chính hãng](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf)

1. **Tr. 13, Hình 10/11.** Đối chiếu LGA bốn terminal, nominal 4,72 × 3,76 × 3,50 mm, port đáy Ø1,50 mm, góc chuẩn, pin 1, marking `730` và date/lot. So hình đáy với orientation thực để tránh lật gương. Ghi lô cùng ảnh hai mặt.
2. **Tr. 11, Hình 8/9.** Yêu cầu land 1:1 theo pad, stencil theo hình hãng, với ba aperture Ø0,65 mm và vòng kem hàn chia đoạn. Vòng land và vòng aperture khác nhau. Lỗ âm PCB được khuyến nghị Ø2,00 mm, căn thông với port. Kỹ sư so min bore, dung sai căn tâm và stack M-W2/G0 với lỗ thực vì ME-03 có ca hở căn tâm âm. Giữ lỗ âm sạch khỏi paste, flux, keo, cặn và thiếc tràn.
3. **Tr. 12 và Hình 1/Bảng 3 ở tr. 5.** Đề nghị stencil + reflow theo kem hàn và giới hạn nhiệt của hãng. Chỉ xét hot-air/rework do kỹ sư có kính soi, gá giữ, kiểm soát nhiệt bằng đo trên mẫu phù hợp và hồ sơ nhiệt theo cùng giới hạn. Giữ port khô, tránh thổi/hút qua port và tránh rửa siêu âm. Xác nhận cách bảo vệ cổng và kiểm mặt dưới sau lắp, kể cả bo dùng phủ bảo vệ.
4. **Nghiệm thu PROVISIONAL.** Lưu ảnh phôi, stencil và port trước/sau hàn, revision và profile nhiệt. Soi lỗ từ phía PCB, đo ID và kiểm căn tâm/mặt kín theo G0. Kiểm hở/chập bằng phép đo điện phù hợp với pinout, thử chức năng A1 theo [fixture FT-2R](../../hardware/breadboard/fixture_two_rail.md) và kiểm rò coupon trước khi dùng số liệu âm. Ngoại quan hỗ trợ kiểm lỗ và căn tâm. Mối hàn ẩn cần phương pháp kiểm phù hợp với kỹ sư, chẳng hạn X-ray khi có điều kiện.

**Đường dự phòng.** Nếu dịch vụ không nhận một mẫu hoặc chưa chứng minh quy trình cho bottom-port, giao kỹ sư phần cứng đánh giá phôi carrier/A1, stencil, kiểm soát nhiệt và phương án hàn mẫu. Hỏi riêng phí stencil, thiết lập, công hàn, kiểm tra và xử lý nếu mẫu lỗi. ICS-40730 là LGA trần, cần carrier đã hàn trước khi đấu fixture. Nếu thiếu đúng mic, phôi hoặc người có quy trình phù hợp, A-A/B analog **BLOCKED** cho hàn bench, tiếp tục A-D và B cơ khí preview. B dùng chính 01 INMP441 + 01 ICS-40730 của cùng bộ lắp, với main PCB cố định; giá gia công vùng carrier trên A1 cần đối trừ nếu đã nằm trong báo giá A1. [Điểm mở ME-03…05](OPEN_ISSUES.md)
