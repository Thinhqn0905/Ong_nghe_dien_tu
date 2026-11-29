# DIN2 và clock chung trên main V3 · M-W2

**CHỐT GPIO21 / U1 pad 23 cho DIN2 theo D-V3M-07.** Bàn giao codex-C để cập nhật schematic main hiện tại và ICD ở bước tích hợp W3. Tách MAIN.J7.6 khỏi GPIO6 rồi đưa `DIN_ANA` đến pad 23. MAIN.J2.5 vẫn là `DIN_DIG` trên GPIO6/pad 6, A1.J1.6 vẫn nối 1:1 với J7.6. Giữ GPIO4 BCLK, GPIO5 WS và GPIO8 SCKI, giữ A1.R28 0 Ω theo D-V2-20. Đối chiếu continuity và hai net độc lập trước lắp đồng thời. Kiến trúc điện ở mức **CONDITIONAL_ELECTRICAL**, phép đo trên main V3 ở mức **PENDING_HARDWARE**. [ICD V2](../../../hardware/handoff/08_pin_map_icd.md) · [Đề xuất M-W1 của C](../electrical/pin_resource.md)

## So sánh ứng viên DIN2

| GPIO / pad WROOM | Reset / sau reset theo cột At Reset / After Reset | Chức năng phụ | Glitch cấp nguồn và lựa chọn |
|---|---|---|---|
| 9 / 17 | Ô At Reset trống, After Reset IE | RTC_GPIO9, TOUCH9, ADC1_CH8, FSPIHD/SUBSPIHD | Mức thấp **output** điển hình 60 µs. Có thể tranh chấp nếu PCM1808 DOUT đang cao và hai rail chưa sụt khi ESP reset/power-cycle. Loại khỏi preset V3. |
| 2 / 38 | IE ở cả hai cột | RTC_GPIO2, TOUCH2, ADC1_CH1 | Mức thấp **output** điển hình 60 µs cùng loại với GPIO9. Dự phòng kém hơn GPIO21. |
| **21 / 23** | Hai ô trống, app bật input khi init I²S | RTC_GPIO21/GPIO21, không ADC/touch hay FSPI | Không có tên trong Bảng 2-2. Chọn để tránh rủi ro glitch đã công bố. Hành vi trên fixture và mọi loại reset vẫn chờ đo. |

`IE` là bật đường input. Bảng 2-1 mô tả trạng thái pad tại và sau reset, Bảng 2-2 mô tả riêng cửa sổ cấp nguồn. Không dùng 60 µs điển hình làm giới hạn bảo đảm hoặc suy ra thời lượng cho mọi reset. Cả ba ứng viên đều là I/O/T, ngoài strap GPIO0/3/45/46, JTAG pad GPIO39–42 và USB Serial/JTAG GPIO19–20. N8R8 ghép **8 MB flash Quad SPI và 8 MB PSRAM Octal SPI**. MSPI dùng các pad flash/PSRAM riêng, GPIO35–37 của WROOM bị chiếm ở cấu hình này. Chức năng FSPIHD/SUBSPIHD trên IO9 là chức năng mux phụ, khác SPIHD chân flash của SoC. UART0, UART1, VBAT GPIO1 và LED GPIO7 đã được dành riêng. Netlist V2 để hở U1 pad 23, 17 và 38. [SoC v2.2, tr. 16–19 Bảng 2-1/2-2, tr. 20–24 §2.3, tr. 31–35 §2.6–3](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf) · [Module v1.8, tr. 3 Bảng 1-1, tr. 11–12 Bảng 3-1 và chú thích b, tr. 13–16 §4](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Netlist V2](../../../hardware/schematic/stethoscope_v1/stethoscope_v1.net)

Với GPIO21, đo cạnh và mức idle ở cả hai phía R28 khi bật nguội, EN reset khi A1 còn điện, mất nguồn một rail và shutdown có kiểm soát. Giữ A1 ở nguồn lab đã được rà soát, tắt và xác nhận rail đã xả trước thay dây. Dòng clamp và mức logic phải đối chiếu với điện áp thực. Điều kiện backfeed đang **PENDING_HARDWARE**. [D-V2-25/26](../../../decisions/DECISIONS.md)

## GPIO matrix và vòng đời hai RX

**TOOL_CHECK** từ ESP-IDF v6.1.1 `051e4c4eb20346e043cdd47bc388fde75ff8af63`. `components/esp_driver_i2s/i2s_std.c:234–257` đặt `is_input` theo role và chọn `s_rx_*` hoặc `m_rx_*` theo controller. `components/esp_driver_i2s/i2s_common.c:1135–1143` nối hai hướng bằng các hàm riêng.

```c
gpio_input_enable(gpio);
esp_rom_gpio_connect_in_signal(gpio, signal_idx, is_invert);
/* Nhánh output */
esp_rom_gpio_connect_out_signal(gpio, signal_idx, is_invert, 0);
```

Nhánh input bật IE và đặt selector của peripheral, nhánh output giữ selector theo pad và quyền output. Cả hai chọn `PIN_FUNC_GPIO`. `components/esp_driver_gpio/src/gpio.c:210–214` chỉ bật IE. `components/esp_hal_i2s/esp32s3/i2s_periph.c:15–26,39–50` và `components/soc/esp32s3/include/soc/gpio_sig_map.h:58–71` ánh xạ GPIO4 I2S0I_BCK_OUT 26 → I2S1I_BCK_IN 31, GPIO5 I2S0I_WS_OUT 27 → I2S1I_WS_IN 32. Cùng SDK, test `components/esp_driver_i2s/test_apps/i2s/main/test_i2s.c:55–87` minh họa output và matrix input cùng pad. Dùng bản debug đọc cả selector `GPIO_FUNC{31,32}_IN_SEL_CFG`, output selector và IE/OE ở GPIO4/5. [ESP-IDF I²S](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/i2s.html) · [TRM v1.8 §6.4–6.5, tr. 474–477](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf)

1. Sau khi xác nhận wiring và rail, init I²S1 RX slave trước để bật đường input khi I²S0 chưa reserve pad. Fs nhận của slave theo BCLK/WS tại pad. Init I²S0 RX master sau để xuất MCLK GPIO8 và đặt BCLK/WS GPIO4/5. DOUT I²S để unused cho cả hai, MCLK của slave cũng unused. PCM1808 strap MD1/MD0/FMT thấp nhận cả ba clock. BCLK/WS chỉ có I²S0 phát. Hai DIN có hai nguồn riêng. MCLK mặc định từ PLL 160 MHz và tỷ lệ 256×Fs. [PCM1808 tr. 16–17 Bảng 2–3/Hình 5](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
2. Đợi MCLK trước BCLK/WS. Code chờ hai tick ở preset 100 Hz, xấp xỉ 10–20 ms cộng jitter. PCM1808 yêu cầu 1024 SCKI = 0,250 ms danh định và sau lúc SCKI chạy lại cần đồng bộ BCK/LRCK trong 4480/Fs = 280 ms. Enable slave rồi master, gắn timestamp hai đầu lệnh enable master. So trace thật với cả hai mốc thời gian. [PCM1808 tr. 15, 16 và 18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
3. Đọc luân phiên từng block. Khi kết thúc, disable master trước để ngừng BCLK/WS, disable slave, chụp counter, xóa slave rồi xóa master. IDF dừng RX/GDMA tại `i2s_common.c:313–326,1510–1529` và giải phóng clock khi xóa channel ở vùng `1346–1379`. Đo cả hai thời điểm disable và delete để xác nhận GPIO idle, MCLK tắt và không có xung ngoài ý muốn. Khi chạy lại cấp epoch mới. Lỗi init dọn handle đã cấp. Host báo thiếu epoch nếu chưa thu được frame.

## Ngân sách setup và hold

**DATASHEET.** PCM1808 SLES177B §6.6 tr. 7, hàng *slave*. DOUT valid từ BCK falling hoặc cạnh LRCK ở `−10…+40 ns` với tải DOUT 20 pF, mốc đo input 1,4 V và output 0,5×VDD. Giới hạn +20 ns thuộc *master* của PCM1808. BCK high và low mỗi pha ít nhất 1,5×T_SCKI. LRCK cần setup 50 ns và hold 10 ns quanh BCK rising. ADC dùng 64 BCK/WS và SCKI 256×Fs. Hình 5 cho Philips MSB trễ một BCK sau WS. [PCM1808 tr. 7 §6.6, tr. 17 Hình 5](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

**DERIVED.** Tại 16 kHz, SCKI 4,096 MHz cho chu kỳ 244,14 ns. BCK 1,024 MHz cho 976,56 ns. Duty 50% danh định cho mỗi pha 488,28 ns, dư 122,07 ns trên yêu cầu độ rộng 366,21 ns của ADC. Với `L` là thời gian từ falling tới rising và `H` là thời gian rising tới falling tiếp theo tại pad BCLK, setup sơ bộ là `L − 40 ns − Δ_max − tSU_RX`. Hold sơ bộ là `H − 10 ns + Δ_min − tH_RX` khi dùng −10 ns làm mốc cạnh thay đổi sớm ở ngưỡng timing của hãng. Các phần ngân sách trước skew và yêu cầu RX tương ứng **448,28 ns và 478,28 ns**. Dùng pha thấp/cao đo thực thay cho 488,28 ns khi có trace. Nếu cạnh LRCK chi phối thời điểm DOUT valid, lấy mốc launch muộn hơn và kiểm hai bên biên slot.

`Δ` là tổng trễ BCK từ pad đến A1, DOUT về pad DIN, cộng trễ đầu vào DIN từ pad tới điểm lấy mẫu I²S rồi trừ trễ tương ứng của BCK. Trễ phát tới pad BCK là mốc chung. BCLK, WS và DIN đều qua pad/input matrix. TRM §6.4.2–3 mô tả GPIO SYNC theo APB. Thanh ghi `GPIO_PINn_REG` có hai tầng đồng bộ tùy chọn, cùng reset 0 (bypass) theo TRM tr. 507 và `components/soc/esp32s3/register/soc/gpio_reg.h`. Hàm route I²S trên giữ mặc định này. Đọc `GPIO_PINx_SYNC1_BYPASS`, `GPIO_PINx_SYNC2_BYPASS` và trạng thái filter trên board sau init. Một chu kỳ APB ở 80 MHz tương ứng 12,5 ns **DERIVED** nếu bật đồng bộ. Hồ sơ SDK/datasheet đã xem thiếu cận min/max của đường matrix I²S và ngưỡng `tSU_RX/tH_RX` ở cấu hình này. Giữ `Δ_min/max` và biên nội là **PENDING_HARDWARE**. [TRM v1.8, tr. 474–476 và 507](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf)

## Bench marker và tiêu chí

| Ca | Quan sát và tiêu chí |
|---|---|
| Clock, boot, packing | Scope đồng thời EN, SCKI, BCK/LRCK, SD và DOUT tại A1 và pad chính. Xác nhận 64 BCK/WS, 256 SCKI/WS, độ rộng BCK và setup/hold LRCK theo bảng hãng. Ghi độ dài harness, tải probe, slew/ringing và min/max khoảng DOUT ổn định hai phía cạnh rise. Decode cả một mã dương và âm qua biên slot từ trace, khớp từ raw DMA từng sensor. |
| Offset số | Trên fixture riêng được kỹ sư duyệt, dùng mã I²S marker đã biết vào hai DIN cách ly, cùng WS, A1/mic ngắt khỏi đường kích. Hoặc decode hai DIN trực tiếp cùng WS trên trace và ánh xạ các từ DMA có mẫu đủ phân biệt. Đo chênh index của cùng WS ở ít nhất 3 epoch độc lập. Đối chiếu cạnh đầu, WS polarity, hai counter và block sequence. |
| Trễ ADC và alignment âm | Đo burst điện vào A1 qua fixture phù hợp bias/mức VINL, có marker trigger chung trên scope. Datasheet §6.5 ghi trễ decimation 17,4/Fs, suy ra 1,0875 ms ở 16 kHz. INMP441 công bố 359 µs ở 48 kHz. Đo riêng trễ toàn AFE và cross-correlation của burst/chirp qua manifold, báo lag analog − digital, mẫu nguyên/phần lẻ và bất định. Giữ ít nhất ba marker theo WS cách nhau khoảng 60 s, báo slope `10⁶ × Δlag_mẫu / (Fs_đo × Δt_s)` ppm. |
| Transport | Sau startup, tối thiểu 1.875 frame đủ mỗi sensor trong một cửa sổ liên tục 30 s danh định, zero gap/CRC/DMA/drop, đủ hai END. Đối chứng khi trì hoãn đọc chủ động để buộc USB drop, kiểm sequence/counter/terminal và log UART0. Ghi Fs đo và SHA256 trace cùng raw. |

Timestamp task và sequence riêng từng A/D giúp truy vết, còn mốc trùng mẫu và bù trễ dựa vào marker trong trace. Trì hoãn âm, bộ lọc, AFE và offset DMA cần tách trong báo cáo. Nếu common clock trượt tiêu chí thì giữ ca **FAIL**, rà phase/slot và SI trước. Phương án đánh giá tiếp ở mức **CONDITIONAL** là hai cặp clock tách vật lý, đo drift và resample bản làm việc nếu cần. Mọi thay đổi pin và phạm vi phải qua owner.

## Bản nguồn dùng để kiểm

PDF dùng bản pin trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Kiểm bốn byte đầu `%PDF` và SHA256 trong lượt đọc ngày 2026-11-29. [Manifest nguồn M-W1 của C](../electrical/sources.json)

| Tệp | Phiên bản | SHA256 |
|---|---|---|
| ESP32-S3.pdf | SoC v2.2 | `2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f` |
| ESP32-S3-WROOM-1.pdf | Module v1.8 | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` |
| ESP32-S3_TRM.pdf | TRM v1.8 | `4484bf8a69035ec42a731c58c64ada6fbd1f1618c5559409f134d9ea083f444f` |
| PCM1808_SLES177B.pdf | SLES177B | `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` |
| INMP441.pdf | DS-INMP441-00 Rev. 1.1 | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` |
