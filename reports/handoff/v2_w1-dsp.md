# Handoff V2 — w1-dsp

**Task ID / Branch / Commit:** ANA_DSP01–03, AB_DSP01–04 / `v2w/w1-dsp` / baseline `4d4ab228670fd5f9d9f0939013f9f76e0811011b`; commit gói: `git log -1` sau bàn giao.

**Goal:** dựng đáp tuyến ICS-40730 có provenance và mô hình HPF/AFE/ADC tham số; replay A/B cùng nguồn ở 16 kHz; không thay đổi DSP01–07.

**Inputs and source revisions:** DS-000139 Rev 1.1, local SHA256 `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901`; trang 3 Table 1, trang 7 Figure 3, trang 8–9 cách ghép analog. [Trang TDK](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730) liệt kê EOL và datasheet v1.1. Bản PDF local bắt đầu `%PDF`, 15 trang; URL PDF TDK trả HTTP 403 khi kiểm tải lại, không gán hash local cho response mạng. Dữ liệu `a0001.wav` (PhysioNet 2016, Fs 2 kHz) và tám WAV KAUH v3 (CC BY 4.0, Fs 4 kHz) được đối chiếu ZIP/bảng chú giải bằng `kauh_input.records`; provenance V1 tại `references/notes/kauh_lung_v3.md` và `reports/handoff/wave3_lung-replay.md`. Mã reuse: `dsp/stetho_dsp/filters.py` (commit `dc7242bf81864382b42a72a903d17f80d4144208`), `simulation/python/dsp02_03/kauh_input.py` (commit `bb42222777efc62f9cdf9a6af7361b8b7e3777c3`).

**Commands executed / tool versions:** Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8; MATLAB R2025a. Từ worktree:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/ana_dsp/digitize.py
py -3.10 simulation/python/ana_dsp/check_matlab.py
py -3.10 simulation/python/ab_dsp/run.py
py -3.10 simulation/python/dsp_verify/audit.py
```

**Artifacts and evidence paths:** [mô tả mô hình](../../docs/design/dsp/README.md), [CSV đáp tuyến](../../docs/design/dsp/ics40730_fig3.csv), [metadata](../../docs/design/dsp/ics40730_fig3.json), [PDF đồ thị](../../docs/design/dsp/ics40730_fig3.pdf); run `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T172653Z_ANA_DSP01_fig3/`, `20261128T172839Z_ANA_DSP02_matlab/`, `20261128T172718Z_AB_DSP01-04_replay/`, `20261128T172422Z_DSP_VERIFY_wave3/`. Mỗi run có manifest/hash; A/B có CSV, WAV float32/PCM16, metadata, biểu đồ waveform/PSD/STFT và PDF đáp tuyến.

**Results:**

| ID | Kết quả | Trạng thái / mức |
|---|---|---|
| ANA_DSP01 | 12 mốc 20–20.000 Hz; Fig.3 tại 20 Hz `−2,249 dB` so 100 Hz; sai số đọc hình ±0,35 dB (ước lượng) | PASS / SOURCE_REPORTED + MODEL_SIM |
| ANA_DSP02 | fc20@20 `−3,0103 dB`; fc60@20 `−10,0000 dB`; sweep fc20/40/60 Hz giả định, Python–MATLAB lệch tối đa `4,66e−15 dB` trên 24 checkpoint | PASS / MODEL_SIM |
| ANA_DSP03 | Transfer phức mic/coupling/ADC HPF/gain; config AFE 10×, coupling 2 Hz, ADC HPF off, noise PSD có seed | CONDITIONAL / DESIGN_ASSUMPTION |
| AB_DSP01–02 | 10 nguồn, 20 chuỗi; tone 20/30/40/60/100/500/1000/2000 Hz: sai khác triển khai số với transfer lý tưởng tối đa `0,00040 dB`. a0001: phần còn 20–60 Hz digital `31,34%`, analog `72,63%` sau quy chiếu 100 Hz; median tám KAUH `26,74%` / `68,14%` | PASS / MODEL_SIM |
| AB_DSP03 | a0001 SNR giả định dải 20–60 Hz `44,84/62,71 dB` digital/analog; gain/PSD và thang áp suất nguồn là giả định, không phải độ nhạy thực | CONDITIONAL / MODEL_SIM |
| AB_DSP04 | 0 clip ADC và 0 mẫu DSP vượt FS trong 20 chuỗi; header WAV, sample count, filter block 257 mẫu khớp toàn chuỗi; lỗi PCM16 RMS tối đa `8,82e−6 FS` | PASS / MODEL_SIM |
| Gate B V1 | DSP_VERIFY: 47 hash artifact khớp, 48 chỉ số SNR sai khác tối đa `3,55e−15 dB`, 12 WAV PCM lệch 0 LSB | PASS / MODEL_SIM + TOOL_CHECK |

**Scope of evidence:** kết quả A/B là `MODEL_SIM` trên WAV công bố hoặc tone `SYNTHETIC_TEST`; chưa có `BENCH_MEASURED`/`PHANTOM_MEASURED`. Năng lượng tính toàn bản ghi bằng rFFT Parseval, cửa sổ chữ nhật, `[lo,hi)`, gồm quá độ đầu; dải chỉ xét dưới Nyquist nguồn. WAV nghe cân mức riêng và không dùng cho so sánh absolute.

**Limitations / assumptions:** `1 FS nguồn = 1 Pa` chỉ là surrogate; WAV a0001/KAUH đã qua thiết bị thu riêng, không là raw mic. Dữ liệu KAUH native Nyquist 2 kHz và FIR nội suy có miền chuyển tiếp sát biên; a0001 native Nyquist 1 kHz. Noise PSD trắng không suy ra từ SNR A-weighted của datasheet; C chưa freeze transfer/noise/ADC. Figure 3 typical không cho dung sai từng đơn vị. Chưa có fixture, seal, gain hiệu chuẩn hay phantom để kết luận nhánh analog thắng thực tế.

**Impact on V1 and shared interface:** không sửa code/config V1; giữ Fs canonical 16 kHz, mono, raw float trước PCM16 và DSP heart 20–500/lung 50–2000 Hz. Trạng thái cũ, kể cả FAIL, giữ nguyên.

**Open decisions / next step:** đề xuất **D-V2-DSP-01**: giữ hình hãng ICS-40730 làm nguồn đối chiếu, dùng HPF fc20 chỉ như mô hình replay ban đầu; không cascade hai response mic. Chờ C cung cấp AFE/ADC transfer/noise/scale đã review để thay config; chờ bench/phantom hiệu chuẩn và procurement ICS-40730 để đánh giá G2/G3. Không chốt sensor ưu thế từ run này.

## Tự kiểm

1. **Checklist spec/datasheet:** ANA_DSP01 ↔ trang 7 Fig.3 và trang 3 Table 1, đúng rev/hash; ANA_DSP02 ↔ công thức và hai checkpoint mục 7; ANA_DSP03 ↔ coupling trang 9 Fig.7, tham số C còn mở; AB_DSP01–04 ↔ cùng nguồn/Fs, tám tone, ba band, seed/PSD, raw/PCM16, pipeline. Đối chiếu từng dòng mục 7 đã có artifact hoặc `CONDITIONAL` rõ lý do.
2. **Render trực quan:** đã xem trang 7 PDF gốc, toàn bộ 1 trang của mỗi PDF xuất và PNG tương ứng; xem waveform/PSD/STFT của a0001 và DP102. Trục, đơn vị, nhãn nguồn và vùng 20–60 Hz đọc được.
3. **Chạy lại:** ANA_DSP01 run `172514`/`172653`, ANA_DSP02 `172820`/`172839`, AB_DSP `172518`/`172718`: tất cả hash output trong sáu manifest khớp (4/4, 4/4, 4/4, 4/4, 91/91, 91/91). AB lặp có 85/85 CSV/WAV/JSON trùng SHA256; 24 checkpoint MATLAB trùng. Tính lại công suất nguồn a0001 dải 20–60 Hz bằng `scipy.signal.periodogram` cho `0,00034257800911238106` so CSV `0,0003425780091123812` (lệch `1,63e−19`). Sweep noise ×0,5/1/2 thay SNR đúng ±6,0206 dB. Regression V1 run `172422` PASS.
4. **Ba cách sai đã kiểm:** (a) lấy nhầm trang/revision hoặc HTML giả PDF → kiểm `%PDF`, 15 trang, Rev 1.1, Fig.3 và SHA256; (b) tính mic HPF hai lần → code chỉ chọn một HPF/mic, hình hãng không vào replay; (c) gán nội dung >Nyquist nguồn → cột `native_nyquist_hz` và bỏ dải vượt giới hạn; (d) cân mức che độ nhạy → WAV nghe riêng, metric dùng cùng scale surrogate; (e) hỏng block/WAV → so block với toàn chuỗi, đọc lại header và số mẫu; (f) nhiễu giả định bị hiểu là dữ liệu đo → config/manifest/CSV ghi PSD, seed và `MODEL_SIM`.
