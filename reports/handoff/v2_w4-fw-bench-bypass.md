# Bàn giao V2-W4-FW-BENCH-BYPASS

## Task ID / Branch / Commit

`w4-fw-bench-bypass` · profile default · `v2w/w4-fw-bench-bypass`. Baseline `f209feed603b9bee5fb4d0d57621064424fbff26`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-fw-bench-bypass.md`.

## Goal

Cho phép thu PCM1808 khi fixture FT-2R cấp thẳng 3,30 V vào TP2 và GPIO1 đọc gần 0 V ở ngõ sense trước LDO. Preset FT-2R yêu cầu nguồn lab giới hạn dòng và cách ly pin/VOUT U2. Preset INMP441 và PCM1808 chuẩn dùng lockout VBAT.

## Inputs and source revisions

- Master V2 §1–3, §8.1–8.2 và §15–16. D26/D31 quy định lockout và không tự thu lại, D28/D32/D36 quy định GPIO1 ADC1_CH0, 160 kΩ/51 kΩ và chờ 30 ms. D35 áp dụng reset RC và brownout ESP32-S3 2,98 V. D-V2-08/09/11 quy định PCM1808, MCLK và settling. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md)
- FT-2R r1 dùng TP2/J6 và đã ghi blocker mất sense; đối chiếu AP2112 DS39724 tr. 2, ESP32-S3-WROOM-1 v1.8 Bảng 4-6/6-2, INMP441 DS-INMP441-00 Rev. 1.1 tr. 11–12 và PCM1808 SLES177B tr. 4, 14–17. Nguồn PDF local tại `references/datasheets/` của repo chính. [Handoff fixture](v2_w5-fixture.md) · [Handoff firmware](v2_w1-fw.md)

## Commands executed / tool versions

Chạy từ gốc worktree, với `$env:PYTHONIOENCODING = 'utf-8'` và `$run` là thư mục mới theo quy cách. PowerShell 5.1, ESP-IDF v6.1.1, Xtensa GCC 15.2.0, Python 3.10.11 và host GCC MinGW 6.3.0. Lệnh chi tiết do các runner ghi trong từng run.

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench_v2.py --case ft2r --ft2r
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File scripts/regress.ps1
```

## Artifacts and evidence paths

- [Preset FT-2R](../../firmware/capture_i2s/sdkconfig.defaults.bench_ft2r) · [Firmware và hợp đồng UART1](../../firmware/README.md) · [Lệnh build riêng trên fixture](../../hardware/breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r).
- [Parser wire](../../experiments/tools/bench_wire.py) · [Kiểm header từ ba bản build](../../experiments/tools/check_capture_v2.py) · [Kiểm ADC/AFE từ I2S4](../../experiments/tools/check_bench_v2.py).
- [Gate D và replay ba preset](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192848Z_V2_W4_FW_BYPASS_gate_d_a/manifest.json>) · [Build theo lệnh fixture và replay lại](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193613Z_FW_FT2R_build/manifest.json>).
- [ADC/AFE I2S4 lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193147Z_W3_SYNTH_ft2r/manifest.json>) · [ADC/AFE I2S4 lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193343Z_W3_SYNTH_ft2r/manifest.json>).
- [Hồi quy V2 lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192751Z_REGRESS_V2/manifest.json>) · [Hồi quy V2 lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193327Z_REGRESS_V2/manifest.json>) · [Đối chiếu hai lượt](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193613Z_FW_FT2R_build/comparison.json>).
- [Đối chiếu chuẩn với baseline Git](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193404Z_V2_W4_FW_BYPASS_visual/baseline-host-normalized/comparison.json>) · [Bản render và tự kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194531Z_V2_W4_FW_BYPASS_final_visual/>).

## Results

- `CAPTURE_VBAT_BENCH_BYPASS` mặc định `n`. Khi bật, UART0 cảnh báo lúc khởi động, state VBAT chuyển sang BYPASS và luồng ADC vẫn đọc theo chu kỳ. ADC báo lỗi dùng sentinel. Brownout vẫn bật.
- Header I2S4 dài 72 byte. Offset 60/64 lần lượt ghi `vbat_bypass=1` và `vbat_mv`. CRC ở offset 68 bảo vệ cả hai trường. UART1 dùng 68.500 byte/s danh định, còn 23.660 byte/s ở 921600 baud 8N1 trước gói nguồn.
- Gate D build **PASS 3/3**. Ảnh app INMP441 223.312 byte, PCM1808 chuẩn 223.344 byte và FT-2R 223.456 byte. Chuỗi cảnh báo UART0 hiện diện trong ảnh FT-2R. Kiểm host đạt **54/54** bước VBAT chuẩn ở mỗi preset và thêm **14/14** bước bypass ở FT-2R. Hai fixture chuẩn khớp baseline Git từng byte. Dữ liệu CSV chuẩn khớp sau khi bỏ BOM do PowerShell thêm.
- Replay đạt 480.000 mẫu cho mỗi preset trong cửa sổ 30 s. Hai lượt khớp cấu hình sinh, fixture C, dữ liệu CSV VBAT, wire và WAV tổng hợp. Hai lượt ADC/AFE I2S4 **PASS** với cùng kết quả định lượng. Hai lượt hồi quy V2 đều **PASS 11/11**, exit 0.

## Scope of evidence

`FIRMWARE_BUILD` áp dụng cho ảnh ESP32-S3 và cấu hình đã sinh. `SYNTHETIC_TEST` áp dụng cho state machine VBAT, replay raw, parser và ADC/AFE host. Nghiệm thu thu FT-2R trên mẫu và phantom còn `PENDING_HARDWARE`.

## Limitations / assumptions

`vbat_mv` là sense trước LDO, gồm số đo mỗi chu kỳ 100 ms danh định hoặc `null` nếu đọc lỗi. JSON giữ số đo của frame hợp lệ cuối. `.wire` giữ các lần đổi số đo. `power_events` giữ giá trị boot nếu host nhận PWR1. Điện áp TP2, VCC/VDD, backfeed, timing EN, brownout thực tế và thông lượng USB–UART cần đo theo checklist FT-2R.

Ảnh app được build trước commit bàn giao nên mang `f209fee-dirty`. Manifest lưu SHA256 nguồn, cấu hình và ảnh để truy vết.

## Impact on V1 and shared interface

INMP441 chuẩn phát I2S2 và PCM1808 chuẩn phát I2S3. Parser đọc I2S1–I2S4. Payload DMA mono 256 từ, 16 kHz, pin map UART/I²S và cách đổi PCM giữ hợp đồng hiện hành. Cầu chia, 30 ms, ngưỡng stop/warn 4.000/4.100 mV và brownout 2,98 V dùng cùng cấu hình chung. [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)

## Open decisions / next step

**Đề xuất D-V2-17, coordinator xác nhận ID.** Cho phép opt-in preset `bench_ft2r` để thu khi cấp TP2 từ nguồn lab giới hạn dòng với pin/VOUT U2 cách ly. Lưu cảnh báo UART0, ảnh cấu hình rail, raw wire và JSON `vbat_bypass=1` vào hồ sơ mỗi ca. Nạp preset chuẩn trước khi dùng pin. Owner thực hiện checklist cách ly, hai rail, clock và capture A-B01–03 trên fixture thật. Mốc chạy pin analog theo D-V2-10 còn mở.

## Tự kiểm

| Yêu cầu hoặc cách kết quả có thể sai | Đối chiếu |
|---|---|
| Bypass lọt vào preset chuẩn hoặc thay ngưỡng pin | Kiểm macro build riêng và vector D26/D31 ở biên 3.999/4.000/4.100 mV, hồi phục và lỗi ADC. D32/D36 đối chiếu GPIO1, 160/51 kΩ và 30 ms. |
| Nguồn lab cấp TP2 có thể bị nhầm với sense trước LDO | Đối chiếu AP2112 DS39724 tr. 2 (VOUT chân 5), WROOM v1.8 tr. 16 Bảng 4-6 và tr. 27 Bảng 6-2 (EN, VDD), PCM1808 SLES177B tr. 4 §6.3 (VDD/VCC). Phép đo rail/EN trên mẫu còn `PENDING_HARDWARE`. |
| VBAT bằng 0 hoặc ADC lỗi làm firmware vào STOP nhầm | Vector bypass boot 0/lỗi và chuỗi tụt áp/lỗi/hồi phục. Replay PWR1 BYPASS mang sentinel và xác nhận parser dừng khi thấy boot lại trong cửa sổ. |
| Header cờ sai, byte VBAT hỏng hoặc giá trị ADC đổi làm mất đồng bộ | So offset header byte với fixture C, cài lỗi CRC/flag, replay các số đo 0/125/`null` và kiểm payload. |
| Đổi wire làm hỏng capture chuẩn hoặc sai clock/PCM | So payload biên signed, WAV 480.000 mẫu, counter/gap, I2S1–I2S3 lịch sử. INMP441 Rev. 1.1 tr. 11–12 Hình 8–10, PCM1808 SLES177B tr. 14–17 Bảng 1–3 và Hình 24. |
| §15–16, đầu ra trực quan và khả năng tái lập | Đã xem từng trang của README, fixture và báo cáo này, cùng 8 trang V1, 4 trang A1, footprint và 4 hình CAD. Các bản PNG hồi quy khớp SHA256 giữa hai lượt. Đã xem lại SVG footprint của lượt 2. |
