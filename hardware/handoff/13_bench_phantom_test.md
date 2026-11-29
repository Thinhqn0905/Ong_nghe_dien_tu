# Bench và phantom

**Phiên bản** V2 draft 2 · **Owner** Owner lab / E / C / D · **Đầu vào** w1-mech, D26/D31–D36, master §11 · **Điểm mở** G0–G4, T01–T07, analog PENDING_PROCUREMENT và PENDING_HARDWARE · **Ngày** 2026-11-29

| Giai đoạn | Thao tác và điều kiện qua |
|---|---|
| G0 | Chụp mẫu/nhãn/lô, đo ống, hai carrier, port, chiều lắp; kiểm kín và checklist fit. [Checklist](../../mechanical/measurement_checklist.md) |
| T01 / P-B01/02 | Nguồn riêng giới hạn dòng. Đo ripple, dropout, nhiệt, xung tải, backfeed và VIN/3V3/EN khi ramp kể cả 50 ms. Đối chiếu BOR, ADC với DMM hai điểm, test dừng dưới 4,0 V, rebound và reboot. [Test point](test_points_bringup.md) |
| T02/T03 / D-B01/02 | Đo tone 1 kHz, LA đủ clock/data, xác minh slot/packing, thu 30 s / 480.000 mẫu, giữ raw/WAV và log; ca so sánh yêu cầu 0 gap/CRC/drop. |
| A-B01 · ADC | Nguồn lab D-V2-10/16. Kiểm F1 và CH2 5,00 V / 30 mA theo [FT-2R](../breadboard/fixture_two_rail.md). Kiểm strap và clock D-V2-09, scope VREF/rail/clock, LA slot/packing. Mốc hãng 3 Vpp sine tại 5 V. Đo Vin sau coupling và ngoại suy full scale trong vùng tuyến tính. Đo noise với termination phía nguồn của tụ ghép, giữ bias ADC. |
| A-B02 · AFE A1 | Dùng nguồn mức mV qua attenuator đã hiệu chuẩn và trở mô phỏng OUT+. Đo VBIAS, gain/pha, settling, noise quy đầu vào và clipping. Đối chiếu G10, đáp tuyến 20/100 Hz và headroom với mục 05 (MODEL_SIM / DESIGN_ASSUMPTION). |
| A-B03 · chuỗi analog | Sau A-B01/02, lắp carrier ICS-40730 đã kiểm port/lô, đo rail và bias qua scope, thu 20/30/40/60/1000 Hz và 30 s ở 1 kHz. Ca A/B yêu cầu đúng slot, tone và 0 clip/gap/CRC/drop (DESIGN_ASSUMPTION). Chờ mẫu, carrier và fixture đã review. |
| T04–T07 / G1–G3 | Kiểm phantom/reference trước, cùng vị trí/lực/gain hiệu chuẩn, L30 làm mốc và lặp theo protocol. So transfer dải thấp với reference và uncertainty, thu tim/phổi và paired ON/OFF, ghi SNR, clipping/dropout và raw mỗi nhánh. [Protocol](../../mechanical/acoustic_test_protocol.md) |
| G4 | Owner và kỹ sư review dữ liệu, fit, điện, procurement và khả năng lặp trước đề xuất lựa chọn. |

[Sơ đồ đấu nối](../breadboard/wiring.md) · [BOM thử](../breadboard/bom_thu.md) · [Phiếu đo](../breadboard/phieu_do.md) · [Quy trình và ngưỡng](../breadboard/README.md) · [Capture/inspect/bench_v2 và schema plan](../../docs/design/fw/capture_contract.md)

Điền sơ đồ fixture A-B02/03 theo [netlist A1](../../docs/design/afe/reference_netlist.md), [ICD](08_pin_map_icd.md) và [nguồn D-V2-10](09_power_budget.md). Ghi mapping theo tên net, kiểm tụ ghép đã có trên module và xác nhận fixture trước cấp điện. Với A1, bắt đầu đánh giá settling tại mốc ≥3,5 s sau khi rail/clock ổn định (DESIGN_ASSUMPTION).

Khi dùng FT-2R cấp CH1 thẳng MAIN.TP2 với pin/VOUT U2 đã cách ly, thu bằng preset `bench_ft2r` theo D-V2-17. Dùng lệnh build/nạp của cấu hình đó và lưu UART0 cùng metadata I2S4. Khi MCU dùng nguồn có sense trước LDO hợp lệ, dùng preset PCM1808 chuẩn với lockout VBAT. [Firmware FT-2R](../breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r) · [Bàn giao firmware](12_firmware_handoff.md)

Tắt nguồn trước khi đổi dây/nhánh, dùng fixture hàn cho WROOM/IC SMD, xác nhận mass nối đất scope/generator, tách USB khỏi rail lab theo wiring. Chỉ thử phantom khi nối thiết bị lab. DevKit cần xác nhận của giảng viên. Kết quả thật toàn bộ PENDING_HARDWARE; mỗi ca giữ trace LA/scope, ảnh, raw/WAV, setup, log và hash trong manifest. [Quy cách lưu](../../docs/02_output_contract.md)

Đo G2 tuyệt đối khi có Pa RMS tham chiếu, ADC scale và hồ sơ gain/ID trùng capture. Khi thiếu điều kiện đó, báo G2 CONDITIONAL ở phạm vi tương đối và ghi uncertainty. G3 dùng paired ON/OFF, SNR theo băng cùng điều kiện gain/lực/fixture, giữ kết luận tương đối đến khi hiệu chuẩn sang đơn vị vật lý chung. S01–S04 đã PASS ở SYNTHETIC_TEST; A-B01–03, G2/G3 vật lý PENDING_HARDWARE. [Handoff sửa scaling](../../reports/handoff/v2_w3-fix-bench.md)
