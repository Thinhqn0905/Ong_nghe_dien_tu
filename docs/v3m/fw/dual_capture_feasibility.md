# Khả thi firmware DUAL_CAPTURE · M-W1

Tài liệu ghi baseline M-W1. M-W2 đã chốt GPIO21 thay GPIO9 và nối entry point với USB. Xem [quyết định GPIO/clock](dual_gpio_clock.md) và [hợp đồng I2S5](dual_usb_capture.md).

**CONDITIONAL_ELECTRICAL** cho main revision V3, **PENDING_HARDWARE** cho clock trên chân, alignment, độ trễ, throughput và nguồn. Baseline firmware M-W0 là `0e0b388`. Phạm vi đánh giá theo [spec §6.3–4, §6.8–9 và §13](../MASTER_PROMPT_MECH_V3.md), [D-V3M-01…03](../../../mechanical/v3/design_decisions.md) và [hợp đồng capture V2](../../v2/fw/capture_contract.md).

## Topology và các chế độ

Giữ 01 INMP441 và 01 ICS-40730. ICS-40730 đi qua A1 (OUT+ → MCP6022 10× danh định → PCM1808 VINL). PCM1808 chọn Philips I²S 24 bit, strap MD1/MD0/FMT thấp, làm slave. Cả hai RX đọc stereo 2 × 32 bit và rút slot trái để lấy từ DMA 32 bit nguyên trạng. Clock danh định 16.000 WS/s, 1,024 MHz BCLK và 4,096 MHz MCLK, tương ứng 64 BCLK/WS và 256 MCLK/WS. [PCM1808 SLES177B tr. 5–7, 14–17](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [INMP441 DS-INMP441-00 Rev. 1.1 tr. 5, 11–12](../../../reports/handoff/v2_w1-fw.md) · [A1 và ICD V2](../../../hardware/handoff/08_pin_map_icd.md)

| Tín hiệu | Chân ESP32-S3 | Nguồn phát duy nhất | Nơi nhận |
|---|---|---|---|
| BCLK | GPIO4 | I²S0 RX master | INMP441 SCK, PCM1808 BCK, I²S1 RX slave qua matrix input |
| WS | GPIO5 | I²S0 RX master | INMP441 WS, PCM1808 LRCK, I²S1 RX slave qua matrix input |
| DIN1 | GPIO6 | INMP441 SD | I²S0 RX |
| SCKI | GPIO8 | MCLK của I²S0 RX master | PCM1808 SCKI |
| DIN2 | GPIO9, pad module 17, **PROVISIONAL** | PCM1808 DOUT | I²S1 RX |

D-V2-02/14 áp dụng một cartridge và một DIN trên main V2. D-V3M-01 cho phép hai cartridge trên main V3 có hai đường DIN riêng. J2.5 và J7.6 đang cùng GPIO6 ở V2. Main V3 cần tách J7.6 sang DIN2 và đặt hai dây SD/DOUT độc lập. GPIO9 khớp đề xuất song song của codex-C trong `docs/v3m/electrical/pin_resource.md` tại worktree `m1-dual-icd`. M-W3 đồng bộ Kconfig, ICD và netlist khi kỹ sư review. Giữ riêng USB19/20, UART, strap, PSRAM, VBAT và LED. [ICD 08](../../../hardware/handoff/08_pin_map_icd.md) · [WROOM-1/1U v1.8, Bảng 3-1 tr. 11–12](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)

| Chế độ | Cấu hình và đường dữ liệu | Trạng thái |
|---|---|---|
| `DIGITAL_ONLY` | A-D hoặc B lấy INMP441/GPIO6 qua I²S0 RX master. Trong B, giữ SCKI/BCLK/WS và rail của A1, chỉ mở RX digital. | API V3 build-only. Preset V2 `inmp441` tiếp tục dùng cho main V2. |
| `ANALOG_ONLY` | A-A hoặc B lấy PCM1808/DIN2 qua I²S0 RX master, vẫn phát SCKI/BCLK/WS. Trong B, INMP441 vẫn nhận clock, chỉ mở RX analog. | API V3 build-only. `pcm1808` và `bench_ft2r` V2 dùng GPIO6 theo ICD V2. |
| `DUAL_CAPTURE` | B bật hai RX và có hai luồng raw riêng. Chọn luồng ở phía đọc/xuất theo chế độ phần mềm, với mỗi RX đang bật được đọc đúng hạn. | `sdkconfig.defaults.dual` build-only. API dual được biên dịch vào archive component, `app_main` ghi log rồi thoát. |

## Bằng chứng ESP-IDF và thứ tự vận hành

Đối chiếu checkout ESP-IDF `v6.1.1` tại `E:/Espressif/esp-idf-v6.1.1`, commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`. Số dòng dưới đây tính từ gốc checkout. [I²S Programming Guide v6.1.1](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html)

| Kiểm tra | Căn cứ trong checkout / datasheet | Kết luận |
|---|---|---|
| Một pad vừa phát vừa được đọc | `components/esp_driver_i2s/i2s_std.c:234–257` chọn signal theo controller, vai trò và chiều RX. `i2s_common.c:1088–1100,1130–1155` bật input rồi nối selector input khi slave, dành quyền output và nối selector output khi master. `components/esp_driver_gpio/src/gpio.c:210–214` và `components/esp_hal_gpio/esp32s3/include/hal/gpio_ll.h:205–208` chỉ bật IE khi gọi `gpio_input_enable()`. | **TOOL_CHECK**. ESP32-S3 có IE và OE riêng, selector IN theo tín hiệu ngoại vi và selector OUT theo pad. Slave đọc từ cùng pad qua matrix và giữ tuyến output cho master. Khởi tạo slave trước để cấu hình input trước khi master đặt quyền output. Tránh `gpio_set_direction(INPUT)` hoặc `gpio_output_enable()` sau khi route clock vì các API này có thể bỏ output I²S. [TRM v1.8 §6.3–6.5, tr. 474–477](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf) |
| Controller và hướng tín hiệu | `components/esp_hal_i2s/esp32s3/i2s_periph.c:12–56` và `components/soc/esp32s3/include/soc/gpio_sig_map.h:50–71`. `i2s_std.c:196–207`, `i2s_common.c:1159–1183`. | GPIO4/5 chọn I2S0I BCK/WS output (26/27) và cấp I2S1I BCK/WS input (31/32). MCLK chỉ xuất từ I²S0. I²S1 không có tuyến MCLK/DOUT ra chân. PCM1808 nhận BCK/LRCK theo strap slave. [PCM1808 tr. 16 Bảng 2–3, tr. 17 Hình 5](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| Clock chung và khởi động | `i2s_std.c:30–44,206–230,339–359` tính divider master và mở MCLK lúc init. `components/esp_driver_i2s/include/driver/i2s_std.h:203–221` chọn mặc định 256×Fs từ PLL 160 MHz theo `components/soc/esp32s3/include/soc/clk_tree_defs.h:326`. `i2s_common.c:270–324,1478–1547` khởi động/dừng RX và DMA. | MCLK chia 4 ra BCLK và frame 64 BCLK ra WS cho cả PCM1808 và INMP441. Hai hàng đợi DMA có mốc khởi động riêng. Cần trace đo cạnh đầu, pha ổn định và độ trễ trước khi căn mẫu. |
| Định dạng và timing | PCM1808 tr. 5–7, 15–17, INMP441 tr. 5, 11–12. PCM1808 tr. 7 ghi BCK→DOUT valid tối đa 40 ns ở slave theo điều kiện bảng. | 16 kHz và 1,024 MHz nằm trong dải INMP441 (WS 7,8–50 kHz, SCK 0,5–3,2 MHz). PCM1808 nhận 64 BCK/frame và 256×Fs. Kiểm setup/hold, ringing và polarity tại receiver. Đường input qua matrix có đồng bộ APB theo TRM §6.4. |
| DMA và mất block | `i2s_common.c:468,790–821,1658–1701` đặt queue 7 phần tử cho 8 descriptor, báo overwrite hàng đợi và trả kích thước đọc thực. | Mỗi block 256 frame ứng với 16 ms và 2.048 B DMA stereo mỗi RX, đưa 1.024 B/stream sau rút slot. Khoảng đệm hàng đợi danh định 112 ms mỗi RX. Task thu cần tách khỏi thao tác ghi có thể chặn lâu. |

1. Xác minh đúng main V3, A1 strap slave, hai DIN cách ly và các rail ổn định. Các cổng được lắp khi tắt nguồn. Power gating riêng và điều kiện nguồn dual chờ review theo D-V2-10/25/26 và gói codex-C.
2. Cấp phát và init `I2S_NUM_1` RX slave trước, GPIO4/5 matrix input, DIN2 riêng. Init `I2S_NUM_0` RX master, GPIO4/5 output và GPIO8 MCLK. MCLK được bật trong init. Từ lúc MCLK hoạt động chờ ít nhất 1024 chu kỳ (0,250 ms danh định). Code kế thừa chờ hai tick ở 100 Hz mặc định (xấp xỉ 10–20 ms cộng jitter). Khi SCKI chạy lại, PCM1808 yêu cầu BCK/LRCK đồng bộ trong 4480/Fs = 280 ms, nên phải kiểm cả cận trên của lịch và startup trên bench. [PCM1808 tr. 15, 18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
3. Enable I²S1 trước rồi enable I²S0. Đánh dấu cửa sổ gọi enable master với đồng hồ `esp_timer` và epoch do caller cấp. Đọc luân phiên. Cờ `settling` cho 32 block digital (512 ms) và 219 block analog mặc định (56.064 mẫu, 3,504 s). INMP441 công bố 2¹⁸ chu kỳ đến dữ liệu sau bật nguồn, tương đương 256 ms ở 1,024 MHz. PCM1808 mô tả 1024 SCKI + 8960/Fs (0,250 + 560 ms) và thêm fade-in. Khoảng analog V2 còn bao gồm AFE. Đo lại trên cả hai rail và loại khỏi phân tích cặp theo mốc muộn hơn sau khi đã xác định offset. [INMP441 tr. 10](../../../reports/handoff/v2_w1-fw.md) · [PCM1808 tr. 15–16, 18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
4. Khi kết thúc hoặc lỗi đọc, task sở hữu phiên đóng epoch, disable master để dừng phát BCLK/WS, disable slave, xóa slave rồi xóa master để giải phóng clock. Ghi log terminal trước khi bỏ buffer. MCLK hoạt động từ init, vì vậy khi đo shutdown cần quan sát cả lúc xóa master. Kiểm mức idle, reset và dòng ngược thực tế khi hạ rail. Mỗi lần start lại cấp epoch mới. Khi start thất bại, API dọn các handle đã cấp và trả lỗi.

## Raw và metadata

API [`capture_dual_start/read/close`](../../../firmware/capture_i2s/main/capture_dual.h) dùng một task, chọn chế độ khi mở epoch và đọc riêng từng nguồn. Payload là 256 từ DMA mono 32-bit, theo slot đã cấu hình, giữ byte đệm và chưa unpack. Khi có sink, mỗi sensor có raw `.bin` và sidecar riêng, liên kết bằng run ID và epoch. Build-only hiện có cấu trúc metadata RAM. Writer, USB/storage, parser, VBAT runtime và kết nối API vào entry point dành cho giai đoạn bench. `I2S1–I2S4` tiếp tục là các phiên bản wire V2.

| Metadata | Ý nghĩa trong prototype / hồ sơ sau bench |
|---|---|
| `sensor_id`, format, calibration | `INMP441` hoặc `ICS-40730`. Sidecar analog ghi ADC MPN `PCM1808` cùng revision, lô, slot và shift đã xác minh. Hai calibration ID độc lập, dùng 0 khi chưa hiệu chuẩn. Gain analog mặc định 20.000 milli-dB danh định. |
| Clock, epoch, timestamp | Ghi clock owner I²S0, GPIO và Fs/BCLK/MCLK danh định. Lưu trace/hash và `measured_fs_hz` sau đo. Cặp `master_enable_before_us/after_us` đóng khung lời gọi phần mềm. `read_done_us` là thời gian task đọc xong theo MCU, chịu trễ queue/lịch. |
| Counters, drop/overflow | `block_sequence`, `first_stream_sample` riêng từng RX từ đầu epoch, và `sample_count`. Số overflow DMA là sự kiện, không quy ngược thành số mẫu mất. Lưu cả timeout, short-read, dropped block và số mẫu startup. Khi lỗi, API trả metadata của lần đọc lỗi kèm 0 mẫu và khóa đọc đến khi đóng phiên. Sink cần ghi thêm gap/CRC, phần đuôi thiếu và drop do transport, kể cả trường hợp host mất kết nối. |
| Clipping | `clipping_code_hits` đếm lần chạm mã cực trị signed 24-bit suy theo bit [31:8], theo block. Xác minh packing bằng LA trước khi dùng chỉ số này. Ghi riêng quá tải analog quan sát trước ADC để bắt clipping trước khi mã ADC chạm full scale. |

Mỗi lượt bench lưu raw nguyên trạng với hash, trace của chính phiên đo và sidecar theo [hợp đồng đầu ra](../../02_output_contract.md). Dùng bản unpack/hiệu chỉnh/PCM16 riêng khi làm DSP hoặc nghe.

## Transport và phép đo

| Dạng | Payload tại 16 kHz | Đánh giá |
|---|---:|---|
| Hai kênh PCM16 | 64.000 B/s | UART 921600 8N1 còn 28.160 B/s lý tưởng trước header. Phù hợp hơn cho bản nghe nếu throughput bench đạt. |
| Hai raw từ DMA int32 | 128.000 B/s | UART 921600 8N1 tối đa lý tưởng 92.160 B/s, thiếu ít nhất 35.840 B/s. |
| USB native CDC-ACM | ≥128.000 B/s cộng framing | Ưu tiên thử CDC-ACM của USB Serial/JTAG qua GPIO19 D−/GPIO20 D+, UART0 giữ console. Dùng writer riêng với queue hữu hạn, xử lý backpressure và thử trên đúng host/cáp. OTG CDC/TinyUSB cần review chia sẻ PHY với USB Serial/JTAG. [USB Serial/JTAG guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html) · [USB OTG Console guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-otg-console.html) |
| Lưu local | 3,84 MB/30 s hoặc 7,68 MB/phút trước metadata | Ứng viên nếu USB nghẽn hoặc cần ghi offline. Cần xác nhận storage thật, dung lượng sau partition, tốc độ tuần tự, stall ghi/xóa, mất nguồn và giao diện đọc lại. Flash 8 MB danh định bao gồm các partition firmware. |

- Đo transport với tải raw hai stream 30 s sau startup, mục tiêu mỗi stream 480.000 mẫu và 1.875 block đủ, queue overflow/timeout/short-read/drop/CRC gap bằng 0. Đo tốc độ nhận thực, mức đầy tối đa và thời gian stall. Lặp với host trì hoãn đọc và rút cáp để xác minh log lỗi/đóng epoch. Không dùng số baud CDC làm phép đo USB.
- Sau init, kiểm cấu hình pad GPIO4/5 bằng `gpio_dump_io_configuration()` và đối chiếu cả selector input/output theo bảng trên. Đo clock tại chân chip với scope/LA, ghi SCKI/BCK/LRCK cùng DIN1/DIN2. Lấy số xung trên mỗi frame, pha SCKI/BCK qua nhiều frame, frame đầu/cạnh WS và đóng/mở lại. Kích riêng từng đường và đối chiếu ít nhất một mẫu dương, một mẫu âm với raw hai luồng để xác định slot và shift duy nhất. [GPIO guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html) · [Checklist V2](../../v2/fw/capture_contract.md#checklist-trace-la-trước-khi-phân-tích-bench)
- Đo trễ ADC bằng tín hiệu điện từ generator vào đường VINL qua fixture phù hợp mức/bias A1. Ghi marker điện trên scope cùng trace LRCK/DOUT, đối chiếu mã DMA với frame trên trace và ước lượng độ trễ từ marker tới đáp ứng theo dải kích. PCM1808 tr. 6 §6.5 ghi delay bộ lọc decimation `17,4/Fs` (nominal 17,4 mẫu, 1,0875 ms tại 16 kHz). Kích ở đầu AFE nếu cần đo trên toàn A1. INMP441 tr. 4 Bảng 1 ghi 359 µs ở 48 kHz. Hai giá trị hãng có điều kiện riêng, nên offset hai nhánh ở 16 kHz phải đo trong hệ.
- Đo alignment hệ bằng burst/chirp lặp từ một nguồn âm chung vào manifold, kèm marker trigger của generator và trace WS. Lưu cross-correlation theo dải, lag nguyên mẫu và phần lẻ, độ phân tán giữa lần lắp và lần khởi động. Với các marker đầu/giữa/cuối cách nhau khoảng 60 s, fit độ dốc lag theo thời gian. Báo drift tương đối `(Δlag_mẫu / (Fs × Δt_s)) × 10⁶ ppm` với quy ước lag analog trừ digital và bất định. Đối chiếu với số cạnh WS, gap counters và trace đồng thời để phân biệt offset cố định, drift và mất block.

Phương án dự phòng nếu bench bác clock chung là hai cặp BCLK/WS tách điện, mỗi RX master chỉ điều khiển bus của mình, MCLK analog đi cùng BCLK/WS analog. Cần chân bổ sung và kỹ sư review main. Thiết lập cùng Fs vẫn có thể cho lệch pha khởi động hoặc sai tốc độ tương đối. Ví dụ giả định 100 ppm tương ứng 96 mẫu trong 60 s ở 16 kHz. Đo start offset và slope bằng marker như trên. Nếu đo thấy drift bền vững, resample bản làm việc theo tỷ lệ đo và lưu bộ lọc cùng tỷ lệ trong sidecar. Giữ hai raw, epoch và trace gốc. Clock chung được ưu tiên ở mức CONDITIONAL_ELECTRICAL.
