# Firmware thu và giao diện dữ liệu

| Phần cứng | Preset | Giao diện và pin |
|---|---|---|
| Main V3, A-D/A-A/B | `dual` | J3 native USB Serial/JTAG CDC-ACM (GPIO19/20), I2S5. `D` DIGITAL_ONLY dùng GPIO6, `A` ANALOG_ONLY dùng GPIO21, `S` DUAL_CAPTURE dùng cả hai. `Q` dừng epoch. UART0 giữ log. |
| Fixture DevKit, INMP441 | `inmp441` | BCLK/WS/DIN GPIO4/5/6. UART1 I2S2. Bỏ 512 ms. |
| Fixture DevKit, A1 | `pcm1808` | BCLK/WS/DIN GPIO4/5/6, MCLK GPIO8. UART1 I2S3 (header 64 B). |
| Fixture một nhánh A1, cấp trực tiếp rail MCU đã cách ly | `bench_ft2r` | Pin như `pcm1808`. UART1 I2S4 (header 72 B), bypass VBAT theo D-V2-17 và giữ brownout. Ghi cảnh báo UART0 và metadata `vbat_bypass=1`, `vbat_mv`. |

Firmware dùng ESP-IDF v6.1.1 và target ESP32-S3. Preset UART dùng TX GPIO17 ở 921600 baud 8N1. Hai preset analog trên fixture nhận GPIO6. Main V3 nhận A1 ở GPIO21 và dùng preset `dual` cả khi chỉ thu analog. Chỉ dùng `bench_ft2r` với nguồn lab giới hạn dòng, nguồn cũ và ngõ ra LDO đã cách ly. Main với preset `dual` cần VBAT sense hợp lệ và rail analog đã kiểm khi lắp A1. [Hợp đồng single](../../docs/design/fw/capture_contract.md) · [FT-2R](../breadboard/fixture_two_rail.md) · [Hướng dẫn build và thu USB](../../docs/design/fw/dual_usb_capture.md#host-và-tái-lập)

**Clock và packing.** Philips I²S, Fs 16 kHz, 2 slot × 32 bit, BCLK 1,024 MHz. INMP441 slot trái. PCM1808 nhận MCLK 4,096 MHz (256×Fs), strap 000 (slave), VINL/slot 0. Khi dual, I²S0 RX master phát BCLK/WS/MCLK và I²S1 RX slave nhận BCLK/WS qua GPIO matrix. Với `A`, I²S0 RX master đọc DIN analog. Lưu raw mono DMA 32 bit từng cảm biến, mẫu hữu ích dự kiến tại [31:8]. Đối chiếu trễ Philips một bit, slot và shift với hai mẫu trái dấu, LA và hash của raw cùng lượt thu. [Clock và tiêu chí đo](../../docs/design/fw/dual_gpio_clock.md)

**Startup và dữ liệu.** I2S5 giữ frame gắn cờ SETTLING, digital 32 block/512 ms, analog mặc định 219 block/56.064 mẫu/3,504 s. Bỏ cửa sổ khi phân tích và đo settling thật từ rail/clock/VBIAS. Giữ sensor ID, epoch, timestamp, sequence, CRC, counter DMA/USB, clipping và hiệu chuẩn từng stream. Tải USB danh định 128.000 B/s raw, 144.000 B/s sau framing I2S5 trước overhead bus (DERIVED). Xác nhận hai END, drop/overflow, throughput, marker alignment và drift trên mẫu. Giữ raw riêng trước DSP và dùng Fs đo cho tone/PSD. Sine peak cao hơn RMS 3,0103 dB (SYNTHETIC_TEST). [Schema I2S5 và công cụ host](../../docs/design/fw/dual_usb_capture.md) · [Hợp đồng đầu ra](../../docs/02_output_contract.md)

**Bằng chứng.** Build và replay fixture 480.000 mẫu/preset, 0 gap ở ca sạch, VBAT 54/54 bước/preset. Các run `20261128T171008Z_D_GATE_fw_replay1` và `20261128T171052Z_D_GATE_fw_replay2` giữ FIRMWARE_BUILD/SYNTHETIC_TEST cho revision nguồn tương ứng. Dấu vết dual ở mức FIRMWARE_BUILD/SYNTHETIC_TEST, gồm FAIL backpressure dự kiến ở host. Clock, rail, USB, packing và alignment trên main còn PENDING_HARDWARE. [Gate D](../../reports/handoff/v2_w1-fw.md) · [Replay bench](../../reports/handoff/v2_w3-fix-bench.md) · [Build FT-2R](../../reports/handoff/v2_w4-fw-bench-bypass.md) · [Kiểm USB](../../reports/handoff/v3_m2-fw-sink.md)
