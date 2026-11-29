# Giả định và giới hạn mô hình âm học adapter

**MODEL_SIM** dùng để sàng lọc hình học. Các mốc mới chờ đối chiếu với phép đo.

## Vật lý

- Không khí 25 °C, 101,325 kPa: ρ = 1,184 kg/m³, c = 346,1 m/s, η = 1,849e-5 Pa·s, γ = 1,4, Pr = 0,707.
- Ống tròn: Zwikker–Kosten đầy đủ bằng hàm Bessel (tổn hao nhớt và nhiệt, đúng cả ở ống rất hẹp). Ma trận truyền ABCD theo (p, U). Ở tần thấp ống hẹp gần đẳng nhiệt nên compliance lớn hơn công thức V/(ρc²) tới γ lần. Mô hình giữ hiệu ứng này; phép tự kiểm compliance dùng η → 1e-9 để so với công thức đoạn nhiệt.
- Rãnh B1/B2 không tròn: tổn hao theo bán kính thủy lực 2A/P, khối lượng và compliance theo diện tích thật. Đây là xấp xỉ.
- Bước tiết diện: hiệu chỉnh đầu Karal xấp xỉ 0,82·a_nhỏ·(1 − 1,35·a_nhỏ/a_lớn). Ảnh hưởng nhỏ trong 20–2000 Hz.
- Hai nhánh B nối song song tại junction tâm. Hình học hiện hành lấy các đoạn từ CAD. Trong lượt M-W1, B1 thêm thể tích hai đầu obround (phần plenum ngoài 24 × 5,12 mm²) như cavity tập trung ở chân riser.
- Rò: ống hẹp Ø d dài 1 mm ra môi trường (p = 0), đặt sau gioăng mỗi cảm biến. Ø 0,05–0,3 mm là proxy, không phải số đo.

## Phần chưa biết, thay bằng sweep

| Đại lượng | Sweep | Lý do |
|---|---|---|
| Nguồn | Áp suất lý tưởng tại đầu PVC; hoặc nguồn thể tích có khoang chestpiece V_cp 0,3 / 1 / 3 cm³ | Trở kháng nguồn chestpiece FT-801 chưa đo. Nguồn áp suất phóng đại Q cộng hưởng; nguồn thể tích cho suy hao chung do thêm khí |
| Chiều dài PVC tự do | 15 / 30 / 60 mm, ID 4 mm | Theo spec §8; ID danh nghĩa IFU FT-801 |
| Khoang trước màng mic | 0,2 / 1 / 3 mm³, kết thúc kín | Datasheet không công bố; tải màng chưa biết |
| Dung sai | Lệch dài một nhánh +1 mm, lỗ carrier ±0,1 mm | Ví dụ biên, không phải phân bố |

Giả định FT-801: phần PVC sau điểm cắt (nhánh Y, tai nghe) đã tháo, hệ kín sau adapter. Lượt mô hình hiện hành lấy L/A/V của B2 rãnh T mở từ CAD M-W2. Lượt lịch sử M-W1 dùng phác T tròn Ø2,6 mm. [Nguồn hình học và kết quả từng lượt](README.md)

## Không bao gồm

Đáp ứng mic, AFE, ADC, HPF mic (không nhân đôi HPF). Truyền rung qua thân, rò qua vật liệu in, nhiệt độ cơ thể, tải màng chestpiece thật, phantom. Cộng hưởng chỉ là sàng lọc, không phải resonance đo của hệ FT-801.
