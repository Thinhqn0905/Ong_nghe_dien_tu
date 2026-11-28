# Test point và bring-up · T01–T03

**Phiên bản** V2 draft 2 · **Owner** Owner lab / E / C · **Đầu vào** KiCad V1, D28/D31–D36, w1-mech · **Điểm mở** T01–T03, test point analog chờ schematic và mẫu · **Ngày** 2026-11-29

Bảng dưới áp dụng digital/V1. [Ma trận V2 và phantom](13_bench_phantom_test.md). Với đo VBAT chờ 30 ms trước lần đọc đầu theo D36.

Dùng board/fixture đã xác nhận G0, trên bàn hoặc phantom. USB, nguồn lab, scope và LA chỉ dùng với fixture. Dừng thu, tắt nguồn và rút cáp trước khi đổi nguồn hoặc cắm/tháo breakout. Gắn probe với GND gần node cần đo và đưa mã TP lên silkscreen.

| TP | Vị trí | Phép đo |
|---|---|---|
| Đầu pack (BAT_RAW) | J1 chân 1, trước Q1 và SW1, cùng điểm hồi GND của pack | OCV, sag, so với VIN để xác định sụt áp đầu nối/bảo vệ |
| TP_VBAT (TP1) | VIN tại chân 1 AP2112 sau SW1 | Kiểm VIN có tải, chuyển nguồn và đối chiếu ADC |
| TP_3V3 | Sát pad 2 WROOM | Startup, ripple, undershoot/overshoot, brownout |
| TP_3V3_MIC | Tại breakout hoặc đầu nhận trên fixture | VDD/timing tại mic, phân biệt sụt dây với sụt rail chính |
| TP_EN | Pad 3 WROOM, cùng nút R14/C6/SW2 | Ngưỡng và thời gian assert/nhả reset |
| TP_GND | Cạnh nhóm nguồn/reset và nhóm I²S; có chỗ gắn ground spring/LA | Mass chung cho đo nhỏ và cạnh nhanh |
| TP_BCLK, TP_WS | Phía nhận sau R series và đầu nối, có điểm phù hợp ở breakout khi dùng dây | Tần số, 64 clock/frame, timing, ringing |
| TP_SD | Phía nhận tại WROOM, nhánh probe ngắn | Alignment, mức logic và packing T02 |
| TP_VBUS, TP_VSENSE | Đầu cổng USB và node sau cầu chia tùy bố trí | Hai chiều backfeed, đối chiếu DMM/ADC |
| Header debug | CAPTURE_TX + GND, UART0 TX/RX + GND, BOOT/RESET tiếp cận được | Thu raw 921600 8N1 và phục hồi nạp |

## T01 · Nguồn, reset và nạp

1. **Chưa cấp nguồn.** Kiểm đúng lô, cực pin, footprint WROOM/regulator và Q1/U5, selector OFF và hai đường dương độc lập. Đo continuity GND và kiểm short VBAT/VIN/3V3. Ghi board rev, part marking, giá trị lắp, gồm R14/C6.
2. **Cấp nguồn lần đầu.** Tháo mic. Dùng nguồn lab giới hạn dòng trên đường đã chọn, theo dõi VIN, 3V3 và EN từ lúc cấp; xác nhận dòng khởi động hợp lý trước khi mở limit. Dừng nếu rail vượt 3,6 V ở WROOM, tiêu thụ bất thường, lắp ngược hoặc thấy nóng lên nhanh. Kiểm scope với mass ngắn và ghi bandwidth/probe.
3. **Timing và reset.** Ghi VIN/3V3/EN, dùng math `0,25×VDD` và `0,75×VDD` để xác định các mốc. Ghi t_rail_valid, t_EN_release, thời gian EN thấp, VOL, VOH, lần reset và log boot. Đo ramp nhanh/chậm, power cycle, nút tay, brownout/recovery, load dip và nhiễu cận ngưỡng với các độ sâu/thời gian khác nhau. Giữ nút RESET, kiểm mức EN thấp và dòng qua R14. Đối chiếu ≥50 µs sau rail ổn định và reset low ≥50 µs theo RST-02. Kiểm boot chuẩn, BOOT/RESET tay, tự vào download mode qua native USB và UART0 dự phòng. Thử hai chiều cắm USB-C.
4. **Envelope/nhiệt.** Chạy chế độ lab/USB/AA riêng, kiểm min/max khi boot, idle và thu. Dùng nguồn lab để khảo sát xung tải 50–500 mA, stress 600 mA theo duty có kiểm soát. Tăng tải theo từng bước và ghi giới hạn/điều kiện dừng đã duyệt. Ghi VINmin dưới tải, VOUTmin/max, ripple, nhiệt môi trường/vỏ và profile tải. Dùng AP2112 thermal estimate và phép đo để thiết lập tải liên tục. Đo lại có RF/BLE khi phase đó có firmware, ghi tách case.
5. **Tách nguồn và pin yếu.** Với fixture dùng nguồn giả lập pack có giới hạn dòng, thử USB và AA riêng rồi đồng thời hiện diện, các trạng thái AA/OFF/USB và cắm/rút. Đo VBUS/BAT_RAW/AA_PLUS/VIN và chiều dòng trên nhánh chưa chọn, kiểm đường D±/UART/ADC gây phantom power. Đo VADC và EN cùng VIN. Kiểm VADC ≤1,4 V trong 5 ms sau khi EN lên 0,75×VDD. So ngưỡng D31 với DMM sau khi xác nhận config D32. Khi firmware hỗ trợ, kiểm cảnh báo, dừng/flush, tắt/thay pin và rebound sau khi tải giảm. Giữ trace cả khi FAIL. Cắm mic sau khi đã tắt nguồn, lặp kiểm VDD mic, EN và clock transition trước T02.

Đánh giá T01 theo PWR-02, PWR-05, RST-02, ADC-01–02 và MIC-01. Ghi mốc 3V3 ổn định, mốc EN nhả và reset do brownout (mức danh định 2,98 V) từ log firmware. Ghi riêng stress ngoài envelope, trạng thái thermal và backfeed theo giới hạn đã duyệt.

## T02 · Clock và packing

1. Tắt nguồn, xác nhận pinout của breakout thực tế, L/R=GND, đường cấp/mass và điện trở SD. Bật với firmware thu đã xác nhận target ESP32-S3, ghi hash binary/sdkconfig. USB UART capture nối RX 3,3 V với CAPTURE_TX, chung GND, tránh cấp VCC; dùng UART0 riêng cho boot log.
2. Ghi trace LA cho BCLK, WS, SD đồng thời với UART TX hoặc mốc đồng bộ có thể đối chiếu đến gói wire/DMA. Ghi tần số lấy mẫu LA và ngưỡng logic. Dùng scope ở chân nhận cho ringing, biên độ, setup/hold; thử C_EN/R clock và chiều dài dây theo phiên bản test. Kiểm WS 16 kHz, BCLK 1,024 MHz, 32 clock mỗi nửa WS, 64 clock mỗi frame, L/R trái và MSB trễ một BCLK.
3. Dùng tone tham chiếu và chọn mẫu âm/dương, chẵn/lẻ, tránh clipping để bắt lệch bit. Giải mã 24 bit two's complement từ LA rồi so với các từ 32 bit tương ứng trong raw DMA/packet. Lưu cặp mẫu, bit shift, sign extension, đơn vị, thứ tự byte, slot, trace gốc và hash của capture mà proof tham chiếu. Kiểm khởi động và bỏ warm-up. INMP441 nêu 2¹⁸ SCK sau power-up, khoảng 256 ms tại 1,024 MHz. Source Wave 1 bỏ 32×256 frame, tương đương 512 ms ở 16 kHz. [INMP441 tr.10–12](https://www.invensense.tdk.com/en-us/download-resource/ds-inmp441-00-inmp441-datasheet)

## T03 · Tính liên tục dữ liệu

1. Thu 30 s cửa sổ hợp lệ với tone 500 Hz hoặc 1 kHz. Mốc danh định là `16000×30 = 480000` mẫu trái. Ghi Fs thực từ WS, thời gian cửa sổ, tần số chuẩn, firmware revision, rail và fixture. Kiểm packet sequence liên tục, CRC đúng, không tăng bộ đếm DMA overflow, không clipping và số mẫu đủ. Đối chiếu FFT trong độ phân giải của cửa sổ thực và sai số nguồn kích.
2. Giữ raw word little-endian signed int32 nguyên vẹn, kèm wire capture, proof T02 gắn đúng nguồn, biểu diễn và thang PCM. Xuất WAV PCM16 theo brief Wave 3 cùng metadata; WAV PCM24 trong công cụ Wave 1 là bản xuất chẩn đoán, nếu có. Kiểm WAV mono, sample rate, số frame, scaling/clipping. So WAV tái dựng với raw.
3. Dùng lệnh của revision firmware được duyệt trong `experiments/README.md` ở worktree bench-fw. Lưu trace scope/LA native và CSV, raw, WAV, log nguồn/boot/capture, bảng actual–expected, metadata và hash trong run mới theo [output contract](../../docs/02_output_contract.md). Mẫu thật giữ bản raw bất biến theo quy định `experiments/raw/`. Mức T01–T03 hiện là `NOT_RUN`.

## Nhánh analog A1

Theo [ICD](08_pin_map_icd.md) và [nguồn bench](09_power_budget.md), kiểm 3V3, 5V_ANA, EN, mass hồi, ADC_VREF, VMID/VBIAS, MIC_P, AFE_IN, AMP_OUT và ADC_L. Đo SCKI tại ADC và đối chiếu LRCK/BCK/DOUT với DMA của cùng capture. Tên test point là DESIGN_ASSUMPTION theo netlist tham chiếu, vị trí và kết quả đo PENDING_HARDWARE. [Trình tự A-B01–03](13_bench_phantom_test.md)
