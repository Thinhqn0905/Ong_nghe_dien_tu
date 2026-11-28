# Handoff Wave 1 — DSP04 Butterworth, DSP05 FFT/STFT

## Phạm vi đã làm

- Thêm thư viện `dsp/stetho_dsp/`: Butterworth BPF SOS causal có state cho từng block; FFT biên độ, Welch PSD và STFT có trục Hz. Code tự viết dựa trên SciPy, không sao chép `references/upstream/`.
- Thêm hai entry point `simulation/python/dsp04_05/run_dsp04.py` và `run_dsp05.py`. DSP04 đọc Fs và hai dải từ `configs/phase1.json`. DSP05 dùng tone tổng hợp seed `20261128` và `a0001.wav` PhysioNet Challenge 2016 ở Fs gốc 2 kHz, không resample.
- Xuất CSV, PNG 300 dpi, PDF vector, NPZ STFT, log, parameters và manifest kèm SHA256, command, version, assumptions, limitations.

## Lệnh tái lập

Chạy tại worktree với Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8:

```powershell
python simulation/python/dsp04_05/run_dsp04.py
python simulation/python/dsp04_05/run_dsp05.py
```

Mỗi lệnh tạo thư mục mới trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`; không ghi đè run trước. Hai run dùng cho bảng dưới:

- DSP04: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121840Z_DSP04_butterworth/`
- DSP05: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121853Z_DSP05_tone_pcg_native/`

Các CSV đầy đủ là `metrics.csv` trong từng run. `response.csv` giữ gain, pha và group delay; `transient.csv` giữ waveform start/stop. `fft.csv`, `welch_psd.csv`, `stft_*.npz` giữ dữ liệu phổ. Các file `manifest.json` có hash của mọi input và output. Đã đối chiếu lại 5 input/8 output của DSP04 và 7 input/11 output của DSP05: SHA256 đều khớp.

## Kết quả

Tất cả giá trị actual bên dưới lấy từ `metrics.csv` của hai run nêu trên. Mức bằng chứng `MODEL_SIM`; WAV PCG là **dữ liệu công bố**, không phải đo bench/phantom của dự án. Dải FFT dài dùng Hann; `nfft=65536` (tone) và `131072` (PCG). STFT ngắn dùng 512 mẫu (tone) và 256 mẫu (PCG), overlap 75%, scaling `spectrum`.

| ID / metric | Giá trị actual | Đơn vị | Evidence level | Trạng thái |
|---|---:|---|---|---|
| DSP04 cutoff tim −3 dB | 20.000 / 500.000 | Hz | MODEL_SIM | PASS (sai số mỗi mép ≤0.01 Hz) |
| DSP04 cutoff phổi −3 dB | 50.000 / 2000.000 | Hz | MODEL_SIM | PASS (sai số mỗi mép ≤0.01 Hz) |
| DSP04 gain tim tại 20/30/40/60/100/500/1000/2000 Hz | −3.010/−0.643/−0.157/−0.011/0.000/−3.010/−12.972/−25.633 | dB | MODEL_SIM | BLOCKED đánh giá hiệu năng: chưa có ngưỡng gain |
| DSP04 gain phổi tại cùng mốc | −16.370/−9.641/−5.475/−1.649/−0.196/−0.002/−0.162/−3.010 | dB | MODEL_SIM | BLOCKED đánh giá hiệu năng: chưa có ngưỡng gain |
| DSP04 group delay max trong dải tim/phổi | 12.189 / 4.720 | ms | MODEL_SIM | BLOCKED đánh giá hiệu năng: chưa có ngưỡng delay |
| DSP04 block vs one-pass, hai mode | 0 / 0 | biên độ tuyến tính | MODEL_SIM | PASS (≤1e−12) |
| DSP05 đỉnh tone 30/100/1000 Hz | 30.0293 / 100.0977 / 1000.0000 | Hz | MODEL_SIM | PASS (sai số ≤1 bin FFT, 0.24414 Hz) |
| DSP05 Fs PCG gốc / số mẫu / thời lượng | 2000 / 71332 / 35.666 | Hz / mẫu / s | MODEL_SIM | PASS (đọc từ WAV, không resample) |
| DSP05 độ phân giải bản ghi tone / PCG | 0.2500 / 0.02804 | Hz | MODEL_SIM | PASS (Fs/N; khác độ rộng bin do zero-padding) |

Input WAV: `E:/PROJECTS/ong_nghe_dien_tu/references/samples/physionet_2016/a0001.wav`, SHA256 `54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0`, nguồn `https://physionet.org/files/challenge-2016/1.0.0/training-a/a0001.wav` theo `references/downloads.json`. Nyquist của PCG là 1 kHz, nên file này không kiểm chứng được toàn dải phổi đến 2 kHz.

## Kiểm tra và điểm mở

- `python -m compileall -q dsp simulation/python/dsp04_05`: PASS. `git diff --check`: PASS.
- DSP04 khẳng định sai số block-wise bằng `assert`; DSP05 so tần số đỉnh tone với độ rộng bin. Hai manifest ghi `outcome=PASS` và đã kiểm hash độc lập.
- So hệ số SOS với MATLAB là tùy chọn, trạng thái **NOT_RUN** trong Wave 1. Không có dữ liệu phantom/bench để kiểm hiệu năng mic hoặc G2; mục này **BLOCKED** cho đến khi có capture và metadata fixture.
- Run DSP04 đầu tiên `20261128T121706Z` có điểm gãy giả của phép đạo hàm pha trên lưới không đều. Đã đổi sang sai phân pha đối xứng và tạo run mới `20261128T121840Z`; chỉ dùng run mới cho báo cáo. Run cũ được giữ nguyên theo quy tắc không xóa dữ liệu.

## Đề xuất cho người tích hợp và Wave 2

- `STATUS.md`: đánh dấu DSP04/DSP05 `MODEL_SIM PASS`, dẫn hai run cuối; giữ T04–T06/G2 `NOT_RUN` và không suy ra đáp tuyến mic từ mô hình BPF.
- `SESSION_STATE.md` và `Instruction/Session_Checklist.md`: ghi lệnh, run, hash validation, giới hạn PCG và bước tiếp theo; worker không sửa các file này do phạm vi Wave 1.
- `decisions/DECISIONS.md`: nếu cần chốt API DSP dùng chung, thêm quyết định sử dụng SOS causal với state và xử lý WAV ở Fs gốc trừ khi task yêu cầu resample có chống alias; hiện chỉ là đề xuất, chưa tự sửa nhật ký quyết định.
- Wave 2: DSP06/07 dùng lại `dsp/stetho_dsp/` và cùng raw; kiểm trên phantom khi có T04–T06. Nếu so MATLAB, xuất hệ số SOS và sai khác theo cùng cách chuẩn hóa trước khi báo PASS.
