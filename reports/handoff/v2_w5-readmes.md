# Bàn giao Wave 5 · README thư mục V2

## Task ID / Branch / Commit

`w5-readmes` · Codex-E · `v2w/w5-readmes`. Baseline `fc29716ecce1162f000effb55ade0b68bc6f7347`. Tra SHA bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-readmes.md`.

## Goal

Thêm điểm vào V2 cho năm thư mục và kiểm mọi liên kết tương đối trong năm README. [Master V2 §1–3, §13, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

D15–D36 và D-V2-01/02/03/08/10/12/15/16 ở baseline. Nguồn đối chiếu gồm đặc tả, hai hồ sơ bàn giao, fixture FT-2R, mã runner và kết quả hồi quy trước đó. D-V2-16 đang được worker D đồng bộ trong hồ sơ phần cứng. [Quyết định](../../decisions/DECISIONS.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Handoff V2](../../hardware/HANDOFF.md) · [Quy cách đầu ra](../../docs/02_output_contract.md)

## Commands executed / tool versions

Chạy mỗi entry point hai lượt ở cùng SHA nguồn. Bộ soát cục bộ ghi lệnh, SHA256, kết quả link và render trong manifest. Dùng Python 3.10.11, `markdown-it-py` và PyMuPDF 1.28.2.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 reports/handoff/check_v2_readme_links.py
py -3.10 simulation/python/regress_all.py --afe-json simulation/python/ana_dsp/afe_profile.json
git diff --check
```

## Artifacts and evidence paths

- [hardware](../../hardware/README.md) · [simulation](../../simulation/README.md) · [docs](../../docs/README.md) · [dsp](../../dsp/README.md) · [scripts](../../scripts/README.md)
- Kiểm README và bản render từng trang. [Manifest A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194259Z_W5_READMES_first/manifest.json>) · [Manifest B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194358Z_W5_READMES_repeat/manifest.json>)
- DSP smoke với profile AFE đã merge. [Manifest A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194252Z_DSP_REGRESSION_smoke/manifest.json>) · [Manifest B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194417Z_DSP_REGRESSION_smoke/manifest.json>)

## Results

**PASS trong phạm vi năm README.** Hai lượt kiểm cùng thấy 423 liên kết tương đối trên 37 README, tăng 31 so với baseline. Cả 14 lỗi liên kết local ngoài phạm vi đều có từ baseline, thuộc `flow/README.md` và `references/README.md`. Hai lượt DSP đạt 6/6 mục, gồm 24/24 pytest. `results.csv` và hai WAV đầu ra khớp SHA256.

## Scope of evidence

Kiểm tài liệu và bố cục, `SYNTHETIC_TEST` cho DSP smoke. Trạng thái hồ sơ phần cứng theo §16 là `HANDOFF_DRAFT`. Bench và phantom còn `PENDING_HARDWARE`.

## Limitations / assumptions

Lượt này chạy thành phần DSP của regression. Hướng dẫn PowerShell được đối chiếu với mã runner và kết quả đã ghi của hai lượt hồi quy đầy đủ trước đây. Mốc khoảng 15 phút là dự trù. Hai lượt tham chiếu mất 20 phút 09 giây và 20 phút 39 giây. [Handoff regression](v2_w5-regress-all.md)

## Impact on V1 and shared interface

Đối chiếu `git show` xác nhận văn bản V1 của cả năm README được bảo toàn. Diff chỉ thêm tài liệu. Main dùng `J_CART` và một nhánh mỗi lần theo D-V2-02/12.

## Tự kiểm

Đã xem từng trang render, kiểm dấu tiếng Việt, mục V2, bảng, ngắt dòng liên kết và khối lệnh. Năm ảnh README của hai lượt khớp SHA256.

| Mục | Đối chiếu |
|---|---|
| Hardware · §3, §11, §13, §16 | Main và sheet khớp D-V2-12. Analog khớp D-V2-08. Fixture và trạng thái khớp `HANDOFF_V2.md`. INMP441 DS-INMP441-00 Rev. 1.1 tr. 1 nêu I²S. ICS-40730 DS-000139 Rev. 1.1 tr. 3 Bảng 1 và tr. 8 mô tả đầu ra analog. MCP6022 DS20001685F tr. 1 xác nhận op-amp. PCM1808 SLES177B tr. 1 xác nhận ADC và I²S. |
| Simulation · §6, §10 | Khớp ma trận ANA_SIM01–07, netlist nguồn, hai runner đối chứng Python và hai entry point hồi quy. |
| Docs · §1–3, §13 | Mở được chỉ mục, Master, quyết định owner, changelog và đủ năm nhóm tài liệu. |
| DSP · §3, §7 | Replay A/B dùng cùng đầu vào. Profile ANA_DSP03 trỏ đúng JSON và dùng được với smoke 16 kHz. |
| Scripts · §2, §8.2 | Cú pháp PowerShell, mã thoát, vị trí run và kiểm SHA nguồn khớp mã runner. |

- Đích có thể chỉ tồn tại ở local hoặc fragment sai. Parser kiểm đích thuộc Git index và heading, đồng thời so danh sách lỗi với baseline.
- Phần thêm có thể ghi đè V1 hoặc lẫn link meta. So prefix với blob baseline, rà đích link và nhãn trạng thái, kiểm danh sách file trong diff.
- Có thể trỏ nhầm project KiCad do tên `stethoscope_v1`. Đối chiếu project main, sheet `08_Cartridge_V2` và project `analog_v2` với handoff và D-V2-12.
- Hướng dẫn có thể nhầm cấu hình AFE hoặc kết quả runner. Chạy lại DSP với JSON tường minh và kiểm manifest, CSV, WAV. Đối chiếu nhánh xử lý mã thoát và kiểm `HEAD` trong PowerShell.

## Open decisions / next step

**Đề xuất D-V2-19, ID tạm.** Dùng năm README làm điểm vào theo thư mục. Khi đổi đích hoặc quy trình V2, chạy lại trình kiểm link, so lỗi toàn repo với baseline và yêu cầu các README sửa có đủ đích trong Git. Coordinator cấp ID và quyết định áp dụng.
