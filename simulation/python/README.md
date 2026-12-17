# Mô hình và phân tích bằng Python

| Entry point | Bài và dữ liệu |
|---|---|
| [`dsp01/dsp01.py`](dsp01/dsp01.py) | DSP01 đọc `phase1.json`, đối chiếu MATLAB, tùy chọn overlay CSV Fig. 5. [Handoff](../../reports/handoff/wave1_dsp01.md) |
| [`fig5/digitize.py`](fig5/digitize.py) | Đọc PDF INMP441 cục bộ và xuất điểm Fig. 5 có provenance. [Handoff](../../reports/handoff/wave1_fig5.md) |
| [`dsp02_03/dsp02_03.py`](dsp02_03/dsp02_03.py) | Replay PCG và dữ liệu tổng hợp, có mode KAUH v3 khi đủ nguồn và run đối chứng. [Wave 2](../../reports/handoff/wave2_dsp02-03.md) · [KAUH](../../reports/handoff/wave3_lung-replay.md) |
| [`dsp04_05/`](dsp04_05), [`dsp06_07/`](dsp06_07) | Butterworth SOS, FFT/STFT, SNR và A/B DSP. [DSP04/05](../../reports/handoff/wave1_dsp04-05.md) · [DSP06/07](../../reports/handoff/wave2_dsp06-07.md) |
| [`dsp_verify/`](dsp_verify) | Kiểm lại metrics và hash DSP03/06/07, phân tích PCG bổ sung. [Handoff](../../reports/handoff/wave3_dsp-verify.md) |

Từ gốc worktree, dùng Python 3.10 và các gói trong [`requirements.txt`](requirements.txt). DSP01 cần thêm MATLAB R2025a với Signal Processing Toolbox để đối chiếu và bản INMP441 PDF cục bộ của repo chính.

```powershell
python simulation/python/dsp01/dsp01.py
```

Run DSP01 lưu CSV đáp tuyến/đối chiếu, đồ thị PNG/PDF và manifest. Các lệnh replay trong handoff yêu cầu WAV nguồn đã được xác minh hoặc tạo dữ liệu tổng hợp theo từng bài. Số hóa Fig. 5 là `DERIVED`. Replay, đáp tuyến và các phép kiểm thuật toán là `MODEL_SIM`. Kết quả qua mô hình trên WAV công bố chưa thay thế T04–T06 phantom. [Quy cách đầu ra](../../docs/02_output_contract.md)

## Thư mục con khác

| Thư mục | Nội dung |
|---|---|
| `fig5/` | Số hóa Fig. 5 datasheet INMP441 |
| `ana_dsp/`, `xcheck_afe/` | DSP nhánh analog và đối chiếu AFE với MATLAB |
| `power_v2/` | Nguồn V2: cắm ngược, đầu vào 5 V lab J6 (`run.py`) |
| `xcheck_5v/` | Chọn và kiểm cầu chì F1 cho nhánh 5 V (`run.py`) |
