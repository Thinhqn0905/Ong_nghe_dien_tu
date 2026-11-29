# Bàn giao V2-W4-FW-REVIEW

## Task ID / Branch / Commit

`w4-fw-review` · profile codex-B · branch `v2w/w4-fw-review`. Baseline `467696a3eb59c21bfb4053209f0894ac0d3878cd` (merge R27). Commit bàn giao: `git log -1 --format=%H -- reports/handoff/v2_w4-fw-review.md`.

## Goal

Review độc lập firmware bypass VBAT FT-2R theo D-V2-17, hợp đồng I2S1–I2S4 và ảnh hưởng của R27 0 Ω trên MCLK theo D-V2-20. Sửa lỗi xác nhận được trong firmware/parser và để lại test hồi quy.

## Inputs and source revisions

- [Master V2 §1–3, §8, §15–16](../../docs/design/MASTER_PROMPT_V2.md), [D26/D31/D32/D35/D36 và D-V2-09/11/17/20](../../decisions/DECISIONS.md), [ICD J_CART](../../hardware/handoff/08_pin_map_icd.md), [handoff bypass](v2_w4-fw-bench-bypass.md), [handoff R27](v2_w4-series-r.md).
- PDF local repo chính: `ESP32-S3-WROOM-1.pdf` v1.8 Bảng 3-1 tr. 11; `PCM1808_SLES177B.pdf` tr. 14, 16–17; `INMP441.pdf` tr. 11–12. Cả ba có magic `%PDF`; SHA256 và trang được đối chiếu trong [review](../review/v2_fw_review_by_B.md).

## Commands executed / tool versions

PowerShell 5.1, Python 3.10.11, ESP-IDF v6.1.1, Xtensa GCC 15.2.0 và GCC host MinGW 6.3.0. Chạy từ worktree với `PYTHONIOENCODING=utf-8`; runner Gate D kích hoạt ESP-IDF với `IDF_TOOLS_PATH=E:\Espressif\tools`, `PIP_CONFIG_FILE=nul`.

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run <run>
py -3.10 experiments/tools/check_capture_v2.py <run>
py -3.10 experiments/tools/check_capture_v2.py <run_moi> --repo-root E:\PROJECTS\ong_nghe_dien_tu
py -3.10 experiments/tools/check_bench_v2.py --case ft2r --ft2r
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File scripts/regress.ps1
git diff --check
```

## Artifacts and evidence paths

- [Review chi tiết và checklist](../review/v2_fw_review_by_B.md) · [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild) · [parser](../../experiments/tools/bench_wire.py) · [test header](../../experiments/tools/check_capture_v2.py).
- Gate D: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221927Z_W4_FW_REVIEW_gate_d/`.
- [Manifest Gate D](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221927Z_W4_FW_REVIEW_gate_d/manifest.json>) · [replay JSON](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221927Z_W4_FW_REVIEW_gate_d/capture-v2-results.json>).
- [Replay lượt hai và so sánh](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223716Z_W4_FW_REVIEW_replay_b/manifest.json>) · [host ADC/AFE FT-2R](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223747Z_W3_SYNTH_ft2r/manifest.json>).
- Hồi quy V2: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222151Z_REGRESS_V2/`.
- [Manifest hồi quy V2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222151Z_REGRESS_V2/manifest.json>): 11 bước.

## Results

Kconfig giữ bypass mặc định tắt, chỉ cho bật ở backend PCM1808; preset INMP441/PCM1808 chuẩn khai báo tắt. Parser nay báo lỗi khi EOF cắt header/payload; test kiểm I2S1–I2S4, PWR1, version/size lạ và giữ khả năng đọc frame sau lỗi. R27 không đổi GPIO8 hoặc thứ tự J_CART.

Gate D **PASS 3/3**. Ảnh app lần lượt 223.312/223.344/223.456 byte; macro bypass chỉ có trong FT-2R, ảnh bench có chuỗi cảnh báo. Battery state đạt 54/54 mỗi preset chuẩn, thêm 14/14 bypass ở FT-2R. Replay 480.000 mẫu mỗi preset, đúng I2S2/3/4 và 67.750/68.000/68.500 byte/s wire danh định. Hồi quy V2 **PASS 11/11, exit 0**.

Replay lần hai từ fixture cùng SHA256 cho metadata/số mẫu/byte wire/bộ đếm giống lần đầu, loại trừ path và thời gian host. Bộ host ADC/AFE FT-2R PASS ở mức `SYNTHETIC_TEST`.

## Scope of evidence

`FIRMWARE_BUILD` cho build ESP32-S3; `SYNTHETIC_TEST` cho state machine, parser, wire và WAV. Đo nguồn TP2, cảnh báo UART0 trực tiếp, thông lượng serial và dạng sóng MCLK qua R27: `PENDING_HARDWARE`.

## Limitations / assumptions

Build dùng `SDKCONFIG` và build dir riêng cho mỗi preset. Khi thao tác bằng tay phải giữ cách ly cấu hình và nạp đúng ảnh trước khi chuyển từ FT-2R sang pin. R27 0 Ω chỉ là đường mặc định cho mẫu đầu; 22–33 Ω là `DESIGN_ASSUMPTION` chờ đo cạnh tại đầu nhận. Không có kết quả bench/phantom thực.

## Impact on V1 and shared interface

Preset INMP441 vẫn I2S2, PCM1808 chuẩn I2S3, FT-2R I2S4. Parser giữ I2S1 cũ. D31/D26, cầu chia 160/51 kΩ, chờ 30 ms và brownout 2,98 V tiếp tục áp dụng khi bypass tắt. R27 không đổi net đầu nối hoặc GPIO firmware.

## Open decisions / next step

**Đề xuất D-V2-21** cho coordinator: chấp nhận ràng buộc Kconfig chỉ PCM1808, hai preset chuẩn tắt rõ bypass và lỗi EOF được báo trong parser như điều kiện review D-V2-17. Vẫn yêu cầu owner đo rail, UART0, VBAT ADC và clock trên FT-2R; R27 0 Ω cần xác nhận bằng scope/LA trước khi thử trị số khác. `PENDING_HARDWARE`.

## Tự kiểm

| Rủi ro | Cách kiểm |
|---|---|
| Bypass lọt preset chuẩn | So Kconfig, preset và macro sinh của cả ba build; host test 54/54 vector lockout mỗi preset. |
| Header sai endian/offset, file cũ vỡ | So fixture C với `struct.pack('<...')`, static assert và replay I2S1–I2S4; kiểm CRC/metadata/WAV. |
| Header cắt ngắn hay version lạ không bị từ chối | Test tại 1/4/header−1/header/payload−1 byte, version/size lạ và đồng bộ lại ở frame kế. |
| R27 đổi pin map | Đối chiếu netlist main, ICD J_CART.7 và macro MCLK GPIO8 từ build; dạng sóng thực `PENDING_HARDWARE`. |
| Khả năng tái lập và đầu ra trực quan | Entry point chạy trong run mới, so log/manifest; xem trang PDF/đồ thị/schematic/CAD phát sinh và ghi giới hạn trong review. |

Đã xem 8/8 trang V1, 4/4 trang analog, footprint PNG/SVG và 4/4 hình CAD do hồi quy tạo. PDF có đúng 8 và 4 trang; không thấy lỗi cắt nội dung. Kết luận xem hình ở mức kiểm trình bày.
