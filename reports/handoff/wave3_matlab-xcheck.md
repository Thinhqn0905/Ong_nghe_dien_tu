# Handoff Wave 3 — Đối chiếu MATLAB theo D09

DSP04 và DSP02/03 đạt **149/149 phép đối chiếu** ở mức `MODEL_SIM`. MATLAB thiết kế hai mode Butterworth và replay ba WAV từ nguồn gốc. Runner mở kết quả Python sau khi MATLAB kết thúc. DSP04 Python đã có nhãn biên độ tuyến tính trên cả bốn panel quá độ.

## Tái lập

Chạy từ `E:/PROJECTS/ong_nghe_wt/matlab-xcheck`. Công cụ đã dùng gồm Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8, MATLAB R2025a Update 1 và Signal Processing Toolbox 25.1.

```powershell
py -3.10 simulation/python/dsp04_05/run_dsp04.py
py -3.10 -B simulation/matlab/run_xcheck.py
```

Lệnh thứ hai mặc định lấy run DSP04 mới nhất. Để tái lập đúng baseline dưới đây, truyền thêm `--dsp04-run E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T143730Z_DSP04_butterworth`. Runner gọi `E:/Programer/bin/matlab.exe -wait -logfile matlab.log -batch "addpath('source'); dsp_xcheck"` từ thư mục run mới có `job.json` và snapshot nguồn. [MATLAB](../../simulation/matlab/dsp_xcheck.m) · [Runner](../../simulation/matlab/run_xcheck.py)

| Run hoặc tập đầu vào | Vị trí trong `E:/PROJECTS/ong_nghe_dien_tu/runs/` | Đầu ra chính |
|---|---|---|
| MATLAB cuối và lần lặp | `20261128T144157Z_DSP_MATLAB_xcheck`, `20261128T144158Z_DSP_MATLAB_xcheck` | [Manifest lần lặp](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T144158Z_DSP_MATLAB_xcheck/manifest.json), `metrics.csv`, `checkpoints.csv`, `sos_comparison.csv`, `replay_comparison.csv`, `matlab_*.csv`, `comparison.pdf/png` |
| DSP04 có nhãn trục | `20261128T143721Z_DSP04_butterworth`, `20261128T143730Z_DSP04_butterworth` | `response.csv`, `transient.csv`, [hình quá độ](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T143730Z_DSP04_butterworth/transient.pdf) |
| DSP02/03 Python · PCG | `20261128T122857Z_DSP02_default`, `20261128T122911Z_DSP03_default` | FIR, WAV float32 replay và `heart_energy_loss.csv` |
| DSP02/03 Python · KAUH | `20261128T130238Z_DSP02_kauh_v3`, `20261128T130321Z_DSP03_kauh_v3` | FIR, metadata và `lung_band_energy.csv` |

Run MATLAB đầu `20261128T144008Z_DSP_MATLAB_xcheck` đạt ngưỡng. Hai run cuối bổ sung đối chiếu từng cặp tử–mẫu SOS, log MATLAB và đưa chú giải xuống dưới panel replay.

## Kết quả và cách tính

Ngưỡng đã lưu trong `source/run_xcheck.py` của run đầu trước khi có kết quả. DSP04 dùng Fs 16 kHz, prototype bậc 2, BPF bốn cực với hai SOS mỗi mode. So trực tiếp tại 20, 30, 40, 60, 100, 500, 1.000 và 2.000 Hz. Pha so theo hiệu góc modulo 360°. MATLAB lấy trễ nhóm từ đạo hàm giải tích của đáp tuyến SOS. CSV Python dùng sai phân pha đối xứng. Run Python ghi CSV đáp tuyến và hash nguồn thiết kế. Runner tái tạo SOS Python qua `bandpass_sos` sau khi kiểm hash `filters.py` và `phase1.json` với manifest DSP04. So từng section sau khi đưa `a0` và `b0` về 1, xếp theo hệ số mẫu số và so riêng gain toàn cascade. [Handoff DSP04/05](wave1_dsp04-05.md) · [Tài liệu zp2sos](https://www.mathworks.com/help/signal/ref/zp2sos.html)

| ID | Sai lệch tuyệt đối lớn nhất | Đơn vị | Ngưỡng | Mức bằng chứng | Trạng thái |
|---|---:|---|---:|---|---|
| DSP04 gain · tim 20 Hz | 1,487e−11 | dB | 1e−6 | MODEL_SIM | PASS |
| DSP04 pha · tim 20 Hz | 7,353e−11 | độ | 1e−5 | MODEL_SIM | PASS |
| DSP04 trễ nhóm · tim 30 Hz | 7,165e−8 | ms | 1e−5 | MODEL_SIM | PASS |
| DSP04 hệ số SOS, 24 giá trị | 3,331e−15 | 1 | 1e−12 | MODEL_SIM | PASS |
| DSP04 gain cascade, sai lệch tương đối | 1,265e−14 | 1 | 1e−12 | MODEL_SIM | PASS |
| DSP02 FIR Kaiser, sai lệch hệ số | 4,164e−16 | 1 | 1e−12 | MODEL_SIM | PASS |
| DSP03 replay với FIR mặc định MATLAB | 0,044322 | điểm % | 0,25 | MODEL_SIM | PASS |
| DSP03 replay với FIR Kaiser cùng đặc tả | 2,482e−7 | điểm % | 1e−4 | MODEL_SIM | PASS |
| DSP03 kiểm Parseval | 6,072e−18 | FS² | 1e−12 | MODEL_SIM | PASS |

DSP02/03 dùng `butter(1,2*pi*fc,'high','s')`, bilinear không prewarp rồi lọc causal từ state 0 tại 16 kHz. Tỷ lệ mất là `100 × (P_trước − P_sau) / P_trước`, với `P` là tổng bình phương phổ một phía trong cùng dải [lo, hi). FFT dùng cửa sổ chữ nhật toàn bản ghi, gồm quá độ đầu. Bảng dưới theo thứ tự fc **40 / 60 / 80 Hz**, lấy từ `replay_comparison.csv`.

| ID · WAV · dải | MATLAB mặc định | Python tham chiếu | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---:|---|---|---|
| DSP03 · a0001 · [20, 60) Hz | 60,983 / 76,959 / 85,227 | 60,988 / 76,963 / 85,230 | % trong dải | MODEL_SIM | PASS |
| DSP03 · a0001 · [50, 2.000) Hz | 24,905 / 41,593 / 54,817 | 24,926 / 41,628 / 54,862 | % trong dải | MODEL_SIM | PASS đối chiếu, băng gốc tới 1 kHz |
| DSP03 · DP102 · [20, 60) Hz | 64,231 / 79,285 / 86,848 | 64,233 / 79,286 / 86,849 | % trong dải | MODEL_SIM | PASS |
| DSP03 · DP102 · [50, 2.000) Hz | 26,587 / 43,439 / 56,171 | 26,592 / 43,447 / 56,181 | % trong dải | MODEL_SIM | PASS |
| DSP03 · DP1 · [20, 60) Hz | 67,822 / 81,952 / 88,744 | 67,823 / 81,952 / 88,744 | % trong dải | MODEL_SIM | PASS |
| DSP03 · DP1 · [50, 2.000) Hz | 18,889 / 31,263 / 41,077 | 18,899 / 31,278 / 41,095 | % trong dải | MODEL_SIM | PASS |

Hai WAV KAUH được chọn cùng vị trí `P L L`, một mẫu Normal và một mẫu có nhãn Asthma. `matlab_replay.csv` ghi WAV mono PCM16, nguồn Fs 2/4/4 kHz, dài 35,666/19,056/30 s, đã nội suy thành 570.656/304.896/480.000 mẫu ở 16 kHz. SHA256 của cả ba WAV khớp với các handoff nguồn và được giữ trong manifest. Riêng Python a0001 dải [50, 2.000) Hz, CSV Wave 2 chưa có hàng này. Runner tính `python_pcg_50_2000.csv` từ bốn WAV float32 của run DSP02 Python sau khi kiểm hash. Phần [1.000, 2.000) Hz chỉ chiếm khoảng 6,09e−6% công suất tham chiếu [50, 2.000) Hz trong WAV Python trước HPF. Nyquist gốc vẫn là 1 kHz. [Handoff DSP02/03 Wave 2](wave2_dsp02-03.md) · [Handoff KAUH](wave3_lung-replay.md)

`resample(x,up,1)` dùng 161 tap cho PCG và 81 tap cho KAUH. Phép đối chứng dựng FIR Kaiser β=8,6 từ đặc tả, 641 tap/900 Hz cho PCG và 1.601 tap/1.900 Hz cho KAUH, rồi truyền vào `resample`. Ví dụ tại 900 Hz, FIR mặc định PCG cho −0,66 dB và FIR Kaiser cho −6,02 dB. Với KAUH tại 1.900 Hz, hai giá trị là −2,43 và −6,02 dB. Gợn dải thông và vùng chuyển tiếp đổi trọng số năng lượng theo tần số. Thay riêng FIR trong MATLAB làm sai lệch lớn nhất giảm từ 0,044322 xuống 2,482e−7 điểm %. WAV Python lưu float32, MATLAB tính double. Gain xuất WAV KAUH 0,5 của Python triệt tiêu trong tỷ lệ trước/sau. MATLAB giữ đỉnh nội suy mặc định 1,000606 FS của hai WAV KAUH trong double. [Tài liệu resample](https://www.mathworks.com/help/signal/ref/resample.html)

## Tự kiểm

| Yêu cầu hoặc rủi ro | Cách kiểm và bằng chứng | Kết quả |
|---|---|---|
| D09 và brief §0, độc lập trước đối chiếu | `dsp_xcheck.m:1–38,41–103` chỉ đọc job, config và WAV gốc. `run_xcheck.py:288–293` chờ MATLAB thoát rồi mới đối chiếu | PASS |
| DSP04, đúng mode, bậc, chuẩn hóa và thứ tự SOS | `dsp_xcheck.m:13–34`, `run_xcheck.py:103–129`, `matlab_sos.csv` và `sos_comparison.csv`. Kiểm bốn cực/mode đều nằm trong vòng tròn đơn vị và gain tại cả bốn mép đúng −3,010300 dB trong 1e−6 dB | PASS |
| Sai dấu pha, nhầm Hz/rad hoặc mẫu/ms | Tính lại trễ nhóm từ nghiệm zero/pole của SOS xuất, lệch tối đa 2,81e−10 ms so với CSV MATLAB. Phép thử phụ `scipy.signal.group_delay` trên đa thức SOS lệch tới 5,26e−7 ms gần mép thấp, nên dùng biểu thức từ nghiệm để kiểm với ngưỡng phụ 1e−7 ms. Ngưỡng nghiệm thu DSP04 vẫn là 1e−5 ms | PASS |
| DSP02/03, sai dấu hệ số hoặc dùng prewarp ngoài đặc tả | `dsp_xcheck.m:41–48` kiểm `b,a` theo công thức đóng. Tính lại đáp tuyến phức từ `matlab_hpf.csv` tại 0/20/60/2.000/8.000 Hz, sai lệch tối đa 1,07e−14. DC bằng 0 và cả ba cực HPF ổn định | PASS |
| Sai WAV, Fs, dải hoặc mẫu số năng lượng | Hash gốc khớp handoff nguồn, so số mẫu trước/sau và hai FIR. `dsp_xcheck.m:108–121` dùng bin nửa mở. Kiểm Parseval và tính ngược 36 tỷ lệ từ FS², sai lệch tối đa 3,24e−13 điểm % | PASS |
| Datasheet và giới hạn mô hình | Đã đọc INMP441 Rev. 1.1 tr. 4 bảng 1, tr. 9 Fig. 5, tr. 13 bảng 7. Tr. 4 ghi điểm −3 dB thấp điển hình 60 Hz. Tr. 13 mô tả thêm HPF số nội bộ; mô hình replay chỉ dùng HPF bậc một cho đáp tuyến thấp, quét 40/60/80 Hz | PASS truy vết, T04–T06/G2 NOT_RUN |
| Nhãn quá độ DSP04 và kiểm trực quan | `run_dsp04.py:137`. Đã dùng MiKTeX `pdftoppm` render và mở cả 7 trang PDF đồ thị của 3 run MATLAB và 2 run DSP04, cùng 7 PNG xuất. Đã đọc chú giải, trục Hz/s/dB/độ/ms/điểm %, nhãn biên độ tuyến tính trên bốn panel và thang sai lệch | PASS |
| Brief §7 và hợp đồng đầu ra, tái lập sạch | Hai process MATLAB mới ở hai thư mục run riêng, hai lần chạy DSP04 mới. SHA256 khớp 23 input/25 output mỗi run MATLAB và 5/8 mỗi run DSP04. Các cặp lặp trùng byte 13 CSV + PNG MATLAB, 3 CSV + 2 PNG DSP04 và mọi ảnh render tương ứng | PASS |
| Brief §8, giới hạn kết luận | So lại `response.csv`, `transient.csv`, `metrics.csv` và PNG đáp tuyến với DSP04 trước sửa `20261128T143005Z_DSP04_butterworth`; cả bốn tệp trùng byte. Chưa có phép đo phantom hoặc kiểm đáp tuyến hệ thống | PASS phạm vi, đo vật lý NOT_RUN |

Datasheet đã có sẵn trong repo chính, chữ ký `%PDF` và SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` khớp catalog. [Bản PDF theo catalog R05](https://atta.szlcsc.com/upload/public/pdf/source/20260302/0362EE0C534AF925A98E012804182F4D.pdf)

## Điểm mở, tích hợp và việc tiếp theo

- Đề xuất coordinator cập nhật STATUS và SESSION_STATE với hai đối chiếu ở mức `MODEL_SIM PASS`, dẫn run `20261128T144158Z_DSP_MATLAB_xcheck` và hình quá độ mới. D09 đã bao quát cách đối chiếu, chưa có đề xuất quyết định mới.
- Kết quả áp dụng cho mô hình HPF và ba WAV qua chuỗi thu nguồn. Phần gần 2 kHz của KAUH chịu Nyquist và vùng chuyển tiếp FIR. Đánh giá cảm biến lắp thật, ghép âm, nhiễu và G2 chờ T04–T06 trên phantom theo kế hoạch.
