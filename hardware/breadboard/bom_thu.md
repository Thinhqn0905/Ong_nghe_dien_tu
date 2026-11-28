# BOM thử bench V2

Số lượng cho một setup mỗi lần. Xác nhận nhãn, lô, rating và continuity trên mẫu. Tình trạng mẫu PENDING_HARDWARE. ICS-40730 và carrier còn PENDING_PROCUREMENT. Dùng thiết bị sẵn của lab theo cấu hình đã kiểm.

| Nhóm | Mục | SL | Ghi chú |
|---|---|---:|---|
| Chung | ESP32-S3 DevKit được phép hoặc fixture ESP32-S3-WROOM-1-N8R8 với EN/BOOT/nạp | 1 | Xác định schematic/nhãn của mẫu, 3,3 V logic và chế độ nguồn |
| Chung | USB–UART mức logic 3,3 V, cáp USB/cổng console | 1 bộ | Không lấy rail từ dây VCC USB–UART. TC/fixture phải hỗ trợ nguồn được chọn |
| Chung | Nguồn giới hạn dòng có 3,3/5 V, DMM, scope ≥3 kênh và LA, đầu dò và ESD | 1 bộ | Đo riêng mass, rail, logic. Lưu trace đã time-align |
| D-B01/02 | HS1271V / INMP441 | 1 | Kiểm chân theo ảnh và chữ trên mẫu |
| D-B01/02 | Tụ 100 nF, R 100 kΩ | 1 mỗi loại | Chỉ thêm nếu breakout thiếu |
| D-B01/02, P-B02 | R 160 kΩ, 51 kΩ 1% và C 100 nF | 1 bộ | Sense VIN → GPIO1 theo D32, không cấp nguồn qua cầu chia |
| A-B01 | PCM1808 trên fixture đã hàn hoặc module được phép | 1 | Kiểm rail, clock, strap, linh kiện có sẵn. Header theo mẫu |
| A-B01 | C 1 µF ghép AC cho VINL/R, C 0,1 µF và 10 µF cho VCC, VDD, VREF | 2. 3 mỗi loại | Theo TI Hình 26, chỉ bổ sung phần thiếu của fixture. Kiểm cực tụ, ground return |
| A-B01/02 | Generator, terminator, attenuator, shield và dây | 1 bộ | Đo mức thật và nhiễu ở BW sử dụng. Trở nguồn A-B02 phải theo topology |
| A-B02 | AFE và linh kiện coupling/bias/gain/filter, connector/adapter | Chờ | PLACEHOLDER Codex-C. Điền revision, BOM và nguồn được duyệt |
| A-B03 | ICS-40730, carrier bottom-port đã lắp, tụ 100 nF | 1 bộ | Carrier có lỗ âm xuyên, kiểm polarity/package pin 1. Xem [reference carrier](../../mechanical/assembly_guide.md) |
| P-B01 | AP2112K-3.3TRG1 SOT-25 và fixture, tụ 1 µF X7R/X5R | 1 + 2 | Tụ thử theo datasheet, đo C hiệu dụng, kiểm revision cụm nguồn sau đó |
| P-B01/02 | Tải điện tử hoặc RL tải có rating, probe nhiệt, nguồn lập trình ramp/dip | 1 bộ | Tải 10/33/100/150 mA. Giới hạn nhiệt và công suất theo fixture đã duyệt |
| P-B02 | R 10 kΩ, C 1 µF, nút RESET thường hở. Fixture chọn nguồn AA/OFF/USB nếu thử đúng baseline | 1 bộ | Xác minh mạng EN của board, tránh lắp song song với RC có sẵn. Q1/SW1 và đầu vào theo [handoff V1](../HANDOFF_V1.md) |
| G1–G4 | FT-801 nguyên bản, ống PVC Y-05, 1 thân, 2 loại kẹp, gioăng, 2 bộ vít M3/đệm/ê-cu, dây rút, tee kiểm kín | 1 bộ | Ba chiều dài 15/30/60 mm tự do. Các thông số fit chờ G0 |
| G1–G4 | Phantom/fixture, bộ kích và reference dải 20–2000 Hz, gauge lực, gá đỡ thân và dây | 1 bộ | Kiểm nguồn ở 20–60 Hz và thông tin hiệu chuẩn reference. Giữ setup ảnh/rating |
