# Thư viện xử lý tín hiệu

| Tệp | Vai trò |
|---|---|
| [`stetho_dsp/filters.py`](stetho_dsp/filters.py) | Thiết kế Butterworth band-pass dạng SOS, tạo và giữ trạng thái qua block |
| [`stetho_dsp/pipeline.py`](stetho_dsp/pipeline.py) | Scale/offset native, resample, mono, lọc heart/lung và WAV PCM16; kiểm gap/Nyquist |
| [`stetho_dsp/spectra.py`](stetho_dsp/spectra.py) | FFT biên độ, Welch PSD và STFT |
| [`stetho_dsp/__init__.py`](stetho_dsp/__init__.py) | API thư viện dùng từ các script mô phỏng |

Đầu vào là chuỗi mẫu, Fs và tham số lọc hoặc phổ. Đầu ra thư viện là mẫu đã lọc, state, trục tần số và các đại lượng phổ. Chạy kiểm Butterworth và state theo block từ gốc worktree đã cài các gói Python.

```powershell
python simulation/python/dsp04_05/run_dsp04.py
```

Trên đồ thị `transient` của DSP04, trục dọc biểu diễn biên độ tuyến tính không thứ nguyên của tín hiệu bước và tone tổng hợp. Các bài DSP05–07 có lệnh và yêu cầu WAV đầu vào ở [README Python](../simulation/python/README.md). Các runner lưu WAV, CSV/đồ thị và manifest tùy bài.

DSP04/05 đã đối chiếu cutoff, lọc theo block và FFT tone ở mức `MODEL_SIM`. DSP06/07 có review về SNR, delay và lượng tử PCM16. Hiệu năng trên capture thật và tiêu chí G3 vẫn mở. [Handoff DSP04/05](../reports/handoff/wave1_dsp04-05.md) · [Review DSP03/06/07](../reports/review/wave3_dsp_verify.md)
