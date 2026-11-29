# Phiếu hỏi giá và khả năng in adapter FT-801

Kính gửi xưởng in 3D,

Nhóm đang chuẩn bị mẫu adapter FT-801. Xin báo giá tham khảo và nhận xét khả năng in theo danh mục. Các tệp **PROVISIONAL_PREVIEW chỉ dùng để hỏi giá. Đây không phải đơn đặt in.** Danh mục dùng [exports preview](exports/preview/) và [coupon](coupons/). Sau G0 và coupon, đối chiếu lại revision trước khi duyệt lô mẫu.

**Revision báo giá** ghi commit và SHA256 của từng tệp đính kèm · **Đơn vị STEP/STL** mm, tỉ lệ 1:1. Tên STEP có đuôi `_PROVISIONAL_PREVIEW.step`. Số lượng dưới đây là kịch bản báo giá cho một bộ khảo sát dùng chung đế và hai cặp gá.

| Đợt | Chi tiết STEP | Số lượng báo giá | Ghi chú |
|---|---|---:|---|
| 1 | `coupon_barb_v3` | 2 | Bore Ø2,05, thành đầu barb 0,900 mm. |
| 1 | `coupon_barb_v2` | 2 | Bore Ø2,60, thành đầu barb 0,625 mm. |
| 1 | `coupon_seat_clamp` | 2 | Hốc, cữ, pilot, thử đóng mở gioăng. |
| 1 | `coupon_B2_channel` | 2 | Soi rãnh, mặt cầu và lỗ hai nhánh. |
| 2 · A | `common_inlet` | 1 | Đế dùng chung với B. |
| 2 · A | `single_top` | 1 | Dùng luân phiên A-D và A-A. |
| 2 · A | `digital_mount` | 1 bộ = 2 tai | Dùng lại ở B. |
| 2 · A | `analog_mount` | 1 bộ = 2 tai | Dùng lại ở B. |
| 3 · B | `dual_manifold_B2` | 1 để ước giá | Manifold T hai cổng. |
| 3 · B, tùy chọn | `blank_insert` | 1 | Dùng thử bịt cổng, báo riêng. |
| Tham chiếu | `seal_template`, `face_seal_template` và `single_face_seal_template` | 0 in | Nếu có dịch vụ cắt silicone, báo riêng 2 vòng mic và 1 gioăng mặt ghép mỗi loại A/B2 cho khảo sát. |

Ba cấu hình dùng lại đúng 01 INMP441 và 01 ICS-40730. Phần báo giá này chỉ tính chi tiết cơ khí. Miền khí `single_D`, `single_A`, `B1` và `B2` biểu diễn miền khí. Báo giá theo tên chi tiết trong bảng.

## Xin xưởng phản hồi

1. Báo riêng giá từng chi tiết và từng đợt, phí thiết lập, hậu xử lý, lựa chọn PETG/PLA coupon, VAT, vận chuyển, thời gian và số lượng tối thiểu. Cho biết thay đổi giá khi phải thử hai cài đặt cho coupon.
2. Nêu máy, vật liệu, nozzle Ø0,4 mm, line width và layer đề xuất. Mốc khảo sát là 0,42 mm và 0,16 mm. Cho xem đường đùn từng lớp tại tip 0,625/0,900 mm, hốc gioăng, vùng cầu và trần đường âm. Đề nghị ý kiến về hướng/split và cài đặt thành mỏng.
3. Đề xuất hướng in theo [đặc tả](print_specification.md), seam và vị trí support ngoài. Giữ mọi đường âm, hốc gioăng và mặt kín sạch support. Nêu vùng có nguy cơ cầu võng, lỗ co, elephant foot, xước, rỗ hoặc khó làm sạch.
4. Nêu kích thước nào xưởng đo được, phương tiện/độ phân giải và dung sai có thể cam kết sau coupon. Cho biết cách bàn giao ảnh slicer, báo cáo bore thông, mặt kín, bù co ngoài/lỗ và revision dùng để báo giá.
5. Xác nhận có thể làm theo thứ tự G0 → coupon → A → B2, mỗi đợt chờ owner duyệt. Nếu cần sửa CAD, xin đánh dấu trực tiếp vị trí và lý do trên ảnh hoặc bản cắt.

Xin cảm ơn xưởng.

## Người nhận dự kiến

Danh sách để owner chọn nơi hỏi giá, tra **29/11/2026**. Cả sáu nơi công bố FDM PLA/PETG. Đọc giá theo đúng điều kiện từng trang. Thời gian báo giá, thời gian máy và thời gian nhận hàng là ba mốc khác nhau.

| Xưởng · khu vực | Kênh gửi file và nhận báo giá | Giá công bố (VNĐ) | Thời gian công bố | Kiểm cấu hình Ø0,4 / layer 0,12–0,16 mm | Nguồn |
|---|---|---|---|---|---|
| Good Gearz · TP.HCM, Bảy Hiền | Zalo qua trang giá, nhận STL/STEP/3MF/OBJ | PLA/PETG chuẩn từ 1.200 đ/g, tối thiểu 70.000 đ, nhận 1 mẫu | Báo trong ngày. Máy chạy mẫu nhỏ khoảng 30 phút đến 2–3 giờ | Công bố layer 0,12–0,28 mm. **MANUAL_CHECK** nozzle và coupon. | [Bảng giá](https://goodgearz.com/bang-gia-in-3d/) |
| CT3D · TP.HCM, Linh Trung/Tam Bình/Quận 6 cũ | Website, Zalo 0975 008 728 hoặc email trên trang, nhận STL/STEP/OBJ/3MF | PLA/PETG từ 650 đ/g, dưới 50 g áp dụng mức tối thiểu. Chế độ 0,08–0,12 mm báo theo file. | 1–3 ngày với file sẵn là mốc thị trường trên bài 19/10/2026. ETA xưởng **MANUAL_CHECK**. | Có lớp 0,12 mm trong dải công bố. **MANUAL_CHECK** nozzle, layer 0,16 mm và coupon. | [Bảng giá và quy trình](https://ct3dgroup.com/cong-nghe/gia-in-3d-tphcm/) |
| Tiệm 3D · TP.HCM, Tân Phú/Thủ Đức | Form báo giá hoặc Zalo 0384 844 730, gửi file kèm kích thước. Tân Phú tiếp nhận trực tuyến. | Mốc tham khảo 08/2026 tại TP.HCM, PLA 2.000–3.000 đ/g, PETG 2.500–3.500 đ/g. Giá xưởng theo file. | Tham khảo 1–3 ngày cho PLA/PETG. ETA xưởng **MANUAL_CHECK**. | **MANUAL_CHECK** nozzle, layer và coupon. | [Kênh gửi và bảng tham khảo](https://tiem3d.com/blog/in-3d-o-dau-tphcm/) |
| 3D Minion · Hà Nội | Form tư vấn trên trang dịch vụ, nhận STL/STEP/OBJ | Công bố từ vài chục nghìn đồng cho chi tiết nhỏ. Đơn giá **MANUAL_CHECK**. | Báo trong ngày. Có thể lấy chi tiết nhỏ trong ngày, lịch cụ thể theo file. | Nhận 1 mẫu. **MANUAL_CHECK** nozzle, layer và coupon. | [Dịch vụ FDM](https://3dminion.com/dich-vu/dich-vu-in-3d-fdm/) |
| TT Minimal · Hà Nội, Thanh Liệt | Form đính kèm file hoặc Zalo trên trang. Công cụ ước tính nhận STL/OBJ/3MF. | PLA/PETG dưới 1 kg 1.500 đ/g, mốc 800 đ/g áp dụng từ 4 kg | Công cụ ước tính khoảng 5 giây theo công bố. Hạn phản hồi và ETA xưởng **MANUAL_CHECK**. | **MANUAL_CHECK** nozzle, layer và coupon. | [Dịch vụ và bảng giá](https://www.ttminimal.com/in-3d/) |
| SAN3D · Hà Nội, Vân Canh | Email san3d02@gmail.com theo trang dịch vụ, định dạng nhận **MANUAL_CHECK** | PLA/PETG dưới 1 kg 1.000 đ/g. Trang có biểu phí theo giờ riêng, cách áp dụng **MANUAL_CHECK**. | **MANUAL_CHECK** thời gian báo giá và lịch in. | **MANUAL_CHECK** nozzle, layer và coupon. | [Biểu giá và liên hệ](https://san3d.vn/dich-vu-in-3d/) |
