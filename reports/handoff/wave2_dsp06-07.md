# Handoff Wave 2 — DSP06 Noise/SNR, DSP07 A/B DSP

## Đã làm

- Thêm hai entry point `simulation/python/dsp06_07/run_dsp06.py` và `run_dsp07.py`; dùng lại `dsp/stetho_dsp` của DSP04–05, không lấy code từ `references/upstream/`.
- DSP06 dùng seed `20261128`, tách signal và noise trong `components.npz`. Các case: white noise biên độ 0.02/0.06/0.12, rumble 15 Hz + hum 50/100/150 Hz, burst cọ băng rộng, clipping tại ±0.25 full scale. SNR = 10 log10(P_signal/P_error) trên cùng bin rFFT trong băng, cùng thời lượng sau bỏ transient 0.25 s. Với clipping, error gồm cả méo phi tuyến. Lọc SOS causal theo block 257 mẫu; lưu `cases.csv`, `metrics.csv`, manifest và log.
- DSP07 so raw, DC-only (trừ mean toàn bản ghi) và BPF tim/phổi trên cùng raw 16 kHz, cùng scale. Xuất WAV PCM16 mono và JSON riêng cho từng file; không dither, round và saturate về ±32767. Xuất thêm 8 kHz bằng `resample_poly(1,2)` với FIR chống alias. Lưu waveform PNG/PDF, correlation/NRMSE sau align và gain LS, độ dịch căn chỉnh và group delay tại 100/500 Hz. Độ dịch từ tương quan có thể âm, không được hiểu là latency hệ thống.
- Tone 100/280 Hz tổng hợp; PCG `a0001.wav` là **dữ liệu công bố** PhysioNet Challenge 2016, SHA256 `54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0`. PCG gốc 2 kHz được nâng lên 16 kHz bằng `resample_poly(8,1)`; không có thông tin nguồn trên 1 kHz. Đây là `MODEL_SIM`, không phải dữ liệu phantom/bench hay tích hợp BLE.

## Lệnh tái lập và run dùng để báo cáo

```powershell
python simulation/python/dsp06_07/run_dsp06.py
python simulation/python/dsp06_07/run_dsp07.py
```

Chạy từ `E:/PROJECTS/ong_nghe_wt/dsp06-07` bằng Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8. Mỗi lần chạy tạo run mới, không xóa run cũ.

- DSP06: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122709Z_DSP06_noise_snr/`
- DSP07: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122722Z_DSP07_ab_pcm16/`

Mỗi run có `manifest.json`, `metrics.csv`, command, tham số, giới hạn, tool version, SHA256 input/output. Đối chiếu độc lập: DSP06 6 input/4 output, DSP07 6 input/30 output, tất cả hash khớp.

## Kết quả actual

Các giá trị dưới đây lấy từ `metrics.csv` và `cases.csv` của hai run trên. `INFO` trong CSV nghĩa là chưa có limit thiết kế; bảng này ghi `BLOCKED` cho kết luận đạt hiệu năng, không tự đặt PASS. Ngoại lệ `PASS` là phép tự kiểm có expected độc lập.

| ID / case / metric | Actual | Đơn vị | Evidence level | Trạng thái |
|---|---:|---|---|---|
| DSP06 tone/white_006/heart SNR trước → sau | 18.728 → 19.326 | dB | MODEL_SIM | BLOCKED: chưa có limit |
| DSP06 tone/rumble_hum/lung SNR trước → sau | 12.890 → 14.034 | dB | MODEL_SIM | BLOCKED: chưa có limit |
| DSP06 tone/clipping/heart SNR trước → sau | 12.434 → 12.881 | dB | MODEL_SIM | BLOCKED: chưa có limit |
| DSP06 clipping tone / PCG | 4949 / 23260 | mẫu | MODEL_SIM | BLOCKED: chưa có limit |
| DSP06 PCG/white_006/heart SNR trước → sau | 2.696 → 2.653 | dB | MODEL_SIM | BLOCKED: chưa có limit |
| DSP06 white SNR giảm khi noise tăng, tone và PCG, hai mode | 4/4 | chuỗi | MODEL_SIM | PASS: thứ tự 0.02 > 0.06 > 0.12 |
| DSP07 tone/heart group delay tại 100 Hz | 0.936 | ms | MODEL_SIM | BLOCKED: chưa có limit |
| DSP07 PCG/heart correlation / NRMSE sau align | 0.653 / 0.758 | 1 | MODEL_SIM | BLOCKED: chưa có limit |
| DSP07 PCG/lung correlation / NRMSE sau align | 0.330 / 0.944 | 1 | MODEL_SIM | BLOCKED: chưa có limit |
| DSP07 PCG/heart độ dịch căn chỉnh | −2.125 | ms | MODEL_SIM | BLOCKED: không phải latency hệ thống |
| DSP07 PCM16 clipping trước lượng tử, tone và PCG hai mode | 0 | mẫu | MODEL_SIM | BLOCKED: chưa có limit thiết kế |
| DSP07 PCG/heart export 8 kHz | 285328 | mẫu | MODEL_SIM | PASS: Fs, dtype, số mẫu WAV đọc lại khớp |
| DSP07 chống alias tone kiểm tra 6 kHz | 0.000388 | RMS full scale | TOOL_CHECK | PASS: <0.01, assert trong entry point |

## Kiểm tra và điểm mở

- `python -m compileall -q dsp simulation/python/dsp06_07`, `git diff --check`: PASS. DSP06 có assert thứ tự SNR theo mức white noise. DSP07 assert triệt tone 6 kHz trước export 8 kHz và đọc lại WAV PCM16.
- Group delay là đạo hàm pha tại một tần số chọn trước; độ dịch waveform là tương quan với DC-only, có thể lệch chu kỳ trên tone tuần hoàn. Correlation/NRMSE so với DC-only là chỉ số hình dạng, BPF chủ ý đổi hình dạng và không có reference sạch độc lập cho PCG.
- Các run trước `20261128T122357Z_DSP06_noise_snr`, `20261128T122451Z_DSP06_noise_snr`, `20261128T122406Z_DSP07_ab_pcm16`, `20261128T122507Z_DSP07_ab_pcm16`, `20261128T122530Z_DSP07_ab_pcm16` và `20261128T122631Z_DSP07_ab_pcm16` được giữ nguyên. Chỉ hai run liệt kê ở trên dùng cho bảng actual.
- Thiếu dữ liệu phantom của T04–T06, metadata fixture và ngưỡng DSP07/T08; đánh giá chất lượng cảm biến, G2 và BLE vẫn `NOT_RUN`/`BLOCKED`.

## Đề xuất cho người tích hợp và Wave 2 tiếp theo

- `STATUS.md`: ghi DSP06/07 đã có run `MODEL_SIM`; dẫn hai run cuối, giữ T04–T06/G2 `NOT_RUN`. `SESSION_STATE.md` và checklist: thêm lệnh, hash check và giới hạn PCG. Worker không sửa các file này theo phân công.
- `decisions/DECISIONS.md`: nếu nhóm chốt quy trình, ghi cách tính SNR in-band cùng băng và chính sách PCM16 không dither/chống alias 8 kHz; hiện là đề xuất, chưa phải quyết định.
- Khi có raw phantom với metadata, chạy lại DSP06/07 trên cùng raw và source ON/OFF; đo SNR theo công thức bench của đề bài, kiểm waveform và giới hạn T08 được nhóm phê duyệt. PCG 2 kHz không thể kiểm chứng dải phổi 1–2 kHz.
