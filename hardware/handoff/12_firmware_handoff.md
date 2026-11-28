# Firmware bench và giao diện capture

**Phiên bản** V2 draft 2 · **Owner** Codex-D / coordinator · **Đầu vào** Gate D, w3-fix-bench, D-V2-09/10 · **Điểm mở** flash, rail, proof LA và nguồn pin analog · **Ngày** 2026-11-29

**V1 trong worktree hiện tại.** ESP-IDF v6.1.1, ESP32-S3, build INMP441 BUILD_PASS kế thừa. Từ `firmware/capture_i2s` chạy `idf.py set-target esp32s3` rồi `idf.py build` sau khi export SDK theo [README firmware](../../firmware/README.md). D28 GPIO4/5/6, Philips, 16 kHz, hai slot 32 bit, lấy trái, BCLK 1,024 MHz, không xuất MCLK. D35/D36 đi với D31/D32. [BUILD_PASS và cấu hình](../../reports/handoff/wave3_fw-power.md) · [Test ngưỡng](../../reports/handoff/wave3_fw-thresh.md)

**V2 đã merge.** Gate D tại `31f1265` có FIRMWARE_BUILD hai preset và SYNTHETIC_TEST 480.000 mẫu/preset, 0 gap ở ca sạch, 54/54 bước VBAT/preset và regression I2S1/PWR1. Manifest `20261128T171008Z_D_GATE_fw_replay1` và `20261128T171052Z_D_GATE_fw_replay2`. Wave 3 sửa S01–S04 và replay hai backend, kiểm PCM24, peak/RMS, proof cùng raw và điều kiện hiệu chuẩn. Những kết quả này thuộc revision nguồn từng run. [Gate D](../../reports/handoff/v2_w1-fw.md) · [Wave 3](../../reports/handoff/v2_w3-fix-bench.md)

| Preset · FIRMWARE_BUILD | Bus và cấu hình |
|---|---|
| INMP441 | GPIO4/5/6, BCLK 1,024 MHz, WS 16 kHz, 2×32 bit, Philips slot trái, bỏ 512 ms. |
| PCM1808 A1 | ESP32-S3 master, PCM1808 slave Philips I²S (FMT/MD0/MD1 = 0/0/0). GPIO8 MCLK 4,096 MHz (256 Fs), BCLK/WS/DIN GPIO4/5/6, VINL/slot 0 mặc định, discard mặc định 3,5 s = 56.064 mẫu (D-V2-11). Mốc A1 ≥3,5 s là DESIGN_ASSUMPTION để kiểm settling. Clock/rail/packing PENDING_HARDWARE. |

Build bằng ESP-IDF v6.1.1. Sau khi export SDK, chạy `powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run <thư_mục_run_mới>` từ root để build cả hai cấu hình với SDKCONFIG riêng. Dùng `py -3.10 experiments/tools/check_capture_v2.py <thư_mục_run>` để replay theo manifest. Với PCM1808, ghi slot, gain đã hiệu chuẩn và ID calibration vào config/metadata. Preset hiện hành giữ mặc định dừng dưới 4,0 V khi theo dõi pin; dùng lab cho A1, ngưỡng pin analog D-V2-10 chờ đo. [Cấu hình và lệnh capture](../../docs/v2/fw/capture_contract.md)

UART1 TX GPIO17, 921600 baud 8N1, UART0 console riêng (FIRMWARE_BUILD). I2S2 giữ từ DMA 32 bit, payload hữu ích dự kiến 24 bit tại [31:8]. Xác nhận Philips trễ một bit, slot và shift bằng hai mẫu trái dấu, trace/hash cùng capture. Giữ DMA cùng sidecar, xuất PCM24 để đo, dùng Fs đo cho tone/PSD. PCM16 sau DSP dùng để nghe và giao diện BLE/APP phase cuối. S02 dùng peak dBFS để đối chiếu độ nhạy INMP441; sine peak cao hơn rms 3,0103 dB (SYNTHETIC_TEST). [Hợp đồng capture và proof](../../docs/v2/fw/capture_contract.md) · [Pipeline](../../experiments/README.md)
