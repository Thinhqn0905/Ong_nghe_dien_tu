# Firmware bench và giao diện capture

**Phiên bản** V2 draft 1 · **Owner** Codex-D / coordinator · **Đầu vào** BUILD_PASS V1, báo cáo w1-fw và revision 31f1265 · **Điểm mở** `PENDING_FW` tích hợp, Gate C1 và trace · **Ngày** 2026-11-29

**V1 trong worktree hiện tại.** ESP-IDF v6.1.1, ESP32-S3, build INMP441 BUILD_PASS kế thừa. Từ `firmware/capture_i2s` chạy `idf.py set-target esp32s3` rồi `idf.py build` sau khi export SDK theo [README firmware](../../firmware/README.md). D28 GPIO4/5/6, Philips, 16 kHz, hai slot 32 bit, lấy trái, BCLK 1,024 MHz, không xuất MCLK. D35/D36 đi với D31/D32. [BUILD_PASS và cấu hình](../../reports/handoff/wave3_fw-power.md) · [Test ngưỡng](../../reports/handoff/wave3_fw-thresh.md)

**V2 worker độc lập.** Báo cáo `E:/PROJECTS/ong_nghe_wt/w1-fw/reports/handoff/v2_w1-fw.md` tại `6a3ee7bd36eb6ceb72de8c9d8d090bfa440288df`, nguồn build `31f1265cefdf55f6a07a1e9d4da9dba2abd1cf13`. Hai lượt manifest `20261128T171008Z_D_GATE_fw_replay1` và `20261128T171052Z_D_GATE_fw_replay2` dưới runs của repo chính. Bằng chứng FIRMWARE_BUILD hai preset và SYNTHETIC_TEST 480.000 mẫu/preset, 0 gap ở ca sạch, 54/54 bước VBAT/preset và regression I2S1/PWR1. Chờ merge và đối chiếu với mạch trước khi chạy analog thật.

| Preset tại revision D | Bus và cấu hình |
|---|---|
| INMP441 | GPIO4/5/6, BCLK 1,024 MHz, WS 16 kHz, 2×32 bit, Philips slot trái, bỏ 512 ms. |
| PCM1808 ứng viên | ESP32-S3 master, ADC slave Philips I²S với MD1/MD0/FMT mức thấp, GPIO8 MCLK 4,096 MHz (256 Fs), BCLK/WS/DIN dùng GPIO4/5/6, VINL mặc định, chờ 1,12 s. Cần xác nhận C1, clock, rail và pin trên mẫu. |

Tái lập V2 tại tree của revision D với ESP-IDF v6.1.1. Tạo `$run` mới dưới runs của repo chính, chạy `powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run`, `py -3.10 experiments/tools/check_capture_v2.py $run`, `py -3.10 experiments/tools/check_bench.py`. Lượt này w5 dùng bằng chứng manifest w1-fw, không build firmware V2.

UART1 TX GPIO17 921600 baud 8N1 và UART0 console riêng. V2 đề xuất I2S2, đọc I2S1/PWR1 cũ; raw giữ 32 bit với 24 bit hữu ích dự kiến [31:8]. Xác minh bằng LA và proof đúng raw trước unpack, ghi channel, scale, clipping, gap, gain, hiệu chuẩn và reset. Đưa PCM mono 16 kHz vào DSP, xuất WAV PCM16. BLE/APP dùng hợp đồng phase cuối của [đề bài §9.2](../../ong_nghe_dien_tu.md). [Pipeline hiện tại](../../experiments/README.md)
