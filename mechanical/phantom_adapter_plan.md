# Phương án phantom tim/phổi và adapter FT-801 cho T04–T07

Tài liệu này lưu cơ sở bố trí phantom và nguồn kích. Khi thử adapter, lấy hình học và mốc đo từ [CAD hiện hành](adapter/README.md) và [checklist G0](measurement_checklist.md). Dùng [ma trận adapter](acoustic_test_protocol.md), [phương pháp T04–T07](phantom_protocol_t04_t07.md) và [danh sách vật tư phantom](phantom_bom_vn.md).

Thử trên phantom theo §1.2 và §5 của [đề bài](../ong_nghe_dien_tu.md) và §5 của [kế hoạch Phase 1](../docs/01_phase1_sensor_simulation.md). G0 và bài kiểm điện quyết định cấu hình sẵn sàng để thu. Kích thước gá và mức lực bên dưới là thông số chế thử PROVISIONAL.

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
FT-801 (mặt màng) → đầu nối → ống thay được → adapter kín → port mic
                      ↓
Gel / silicone mặt phẳng, có dấu tâm và điểm tham chiếu cạnh màng
                      ↓
Tấm kích cứng tháo được → bộ rung → đế nặng trên chân cao su
```

- **Đề xuất phantom dùng chung.** Khung tháo lắp khoảng 160 × 160 mm, miếng gelatin kỹ thuật hoặc silicone mềm có mặt hữu ích khoảng 120 × 120 mm, dày danh nghĩa 20 mm cho r0. Tấm kích PETG/cứng khoảng 100 × 100 × 3 mm ngay dưới miếng mềm, mối ghép đều và không có bọt khí. Gá đầu nghe ở tâm, vuông góc mặt, đánh dấu vị trí reference cạnh vành. Đo lại các kích thước theo đường kính FT-801 và kích thước bộ rung mua được. 20 mm phục vụ chế thử và thay nhanh, 110 mm là điều kiện của R04. Ghi loại vật liệu, độ dày đo, nhiệt độ, ngày đúc và trạng thái bề mặt.
- **Đề xuất nguồn kích.** Interface phát WAV → ampli có gain cố định → bộ kích rung tiếp xúc, bắt vào mặt dưới tấm kích. Ưu tiên mượn bộ rung có đủ hành trình vùng 20–60 Hz cho T04/T05. Nếu bộ rung đang có hụt băng trên, dùng cụm kích riêng T06 và đo lại dải 50–2000 Hz. Đặt loa nhiễu tùy chọn trên chân riêng, khoảng 0,65 m tính từ tâm phantom để khởi tạo bố trí. Ghi khoảng cách thực và mức nhiễu tại phantom. Nguồn phát chính và loa nhiễu phải điều khiển độc lập.
- **Đề xuất lực và reference.** Dùng gá trượt đứng, đầu kẹp mềm không chạm màng, cân hoặc load cell để chốt lực tổng 2 N ban đầu. Pilot 1/2/3 N để kiểm tra tiếp xúc, chọn một mức và giữ cố định trong ma trận chính. Đo rung theo phương vuông góc bằng accelerometer nhẹ có đáp tuyến đã biết 20–2000 Hz hoặc vibrometer. Ưu tiên vị trí sát vành, cố định tọa độ sau khi so pilot bề mặt tại tâm và điểm tham chiếu. Thu đồng thời mic/reference và lưu dấu đồng bộ hoặc cùng clock. Ghi cả drive điện nếu có để truy nguồn lỗi.
- **Adapter và đối chứng.** Dùng đế và top theo cấu hình A-D, A-A hoặc B2. Giữ màng FT-801 nguyên bản, đỡ riêng thân và dây, thử gioăng/barb trên coupon trước khi lắp. Dùng tee ngoài cho ca rò có kiểm soát. Ma trận PVC 15/30/60 mm, thử từng port B2 và tiêu chí reference/nền theo [protocol adapter](acoustic_test_protocol.md).

## Danh sách mua hoặc mượn cho gá phantom

| Số lượng đề xuất | Hạng mục | Điều cần xác nhận |
|---|---|---|
| 1 | FT-801, cả màng và đoạn ống gốc | Đo đường ghép trước khi đặt ống bổ sung |
| 1 bộ | 01 INMP441/HS1271V và 01 ICS-40730/A1 | Tái dùng qua A-D, A-A và B2. Kiểm G0 theo từng mẫu. |
| 1 bộ | Khung, đế, vít, ray trượt và chân cao su | Đủ chỗ cho load cell/cân và giữ dây |
| 1 bộ | Gelatin kỹ thuật hoặc silicone mềm, khuôn tháo lắp, tấm PETG | Đủ đúc miếng 120 × 120 × 20 mm và mẫu dự phòng |
| 1 bộ | PETG, phôi gioăng theo đặc tả in, ống cùng ID, vít và kẹp | In coupon, mua ống sau khi đo barb |
| 1 bộ | Bộ rung/loa kích, ampli, interface và dây | Đo khả năng kích 20 Hz bằng reference trước khi chốt |
| 1 bộ | Reference rung và bộ thu, cân/load cell, thước cặp | Xác minh băng thông, noise và đồng bộ |
| 1 nếu có | Loa nhiễu và thiết bị đọc mức nền | Nguồn riêng, mức cố định |

## Rủi ro và dữ liệu bàn giao

- Nguồn hụt vùng 20–60 Hz, lớp mềm thay đổi theo nhiệt độ hoặc có cộng hưởng kết cấu. Kiểm reference, độ lặp và mốc 100 Hz trước khi quy suy hao cho mic. Reference đặt cạnh vành có thể gặp mode khác tâm, vì vậy khảo sát hai vị trí ở pilot.
- Gioăng che port, rò do lớp in hoặc qua khoang dây, lực gá làm biến dạng màng, dây truyền rung. Kiểm port bằng ảnh, ghi độ nén, đo ca nhiễu có kiểm soát và giữ dây độc lập. Chống ẩm cho breakout và quản lý bụi trong khoang âm.
- Lưu WAV mic/reference, raw PCM/DMA, WAV kích và nhiễu, ảnh gá, chiều dài và lực thực, ID source/fixture/mic, revision và commit firmware, Fs/packing, gain, môi trường và số frame/drop/clip. Lưu SHA256 và `manifest.json` cho từng run theo [quy cách đầu ra](../docs/02_output_contract.md). Trạng thái T04–T07 hiện PENDING_HARDWARE.
