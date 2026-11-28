# Review Wave 3 — DSP03/06/07

Ngày 2026-11-28. Phạm vi: kiểm chứng code và artifact đã merge, bổ sung 4 PCG để có 5 bản ghi `training-a`. Mã nguồn đối chiếu: `simulation/python/dsp02_03/dsp02_03.py` tại commit `bb42222777efc62f9cdf9a6af7361b8b7e3777c3`; `simulation/python/dsp06_07/{common.py,run_dsp06.py,run_dsp07.py}` tại `5bda53c76dc36dde0efc3f4d28056863ea422512`; `dsp/stetho_dsp/filters.py` tại `dc7242bf81864382b42a72a903d17f80d4144208`. Chỉ import bộ lọc của dự án; không sao chép code từ `references/upstream/`.

## Bằng chứng và phương pháp

- Run kiểm chứng: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T124510Z_DSP_VERIFY_wave3/`. Run đầu `20261128T124429Z_DSP_VERIFY_wave3` được giữ; run sau bổ sung kiểm PCM16 8 kHz và group delay. Mỗi run có `manifest.json`, `metrics.csv`, log, hash nguồn/đầu ra.
- Đọc lại 47 đầu ra theo SHA256 trong ba manifest DSP03/06/07. Tính lại 48 SNR DSP06 từ `components.npz` bằng `scipy.signal.periodogram` (boxcar, không detrend, one-sided, scaling spectrum) và lọc SOS one-shot. Đối chiếu 12 WAV DSP07 với lượng tử `round(clip(x, ±1) × 32767)` và metadata clipping. Tính group delay qua `scipy.signal.group_delay(sos2tf(...))`.
- Năm WAV PCG mono PCM16 2 kHz lấy từ [PhysioNet Challenge 2016 v1.0.0](https://physionet.org/content/challenge-2016/1.0.0/), license ODC-By 1.0; hash đối chiếu [SHA256SUMS chính thức](https://physionet.org/content/challenge-2016/1.0.0/training-a/SHA256SUMS). Danh mục tải có SHA256 `a6aa9aa0785f72984fb50969da2634db3edab18347cf8b1f1a0379d537620a08`. Bốn file mới nằm ở `E:/PROJECTS/ong_nghe_dien_tu/references/samples/physionet_2016/`; `a0001` đã có. Không đưa dữ liệu vào git.
- Tăng mẫu 2→16 kHz với FIR 641 tap, cutoff 900 Hz, Kaiser β=8,6 theo DSP02; qua HPF bậc một analog fc 60 Hz biến đổi bilinear và `lfilter` zero-state theo DSP03. Năng lượng là tổng phổ một phía trên toàn WAV, cửa sổ chữ nhật, bin `[20,60)` Hz; tổng tham chiếu `[0,1000)` Hz. So cùng thang full scale, không chuẩn hóa từng output.

## Kết quả

| ID | Actual | Đơn vị | Mức | Trạng thái |
|---|---:|---|---|---|
| V03/06/07 hash đầu ra | 47/47 | file | TOOL_CHECK | PASS |
| V06 SNR tính lại, sai lệch tối đa | 3,55e-15 / 48 chỉ số | dB | MODEL_SIM | PASS, công thức tái lập |
| V07 PCM16 sai lệch tối đa | 0 / 12 WAV | LSB | TOOL_CHECK | PASS |
| V07 group delay sai lệch tối đa | 2,29e-9 | ms | MODEL_SIM | PASS |
| V03 a0001 mất năng lượng 20–60 Hz, fc 60 | 76,9625 | % của năng lượng ban đầu trong dải | MODEL_SIM | REPORTED |
| V03 a0001 phần mất so tổng 0–1.000 Hz ban đầu | 54,6157 | % | MODEL_SIM | REPORTED |
| V03 năm PCG: mức mất trong dải 20–60 Hz | 72,9569–81,7224 | % | MODEL_SIM | REPORTED |
| Phổi thật | — | — | BLOCKED | API tải Mendeley trả HTTP 403; chưa có WAV + hash |

Giá trị 76,96% là tỷ lệ **năng lượng trong dải 20–60 Hz** bị mất của một PCG qua mô hình HPF. Biên độ RMS dải đó còn `0,480` lần ở a0001; năng lượng mất của dải tương ứng `54,62%` tổng năng lượng PCG gốc `[0,1000)` Hz. Ba đại lượng có mẫu số khác nhau, không đồng nghĩa mức suy hao toàn bộ âm tim. Bảng năm mẫu chi tiết nằm ở `heart_samples.csv`; năm bản ghi cùng tập `training-a`, không đại diện toàn Challenge. Dữ liệu PCG đã qua thiết bị thu và hạ mẫu của nguồn công bố; kết quả không phải đặc tính vật lý của INMP441, adapter hoặc phantom.

## Review DSP06/07

- DSP06 dùng `10 log10(P_signal/P_error)` trong cùng băng, cùng khoảng thời gian sau khi bỏ 0,25 s đầu. `signal` là tone hoặc PCG sạch giả định; `error` là hỗn hợp trừ signal, ở clipping có cả méo phi tuyến. `snr_after` lấy hiệu hai luồng đều qua BPF; công thức nội tại đúng với reference mô phỏng. Không dùng công thức T05/T06 `10 log10((P_on−P_noise)/P_noise)` vì chưa có cặp source ON/OFF thực. `seed=20261128`; noise trong `components.npz` và các trường hợp clipping tái lập được. Ví dụ `pcg/white_006/heart` giảm từ 2,696 xuống 2,653 dB; lọc không bảo đảm tăng SNR trong mọi case.
- FFT dùng cửa sổ chữ nhật, có spectral leakage phụ thuộc độ dài; phép đối chiếu dùng đúng bin và được tính lại. Bỏ 0,25 s loại một phần transient đầu nhưng không chứng minh đoạn còn lại hoàn toàn steady-state. Bộ lọc SOS causal có state liên tục theo block 257; phép đối chiếu one-shot khớp SNR trong sai số máy.
- DSP07 dùng cùng raw 16 kHz; DC-only trừ mean toàn file. Group delay tại 100 Hz tim là 0,93644 ms; tại 500 Hz phổi là 0,15967 ms. Độ dịch cross-correlation của PCG tim `−2,125 ms`, PCG phổi `+17,8125 ms`; tone tuần hoàn có dịch khoảng `−10 ms`. Đó là căn hình dạng trong cửa sổ ±100 ms sau trim, có thể chọn đỉnh chu kỳ khác; không phải latency hệ thống. Correlation/NRMSE so với DC-only không có clean reference độc lập cho PCG.
- WAV PCM16 mono dùng cùng scale 32767, round-to-nearest, saturate, không dither. Metadata ghi peak và số mẫu vượt ±1 trước lượng tử. Cả 12 WAV 16/8 kHz khớp từng mẫu; không có clipping trước lượng tử trong DSP07 hiện tại. Export 8 kHz qua `resample_poly(1,2)` có kiểm tone alias 6 kHz, nhưng PCG nguồn 2 kHz không kiểm được vùng phổi 1–2 kHz. Các chỉ số hiệu năng chưa có limit phê duyệt: giữ `BLOCKED` cho kết luận đạt hiệu năng.

Không thấy lỗi tính toán cần sửa trong `dsp/` hoặc `simulation/python/dsp0*/`. Không dùng inverse filter bù suy hao mặc định. D18 và G2 giữ nguyên đến khi có T04–T06 trên phantom. Nguồn phổi hợp pháp đã thử: [KAUH/Mendeley Data v3](https://data.mendeley.com/datasets/jwyy9np4gv/3), license CC BY 4.0, thu bằng Littmann 3200 tại thành ngực; `https://api.data.mendeley.com/datasets/jwyy9np4gv/files?version=3` trả 403 trong môi trường này. Không tải từ mirror thiếu điều khoản và hash.
