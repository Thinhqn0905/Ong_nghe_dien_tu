# Thu raw V3 qua USB Serial/JTAG · I2S5

Preset `sdkconfig.defaults.dual` chạy trên main V3 có hai DIN. D-V3M-08 dùng native USB Serial/JTAG CDC-ACM qua J3 (GPIO19 D−, GPIO20 D+) cho raw V3, UART0 cho log và ba preset V2 qua UART1 cho hồi quy single. Chọn đúng revision netlist trước cấp nguồn. A-D, A-A và B dùng cùng bộ 01 INMP441 và 01 ICS-40730, với capture theo cảm biến đã lắp. [Quyết định](../../../decisions/DECISIONS.md) · [USB Serial/JTAG ESP-IDF 6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-guides/usb-serial-jtag-console.html)

## Phiên thu

Firmware chờ lệnh ASCII một byte. `S` mở `DUAL_CAPTURE`, `D` mở `DIGITAL_ONLY` trên DIN1, `A` mở `ANALOG_ONLY` trên DIN2 qua I²S0 master. `Q` yêu cầu dừng epoch hiện tại. Các lệnh start nhận lúc idle. Mỗi boot dùng seed ngẫu nhiên, mỗi lần start tăng epoch. Firmware kiểm VBAT D31/D32/D35/D36 tại startup và định kỳ trong epoch. D-V2-17 bypass scope vẫn là preset FT-2R V2. Main V3 dùng nguồn đã được kỹ sư duyệt, với VBAT sense hợp lệ và riêng rail analog theo ICD. Ca VBAT chặn start hoặc init lỗi ghi UART0 và host thiếu frame. Khi đang thu, timeout/short-read/overflow DMA hoặc VBAT STOP đóng epoch với cờ lỗi. Epoch cũng có giới hạn 1.800 s ở firmware.

Một task đọc DMA luân phiên. Driver có 8 descriptor mỗi RX, queue 7 block × 16 ms danh định. Mỗi raw frame chuyển nguyên khối vào ring TX 8.192 B của driver, thời gian chờ 0 tick. ESP-IDF v6.1.1 `esp_driver_usb_serial_jtag/src/usb_serial_jtag.c:259–283` dùng `xRingbufferSend` cho nguyên buffer và trả đủ byte hoặc 0. Khi ring đầy, firmware tiếp tục đọc DMA và tăng `usb_dropped_packets` riêng theo sensor. Sequence vẫn tiến theo block DMA đọc đủ. Một record kết thúc mỗi sensor chốt counter và next sequence. Đợi tối đa theo 250 ms làm tròn tick khi xếp END, sau khi dừng RX. UART0 lưu counter và việc xếp END thành công. Việc xếp vào ring chưa xác nhận host đã nhận. Host yêu cầu END thực nhận, CRC đúng và đối chiếu gap. ROM/driver có thể sinh byte ngoài frame lúc reset, parser giữ byte wire và báo lỗi.

Startup vẫn gửi nguyên dữ liệu gắn cờ `SETTLING`. Digital 32 block = 512 ms. Analog mặc định 219 block = 56.064 mẫu = 3,504 s, gồm PCM1808/A1. Ở INMP441, 2¹⁸ SCK tương ứng 256 ms với BCLK 1,024 MHz. Ở PCM1808, 1024 SCKI + 8960/Fs tương ứng 0,250 + 560 ms, cộng fade-in và settling AFE phải đo. Bỏ cửa sổ startup **khi phân tích** và lấy mốc muộn hơn sau khi đo offset hai stream. [INMP441 tr. 10](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [PCM1808 tr. 15–18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Schema wire

Các số little-endian. I2S5 mở rộng mô hình magic/version/sequence/CRC của I2S1–I2S4, dùng magic và parser riêng theo revision. Payload giữ từ DMA mono của slot đã chọn, nội dung 24 bit dự kiến [31:8], để nguyên byte đệm. Gắn metadata theo từng frame, không trộn hai sensor. [Hợp đồng V2](../../v2/fw/capture_contract.md) · [Quy cách raw và manifest](../../02_output_contract.md)

| Offset | Kiểu | Trường và ý nghĩa |
|---:|---|---|
| 0, 4, 6 | 4 byte, u16, u16 | ASCII `I2S5`, version 5, header 128 B |
| 8, 12, 16, 20 | u32 × 4 | Epoch, Fs/BCLK/MCLK danh định (16.000/1.024.000/4.096.000 Hz) |
| 24, 32 | u64 × 2 | Sequence, index mẫu đầu của chính stream. Bắt đầu 0, index = sequence × 256. END mang next sequence/index. |
| 40, 48, 56 | i64 × 3 | µs theo MCU trước/sau gọi enable master, và lúc task đọc xong block. END mang timestamp đọc đủ gần nhất, 0 nếu chưa có block. |
| 64, 68 | u32 × 2 | Số mẫu 256 hoặc 0 cho END. Flags bit 0 `SETTLING`, bit 1 `END`, bit 2 `FAILED` chỉ đi với END. |
| 72–75 | u8 × 4 | Sensor 1 `INMP441`, 2 `ICS-40730`, format 1 `philips_s24_slot32_stereo`, slot trái 0, representation 1 `dma_i32le`. |
| 76, 80, 84 | i32, u32, ASCII 8 B | Gain milli-dB (0 digital, 20000 analog danh định, −100001 chưa biết), calibration ID riêng (0 chưa hiệu chuẩn), `INMP441\0` hoặc `PCM1808\0`. |
| 92, 96 | u32 × 2 | Tổng mẫu startup đọc đủ, tổng mã signed-24 cực trị từ đầu stream. Bao gồm block đọc đủ bị USB drop. |
| 100, 104, 108, 112 | u32 × 4 | Overflow queue DMA, timeout, lần đọc lỗi bỏ block, short-read theo epoch/stream. Một lỗi có thể tăng nhiều counter. Khi DMA lỗi, index chốt ở block đọc đủ kế tiếp, chưa biết số mẫu mất do overflow. |
| 116, 120 | u32 × 2 | Số raw frame từ stream bị từ chối khi enqueue USB, VBAT mV gần nhất (`0xffffffff` khi ADC báo invalid). |
| 124 | u32 | CRC32 tương thích zlib, seed 0 trên byte [0:124] rồi nối payload bắt đầu tại 128. |
| 128 | 0/1.024 B | END không payload. Raw mỗi frame có 256 × 4 B. |

**DERIVED.** 1.152 B × 62,5 frame/s × 2 = **144.000 B/s** USB trước overhead của bus, thêm hai END 128 B mỗi epoch. Raw payload 128.000 B/s. UART 921600 8N1 lý tưởng 92.160 B/s, thiếu 51.840 B/s sau framing I2S5. Ring 8.192 B tương đương khoảng 57 ms theo tải danh định, hiệu dụng còn phụ thuộc ranh giới frame và ISR. Throughput, stall và đánh đổi bộ đệm chờ đo trên thiết bị thật.

## Host và tái lập

Python 3.10. Live dùng PySerial và một cổng CDC mở độc quyền. Replay chỉ dùng thư viện chuẩn. `--run` tạo thư mục mới dưới `runs/` của repo chính. Lưu `capture.wire` đúng byte, một `.bin` DMA và một `.jsonl` mỗi sensor/epoch, `results.json` và manifest có hash. Mỗi dòng JSONL cho biết offset trong wire và raw, sequence và mốc startup. Dùng JSONL khi đọc đoạn có gap để giữ vị trí mẫu. Số đo Fs, packing, lô linh kiện, nguồn, fixture, firmware commit, PCB revision và đường dẫn/hash trace đi vào `--setup` hoặc hồ sơ bổ sung của cùng run sau khi đo.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$base = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
py -3.10 experiments/tools/dual_capture.py --port COM7 --setup setup.json --seconds 35 --run "$base/${stamp}_V3-DUAL_bench"
```

Truyền `--mode digital` hoặc `--mode analog` để chọn một stream trên main V3. Replay dùng `--wire-file <capture.wire>` thay `--port`, chọn thư mục run mới. Lượt live dừng theo wall time kể từ gửi lệnh rồi gửi `Q`, đợi END tối đa 3 s. Chọn cửa sổ đủ dài cho thời gian startup và đoạn đo, sau đó chọn 1.875 frame liên tục từ các block đủ của mỗi sensor bằng JSONL. Setup live tối thiểu cần `firmware_commit`. Nếu USB bị ngắt, giữ run lỗi, chốt UART0 và reset board bằng quy trình bench trước lượt mới.

PASS ở host chỉ xác nhận record hợp lệ theo schema, đúng sensor của mode, chung epoch/timestamp master, có dữ liệu qua startup và END, không gap, lỗi DMA, drop, CRC hoặc mất đuôi. Đối với test cố tình tạo backpressure, kỳ vọng host **FAIL** kèm gap khớp counter USB. Qua Gate D, GCC host biên dịch chính encoder C với CRC tham chiếu, parser Python dùng zlib với fixture signed-24, byte đệm, hai stream và metadata độc lập. Kết quả **SYNTHETIC_TEST**. Clock, bus USB, VBAT trên board, độ trễ, packing và alignment ở **PENDING_HARDWARE**. [Quy trình đo](dual_gpio_clock.md)
