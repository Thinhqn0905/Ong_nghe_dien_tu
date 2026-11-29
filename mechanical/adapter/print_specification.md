# Đặc tả chuẩn bị in adapter FT-801

**PROVISIONAL · mm.** Dùng [STEP/STL](exports/preview/) và [coupon](coupons/) để xem đường chạy và hỏi khả năng in. G0, coupon và phép đo vẫn mở. B dùng manifold B2 theo D-V3M-11. B1 dùng để đối chiếu.

## Quy trình dự kiến

| Mục | Thiết lập và cách kiểm |
|---|---|
| Vật liệu | PETG ưu tiên cho coupon đại diện và thân. PLA dùng khảo sát nhanh hình và cách kẹp. Lặp lại phép đo fit, rò và độ bền trên PETG cùng lô với mẫu. Dùng silicone tấm cho gioăng. TPU là phương án có điều kiện cần thử kín riêng. |
| Đùn và lớp | Nozzle Ø0,4 mm. Line width 0,42 mm và layer 0,16 mm là điểm xuất phát PROVISIONAL. Có thể so layer 0,12–0,20 mm. Lưu line width thực ở vòng trong/ngoài, lớp đầu, tốc độ, seam, vật liệu/lô, máy và slicer/version. Soi từng lớp tại vùng thành mỏng và trần đường âm. |
| Đường âm | Cấm support nằm trong bore, đường T/Y/plenum, seat và vùng kín. Dùng support ngoài khi lấy ra dễ và không xước mặt tỳ. Nếu trần cầu không tạo được đường thông hoặc có sợi chảy trong lòng, đổi hướng/split rồi kiểm lại mối ghép, hình học khí và rò. |
| Bù co và XY | Mở STEP/STL theo mm, tỉ lệ 1:1. Lượt đầu đo riêng ngoài barb, ID bore, mặt/lỗ ghép, seat và cữ. Tách bù XY ngoài, XY lỗ, lớp đầu và sai số Z. Ghi dấu và giá trị bù theo coupon cùng hướng, vật liệu và máy. Bảo toàn datum, mô hình L/A/V và revision khi đổi CAD. |
| Mặt kín | Kiểm phẳng và vòng tỳ 360°, seam, ba via, sợi thừa, khe rãnh và vết support. Vệ sinh không làm mất cữ. Gá cứng nhận lực siết, không ép lên mic, thiếc hoặc làm cong PCB. |
| Vách và rò | Slicer phải cho thấy đường đùn bao kín liên tục trên các lớp cần kín. Infill 100% vẫn cần thử rò thực tế. Ghi vết xước, porosity, seam và khe sau ≥3 lượt lắp/ép–nhả. |

## Hướng in khảo sát theo chi tiết

| Chi tiết STEP | Hướng hoặc cách làm PROVISIONAL | Vị trí soi |
|---|---|---|
| `common_inlet` | Trục barb thẳng đứng, đầu barb hướng lên, mặt ghép về bàn phẳng. Dùng cùng hướng trên coupon barb. | Mép bore và mặt ghép ở lớp đầu, elephant foot, vòng đùn ở tip và chân côn. |
| `single_top` | Đặt mặt ghép Z=0 xuống bàn, seat/cữ mở lên. So thêm hướng nghiêng khi rãnh kín phía bàn bị khép. | Miệng bore, rãnh gioăng mặt ghép, cữ và pilot. |
| `dual_manifold_B1` (đối chứng) | So mặt ghép xuống bàn với hướng nghiêng/dựng cạnh. Dùng coupon để đánh giá trần khoang khi in mặt ghép xuống. | Rãnh mặt ghép, dải nhựa sát khoang chỉ 0,30 mm nominal tại đầu bán nguyệt B1, lỗ hai nhánh và hai tai dây. |
| `dual_manifold_B2` và `coupon_B2_channel` | Đặt mặt ghép Z=0 xuống và cữ hướng lên theo hướng khảo sát. Kiểm vùng bắc cầu tối đa 2,65 mm ở vùng tròn. So hướng mặt rãnh lên khi slicer cho thấy cầu võng, dùng điểm tựa ngoài vùng kín. Nếu phải tách part, kiểm lại mối ghép và đường âm. | Giao T/Y, cả hai đầu ra, bề mặt ghép và khả năng dọn sợi từ đầu đường âm. |
| `digital_mount`, `analog_mount` | Mỗi gá gồm hai tai rời. Tách đặt từng tai, chân phẳng xuống, trục vít theo Z. Kiểm cầu dưới môi kẹp và thử lại trong coupon. | Hai tai đủ số lượng, cữ, độ ăn vít, mặt tỳ PCB. |
| `blank_insert` | Mặt chân ổn định xuống, trục vít theo Z. Dùng bridge/support ngoài nếu cần và giữ mặt đè gioăng sạch. | Độ phẳng vòng kín và lỗ bắt vít, kiểm bịt và rò. |
| `coupon_barb_v3`, `coupon_barb_v2` | Đặt đế phẳng xuống, đầu barb hướng lên như đế chung. | Ø ngoài tại tip/peak/root, ID và thành, độ ngập, lực cắm/rút kéo dọc và vết nứt. |
| `coupon_seat_clamp` | Mặt đáy xuống, hốc và cữ hướng lên. Dùng cặp tai gá tương ứng để đánh giá ép. | Pilot, mô-men, đồng phẳng, cong carrier và độ hồi gioăng. |
| `seal_template`, `face_seal_template`, `single_face_seal_template` | Mẫu cắt silicone theo profile trên mặt XY. | ID/OD hoặc bề rộng rãnh, dày tự do/sau ép, vật liệu, lô và độ hồi. |

## Coupon thành và lỗ

- **Ø2,05 mm** cho thành barb mỏng nhất **0,900 mm** tại tip Ø3,85 mm. Hai line 0,42 mm chiếm 0,84 mm trên danh nghĩa, dư 0,060 mm. Ở biên tip 3,80 và bore 2,10 mm, thành còn 0,850 mm và dư 0,010 mm. Cả hai là tính hình học. Xưởng xác nhận đường đùn thực quanh vành, bao gồm seam và bù lớp đầu.
- **Ø2,60 mm** đối chứng cho thành **0,625 mm**, thiếu 0,215 mm so với hai line 0,42 mm. Yêu cầu đề xuất chế độ thành mỏng/line width biến thiên và hình preview. Nếu đường đùn, độ bền hoặc rò không đạt, xem phương án insert hoặc sửa profile sau G0 và đối chiếu âm học. Thay đổi có chi phí hoặc đổi linh kiện chính cần owner duyệt.
- Ø2,05 giảm tiết diện **37,83%** so với Ø2,60. Giữ cả hai coupon đến khi có dữ liệu fit, rò và so sánh âm học. Không ép mũi khoan hoặc pin quá cỡ qua mẫu. Ghi actual theo mẫu/lượt với pin GO/NO-GO, soi hai đầu và đo tiết diện coupon hy sinh nếu cần kiểm thành tại tip.
- Kiểm rò từng port B2. Chờ owner duyệt từng đợt theo thứ tự G0 → coupon → A → B2. Ghi ID coupon, revision/hash, điều kiện in, kích thước thực, G0 PVC, vách, độ ngập/lực, trạng thái thông lỗ, phẳng, mô-men/chu kỳ kẹp, nén/hồi phục và phép đo rò. Cửa sổ nén 15–25% của M-W1 là DESIGN_ASSUMPTION cần xác nhận theo vật liệu/stack. Mỗi ca lỗi giữ ảnh/số đo và lý do rồi cập nhật CAD/slicer cho lô mới.

[ICD cơ khí](interface_control.md) · [Quy trình đo G0](measurement_guide.md) · [Quy trình rò và âm học](../acoustic_test_protocol.md) · [Checklist MG0–MG8](release_checklist.md)
