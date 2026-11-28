# Bàn giao phần cứng V1 · Ống nghe điện tử

ALPK2 FT-801 → adapter → một breakout INMP441 → I²S → ESP32-S3-WROOM → thu raw và WAV trên máy bench. Thu kênh trái ở 16 kHz. Hai dải xử lý là tim 20–500 Hz và phổi 50–2000 Hz. V1 dùng PCB tự thiết kế, pin 3×AA alkaline khi chạy độc lập và USB 5 V khi nạp/đo trên bàn. BLE và app thuộc phase cuối.

| Tệp | Mục đích |
|---|---|
| [requirements.md](requirements.md) | Yêu cầu theo khối, nguồn kiểm tra và trạng thái từng mục |
| [pinmap.md](pinmap.md) | Net, pad WROOM, chân firmware và chân cần dành riêng |
| [reference_circuits.md](reference_circuits.md) | Kết nối tham khảo, tính R/C và điều kiện áp dụng kết quả SIM |
| [bom_candidates.csv](bom_candidates.csv) | Mã đặt hàng đã đối chiếu, nguồn mua và mục cần xác nhận |
| [sourcing_vn.md](sourcing_vn.md) | Bảng tra nhà bán, mức khớp MPN/suffix và điều kiện kiểm khi nhận |
| [bom_v1_summary.csv](bom_v1_summary.csv) | Đối chiếu BOM KiCad và dự toán 1 bộ, 3 bộ |
| [bom_sourcing_vn.csv](bom_sourcing_vn.csv) | Nguồn theo mã, quy cách gói và giá hiển thị |
| [test_points_bringup.md](test_points_bringup.md) | Test point, trình tự T01–T03 và hồ sơ bàn giao bench |
| [open_questions.md](open_questions.md) | Các điểm cần đóng khi review thiết kế và bring-up |

## Quyết định áp dụng

| ID | Phạm vi áp dụng |
|---|---|
| D15 | Giữ FT-801, INMP441, ESP32-S3-WROOM, 16 kHz và PCB tự thiết kế. Đề bài dùng ESP32-S3-WROOM-1-N8R8 anten PCB làm biến thể dự kiến. |
| D35 | R14 10 kΩ ±1% kéo EN lên 3V3_SYS, C6 1 µF xuống GND và SW2 reset tay. Firmware bật brownout nội ESP32-S3 mức danh định 2,98 V. Kiểm ramp VIN/3V3/EN tại T01. |
| D17/D25 | Giữ 3×AA alkaline và AP2112K-3.3 ở trạng thái CONDITIONAL. VIN ≥3,8 V có tải là mốc khảo sát. Phase vô tuyến chỉ BLE, tắt Wi-Fi. |
| D18 | SIM/DSP với mẫu a0001 chỉ cho biết mức suy giảm năng lượng trong dải 20–60 Hz của mẫu đó. Quyết định electret + AFE qua G2 sau T04–T06 trên phantom. |
| D19 | Profile default bàn giao yêu cầu. Kỹ sư phần cứng chịu trách nhiệm schematic, layout và hồ sơ chế tạo. |
| D31/D32 | Dừng <4,0 V, cảnh báo 4,0–4,1 V, bình thường >4,1 V. ADC đọc VIN sau SW1 qua 160/51 kΩ ±1% và 100 nF. Xác minh ngân sách C07 và T01. |
| D33/D34 | Q1 AO3401A + R25 bảo vệ lắp ngược pin. U5 USBLC6-2SC6 sát J3, shield J3 nối GND. J1 JST-XH 2P, SW1 MTS-103 ON-OFF-ON đấu dây vào ba pad, J4 UART0 GND/TX/RX. Footprint PROVISIONAL tới khi kiểm mẫu. |
| D20 | R03 ra khỏi danh mục cần tải. R02 và bản IEEE R04 do người dùng cung cấp. |

Kỹ sư phần cứng chọn footprint, connector, stackup, kích thước test pad, vị trí linh kiện, giá trị damping và tụ tùy theo nguồn hàng, bố trí mạch và phép đo. Đổi biến thể module cần review flash/PSRAM, anten và pin map với firmware. Mọi thay đổi cảm biến chính, MCU, topology nguồn hoặc phạm vi đi qua coordinator để xin quyết định.

## Bằng chứng tại thời điểm bàn giao

- SIM01–05 Wave 1 thuộc `CIRCUIT_SIM`. SIM02 RC-only và SIM05 pin yếu/chuyển nguồn có case FAIL. SIM03/04 hướng dẫn đặt tụ và footprint damping. Xem [bảng kết quả và hash](../../reports/handoff/wave3_hw-handoff.md).
- SIM05 Rev.B có 117 PASS_IN_ENVELOPE, 7 FAIL_IN_ENVELOPE do ước lượng nhiệt và 168 OUT_OF_ENVELOPE. AP2112 behavioral dùng cho DC, dropout và ước lượng nhiệt. T01 kiểm quá độ tải, ổn định vòng và nhiệt trên mẫu. [SIM05 Rev.B](../../reports/handoff/wave3_power-reset.md) · [Giới hạn nhiệt AP2112](../../reports/handoff/wave3_power-budget.md)
- D35 có BUILD_PASS cho cấu hình brownout. SIM02 RC-only FAIL tại ramp 50 ms. T01 kiểm ramp thực, brownout và phục hồi. [D35](../../decisions/DECISIONS.md#L38)
- Giá trị datasheet thuộc `SOURCE_REPORTED`, phép tính sơ bộ thuộc `DERIVED`. `PROVISIONAL` là trạng thái của lựa chọn hoặc ngưỡng thiết kế cần xác minh. `VERIFIED` trong CSV xác nhận danh tính mã hàng/package qua tài liệu hãng, chưa bao gồm thử phần cứng hoặc cam kết tồn kho.
- Pin I²S/UART1 đối chiếu từ source firmware. T01–T03 cần mẫu lắp và trace, hiện `NOT_RUN`. T04–T06 cần thêm phantom, fixture và nguồn kích tham chiếu. Xem quy tắc bằng chứng (`Instruction/Evidence_Integrity.md`, local) và [D15–D20](../../decisions/DECISIONS.md).

## HISTORY — không dùng

Hồ sơ phương án reset đã đóng gồm [chọn phương án](reset_alt_selection.md), [tham số mạch rời](reset_alt_model_params.md) và [model push-pull](max809t_model_params.md).
