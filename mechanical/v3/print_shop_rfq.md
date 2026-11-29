# Phiếu hỏi giá và khả năng in adapter FT-801 V3

Kính gửi xưởng in 3D,

Nhóm đang chuẩn bị mẫu adapter FT-801. Xin báo giá tham khảo và nhận xét khả năng in theo danh mục. Các tệp **PROVISIONAL_PREVIEW chỉ dùng để hỏi giá. Đây không phải đơn đặt in.** Danh mục lấy từ M-W1 và sẽ cập nhật theo revision M-W2, G0 và coupon trước khi duyệt lô mẫu.

**Revision báo giá** M-W1 concept `d982126` · **Đơn vị STEP/STL** mm, tỉ lệ 1:1. Tên STEP có đuôi `_PROVISIONAL_PREVIEW.step`. Số lượng dưới đây là kịch bản báo giá cho một bộ khảo sát dùng chung đế và hai cặp gá.

| Đợt | Chi tiết STEP | Số lượng báo giá | Ghi chú |
|---|---|---:|---|
| 1 | `coupon_barb_v3` | 2 | Bore Ø2,05, thành đầu barb 0,900 mm. |
| 1 | `coupon_barb_v2` | 2 | Bore Ø2,60, thành đầu barb 0,625 mm. |
| 1 | `coupon_seat_clamp` | 2 | Hốc, cữ, pilot, thử đóng mở gioăng. |
| 2 · A | `common_inlet` | 1 | Đế dùng chung với B. |
| 2 · A | `single_top` | 1 | Dùng luân phiên A-D và A-A. |
| 2 · A | `digital_mount` | 1 bộ = 2 tai | Dùng lại ở B. |
| 2 · A | `analog_mount` | 1 bộ = 2 tai | Dùng lại ở B. |
| 3 · B | `dual_manifold` | 1 để ước giá | B1 M-W1 làm mốc. Cập nhật bằng B2 trong M-W2 và báo lại giá theo file mới. |
| 3 · B, tùy chọn | `blank_insert` | 1 | Dùng thử bịt cổng, báo riêng. |
| Tham chiếu | `seal_template`, `face_seal_template` | 0 in | Nếu có dịch vụ cắt silicone, báo riêng 2 vòng mic và 1 gioăng mặt ghép cho khảo sát. |

Ba cấu hình dùng lại đúng 01 INMP441 và 01 ICS-40730. Phần báo giá này chỉ tính chi tiết cơ khí. Miền khí `single_D`, `single_A`, `dual` và `dual_blank_A` là hình tham chiếu để thấy đường âm.

## Xin xưởng phản hồi

1. Báo riêng giá từng chi tiết và từng đợt, phí thiết lập, hậu xử lý, lựa chọn PETG/PLA coupon, VAT, vận chuyển, thời gian và số lượng tối thiểu. Cho biết thay đổi giá khi phải thử hai cài đặt cho coupon.
2. Nêu máy, vật liệu, nozzle Ø0,4 mm, line width và layer đề xuất. Mốc khảo sát là 0,42 mm và 0,16 mm. Cho xem đường đùn từng lớp tại tip 0,625/0,900 mm, hốc gioăng, vùng cầu và trần đường âm. Đề nghị ý kiến về hướng/split và cài đặt thành mỏng.
3. Đề xuất hướng in theo [đặc tả](print_specification.md), seam và vị trí support ngoài. Giữ mọi đường âm, hốc gioăng và mặt kín sạch support. Nêu vùng có nguy cơ cầu võng, lỗ co, elephant foot, xước, rỗ hoặc khó làm sạch.
4. Nêu kích thước nào xưởng đo được, phương tiện/độ phân giải và dung sai có thể cam kết sau coupon. Cho biết cách bàn giao ảnh slicer, báo cáo bore thông, mặt kín, bù co ngoài/lỗ và revision dùng để báo giá.
5. Xác nhận có thể làm theo thứ tự coupon → A → B, mỗi đợt chờ owner duyệt. Nếu cần sửa CAD, xin đánh dấu trực tiếp vị trí và lý do trên ảnh hoặc bản cắt.

Xin cảm ơn xưởng.
