# Bàn giao cập nhật README V2

## Task ID / Branch / Commit

`w5-docs` · `v2w/w5-docs` · commit bàn giao là commit chứa tệp này. Baseline `d14d22b` từ `v2/dual-path`.

## Goal

Cập nhật README gốc và 16 README của các nhóm tài liệu, mô phỏng, firmware, bench và cơ khí. Giữ hướng dẫn V1, chỉ rõ đường chạy V2 và mức bằng chứng từng gate.

## Inputs and source revisions

- Master V2 §§1–3, 13, 15–16, yêu cầu gói `w5-docs`, D15–D36, D-V2-01…10, quy cách đầu ra và handoff V1. Đọc quy tắc phiên và bằng chứng ở repo chính. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách đầu ra](../../docs/02_output_contract.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Mốc tích hợp `2992aae` cho profile DSP mặc định, Gate D `31f1265`, sửa scaling `8e68164`, nguồn `70bf5d7`, CAD `6b13c25`, handoff analog `0b73f3c`. Lệnh và mức bằng chứng đối chiếu theo báo cáo các gói. [Handoff analog](v2_w5-handoff-fill.md) · [Gate D](v2_w1-fw.md) · [Scaling](v2_w3-fix-bench.md) · [CAD](v2_w2-cad-connector.md)
- PDF local kiểm chữ ký `%PDF` và SHA256. Đối chiếu revision INMP441 DS-INMP441-00 Rev. 1.1, ICS-40730 DS-000139 Rev. 1.1, PCN-000772, PCM1808 SLES177B, MCP6022 DS20001685F, WROOM v1.8 và catalog JST XH. URL và provenance theo kiểm kê nguồn. [Gate A](../../docs/design/sourcing/source_audit.md) · [AFE](../../docs/design/afe/sources.json) · [ICD](../../hardware/handoff/08_pin_map_icd.md)

## Commands executed / tool versions

PowerShell, Python 3.10.11, markdown-it-py 4.0.0 và PyMuPDF 1.28.2. Render Markdown/Mermaid 11.12.2 bằng Edge headless, raster hóa PDF để xem từng trang.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 reports/handoff/check_v2_readme_links.py
py -3.10 simulation/python/regress_all.py
py -3.10 simulation/python/regress_all.py --afe-json simulation/python/ana_dsp/afe_profile.json
py -3.10 -m pytest simulation/python/tests_dsp/test_fw_scaling.py -q
py -3.10 simulation/python/afe/run.py --label w5_docs --budget-only
py -3.10 simulation/python/afe/run.py --label w5_docs_replay --budget-only
py -3.10 simulation/python/ana_dsp/integrate_afe.py
py -3.10 experiments/tools/check_bench.py
py -3.10 experiments/tools/check_bench_v2.py --case scalingrelease1
py -3.10 experiments/tools/check_bench_v2.py --case scalingrelease2
git diff --cached --check
```

Lặp checker, ANA_DSP03 và bench V1. Kiểm `--help` của `bench_v2.py`, `power_v2/run.py` và `xcheck_afe/run.py`. Lệnh build và menu Kconfig đối chiếu với preset, script và code ở baseline.

## Artifacts and evidence paths

- README gốc có sơ đồ và trạng thái A/C1/D/E/B. [README gốc](../../README.md#v2-dual-path) · [Chỉ mục V2](../../docs/design/README.md)
- Hướng dẫn chạy bench, Kconfig/build, xem CAD và mô phỏng. [Bench](../../hardware/breadboard/README.md) · [Công cụ](../../experiments/README.md#bench-v2) · [Firmware](../../firmware/README.md) · [CAD](../../mechanical/README.md) · [LTspice](../../simulation/ltspice/analog/README.md)
- [Checker](check_v2_readme_links.py) kiểm liên kết trong README từ Git index, gồm liên kết tham chiếu, ảnh và đề mục Markdown.
- Run tại repo chính (local). Mỗi thư mục chứa manifest, kết quả hoặc bản render.

| Hạng mục | Run đầu | Run lặp |
|---|---|---|
| Kiểm tài liệu | `20261128T181024Z_W5_DOCS_review` | `20261128T181337Z_W5_DOCS_replay` |
| DSP smoke | `20261128T181001Z_DSP_REGRESSION_smoke` | `20261128T181009Z_DSP_REGRESSION_smoke` |
| AFE budget | `20261128T181003Z_ANA_SIM_w5_docs` | `20261128T181120Z_ANA_SIM_w5_docs_replay` |
| ANA_DSP03 | `20261128T181006Z_ANA_DSP03_afe` | `20261128T181128Z_ANA_DSP03_afe` |
| Bench V1 | `20261128T181001Z_TOOL_CHECK_bench_fw` | `20261128T181120Z_TOOL_CHECK_bench_fw` |
| Bench V2 | `20261128T181015Z_W3_SYNTH_scalingrelease1` | `20261128T181156Z_W3_SYNTH_scalingrelease2` |

## Results

| Hạng mục | Kết quả |
|---|---|
| 17 README trong phạm vi | PASS kiểm trình bày, đường dẫn và phạm vi. |
| Kiểm link toàn repo | FAIL nghiêm ngặt do 14 đích local đã có từ baseline, gồm 5 ở `flow/README.md` và 9 ở `references/README.md`. 36 README, 372 liên kết tương đối, 0 lỗi trong 17 README của gói. |
| DSP và scaling | PASS hai lượt 6/6 mục, 24/24 pytest mỗi lượt. `results.csv` trùng SHA256. Scaling riêng 8/8. |
| AFE và tích hợp | AFE budget `CONDITIONAL`, cả hai lượt trùng SHA256 `budget_summary.json`. ANA_DSP03 PASS 8 checkpoint, `checkpoints.csv` trùng SHA256. |
| Bench host | Hai lượt mỗi pipeline PASS. Đối chiếu kết quả sau khi bỏ đường dẫn run sinh động. |
| Schematic analog và bench thật | `PENDING_HARDWARE` cho phép đo. Schematic KiCad analog chưa có trong baseline. ICS-40730/carrier `PENDING_PROCUREMENT`. |

## Scope of evidence

Kiểm tài liệu, `SYNTHETIC_TEST` cho DSP và bench host, `MODEL_SIM` cho budget AFE và ANA_DSP03. `FIRMWARE_BUILD` của hai preset dẫn từ Gate D. Gate E dẫn về kiểm hình học danh nghĩa. Bench/phantom thực vẫn chờ mẫu, fixture và dữ liệu đo.

## Limitations / assumptions

Lượt này chạy entry point nhẹ. Lệnh build ESP-IDF, chạy LTspice đầy đủ, MATLAB, replay dataset và dựng lại FreeCAD dẫn về handoff nguồn. Checker dùng các đích có trong Git index, bỏ URL ngoài và kiểm fragment theo đề mục Markdown. Hai README có URL local ngoài phạm vi gói.

## Impact on V1 and shared interface

Phần V1 ở README gốc và quy trình Phase 1 vẫn tra cứu được. Diff gồm README và handoff. Dữ liệu I2S1/PWR1 đọc được trong regression V1. Các hướng dẫn V2 mô tả raw DMA/I2S2 → signed PCM24 → DSP/PCM16 theo phiên bản đã merge.

## Open decisions / next step

**Đề xuất D-V2-11**, coordinator cấp ID chính thức. Dùng checker README trên Git index khi review các gói tài liệu và xử lý hai danh mục local trong phạm vi riêng. Sau khi schematic analog được tích hợp, nối đích KiCad từ chỉ mục AFE và chạy lại checker. Giữ trạng thái nguồn cung, G0 và bench theo hồ sơ bàn giao hiện hành. [Điểm mở V2](../../hardware/handoff/14_OPEN_ISSUES.md)

## Tự kiểm

| Nội dung đối chiếu và cách kết quả có thể sai | Kiểm đã thực hiện |
|---|---|
| Yêu cầu 1 và Master §§1–3, 13. Nhầm thứ tự tín hiệu, thêm cảm biến hoặc ghi gate phần cứng đã đạt. | So Mermaid với kiến trúc và D-V2-08/09. Kiểm INMP441 tr. 11–12 Hình 8–10, ICS-40730 tr. 1, 8–9, PCM1808 tr. 14–17 Bảng 1–3. Đối chiếu từng A/C1/D/E/B với handoff và điểm mở. |
| Yêu cầu 2, quy cách đầu ra. Lệnh lỗi, dùng nhầm phiên bản firmware, warm-up hoặc scale. | So CLI với handoff và preset, Kconfig, contract. Kiểm PCM1808 tr. 4 §6.3, tr. 16–17 và INMP441 tr. 11–12. Chạy smoke hai lượt, kiểm shift ở mức fixture, tách 1,12 s ADC và mốc A1 ≥3,5 s theo ICD. |
| Yêu cầu 2, power/CAD/source. Nhầm nguồn 3,3 V/5 V, ngưỡng VBAT, trạng thái EOL hoặc kích thước đã đo. | Đối chiếu D31/D32/D35/D36 và D-V2-10, PCM1808 tr. 4 và 19 Hình 26, MCP6022 tr. 1, PCN-000772 tr. 1–2, hai mic tr. 17–19 và tr. 11–13 tương ứng, JST XH tr. 1, 3–5. So 4 ảnh CAD với giao diện J_CART, giữ Gate E `CONDITIONAL`. |
| Yêu cầu 3–4. Link trỏ sai checkout, file ignore, heading hoặc analog chưa merge. | Kiểm toàn bộ README trong Git index, đối chiếu nhóm lỗi với file baseline không đổi, chạy lại trong run mới. So Git diff và cây schematic. |
| Master §§15–16. Render bị cắt, lỗi tiếng Việt hoặc bảng khó đọc. | Xem từng trang PDF của 17 README và handoff, mở riêng Mermaid V2, hình CAD và đồ thị AFE budget. Rà dấu tiếng Việt, bảng, lệnh, nhãn trục và luồng mũi tên. |
