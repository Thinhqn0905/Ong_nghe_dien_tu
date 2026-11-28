# Bench và phantom

**Phiên bản** V2 draft 1 · **Owner** Owner lab / E / C / D · **Đầu vào** w1-mech, D26/D31–D36, master §11 · **Điểm mở** G0–G4, T01–T07, analog `PENDING_C1` / `PENDING_SOURCING` / `PENDING_FW` · **Ngày** 2026-11-29

| Giai đoạn | Thao tác và điều kiện qua |
|---|---|
| G0 | Chụp mẫu/nhãn/lô, đo ống, hai carrier, port, chiều lắp; kiểm kín và checklist fit. [Checklist](../../mechanical/measurement_checklist.md) |
| T01 / P-B01/02 | Nguồn riêng giới hạn dòng. Đo ripple, dropout, nhiệt, xung tải, backfeed và VIN/3V3/EN khi ramp kể cả 50 ms. Đối chiếu BOR, ADC với DMM hai điểm, test dừng dưới 4,0 V, rebound và reboot. [Test point](test_points_bringup.md) |
| T02/T03 / D-B01/02 | Đo tone 1 kHz, LA đủ clock/data, xác minh slot/packing, thu 30 s / 480.000 mẫu, giữ raw/WAV và log; ca so sánh yêu cầu 0 gap/CRC/drop. |
| A-B01/02/03 | Thử ADC và AFE tách riêng, rail/bias/clock, gain, noise, full scale, sau đó lắp ICS-40730 và ghi raw. Chỉ chạy mạch đã review và có carrier. Setup PCM1808 trong bench package là CONDITIONAL. |
| T04–T07 / G1–G3 | Kiểm phantom/reference trước, cùng vị trí/lực/gain hiệu chuẩn, L30 làm mốc và lặp theo protocol. So transfer dải thấp với reference và uncertainty, thu tim/phổi và paired ON/OFF, ghi SNR, clipping/dropout và raw mỗi nhánh. [Protocol](../../mechanical/acoustic_test_protocol.md) |
| G4 | Owner và kỹ sư review dữ liệu, fit, điện, procurement và khả năng lặp trước đề xuất lựa chọn. |

[Sơ đồ đấu nối](../breadboard/wiring.md) · [BOM thử](../breadboard/bom_thu.md) · [Phiếu đo](../breadboard/phieu_do.md) · [Quy trình và ngưỡng](../breadboard/README.md)

Tắt nguồn trước khi đổi dây/nhánh, dùng fixture hàn cho WROOM/IC SMD, xác nhận mass nối đất scope/generator, tách USB khỏi rail lab theo wiring. Chỉ thử phantom khi nối thiết bị lab. DevKit cần xác nhận của giảng viên. Kết quả thật toàn bộ PENDING_HARDWARE; mỗi ca giữ trace LA/scope, ảnh, raw/WAV, setup, log và hash trong manifest. [Quy cách lưu](../../docs/02_output_contract.md)
