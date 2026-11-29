# Handoff `w2-review-scaling` — review firmware ↔ DSP

## Task ID / Branch / Commit

`w2-review-scaling` · `v2w/w2-review-scaling` · commit: xem `git log -1` của branch này sau khi commit. Baseline review `3b93c893d0c24335c369fb222916088cff3a9930`.

## Goal

Review độc lập đường mẫu I²S INMP441 và PCM1808 qua firmware/parser, quy ước full scale/dBFS, metadata và phép so A/B của DSP; chỉ báo cáo, không sửa code của D.

## Inputs and source revisions

- `docs/design/MASTER_PROMPT_V2.md` §1–3, 10.3, 15–16; D-V2-03; `docs/02_output_contract.md`.
- INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12, SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`; PCM1808 SLES177B Rev. Aug. 2015 tr. 4, 16–17, SHA256 `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547`.
- Firmware/parser/DSP tại baseline trên. Bench tools của D là snapshot worktree chưa commit, HEAD `043d5771bc28138251c138d6d08f8d2d439f1cc1`; hash file ghi trong báo cáo review.

## Commands executed / tool versions

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, pytest 9.1.1, PyMuPDF. Từ worktree:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 -m pytest simulation/python/tests_dsp/test_fw_scaling.py -q
git diff --check
```

Hai lần chạy pytest ghi log và manifest ở run UTC riêng. Đã mở PDF local bằng PyMuPDF, đọc đúng trang/bảng/hình được trích. Không sinh đồ thị/PDF/schematic/CAD mới nên không có đầu ra trực quan cần render.

## Artifacts and evidence paths

- [Báo cáo review](../../docs/design/dsp/review_scaling.md) với bảng finding, file:line và đề xuất.
- [Test chéo](../../simulation/python/tests_dsp/test_fw_scaling.py).
- Run 1 cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174011Z_W2_SCALING_replay3/manifest.json`.
- Run 2 cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174015Z_W2_SCALING_replay4/manifest.json`. Hai run chuẩn bị trước đó được giữ trong `runs/`.

## Results

| Hạng mục | Kết quả | Mức |
|---|---|---|
| Parser → signed24 → DSP float/PCM16, hai backend và ba cấu hình backend/kênh, shift 0/8 | 8/8 PASS hai lượt; khác PCM16 bench/DSP ≤ 1 LSB | `SYNTHETIC_TEST` |
| Sign extension, byte order, saturation, sai shift | PASS trên vector biên; sai shift được phát hiện | `SYNTHETIC_TEST` |
| Timing bit I²S, alignment DMA, gain AFE, calibration A/B | Chưa có trace/thiết bị và profile đo | `PENDING_HARDWARE` |
| Finding review | 1 blocker so A/B tuyệt đối, 3 major, 1 minor; không đổi code D | `CONDITIONAL` |

## Scope of evidence

Frame `I2S2` và raw trong test do Python tổng hợp theo layout firmware, CRC hợp lệ. Test không đo I²S trên chân, không dùng tín hiệu acoustic, không thay thế proof LA. Chỉ xác nhận đường host khi word DMA đã có đúng nội dung. Không chuyển mức bằng chứng thành bench.

## Limitations / assumptions

Shift 8 của ESP-IDF và vị trí slot thực tế chưa xác minh trên fixture. Gói D đang sửa dở nên line number của snapshot có thể đổi. Analog chưa có gain/calibration ID thực; model `AB_DSP` còn dùng giả định 1,0 Vrms ADC. Mức `dBFS rms` của bench không trùng quy ước sine peak trong datasheet INMP441.

## Impact on V1 and shared interface

Không sửa V1 hoặc wire `I2S1/PWR1`. Đề nghị giữ raw 24 bit và chuẩn `float = signed24 / 8388608` cho DSP, PCM16 chỉ xuất cuối. Sidecar cần ghi cách lượng tử và hiệu chuẩn để so A/B có thể tái lập.

## Open decisions / next step

**Đề xuất bổ sung D-V2-03** cho coordinator: xác nhận full scale theo đỉnh, profile hiệu chuẩn có hash cho A/B tuyệt đối; thiếu profile thì không đưa verdict absolute. D cần xem finding S01–S04 trước G2/G3. Owner đo trace LA của hai backend và AFE/ADC để gỡ `PENDING_HARDWARE`.

## Tự kiểm

| Spec / cách kết quả có thể sai | Kiểm tra |
|---|---|
| §3/§10.3 · Nhầm I²S left-justified với Philips hoặc trễ 1 bit | INMP441 Rev. 1.1 tr. 11–12 Fig. 8–10; PCM1808 SLES177B tr. 16 Table 2–3, tr. 17 Fig. 24. Đối chiếu cấu hình Philips và nhận định hardware vẫn pending. |
| §3 · Mất dấu hoặc byte đệm làm lệch scale | Test vector ±rail, ±1 và byte `0xA5` ở shift 8; oracle integer độc lập, cả hai backend PASS. |
| §3/D-V2-03 · Đổi PCM16 gây wrap hoặc sai >1 LSB | Test rail saturation và so lượng tử floor/round; tối đa 1 LSB, không wrap. |
| §3/D-V2-03 · Dùng RMS dBFS như peak dBFS | Đối chiếu INMP441 tr. 10/12 với `bench_v2.py:58–59,167–174`; finding S02 ghi chênh 3,01 dB. |
| §15–16 · Test synthetic bị hiểu là bench hoặc khó chạy lại | Hai run mới đều 8/8 PASS; log và manifest có hash test, không đánh dấu `BENCH_MEASURED`. |
| §15 · Đầu ra trực quan lỗi | Gói chỉ tạo Markdown/Python/log/JSON; đã tự đọc báo cáo, không có file trực quan mới để render. |
