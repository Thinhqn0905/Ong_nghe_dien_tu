# Wave 2 · DSP02–DSP03 · Replay INMP441 và dải 20–60 Hz

DSP02 replay PCG PhysioNet `a0001` ở 16 kHz qua model INMP441 bậc một. DSP03 so đáp tuyến số với analog DSP01, kiểm bằng tone và tính RMS theo dải từ WAV đã xuất. Hai run **PASS · MODEL_SIM** cho phạm vi thực thi. Nhánh mẫu phổi thật **BLOCKED** vì chưa có WAV ICBHI kèm metadata. T04–T06 và G2 cần dữ liệu phantom.

## Tái lập và đầu ra

Chạy từ gốc worktree với Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3 và Matplotlib 3.10.8. Lệnh tạo hai thư mục UTC mới trong repo chính. DSP03 dùng WAV của run DSP02 sinh cùng lần gọi.

```powershell
python simulation/python/dsp02_03/dsp02_03.py
```

| ID | Run | Đầu ra |
|---|---|---|
| DSP02 | `20261128T122857Z_DSP02_default` | [Manifest](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/manifest.json) · [Metrics](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/metrics.csv) · [Bản gốc](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/a0001_original.wav) · [Metadata nguồn](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/heart_a0001_source.json) |
| DSP03 | `20261128T122911Z_DSP03_default` | [Manifest](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/manifest.json) · [Metrics](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/metrics.csv) · [Đáp tuyến PDF](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/frequency_response.pdf) · [Tone kiểm chứng](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/tone_gain.csv) |

DSP02 xuất WAV `<tín hiệu>_before.wav` và `<tín hiệu>_fc{40,60,80}.wav`, mỗi tệp có JSON kèm SHA256, Fs, số mẫu và thang FS. WAV replay dùng IEEE float32 mono, chung thang 1,0 FS giữa các biến thể. Phổ Welch dùng Hann 8192 mẫu, overlap 4096 và scaling density. STFT dùng Hann 4096, overlap 3072, scaling spectrum và một thang màu chung trước/sau tại cutoff danh định. [Replay âm tim](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/heart_a0001_replay.pdf) · [Replay tone](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/tone_replay.pdf) · [Replay SYNTHETIC](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/lung_synthetic_replay.pdf)

Đã kiểm SHA256 của toàn bộ đầu vào và đầu ra trong hai manifest, 12 JSON đi kèm WAV replay, PNG 300 dpi và PDF mở được. Hai lần chạy cho cùng SHA256 ở cả 13 WAV, gồm bản nguồn. Phép kiểm độc lập dựng lại tín hiệu trong từng dải bằng FFT nghịch và xác nhận 68 giá trị RMS cùng ba tỉ lệ mất năng lượng 20–60 Hz.

## Nguồn và phương pháp

- `a0001.wav` của PhysioNet/CinC Challenge 2016 v1.0.0 (`training-a`, ODC-By 1.0) có 71.332 mẫu PCG PCM16 mono ở 2.000 Hz, dài 35,666 s. SHA256 `54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0` khớp danh mục công bố. Header WFDB mô tả thêm một kênh ECG nằm trong tệp `.dat` riêng. [Bộ dữ liệu](https://physionet.org/content/challenge-2016/1.0.0/) · [Header](https://physionet.org/content/challenge-2016/1.0.0/training-a/a0001.hea) · [SHA256 công bố](https://physionet.org/content/challenge-2016/1.0.0/training-a/SHA256SUMS)
- Liu và cộng sự (2016), bảng 1, bảng 4 và §2.1, xác định `training-a` là MITHSDB, thu gốc bằng ống nghe điện tử Welch Allyn Meditron ở 44.100 Hz. Công bố mô tả nguồn ở cấp tập con. WAV của Challenge đã hạ mẫu xuống 2 kHz có chống alias. Vì vậy replay chỉ có thông tin gốc tới Nyquist 1 kHz và đã mang đáp tuyến của chuỗi thu trước đó. [Công bố dữ liệu](https://pmc.ncbi.nlm.nih.gov/articles/PMC7199391/)
- `resample_poly(up=8, down=1)` với FIR low-pass đối xứng 641 tap, Kaiser β = 8,6, tần số cắt thiết kế 900 Hz ở 16 kHz, đệm 0 ở biên. FIR có dải chuyển tiếp gần Nyquist gốc và hạn chế ảnh phổ của nội suy. Dùng hệ số chuẩn hóa và timing căn giữa của SciPy. [Hệ số FIR](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122857Z_DSP02_default/resample_fir.csv)
- Tái sử dụng đáp tuyến analog, lưới và checkpoint từ `simulation/python/dsp01/dsp01.py` ở commit `427243ff701138f10a58162e9e0e7e22fdf992fd`. Dùng nguyên hàm DSP01 để làm đối chứng. Hiện thực replay lấy prototype high-pass bậc một với cutoff 40/60/80 Hz, biến đổi bilinear ở 16 kHz, không prewarp và lọc nhân quả từ trạng thái 0. Hệ số được lưu trong manifest. Sweep là khảo sát độ nhạy theo cutoff. [Handoff DSP01](wave1_dsp01.md) · [Đáp tuyến số và analog](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/response.csv)
- Tone đối chứng gồm 20/30/40/60/100/250/500/1200 Hz, mỗi tone 0,05 FS, dài 5 s. Phép đo gain bỏ 1 s đầu để lấy đoạn ổn định. Mẫu **SYNTHETIC** là nhiễu hồng trong băng 50–2000 Hz, điều chế chu kỳ 4 s, dài 24 s, PCG64 seed 20261128. Lọc băng lần nữa sau điều chế.

## Kết quả kiểm chứng

| ID | Actual | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| DSP02 · a0001 nguồn | 2.000 / 1 / 71.332 | Hz / kênh / mẫu | TOOL_CHECK | PASS · Khớp header, SHA256 khớp nguồn |
| DSP02 · Replay a0001 | 16.000 / 1 / 570.656 | Hz / kênh / mẫu | MODEL_SIM | PASS · Giữ thời lượng 35,666 s |
| DSP02 · Sai số gain FIR lớn nhất, 0–500 Hz | 0,0001431 | dB | MODEL_SIM | PASS · ≤ 0,05 dB |
| DSP02 · Đỉnh gain FIR ở dải ảnh 1.000–8.000 Hz | −89,196 | dB | MODEL_SIM | PASS · ≤ −70 dB |
| DSP03 · Sai lệch số–analog lớn nhất, 20–2.000 Hz, cả 3 cutoff | 0,0007074 | dB | MODEL_SIM | PASS · ≤ 0,01 dB |
| DSP03 · Sai số gain tone lớn nhất, 8 tone × 3 cutoff | 7,84 × 10⁻⁸ | dB | MODEL_SIM | PASS · ≤ 0,001 dB |
| DSP03 · Tỉ phần công suất SYNTHETIC ngoài 50–2.000 Hz trước model | 4,85 × 10⁻¹⁶ | phần | MODEL_SIM | PASS · ≤ 10⁻¹² |
| DSP02–DSP03 · Mẫu phổi thật | — | — | BLOCKED | BLOCKED · Thiếu WAV ICBHI kèm metadata, lần tải ghi trong repo gặp lỗi chứng chỉ |
| T04–T06 · Phantom | — | — | NOT_RUN | NOT_RUN |

### DSP03 · Gain của model số so với 100 Hz

| Cutoff (Hz) | 20 Hz (dB) | 30 Hz (dB) | 40 Hz (dB) | 60 Hz (dB) |
|---:|---:|---:|---:|---:|
| 40 | −6,345 | −3,792 | −2,366 | −0,952 |
| 60 | −8,665 | −5,655 | −3,784 | −1,675 |
| 80 | −10,156 | −6,943 | −4,842 | −2,289 |

Các giá trị mô phỏng dùng mức 100 Hz của chính từng đường đáp tuyến làm chuẩn. [Bảng gain đầy đủ](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/gain_relative_100hz.csv)

### DSP03 · RMS và phần năng lượng âm tim bị mất

RMS tính từ rFFT một phía chuẩn Parseval trên toàn WAV, cửa sổ chữ nhật và bin thuộc `[low, high)`. CSV có các dải 0–20, 20–60, 60–100, 100–500 và 500–1.000 Hz. Tone và mẫu phổi tổng hợp có thêm dải 1.000–2.000 Hz. So sánh giữ thời lượng và thang FS, gồm quá độ khởi động. [RMS tất cả các dải](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/band_rms.csv)

| Tín hiệu, dải 20–60 Hz | RMS trước (FS) | RMS ở fc 40 Hz (FS) | RMS ở fc 60 Hz (FS) | RMS ở fc 80 Hz (FS) |
|---|---:|---:|---:|---:|
| Tone | 0,061237 | 0,036242 | 0,027443 | 0,021764 |
| PCG a0001 | 0,018503 | 0,011557 | 0,008881 | 0,007111 |
| Âm phổi SYNTHETIC | 0,018122 | 0,014645 | 0,012238 | 0,010264 |

Trước model, **70,96%** năng lượng của a0001 trong miền `[0, 1000)` Hz nằm ở `[20, 60)` Hz. Các tỉ lệ dưới đây lấy phần chênh lệch năng lượng của riêng dải 20–60 Hz, chia lần lượt cho năng lượng ban đầu trong dải đó và năng lượng ban đầu trong toàn miền gốc của PCG. [CSV năng lượng](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122911Z_DSP03_default/heart_energy_loss.csv)

| ID | Cutoff (Hz) | Mất so với năng lượng ban đầu 20–60 Hz (%) | Phần mất so với năng lượng ban đầu 0–1.000 Hz (%) | Mức bằng chứng | Trạng thái |
|---|---:|---:|---:|---|---|
| DSP03 · a0001 | 40 | 60,99 | 43,28 | MODEL_SIM | REPORTED |
| DSP03 · a0001 | 60 | 76,96 | 54,62 | MODEL_SIM | REPORTED |
| DSP03 · a0001 | 80 | 85,23 | 60,48 | MODEL_SIM | REPORTED |

## Điểm mở và đề xuất bàn giao

- **STATUS / SESSION_STATE / Session_Checklist** ghi DSP02 và DSP03 PASS ở mức MODEL_SIM cho a0001, tone và SYNTHETIC, kèm hai manifest. Ghi ICBHI BLOCKED và T04–T06 NOT_RUN. G2 tiếp tục mở.
- **DECISIONS** đề xuất ghi vào D14 quy ước bảo toàn thang FS giữa các WAV, lưu bộ lọc nội suy và báo cụ thể mẫu số của phần trăm mất năng lượng. Kết quả là của một bản PCG qua model, phụ thuộc chuỗi thu và tái lấy mẫu của bộ dữ liệu.
- **Wave 2** có thể dùng `*_before.wav` và `*_fc60.wav` cho DSP04–05 để so A/B trên cùng PCG. Bổ sung WAV hô hấp thật có nguồn, Fs, kênh và SHA256 để chạy lại nhánh còn thiếu. Dùng điểm 100 Hz và T04–T06 với nguồn phantom đã xác minh trước khi quyết định G2.
