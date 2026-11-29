# Handoff Wave 1D · Firmware hai backend

## Task ID / Branch / Commit

`w1-fw` · `v2w/w1-fw` · nguồn build `31f1265cefdf55f6a07a1e9d4da9dba2abd1cf13`.
Baseline V1/V2 trước gói này tại `4d4ab228670fd5f9d9f0939013f9f76e0811011b`.

## Goal

Mở rộng firmware bench ESP32-S3 hiện có cho INMP441 và ICS-40730 qua PCM1808 ứng viên. Chọn backend khi build. Bàn giao transport raw có metadata, WAV PCM16, kiểm tra host và regression V1 theo §8. [Master V2](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- D28/D31/D32/D35/D36, contract đầu ra, pin map và các handoff Wave 3. Tái sử dụng ADC VBAT, máy trạng thái pin và parser `PWR1` của repo. [Quyết định](../../decisions/DECISIONS.md) · [Contract](../../docs/02_output_contract.md) · [Bench-fw](wave3_bench-fw.md) · [Fw-power](wave3_fw-power.md) · [Fw-thresh](wave3_fw-thresh.md)
- INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12, PCM1808 SLES177B tr. 4, 7, 9, 14–19, ICS-40730 DS-000139 Rev. 1.1 tr. 1, ESP32-S3-WROOM-1 v1.8 Bảng 3-1 tr. 11–12 và ESP32-S3 v2.2 Bảng 2-8/5-6 tr. 24/66. Manifest có PDF gốc, URL và SHA256. Đã kiểm chữ ký `%PDF` từng tệp. [PCM1808 SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [ICS-40730 DS-000139](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730)

## Commands executed / tool versions

Chạy tại gốc worktree. Build dùng ESP-IDF v6.1.1 (commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`), Xtensa GCC 15.2.0, MinGW GCC 6.3.0, Python 3.10.11 và esptool 5.7.0. Script gọi `idf.py set-target esp32s3`, `idf.py build` và `esptool image-info` với mỗi cặp build/`sdkconfig` riêng. Host C dùng header `sdkconfig.h` đã sinh để kiểm ngưỡng và tạo fixture. Python V2 gọi cả `bench.py capture` và `bench.py inspect` cho hai backend.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_D_GATE_fw'
New-Item -ItemType Directory $run | Out-Null
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench.py
```

## Artifacts and evidence paths

- API `init/start/read/stop/deinit`, hai profile Kconfig và schema `I2S2`. README mô tả GPIO ứng viên, byte offset, CRC, counter và tỷ lệ PCM. [Firmware](../../firmware/README.md) · [Parser](../../experiments/tools/bench_wire.py) · [Test V2](../../experiments/tools/check_capture_v2.py)
- Lượt 1 lưu `commands.txt`, cấu hình sinh, log, fixture C, 2 bộ ảnh firmware, raw/wire/WAV tổng hợp và trang datasheet đã render. Lượt 2 lưu các đầu ra tương ứng để đối chiếu. Các manifest con của `bench.py` dẫn đến raw, WAV, JSON và metrics mỗi backend. [Manifest lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171008Z_D_GATE_fw_replay1/manifest.json>) · [Manifest lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171052Z_D_GATE_fw_replay2/manifest.json>) · [Đối chiếu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171052Z_D_GATE_fw_replay2/replay-comparison.json>)
- Run chuẩn bị bị FAIL ở linker vì đổi danh sách source CMake sau `set-target` khi Ninja đang build. Hai lượt sau có thư mục CMake mới. [Manifest run chuẩn bị](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170632Z_D_GATE_fw/manifest.json>)
- Hai lượt khớp SHA256 của `sdkconfig`, `sdkconfig.h`, test pin, fixture C, wire và WAV theo từng backend. 25 metric V1 trùng sau khi bỏ cột đường dẫn. Mỗi ảnh app là 223.280 byte. Chênh 66 byte ở INMP441 và 68 byte ở PCM1808, giới hạn trong thời gian build, SHA256 ELF, checksum và digest ảnh. Chuỗi app version nhúng của INMP441 là `4d4ab22-dirty` vì cấu hình CMake trước khi commit. Dùng `source_commit` và SHA256 ảnh trong manifest để truy vết. [Đối chiếu hai lượt](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171052Z_D_GATE_fw_replay2/replay-comparison.json>)

## Results

| Hạng mục | Tiêu chí và kết quả | Mức bằng chứng |
|---|---|---|
| Build ESP32-S3 | PASS với preset INMP441 và PCM1808, kiểm ảnh qua esptool | FIRMWARE_BUILD |
| Host V2 | PASS cho cả hai profile. Giá trị signed min/max/0/−1, little-endian, 24 bit có byte đệm, xen kẽ trái/phải, scale và saturation PCM16 | SYNTHETIC_TEST |
| Stream V2 | PASS hai ca 30 s × 16 kHz = 480.000 mẫu, 1.875 frame, tone 1 kHz qua `capture` → `inspect`, 0 gap. Các ca lỗi báo đúng CRC, count sai, sequence wrap/gap, short frame cuối, counter lùi và thay metadata. Hai gap phía host trong ca lỗi, bộ đếm nguồn ghi một block bỏ. | SYNTHETIC_TEST |
| V1 | PASS 54/54 bước test ngưỡng mỗi cấu hình. `check_bench.py` PASS với `I2S1/PWR1`. | SYNTHETIC_TEST |
| UART danh định | 64.000 byte/s raw, 67.750 byte/s có header. Cần 677.500 baud theo 8N1 trước gói trạng thái 20 byte. 115200 baud chỉ có 11.520 byte/s. 921600 baud cho 92.160 byte/s, dư 24.410 byte/s trước gói trạng thái. Ring TX cấu hình 4.096 byte, 8 descriptor DMA × 256 frame stereo tương ứng 128 ms dữ liệu danh định. | DESIGN_ASSUMPTION, kiểm tỷ lệ |
| UART thực tế, USB CDC | PENDING_HARDWARE. Host chưa có cổng serial fixture khi kiểm. USB full-speed S3 có tốc độ bus 12 Mbit/s. Stream 542 kbit/s payload (chưa kể overhead USB) phù hợp về ngân sách đường truyền danh định. Firmware dùng UART1. Chưa có capture qua CDC, chưa đo đủ 30 s trên fixture. [USB-OTG Espressif](https://docs.espressif.com/projects/esp-iot-solution/en/release-v2.0/usb/usb_overview/usb_otg.html) | DESIGN_ASSUMPTION |

## Scope of evidence

Gate D đạt phần build, host test, regression và công cụ bench. Fixture host dùng header và slot selector C theo `sdkconfig`, dữ liệu PCM và lỗi transport do script tạo. Các giá trị clock là danh định từ cấu hình, UART/CDC chỉ có ngân sách tính toán và replay qua host. Đo rail, reset, clock I²S, packing DMA và throughput liên tục giữ `PENDING_HARDWARE`.

## Limitations / assumptions

- PCM1808 provisional. ESP32-S3 cấp SCKI/LRCK/BCK đồng bộ, ADC gắn MD1=MD0=FMT thấp, VCC 5 V và VDD 3,3 V danh định theo SLES177B. GPIO8 (pad 12) nối SCKI (chân 6), GPIO5 nối LRCK (chân 7), GPIO4 nối BCK (chân 8), DOUT (chân 9) về GPIO6. GPIO8 và VINL mặc định là ứng viên. Delay ADC giả định hai rail và clock ổn định. Gain AFE để trống trong metadata mặc định, ADC calibration ID bằng 0 cho đến khi có hồ sơ hiệu chuẩn.
- Header ghi bộ đếm đến frame nhận hợp lệ gần nhất. Khi nguồn hoặc bus ngừng trước frame kế tiếp, số lỗi nguồn cuối phiên có thể chưa đến host. Host vẫn ghi thiếu mẫu cuối cửa sổ và sự kiện `PWR1` nhận được. Overflow là số sự kiện hàng đợi DMA. Khi phân tích mất mẫu, so sequence gap với bộ đếm nguồn vì có thể cùng bao gồm một lần bỏ block.
- Kết luận 24 bit nằm tại bit [31:8] dựa trên cấu hình và fixture. Bench yêu cầu proof LA/hash từ chính cửa sổ raw để xác minh packing. Mono 480.000 mẫu là kích thước cửa sổ được yêu cầu, thời lượng thật cần WS đo thực tế.

## Impact on V1 and shared interface

INMP441 vẫn dùng GPIO4/5/6, Philips 16 kHz, 64 BCLK/WS, slot trái, không xuất MCLK và warm-up 512 ms. Raw DMA vẫn giữ đủ 32 bit. Parser đọc I2S1 đã lưu, cả hai firmware V2 phát I2S2, PWR1 giữ định dạng Wave 3. D31/D32/D35/D36 dùng mặc định cũ, UART1 dữ liệu và UART0 log. D35 áp dụng EN RC 10 kΩ/1 µF và brownout nội. Supervisor rời thuộc lịch sử thiết kế. Báo nguyên nhân reset trên UART0 và chỉ mở phiên mới khi SDK báo bật nguồn hoặc reset ngoài. STOP khi đang thu chốt trong phiên đang chạy.

## Open decisions / next step

- **Đề xuất D-V2-04** cho coordinator. Chấp nhận `I2S2` phiên bản 2 làm wire bench chung và giữ khả năng đọc `I2S1/PWR1`. Cho phép thử PCM1808 slave I²S 16 kHz/256 Fs, MCLK GPIO8 và VINL trong cấu hình provisional. Gate C1 đang chờ kết quả từ `w1-afe`. Chốt cấu hình sau review pin/rail và trace ADC thực.
- Khi có fixture, cấp nguồn và dùng UART0 xem reset reason. Chạy T01 quanh 4.000/4.100/4.150 mV và thử brownout để xác nhận lockout. Với T02/T03, đối chiếu BCLK, WS, SD và SCKI ở nhánh analog bằng LA. Kiểm độ rộng xung MCLK, đồng bộ trong 280 ms, và lấy mẫu dương/âm ở mỗi kênh ADC dùng thực tế. Chạy `bench.py capture --port COMx` với setup bench 30 s, rồi `inspect --packing-shift 8 --packing-proof <proof.json>` với cùng cửa sổ raw nếu LA xác nhận shift 8. Yêu cầu đủ 480.000 mẫu, 0 CRC/gap/counter và 1 kHz trong một bin FFT. Lặp lại để kiểm đường USB–TTL đã chọn. [Quy trình bench](../../experiments/README.md)

## Tự kiểm

| Spec và cách có thể sai | Kiểm tra |
|---|---|
| §3, §8.1 · Nhầm slot, SCK hoặc delay một bit | Kiểm hai slot 32 bit, Fs16 kHz, trễ Philips theo macro ESP-IDF. INMP441 Rev. 1.1 tr. 10–12 (Fig. 7–10) yêu cầu 64 BCLK/frame và 2^18 BCLK sau cấp nguồn, khoảng 256 ms ở 1,024 MHz so với 512 ms đã bỏ. Đối chiếu riêng Bảng 2/3 và Fig. 24 của PCM1808 tr. 16–17. |
| §8.1 · Nhầm role, tần số hoặc warm-up PCM1808 | Bảng 1 tr. 14 xác nhận 4,096 MHz ở 16 kHz/256 Fs. Tr. 7, 9 và 15–18 cho điều kiện clock, đồng bộ và chuỗi reset/fade-in. Tính 1024/4.096.000 + (8960+8192+48)/16.000 = 1,07525 s, chọn 1,12 s. Kiểm strap theo Bảng 2–3, rail theo §6.3/Fig. 26. WROOM Bảng 3-1 tr. 11–12 xác nhận pad GPIO8 và các chân Octal PSRAM. |
| §8.1–8.2 · Sign extension, endian, lấy nhầm kênh và wrap PCM16 | Sóng biên tổng hợp đi qua selector C và giải mã Python. Dùng byte đệm khác 0, mẫu dương/âm khác nhau mỗi slot, và giá trị vượt miền để thử bão hòa. Đối chiếu byte WAV little-endian và raw đã giữ nguyên. |
| §8.1–8.2 · Gộp dữ liệu sau reset, dữ liệu hỏng hoặc đếm thiếu lần drop | Thử magic cắt qua lần đọc 4.096 byte, CRC/payload hỏng, sample count 257, mất frame cuối, counter lùi, metadata thay đổi và wrap sequence. So cả số mẫu đã ghi và khoảng trống sequence. Đối chiếu PWR1 qua regression V1. |
| D31/D32/D35/D36 · Cài nhầm VBAT hoặc level brownout | Đối chiếu `sdkconfig.h` và state test với 160/51 kΩ, 30 ms, STOP <4.000, WARN ≤4.100, hồi ≥4.150 mV. ESP32-S3 Bảng 2-8/5-6 xác nhận GPIO1/ADC1_CH0 và ATTEN2, mức 4,0 V tương ứng khoảng 967 mV danh định ở ADC. Kconfig power của ESP-IDF ESP32-S3 ánh xạ level 3 tới 2,98 V danh định. |
| §15–16 · Mẫu thử synthetic bị nhận nhầm là bench hoặc kết quả khó lặp | Hai lượt tạo riêng build và cấu hình, đối chiếu số mẫu, hash fixture/wire/WAV và metrics V1. Đã render bằng PyMuPDF và mở từng PNG của các trang datasheet liệt kê. Không có đầu ra đồ thị, schematic hay CAD mới trong gói. |
