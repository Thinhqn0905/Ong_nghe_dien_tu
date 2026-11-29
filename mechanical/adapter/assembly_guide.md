# Lắp và tháo adapter FT-801 V3 · PROVISIONAL

## Chọn cấu hình khi đã tắt nguồn và chờ rail xả

| Cấu hình | Top | Gá và cảm biến | Dây |
|---|---|---|---|
| A-D | `single_top` | Một `digital_mount` và INMP441 | 6P, +Y |
| A-A | Cùng `single_top` | Một `analog_mount` và ICS-40730, một A1 | 8P, −Y |
| B2 (B mặc định) | `dual_manifold_B2` | Chính hai gá và hai mic ở trên, một A1 | 6P +Y và 8P −Y |

Mỗi bộ có 01 INMP441 + 01 ICS-40730. A-D và A-A thay phiên dùng từng mic trong bộ. B giữ cả hai mic khi đổi stream. Dùng B1 để đối chứng khi đo. Main revision dùng [dual ICD](../../docs/design/electrical/dual_icd.md) và hai DIN riêng. Legacy V2 dùng gá và wiring V2.

## Trình tự lắp

1. Giữ màng, shaft và cơ chế xoay FT-801. Giữ PVC Y-05 trên shaft. Tại G0, đo hai chiều ngập và đoạn tự do trước khi quyết định chiều dài cắt ống. Lắp barb đúng chiều, giữ lỗ sạch, đỡ riêng thân và dây.
2. Chọn vòng kín mặt ghép. Dùng vòng tròn cho A và obround cho B1/B2. Lau mặt ghép, soi rãnh, bỏ ba via, đặt gioăng vào rãnh rồi ráp top đúng góc thiếu lỗ M3. Siết đều ba điểm tới mặt cữ cứng, giữ ê-cu dưới đế. Hành trình vít, mép vặn và chỗ đưa dụng cụ chờ coupon.
3. Đặt vòng silicone đúng hốc từng port và hướng bottom-port xuống lỗ. Căn từ tâm lỗ carrier, kiểm vòng tỳ 360° không có via, thiếc hay linh kiện. Cữ kê chạm mặt dưới PCB, hai tai giữ mép trên. Bắt vít M2.5 vào pilot mù đến khi kẹp tỳ cữ, kiểm PCB phẳng. Kiểm căn dịch ≤ 0,20 mm tại từng mối. Dùng jig căn hoặc dấu quang học sau khi biết footprint thật, vì CAD chưa có chốt định tâm riêng cho carrier.
4. Luồn dây theo +Y cho D và −Y cho A, dùng hai tai riêng trong B. Chừa độ chùng ở PCB và không siết dây đến biến dạng. Đầu cắm XH nằm ngoài top. Giữ bao thao tác ít nhất đến cao độ 9,8 + 12 mm tính từ mặt main ở vùng giả định, thêm khoảng uốn và thao tác tay theo mẫu thực. Dây, phích, A1 và hộp main thật chờ G0.
5. Khi tháo, tắt nguồn và chờ xả, mở dây rút nếu cản chuyển động, giữ trực tiếp housing và rút thẳng theo trục header. Nới hai kẹp, nhấc carrier theo +Z. Khi thay top, tháo ba vít M3 và làm sạch rãnh trước khi lắp lại.

`blank_insert` dùng để đánh giá nhánh bịt trong B2 với vòng kín mic đã đặt. Dùng tại vị trí A hoặc D, bỏ carrier và kẹp ở chính vị trí đó. Top A là cấu hình thường dùng cho một mic. Giữ thể tích nhánh cụt tính từ CAD khi dùng blank trong phép thử B.

## Hướng coupon và mặt ghép

- Đế và coupon barb đặt mặt rộng Z=0 xuống, barb hướng lên theo trục in. Dùng hai coupon Ø2,05 và Ø2,60 để so lỗ, thành, lực lắp, rút và rò. Coupon Ø2,60 giữ đối chứng thành mỏng của V2.
- Top B2 đặt mặt ghép Z=0 xuống, cữ PCB hướng lên. Slicer để trống rãnh, seat, bore, pilot. B2 có rãnh thông ra cả mặt ghép. Độ rộng mái cần bắc ngang tối đa 2,65 mm ở vùng tròn. Dùng [coupon B2](coupons/) để soi mặt cầu, sụp sợi, lỗ đứng, rãnh kín và biến dạng mặt ghép. Có thể làm sạch từ mặt ghép trước khi gắn đế.
- Tại G0, đo lỗ carrier analog sau hàn, kiểm Ø2,04–2,10 mm và dịch tâm tương đối giữa port package và lỗ carrier ≤ 0,20 mm. Kiểm riêng dịch tâm carrier với hốc/bore ≤ 0,20 mm. Với package Ø1,60 mm max, biên bao phủ là +0,020 mm trong cửa sổ này. Dùng ảnh có thước hoặc jig quang học để xác nhận; nếu vượt cửa sổ, giữ BLOCKED và cập nhật theo footprint thật.
- Đo độ sâu hốc 0,18–0,22 mm, cữ PCB 0,79–0,81 mm, rãnh mặt ghép 0,96–1,04 mm và gioăng tự do 1,23–1,27 mm theo lô. Dùng coupon seat/clamp và cặp kẹp tương ứng để kiểm nén 15–25% với stack thực, khẩu độ sau ép, mặt tỳ, rò và hồi phục qua ≥3 lượt ép–nhả. Nếu nén thiếu, đo khe khi chạm cữ rồi hiệu chỉnh chiều cao cữ, độ sâu hốc hoặc dải gioăng theo mẫu đo và kiểm lại coupon. Thử thêm mô-men pilot M2.5, độ phẳng và lực lên PCB. PETG là vật liệu thử. PLA dùng để khảo sát hình. Gioăng dùng silicone tấm.

G0, lực nén/giữ, rò, in thử và lắp main thật vẫn PENDING_HARDWARE hoặc PENDING_COUPON. Xem [ma trận kiểm](verification_matrix.csv) và [hình chiếu](drawings/orthographic.png) để phân biệt kích thước danh định và giới hạn khảo sát.
