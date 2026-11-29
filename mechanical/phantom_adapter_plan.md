# Phương án phantom tim/phổi và adapter FT-801 cho T04–T07

Phương án r0 lưu cơ sở thiết kế. Wave 3 dùng [CAD và checklist đo mẫu r1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.md), [protocol T04–T07 và G2 r1](phantom_protocol_t04_t07.md) và [danh sách mua hoặc mượn tại Việt Nam](phantom_bom_vn.md). Dùng r1 cho thao tác bench và thông số chế thử.

Thử trên phantom theo §1.2 và §5 của [đề bài](../ong_nghe_dien_tu.md) và §5 của [kế hoạch Phase 1](../docs/01_phase1_sensor_simulation.md). Thiết bị thu dùng một INMP441, I²S Philips, 16 kHz, hai slot 32 bit và payload có dấu 24 bit ở kênh trái. G0 quyết định phần cứng được phép dùng để thu. Những kích thước và mức lực bên dưới là thông số chế thử r0.

## Căn cứ thiết kế

| Nguồn | Giữ lại cho bộ gá |
|---|---|
| R01, SOURCE_REPORTED, §5.1/Fig. 15 và §5.1.3 | Cố định hình học kích–thu, lặp sweep, ghi nền. Bài đặt nguồn loa cách mic 30 mm trong hộp cách âm ở đa số phép thử. Dùng khoảng cách này nếu thực hiện smoke test đường truyền qua không khí. Phép đo T04 chính dùng phantom. [Ghi chú R01](../references/notes/R01_OMES.md) |
| R04, SOURCE_REPORTED, §III-A/B và Figs. 1–3 | Phantom gelatin Humimic Gelatin 2 dày 110 mm, nguồn phantom riêng với loa nhiễu và thu đồng bộ. Màng electret có lỗ 2 mm trong thiết kế thử; nhóm tác giả dùng tải bổ sung 50 g để giữ kín mối ghép. Dùng các ý tưởng về mối kín và gá lặp lại cho FT-801. [Ghi chú R04](../references/notes/R04_Gaudio_diaphragm.md) |
| Đề bài §1.2, §5, §10 | Giữ màng nguyên bản của FT-801 trong đợt đầu, dùng một cảm biến số, thử phantom. Mọi phép thu liên quan người thuộc quy trình chấp thuận riêng. [Đề bài](../ong_nghe_dien_tu.md) |

## Mặt cắt và kích thước chế thử

```text
Khung dẫn hướng + tải đứng, dây được giữ trên khung
                      ↓
FT-801 (mặt màng) → đầu nối → ống thay được → khoang kín → port INMP441
                      ↓
Gel / silicone mặt phẳng, có dấu tâm và điểm tham chiếu cạnh màng
                      ↓
Tấm kích cứng tháo được → bộ rung → đế nặng trên chân cao su
```

- **Đề xuất phantom dùng chung.** Khung tháo lắp khoảng 160 × 160 mm, miếng gelatin kỹ thuật hoặc silicone mềm có mặt hữu ích khoảng 120 × 120 mm, dày danh nghĩa 20 mm cho r0. Tấm kích PETG/cứng khoảng 100 × 100 × 3 mm ngay dưới miếng mềm, mối ghép đều và không có bọt khí. Gá đầu nghe ở tâm, vuông góc mặt, đánh dấu vị trí reference cạnh vành. Đo lại các kích thước theo đường kính FT-801 và kích thước bộ rung mua được. 20 mm phục vụ chế thử và thay nhanh, 110 mm là điều kiện của R04. Ghi loại vật liệu, độ dày đo, nhiệt độ, ngày đúc và trạng thái bề mặt.
- **Đề xuất nguồn kích.** Interface phát WAV → ampli có gain cố định → bộ kích rung tiếp xúc, bắt vào mặt dưới tấm kích. Ưu tiên mượn bộ rung có đủ hành trình vùng 20–60 Hz cho T04/T05. Nếu bộ rung đang có hụt băng trên, dùng cụm kích riêng T06 và đo lại dải 50–2000 Hz. Đặt loa nhiễu tùy chọn trên chân riêng, khoảng 0,65 m tính từ tâm phantom để khởi tạo bố trí. Ghi khoảng cách thực và mức nhiễu tại phantom. Nguồn phát chính và loa nhiễu phải điều khiển độc lập.
- **Đề xuất lực và reference.** Dùng gá trượt đứng, đầu kẹp mềm không chạm màng, cân hoặc load cell để chốt lực tổng 2 N ban đầu. Pilot 1/2/3 N để kiểm tra tiếp xúc, chọn một mức và giữ cố định trong ma trận chính. Đo rung theo phương vuông góc bằng accelerometer nhẹ có đáp tuyến đã biết 20–2000 Hz hoặc vibrometer. Ưu tiên vị trí sát vành, cố định tọa độ sau khi so pilot bề mặt tại tâm và điểm tham chiếu. Thu đồng thời mic/reference và lưu dấu đồng bộ hoặc cùng clock. Ghi cả drive điện nếu có để truy nguồn lỗi.
- **Adapter.** Dùng thân PETG với đầu barb, nắp bắt vít và gioăng silicone/TPU 1–2 mm (đề bài §5.2), chặn nén bằng gờ. Đo OD/ID ống, OD/chiều dài đầu FT-801, đường bao PCB, chiều cao linh kiện và X/Y lỗ âm từ hai cạnh PCB. In coupon barb và coupon gioăng trước. Gá mặt lỗ PCB sát buồng, gioăng ôm quanh cửa âm, tách khoang dây bằng feedthrough kín và có kẹp giảm lực. Giữ mic cùng serial ở mọi ca. Ghi CAD revision, tiết diện đường âm, thể tích buồng tính từ CAD, chiều dài phần ống tự do và chiều dài ghép vào barb.
- **Biến thể.** Dùng các đoạn ống 30 và 60 mm cùng vật liệu/ID, cùng barb, cùng khoang. Ghép trực tiếp 0 mm chỉ khi đủ kích thước. Ghi hình học mối nối nếu kiểu ghép trực tiếp khác. Thử kín/rò ở cùng một chiều dài bằng cổng phụ trên thân với insert bịt và insert có lỗ đo được. Hai insert cùng hình học ngoài. Đo độ kín mối ráp bằng so đáp ứng tại 100 Hz và nền thu khi loa nhiễu phát. Giữ nguyên màng FT-801 qua T04–T07. Thử màng tùy chỉnh, nếu phát sinh, là thí nghiệm riêng.

## Trình tự đo

| ID | Kích thích và ca đối chứng | Đầu ra |
|---|---|---|
| T04 | Tone 20/30/40/60/100/200/500/1000/1600/2000 Hz. Đo reference tại cùng điều kiện gá. Lặp tối thiểu ba lần tháo–gắn. Đo 100 Hz đầu/cuối từng lượt. | Lấy RMS thành phần cơ bản từ cửa sổ ổn định ở cả hai kênh. Tính `H_rel(f) = 20 log10[(A_mic(f)/A_ref(f))/(A_mic(100)/A_ref(100))]`. Báo từng lần, độ phân tán giữa lần, dải tham chiếu và nền. Với reference gia tốc, ghi rõ đây là đáp tuyến tương đối theo gia tốc ở điểm đo. Gắn cờ điểm kích yếu, clipping hoặc có sai lệch tần số. Đánh dấu chưa ước lượng được nếu điểm đó hoặc chuẩn 100 Hz không hợp lệ. Cảnh báo 20–60 Hz suy hao hơn 12 dB theo §5 Phase 1. |
| T05 | Replay WAV PCG được phép sử dụng hoặc cặp xung tổng hợp có thời điểm S1/S2 đã biết. Áp cùng gain cho nguồn ON/OFF. Pilot chọn bản có đủ năng lượng trong 20–500 Hz trên reference. | SNR 20–500 Hz theo công thức bên dưới, dấu thời gian hai cụm xung so với nguồn và độ lặp khi tháo–gắn. |
| T06 | Replay WAV hô hấp có provenance hoặc nhiễu band-pass 50–2000 Hz, điều biến biên độ để tạo chu kỳ hít/thở. Nếu tổng hợp, lưu seed/envelope. Đo ON/OFF như T05. | SNR 50–2000 Hz, thời điểm/độ lặp envelope chu kỳ. Kiểm tra băng gốc của WAV và mức kích thực đến 2 kHz trên reference. |
| T07 | Chốt lực, nguồn và gain. So kín/rò tại 30 mm trước, rồi so 30/60 mm và 0 mm nếu lắp được, tất cả cửa phụ bịt. Luân phiên thứ tự A/B, tối thiểu ba lần tháo–gắn mỗi ca (đề xuất). Thu thêm phantom OFF với loa ngoài OFF và ON. | Đáp tuyến như T04, SNR T05/T06 và mức nhiễu lọt khi loa bật trong mỗi băng. So độ phân tán giữa lần trước khi đề xuất cấu hình. |

- **Kiểm tra có thể đo.** Tạo tone từng điểm, xác nhận gain ghép ổn định bằng hai mức drive trong pilot, đo thành phần cơ bản trên nền OFF và kiểm tra harmonic/clipping. Đề xuất reference tone cao hơn nền cùng băng FFT ít nhất 10 dB trước khi báo T04. Nếu không đạt, thử đổi mức kích, bộ rung hoặc reference rồi đo lại. Điểm thiếu mức kích ghi `BLOCKED`. Giữ mọi raw lần chạy, kể cả ca lỗi.
- **SNR nội bộ theo Phase 1.** Với cùng gain, cấu hình, khoảng thời gian, lọc và môi trường, lấy `P_on` và `P_noise` là trung bình bình phương biên độ trong băng ở đoạn ON/OFF. Báo `10 log10((P_on − P_noise)/P_noise)` dB khi `P_on > P_noise > 0`. Điều kiện ngoài miền này ghi không ước lượng được và nêu lý do. Mục tiêu T05–T06 ≥10 dB kèm đặc trưng lặp. Đề xuất thu tối thiểu ba chu kỳ hữu ích mỗi ca sau giai đoạn ổn định, với OFF dài tương ứng và ampli vẫn bật.
- **Biến giữ cố định.** Kiểu/tuổi miếng phantom, mức lực, tâm và góc, gain và Fs, vị trí reference, mức/khoảng cách nguồn nhiễu, vị trí dây, thời gian phân tích và thuật toán. Tách receiver/nguồn nhiễu khỏi đế để giảm đường truyền rung ngoài ý muốn. Ghi nhiễu nền trước/sau, kiểm T02/T03 và ghi lại 100 Hz nếu đổi ca.

## Danh sách mua hoặc mượn cho r0

| Số lượng đề xuất | Hạng mục | Điều cần xác nhận |
|---|---|---|
| 1 | FT-801, cả màng và đoạn ống gốc | Đo đường ghép trước khi đặt ống bổ sung |
| 2–3 | Breakout INMP441 cùng loại | Kiểm port, pin, PCB của từng mẫu. Mỗi ca chỉ dùng một mic |
| 1 bộ | Khung, đế, vít, ray trượt và chân cao su | Đủ chỗ cho load cell/cân và giữ dây |
| 1 bộ | Gelatin kỹ thuật hoặc silicone mềm, khuôn tháo lắp, tấm PETG | Đủ đúc miếng 120 × 120 × 20 mm và mẫu dự phòng |
| 1 bộ | PETG, tấm silicone/TPU 1 và 2 mm, ống cùng ID, vít và kẹp | In coupon, mua ống sau khi đo barb |
| 1 bộ | Bộ rung/loa kích, ampli, interface và dây | Đo khả năng kích 20 Hz bằng reference trước khi chốt |
| 1 bộ | Reference rung và bộ thu, cân/load cell, thước cặp | Xác minh băng thông, noise và đồng bộ |
| 1 nếu có | Loa nhiễu và thiết bị đọc mức nền | Nguồn riêng, mức cố định |

## Rủi ro và dữ liệu bàn giao

- Nguồn hụt vùng 20–60 Hz, lớp mềm thay đổi theo nhiệt độ hoặc có cộng hưởng kết cấu. Kiểm reference, độ lặp và mốc 100 Hz trước khi quy suy hao cho mic. Reference đặt cạnh vành có thể gặp mode khác tâm, vì vậy khảo sát hai vị trí ở pilot.
- Gioăng che port, rò do lớp in hoặc qua khoang dây, lực gá làm biến dạng màng, dây truyền rung. Kiểm port bằng ảnh, ghi độ nén, đo ca nhiễu có kiểm soát và giữ dây độc lập. Chống ẩm cho breakout và quản lý bụi trong khoang âm.
- Lưu WAV mic/reference, raw PCM/DMA, WAV kích và nhiễu, ảnh gá, chiều dài và lực thực, ID source/fixture/mic, revision và commit firmware, Fs/packing, gain, môi trường và số frame/drop/clip. Lưu SHA256 và `manifest.json` cho từng run theo [quy cách đầu ra](../docs/02_output_contract.md). Trạng thái T04–T07 hiện `NOT_RUN`.
