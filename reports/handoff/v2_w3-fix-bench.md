# Bàn giao Wave 3 · Sửa scaling bench V2

## Task ID / Branch / Commit

`w3-fix-bench` · `v2w/w3-fix-bench` · commit triển khai `d1f8add6feb88bedd7febc5de9c6a4add514eae0` từ baseline `a1b8ef8`.

## Goal

Khép S01–S04 trên đường capture/inspect và phân tích A-B01–03/G2/G3. Kiểm lại I2S1/PWR1, I2S2, ngưỡng pin hai backend và hợp đồng DSP. [Review S01–S04](../../docs/design/dsp/review_scaling.md) · [Master V2 §1–3, §8, §11, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- D15–D36, D-V2-03, quy cách đầu ra, hợp đồng capture I2S2 và gói bench Wave 3. D31/D32/D35/D36 giữ quy chiếu dừng <4,0 V, cầu 160 kΩ/51 kΩ, reset RC/brownout 2,98 V và chờ 30 ms. [Quyết định](../../decisions/DECISIONS.md) · [Quy cách](../../docs/02_output_contract.md) · [Bench Wave 3](v2_w3-benchtools.md)
- INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12, PCM1808 SLES177B tr. 4, 16–17 và ICS-40730 DS-000139 Rev. 1.1 tr. 9. Dùng PDF tại repo chính, kiểm chữ ký và ghi SHA256. [Manifest trang nguồn](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174910Z_W3_FIX_DOC_sources/manifest.json>)
- Dùng lại `sdkconfig.h` và fixture C I2S2 của từng backend từ Gate D. [Manifest build Gate D](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171008Z_D_GATE_fw_replay1/manifest.json>)

## Commands executed / tool versions

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, pyserial 3.5, MinGW GCC 6.3.0 và PyMuPDF 1.28.2. GCC chạy C11 với `-Wall -Wextra -Werror -pedantic`, dùng header build riêng cho từng backend. Script `verify.py` ghi lệnh tuyệt đối, chạy lại `check_capture_v2.py` và `regress_all.py` ở hai chế độ (mặc định và `--afe-json` với fixture tổng hợp).

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/check_bench_v2.py --case scalingrelease1
py -3.10 experiments/tools/check_bench_v2.py --case scalingrelease2
py -3.10 experiments/tools/check_bench.py
py -3.10 experiments/tools/check_bench.py
$audit = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174910Z_W3_FIX_DOC_sources'
py -3.10 "$audit/verify.py" release1
py -3.10 "$audit/verify.py" release2
git diff --check
```

## Artifacts and evidence paths

- Entry point và schema của plan/sidecar. [Capture và inspect](../../experiments/tools/bench.py) · [Phân tích Wave 3](../../experiments/tools/bench_v2.py) · [Hợp đồng capture và checklist LA](../../docs/design/fw/capture_contract.md)
- Fixture, raw/WAV, CSV, JSON và log có SHA256 theo từng run. [Wave 3 lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175000Z_W3_SYNTH_scalingrelease1/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175000Z_W3_SYNTH_scalingrelease2/manifest.json>)
- [Regression V1 lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175000Z_TOOL_CHECK_bench_fw/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175000Z_TOOL_CHECK_bench_fw_02/manifest.json>) · [Pin, I2S2 và DSP lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174957Z_W3_FIX_REG_release1/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174957Z_W3_FIX_REG_release2/manifest.json>)
- Đối chiếu hai lượt khớp 21 ca Wave 3, 3.647 giá trị/trạng thái, 6 JSON so sánh, SHA256 của 95 wire và 28 WAV. Khớp 25 metrics V1, CSV pin và kết quả DSP. Khi đối chiếu bỏ đường dẫn nguồn và chuẩn hóa tên ca có hậu tố lượt chạy. [Run đối chiếu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175224Z_W3_FIX_COMPARE_replay/manifest.json>)

## Results

| ID | Kết quả |
|---|---|
| S01 | PASS tổng hợp. G2 với Pa rms và hồ sơ gain/ID/ADC khớp xuất kết quả tuyệt đối và tương đối. Thiếu riêng gain, thiếu riêng ID, thiếu hồ sơ hoặc ID hồ sơ sai đều trả `relative_only` và `CONDITIONAL`, bỏ toàn bộ chỉ số `absolute_*`. G3 ghi `relative_only` cho delta SNR. |
| S02 | PASS tổng hợp. Sine 1 kHz với biên độ 10^(−26/20) FS cho −26,0000 dBFS peak và −29,0103 dBFS rms. Cột `tone_peak_dbfs` dùng đối chiếu sensitivity INMP441. |
| S03 | PASS tổng hợp. PCM24 khớp từng mẫu signed24, kể cả ±1 count và hai rail. WAV nghe PCM16 dùng hàm DSP mặc định và có tùy chọn TPDF có seed. Bật TPDF giữ nguyên PCM24 và metrics, sai biệt PCM16 tối đa 1 count trong ca thử. |
| S04 | PASS tổng hợp. Proof mẫu ký hiệu âm/dương xác nhận shift 8 và từ chối shift 7 cho INMP441 lẫn PCM1808. Regression V1 cũng từ chối thiếu proof khi đường bench yêu cầu. |
| Regression | `check_bench.py` PASS, replay `check_capture_v2.py` PASS và pin 54/54 mỗi backend. `regress_all.py` qua 24 bài pytest. Manifest DSP PASS khi dùng fixture AFE tổng hợp, chế độ mặc định CONDITIONAL vì `ANA_DSP03_AFE` thiếu cấu hình C đã review. |
| Bench và phantom vật lý | `PENDING_HARDWARE` cho trace thật, gain AFE, ADC scale, áp suất tham chiếu và G2/G3 vật lý. |

## Scope of evidence

`SYNTHETIC_TEST` cho scaling, WAV, proof mô phỏng và test host. `DESIGN_ASSUMPTION` cho packing dự kiến [31:8] trước LA. Bộ kiểm firmware dùng đầu ra build Gate D và Kconfig chỉ đổi phần trợ giúp cấu hình.

## Limitations / assumptions

- Tool kiểm hash dữ liệu và tính nhất quán gain/ID/thang ADC theo hồ sơ khai báo. Owner đo và xác nhận tính truy xuất của hiệu chuẩn điện/âm, nội dung trace, slot và trễ bit. Chuỗi absolute G2 gồm AFE ở mức gain đã ghi. Các mức G3 FS²·s theo từng chuỗi cần hiệu chuẩn chung để so bằng đơn vị vật lý.
- WAV ghi Fs danh định 16 kHz và sidecar giữ Fs đo. Phép đo dùng raw gốc và Fs đo. Fixture AFE regression phục vụ kiểm hook, dùng gain 20 V/V từ fixture bench, không thêm cực coupling và PSD lượng tử hóa lý tưởng. Tham số AFE đã review vẫn `BLOCKED`.
- Lượt kiểm bổ sung đầu tiên của `check_capture_v2.py` còn kỳ vọng floor trong một assertion PCM16. Giữ log FAIL, sửa oracle theo thang DSP và chạy lại ở run mới. [Run FAIL đã lưu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T174920Z_W3_FIX_REG_final1/manifest.json>)

## Impact on V1 and shared interface

I2S1/I2S2/PWR1 giữ định dạng và metadata trên dây. `inspect` giữ đường dẫn PCM16 cũ với lượng tử hóa mới, thêm bản `*_raw.wav` PCM24. CSV Wave 3 thay `tone_level` bằng `tone_rms_dbfs` và `tone_peak_dbfs`. Kết quả G2/G3 có thêm `comparison_scope`. G3 `*_on_raw.wav` chuyển sang PCM24.

## Open decisions / next step

**Đề xuất D-V2-11, coordinator cấp số chính thức.** Bổ sung D-V2-03 với thang peak/RMS, PCM24 để đo, PCM16 DSP để nghe, hồ sơ gain/ID/thang ADC đã đo cho G2 tuyệt đối và proof LA riêng theo backend. Owner thu trace và hồ sơ hiệu chuẩn trên các fixture A-B01–03 trước G2/G3, giữ kết luận G3 ở phạm vi tương đối cho tới khi có phép quy đổi sang cùng đơn vị vật lý.

## Tự kiểm

| Đối chiếu spec và khả năng sai | Kiểm tra |
|---|---|
| §3, §11 · Sai 3,01 dB khi lấy RMS so với sensitivity | So công thức đỉnh/RMS với INMP441 tr. 10, 12 Fig. 11. Kiểm giá trị và nhãn CSV với sine tổng hợp. |
| §3, §8.1, §11 · Mất 8 LSB, đảo dấu hoặc hỏng rail | So PCM24 với oracle byte little-endian và round-trip SciPy. Kiểm PCM16 ở ranh ±128/129, ±1 và hai rail, rồi bật TPDF và đối chiếu raw/metrics. |
| §11.2 và D-V2-03 · Nhận sentinel, nhầm ID hoặc dùng áp suất danh nghĩa để so tuyệt đối | Bỏ từng trường và thay ID hồ sơ trong kế hoạch 3 cặp. Kiểm CSV và JSON tuyệt đối bị chặn, delta tương đối 100 Hz giữ giá trị đối chứng. Đối chiếu scale theo PCM1808 tr. 4 §6.3 và ghép AC ICS-40730 tr. 9 Fig. 7. |
| §8.1, §11 · Dịch sai, đọc nhầm slot hoặc bỏ trễ Philips | Đối chiếu INMP441 tr. 11–12 Fig. 8–10 và PCM1808 tr. 16 Bảng 2–3, tr. 17 Fig. 24. Replay proof hai dấu, thử shift sai trên hai backend, thử sai slot và proof thiếu/sai. Trễ và slot vật lý chờ trace LA. |
| §15–16 · Bằng chứng thiếu hoặc trình bày lỗi | Render và mở từng PNG của bảy trang nguồn. Kiểm cấu trúc Markdown, JSON, độ rộng mẫu, số mẫu WAV và lặp entry point trong hai thư mục run mới. |
