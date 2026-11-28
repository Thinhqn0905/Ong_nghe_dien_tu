# Chế thử adapter V2 · PROVISIONAL

Ba cặp [STEP/STL](../reports/handoff/v2_w1-mech.md) đặt tên `PROVISIONAL_PREVIEW` gồm `adapter_v2_base`, `mount_inmp441` và `mount_ics40730`. STEP dùng đơn vị mm. Khi nhập STL chọn mm. Chỉnh bảng `Parameters` trong [FreeCAD](adapter_v2.FCStd) để kiểm ý tưởng hoặc chạy [source](adapter_v2_build.py) bằng `--set Alias="giá trị mm"` cho một run có dấu vết. PCB, mic, PVC và gioăng trong FCStd là tham chiếu lắp. Mở một nhóm cartridge mỗi lần.

| Mục | Bắt đầu đánh giá | Cách kiểm trước khi phát hành mẫu |
|---|---|---|
| Thân | Giữ barb V1 Ø3,85 → 5 → 4 mm, dài 7 mm. Đường âm Ø2,6 mm, hốc gioăng Ø5,6 × 0,2 mm. Thành hướng kính danh nghĩa mỏng nhất 0,625 mm, cần đánh giá theo bề rộng đùn thật hoặc đổi chu trình chế tạo | Coupon barb ba cỡ theo số đo thật, GO/NO-GO lòng, kiểm lòng thông/thành đủ kín. Giữ không có support trong lỗ. Nếu thành/lòng không ổn, sửa sau đo fit và kiểm lại đường âm |
| Hướng thân | PETG cứng hoặc PLA thử. Xem trục barb thẳng đứng và barb hướng lên. Kiểm gối nhỏ và mặt hốc đối diện bàn. Xưởng chọn layer/nozzle, support mặt cần thiết và bù co dựa trên coupon | Xem ở slicer từng lớp quanh lòng, thanh gối, barb, tai và lỗ vít. Kiểm xước, vật sót, độ phẳng và rò FDM trước lắp |
| Hai kẹp | Một kẹp mỗi nhánh. Ưu tiên đặt mặt trên phẳng về bàn để túi PCB hướng lên, lỗ vít hướng Z. Kiểm cầu thấp tại khe dây và lớp vát khi slice | Lấy số đo mép chừa, chiều cao kẹp, đầu phích cắm và dây trên mẫu. Kiểm hai cữ chịu ép đều, kẹp trùng mặt thân, không đè linh kiện/pad |
| Gioăng | Vòng silicone mềm kín ô hoặc đặc mềm, ID/OD sau ép Ø2,8/5,4 mm danh nghĩa. Dày tự do 1,25 mm, chiều cao ép 1,00 mm (= 0,8 + 0,2 mm) | Đo ID thực cả trước/sau ép, độ phẳng, nén, lún và kiểm rò qua ≥3 lượt. Thay vật liệu/chiều dày sau khi có mẫu |
| Lắp và phát hành | G0 → coupon → lắp khô → kiểm rò trên phantom. Ghi revision FreeCAD, slicer, vật liệu, hướng, thông số và batch | Dùng [checklist G0](measurement_checklist.md). Sau G0 mới đề nghị phát hành geometry chế thử đã đo. Mẫu in chỉ dùng trên fixture/phantom |

---

﻿# Thông số chế thử adapter V1 · PROVISIONAL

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
