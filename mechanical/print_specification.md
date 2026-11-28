# Thông số chế thử adapter V1 · PROVISIONAL

Các STEP/STL có tên **PROVISIONAL_PREVIEW**. In coupon theo số đo thật trước khi chọn thông số cho thân và kẹp.

| Mục | Bắt đầu chế thử | Cách kiểm |
|---|---|---|
| Thân, hai kẹp | PETG. Nozzle 0,4 mm, lớp 0,16–0,20 mm, đường đùn khoảng 0,42 mm; ≥3 đường thành, 100% infill cho mẫu nhỏ này. Nhiệt và bù co theo filament/máy và coupon. | Cắt coupon cùng hướng để xem thành và khe in. Đo lỗ âm, vòng barb, mặt tỳ gioăng và lỗ vít. Kiểm rò thô và T07 mỗi khi đổi máy hoặc hướng. |
| Gioăng | Vòng cắt tấm silicone xốp kín ô là phương án đầu. TPU mềm có thể thử nếu bề mặt kín, lớp 0,12–0,16 mm, 100% infill và thành liên tục. | Đo ID/OD sau ép và hồi phục sau 3 chu kỳ. Với hình học dựng thử, gối 0,85 mm cộng hốc 0,25 mm cho dày ép 1,10 mm, từ dày tự do 1,40 mm tương ứng khoảng 21,4%. Chọn khoảng nén theo vật liệu đã mua và thử rò. |
| Hướng thân | Trục barb thẳng đứng, mũi barb hướng lên, mặt PCB hướng bàn. Đỡ vùng mặt thân lõm giữa hai gối bằng support có thể tháo từ ngoài, chặn support khỏi đường âm và hốc. Bố trí brim cho gối/chân kê nếu cần. | Xem từng lớp trong slicer, đặc biệt vai barb, lòng Ø1,6 mm và hốc 0,25 mm. Làm phẳng/đo lại mặt kín sau khi gỡ support. Nếu máy khó giữ mặt chuẩn, thử hướng khác trên coupon và kiểm biến dạng, độ thông và độ kín. |
| Hướng kẹp | Nằm phẳng với lỗ vít hướng trục Z, in hai kẹp. | Kiểm vòng đệm tỳ trọn, vít xuyên nhẹ, kẹp nằm phẳng sau lắp. |
| Dung sai khảo sát | Bắt đầu với mục tiêu sai số kích thước ±0,15 mm cho biên ngoài và độ rộng; đo trực tiếp lỗ nhỏ, vị trí lỗ và trục. Khảo sát ba coupon barb với biên đường kính danh nghĩa, −0,10 mm, +0,10 mm so với bản theo số đo. | Dùng chốt GO/NO-GO, ảnh phóng đại và thước cặp. Bù lỗ riêng trong CAD/slicer nếu sai số vượt ngân sách; giữ chênh kích thước sau hiệu chỉnh trong ngân sách lệch tâm theo code và đo nén thực. |
| Tệp chế thử | Các bản xem trước gồm thân và hai kẹp. Gioăng lấy kích thước từ bảng để cắt coupon theo vật liệu. | Giữ mốc CAD, máy, slicer và cài đặt. Chặn phát hành đến khi đạt fit thật, khả năng tháo lắp, kiểm rò và T04–T07. |

Thành nhỏ nhất mô hình ở đầu barb là 1,125 mm và phép kiểm CAD dùng 1,00 mm. Độ kín phụ thuộc đường đùn thực tế, đặc biệt khi thay bề rộng line, hướng lớp hoặc sửa bề mặt. Tách lực từ ống/dây bằng gá khi đo phantom.
