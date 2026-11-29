# Bàn giao V2-W5-PR-FIX

## Task ID / Branch / Commit

`w5-pr-fix` · profile codex-D · `v2w/w5-pr-fix`. Baseline `2a35771`. Tra SHA gói bằng `git log -1 --format=%H -- reports/handoff/v2_w5-pr-fix.md`.

## Goal

Đóng các phát hiện tài liệu và BOM PR01–PR07 trước khi bàn giao. Hướng dẫn lắp và thu FT-2R phải dùng cùng cấu hình nguồn, preset và hợp đồng dữ liệu. Trạng thái phát hành theo điều kiện tiếp nhận ở §16.

## Inputs and source revisions

- Master §1–3, §8, §13, §15–16 và review Codex-D trên `467696a`. D31/D32/D35/D36 và D-V2-12/15/17/18/20/22 theo sổ quyết định ở `2a35771`. MPN J1/J6 đã áp ở `2c08dc0`, tụ A1 ở `8525bf3`. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Review](../review/v2_prerelease_by_D.md) · [Quyết định](../../decisions/DECISIONS.md)
- KiCad main/A1, ICD 08 draft 6, BOM KiCad A1, mã header firmware và parser. Nguồn hãng đã lưu ở `references/datasheets/` của repo chính, hash và URL trong manifest fixture. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Header](../../firmware/capture_i2s/main/capture_format.h) · [Parser](../../experiments/tools/bench_wire.py)

## Commands executed / tool versions

PowerShell 5.1, Python 3.10.11, KiCad 10.0.8, ESP-IDF v6.1.1. Render Markdown bằng Python Markdown, Edge và PyMuPDF. Đối chiếu PDF hãng bằng `pdftotext -layout` ở các trang trong mục Tự kiểm.

```powershell
$env:PYTHONUTF8 = '1'
py -3.10 reports/handoff/check_v2_readme_links.py
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 experiments/tools/check_bench_v2.py --case prfixft2r --ft2r
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File scripts/regress.ps1
```

Lượt hồi quy chạy lại đặt `OPENBLAS_NUM_THREADS=1` và `OMP_NUM_THREADS=1` trong tiến trình gọi lệnh.

## Artifacts and evidence paths

- [Lắp FT-2R](../../hardware/breadboard/fixture_two_rail.md) · [Quy trình thu](../../hardware/breadboard/README.md#thu-analog) · [Hợp đồng capture](../../docs/design/fw/capture_contract.md) · [BOM 07](../../hardware/handoff/07_bom.csv) · [Power tree](../../docs/design/power/power_tree.md)
- [Checklist phát hành](../../hardware/handoff/15_release_checklist.md) · [Trang vào cho kỹ sư](../../hardware/HANDOFF.md) · [Trạng thái từng PR](../review/v2_prerelease_by_D.md)
- [Fixture lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222456Z_V2_W5_FIXTURE_netlist/manifest.json>) · [Fixture lượt cuối](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T224122Z_V2_W5_FIXTURE_netlist/manifest.json>)
- [Replay I2S4 lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222548Z_W3_SYNTH_prfixft2r/manifest.json>) · [Replay I2S4 lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223012Z_W3_SYNTH_prfixft2r/manifest.json>)
- [Kiểm link, BOM và render tài liệu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223754Z_V2_W5_PR_FIX_final_visual/manifest.json>) · [Render handoff cuối](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225609Z_V2_W5_PR_FIX_handoff/manifest.json>) · [SVG footprint](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225412Z_V2_W5_PR_FIX_svg/manifest.json>)
- [Hồi quy PASS lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222456Z_REGRESS_V2/manifest.json>) · [Hồi quy BLOCKED](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223004Z_REGRESS_V2/manifest.json>) · [Hồi quy PASS lượt chạy lại](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223617Z_REGRESS_V2/manifest.json>) · [Đối chiếu với baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225553Z_V2_W5_PR_FIX_repeat/manifest.json>)

## Results

- **PR01/02.** FT-2R dùng `bench_ft2r` khi cấp thẳng TP2 đã cách ly. Kiểm `wire_version=4` và `vbat_bypass=1` trên JSON và lưu raw/cảnh báo. DIN high-Z khi MAIN.R4 bỏ lắp, có kéo xuống 100 kΩ khi dùng lại main đã lắp.
- **PR03–05/07.** SW1 dùng cùng chuỗi với trường KiCad. BOM 07 ghi A1.TP1–14 và MAIN.TP8/9 với số lượng mua 0. Tài liệu ghi FT-2R r2, MPN J1/J6 đã áp, R27/R28, D-V2-17…22, net `VBAT` tại MAIN.TP1 và `3V3_MIC` tại MAIN.J7.1 ghép `3V3_CART` trên A1.
- **PR06 · BLOCKED ở gate tiếp nhận.** Checklist giữ `HANDOFF_DRAFT`. Kỹ sư cần xác nhận tiếp nhận trên SHA tích hợp cuối, coordinator ghi người, ngày và phạm vi.
- **Kiểm fixture và I2S4 PASS.** Netlist main/A1 lần lượt có 31/21 net, harness 8/8 circuit. Hai lượt replay ADC/AFE FT-2R có cùng kết quả định lượng và SHA256 `metrics.csv`.
- **Kiểm tài liệu/BOM PASS trong phạm vi gói.** Cả 78 vị trí ngoài tụ A1 khớp footprint và số lượng, gồm 16 pad PR04. Dòng SW1 khớp trường MPN của KiCad. Kiểm 299 link và anchor trên 12 tài liệu đã sửa bằng parser của link checker repo.
- **Hồi quy V2 PASS 11/11, exit 0 ở hai run.** Mọi bước khớp trạng thái với run tại `467696a`. Hai preset chuẩn đạt 54/54 bước VBAT mỗi preset. Hai CSV kiểm VBAT khớp SHA256, các macro capture và brownout khớp cấu hình từ run trước release. 17 ảnh KiCad/FreeCAD khớp SHA256 giữa hai run PASS.

## Scope of evidence

Kiểm tài liệu, KiCad và đối chiếu BOM ở mức `DESIGN_ASSUMPTION`. Replay I2S4 và kiểm payload ở mức `SYNTHETIC_TEST`. Build ESP32-S3 trong regression ở mức `FIRMWARE_BUILD`.

## Limitations / assumptions

Thu qua serial, rail/inrush/backfeed, EN/clock, R4 trên mẫu và phantom còn `PENDING_HARDWARE`. Gói A-B03 còn chờ ICS-40730 và carrier. Nguồn 5 V standalone và ngưỡng pin analog tiếp tục theo các mục mở. Link checker toàn repo exit 1 vì 14 link baseline vào `flow/` và `references/` chỉ có ở repo chính. Các tài liệu trong phạm vi gói đều PASS.

Một lượt lặp hồi quy ghi `BLOCKED_TOOLCHAIN` ở bước import DSP, tiến trình import exit −1 và log rỗng. Mười bước còn lại PASS. Lượt chạy lại đã PASS cả 11 bước. Các manifest giữ riêng kết quả từng lượt.

## Impact on V1 and shared interface

Gói chỉ sửa tài liệu và BOM bàn giao. Regression bao phủ capture digital, firmware, DSP và schematic. D31/D32/D35/D36 áp dụng cho nguồn chuẩn. FT-2R dùng bypass opt-in theo D-V2-17. [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)

## Open decisions / next step

**Đề xuất D-V2-23, coordinator xác nhận ID.** Ghi PR01–PR07 đã xử lý trong hồ sơ tham chiếu và giữ `HANDOFF_DRAFT` đến khi kỹ sư xác nhận SHA tích hợp cuối. Lưu xác nhận gắn với người, ngày, SHA và phạm vi. Các ca procurement, lab và phantom theo checklist.

## Tự kiểm

| Hạng mục hoặc cách kết quả có thể sai | Đối chiếu |
|---|---|
| PR01 · Nhầm nguồn sense hoặc nạp preset chuẩn vào fixture | D31/D32/D35/D36, D-V2-17 và AP2112 DS39724 tr. 2 chân 5. CH1 cấp sau LDO, CH2 qua J6/F1/Q2. WROOM v1.8 tr. 16 Bảng 4-6 và tr. 27 Bảng 6-2, PCM1808 SLES177B tr. 4 §6.3 và tr. 16–17 §7.3.4–5. |
| PR01 · Sai offset hoặc nhận nhầm I2S3 là I2S4 | Đối chiếu header C, parser và replay I2S4. CRC ở byte 68, payload ở byte 72, `vbat_bypass=1` và sentinel `0xFFFFFFFF` thành `null`. Biên UART tính từ 1.096 byte × 62,5 frame/s. |
| PR02 · Nhầm footprint R4 với phần đã lắp, hoặc dây sai hốc | Netlist có R4 trên `I2S_SD`. BOM nhóm digital và ICD yêu cầu bỏ lắp ở main analog-only. INMP441 Rev. 1.1 tr. 11, Hình 7 mô tả kéo xuống 100 kΩ. Cả hai lượt fixture cho 8/8 circuit, cùng SHA256 `connector.json`. |
| PR03/04 · Gom nhầm ref hoặc đặt mua pad | So SW1 với trường MPN trong main, bung nhóm pad và so footprint KiCad cùng số lượng mua 0. Mẫu SW1 và rating DC còn chờ xác minh. |
| PR05/07 · Nhầm Value với net hoặc đảo phía R27/R28 | ICD và hai netlist cho MAIN.TP1 trên `VBAT`, MAIN.J7.1 trên `3V3_MIC`, A1.J1.1 trên `3V3_CART`. D-V2-18 và JST eXH tr. 4–5 cho đầu nối. WROOM v1.8 tr. 11–12 Bảng 3-1 và SLES177B tr. 3–4, 16–17 cho chân nguồn phát MCLK/DOUT. |
| PR06 · Nâng trạng thái trước khi kỹ sư nhận | Đối chiếu §13/16, checklist mục 10 và trang vào. Giữ mục tiếp nhận ở `BLOCKED`, các phép đo ở mức chờ tương ứng. |
| §15–16 · Tài liệu khó đọc hoặc hình lệch revision | Xem từng trang render Markdown và các dòng BOM sửa. Xem 9 trang main V2, 8 trang hồi quy V1, 4 trang A1, footprint và 4 hình CAD. Đối chiếu ảnh schematic/CAD của hồi quy theo SHA256 với các run tham chiếu. |
