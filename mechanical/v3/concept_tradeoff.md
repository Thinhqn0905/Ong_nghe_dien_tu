# FT-801 V3 · Top A và đối chiếu B1/B2

**M-W2 · PROVISIONAL.** D-V3M-04 ưu tiên B2. A-D và A-A dùng top một port. B2 dựng đủ hai port và tái dùng gá D/A, PCB proxy và hai cảm biến theo D-V3M-05. B1 vẫn có top và miền khí riêng để mô hình và đối chứng. W3 dùng dữ liệu âm học để đề xuất kết cấu cuối.

![Hai mặt ghép và các coupon từ B-rep](drawings/parts_coupons.png)

| Tiêu chí nominal | B1 · plenum obround | B2 · T hai rãnh mở tại mặt ghép |
|---|---|---|
| Phân phối | Rộng 3,20 × sâu 1,60 mm. Hai lỗ đứng Ø2,60 dài 3,20 mm. | Hai rãnh rộng 2,15 × sâu 1,45 mm, inlet tròn Ø2,60. Hai lỗ đứng Ø2,60 dài 3,35 mm. |
| Chiều dài / L/A từ biên junction tới đáy seat | 15,225 mm / 2,878 mm⁻¹ mỗi nhánh. | 15,025 mm / 4,225 mm⁻¹ mỗi nhánh. Phần rãnh thẳng 9,65 mm, tiết diện 3,1175 mm². |
| Thể tích rãnh dưới / manifold tới đáy hai seat | 138,308 / 172,287 mm³. | 85,373 / 120,945 mm³. Manifold giảm 51,342 mm³ (29,8%). |
| Thể tích toàn miền từ barb tới hai package proxy | 227,449 mm³. | 176,107 mm³. |
| Mối kín và in thử | 1 PVC/barb, 1 gioăng obround đế/top, 2 vòng mic. Mái rãnh rộng đến 3,40 mm ở biên. | Cùng số mối kín. Đế đóng hai rãnh. Đặt mặt ghép xuống, cho bắc cầu tối đa 2,65 mm ở vùng tròn và giữ lỗ sạch support. Mở đế để soi và vệ sinh. |
| Lắp | Hai port cách 24,50 mm, hai gá ở ±12,25 mm. | Cùng datum. Hai hướng dây ±Y. Cữ PCB và vít pilot mù; bố trí XH bên ngoài miền khí. |

L/A là tổng hình học của rãnh thẳng, khuỷu hữu hiệu và đoạn đứng. Hai nhánh nhựa B2 đối xứng danh định. Lỗ carrier Ø0,80/2,05 và port package Ø0,25/1,50 làm tổng L/A từ junction tới hết proxy còn khoảng 12,66/5,01 mm⁻¹ (D/A). B2 giảm dung tích nhưng tăng L/A của phần nhựa. Mô hình W3 cần xét quán tính, hiệu chỉnh đầu ống, tổn hao và tải từng mic trước khi kết luận. Các bảng dùng tích phân B-rep và chiều dài hữu hiệu có trong [results.json](results.json).

![Bốn miền khí và hai thể tích phân phối](drawings/air_domain.png)

Top A có vòng kín tròn riêng, đường đứng Ø2,60 dài 4,8 mm. A-D/A-A có thể tích lần lượt 68,766/73,672 mm³. Trong B, giữ hai mic khi đổi stream. Nếu thử blank, dùng cùng vòng mic và để khí cụt trong mô hình. Khi cần một mic cho phép đo thông thường, dùng top A.

Giữ profile ngoài barb FT-801 Ø3,85/5/4 mm, côn dài 4,5 + 2,5 mm; đặt trên đoạn thẳng PVC trước chỗ chia Y. Bore Ø2,05 cho thành 0,900 mm nominal và 0,850 mm ở góc mỏng 3,80/2,10. Bore Ø2,60 làm thành 0,625 mm; giữ làm coupon đối chứng. ID PVC 4 mm danh nghĩa theo IFU tr.1. Fit ống, xác nhận bắc cầu, nén, rò và hiệu quả âm học chờ G0/coupon/W3. [IFU FT-801](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf)

[ICD](interface_control.md) · [Hướng dẫn lắp](assembly_guide.md) · [Các tham số](parameters.csv)
