# Wave 1 · DSP01 · Đáp tuyến INMP441

**Đối chiếu Python–MATLAB PASS ở mức MODEL_SIM.** Hai chương trình đọc cùng cấu hình JSON và tự tính đáp tuyến bằng biểu thức biên độ và hàm truyền phức `freqs`. Bước so sánh đọc hai CSV độc lập. Lưới gồm 601 điểm log và các checkpoint tường minh, cho 611 tần số duy nhất từ 10 đến 5000 Hz. Mỗi tần số có bốn kết quả cho mỗi cutoff khảo sát 40/60/80 Hz.

## Chạy lại

Từ worktree, chạy profile mặc định hoặc truyền thêm CSV đã số hóa từ gói fig5. Mỗi lệnh tạo thư mục UTC mới trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8 và MATLAB R2025a Update 1 với Signal Processing Toolbox 25.1 là các phiên bản đã chạy.

```powershell
python simulation/python/dsp01/dsp01.py
$fig5 = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121758Z_DSP01_fig5digitize/datasheet_fig5_points.csv'
python simulation/python/dsp01/dsp01.py --case fig5_overlay --fig5-csv $fig5
```

Hàm MATLAB `dsp01(configPath, outputDir)` chạy độc lập với `matlab -batch` và xuất `response_matlab.csv` cùng `matlab_version.json`. Lệnh bên dưới chạy riêng phần MATLAB vào một thư mục mới. Lệnh Python ở trên tạo trọn bộ log, biểu đồ, CSV đối chiếu và manifest.

```powershell
$src = (Resolve-Path simulation/matlab/dsp01).Path.Replace('\','/')
$cfg = (Resolve-Path configs/phase1.json).Path.Replace('\','/')
$id = [datetime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$out = "E:/PROJECTS/ong_nghe_dien_tu/runs/${id}_DSP01_matlab_only"
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null
& 'E:/Programer/bin/matlab.exe' -batch "addpath('$src'); dsp01('$cfg','$out');"
```

## Run và kết quả

- Mặc định `20261128T122023Z_DSP01_default`. Fig. 5 ở trạng thái NOT_RUN vì lệnh này để trống đầu vào tùy chọn. [Manifest](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122023Z_DSP01_default/manifest.json)
- Overlay `20261128T121952Z_DSP01_fig5_overlay`. Đã đối chiếu SHA256 của CSV và PDF với metadata từ gói fig5. [Manifest](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121952Z_DSP01_fig5_overlay/manifest.json) · [PDF vector](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121952Z_DSP01_fig5_overlay/frequency_response.pdf) · [CSV đối chiếu hãng](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121952Z_DSP01_fig5_overlay/fig5_comparison.csv)
- Hai manifest lưu lệnh thực thi, phiên bản, SHA256, bản sao cấu hình và source chạy. Đã xác minh lại hash, các CSV, PNG 3300 × 1350 ở 300 dpi và PDF vector. [Checkpoints](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122023Z_DSP01_default/checkpoints.csv) · [Metrics](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122023Z_DSP01_default/metrics.csv)

| ID | Giá trị actual | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| DSP01 · 60 Hz cutoff, checkpoint 20 Hz | −10,000 | dB | MODEL_SIM | PASS |
| DSP01 · 60 Hz cutoff, checkpoint 40 Hz | −5,119 | dB | MODEL_SIM | PASS |
| DSP01 · 60 Hz cutoff, checkpoint 60 Hz | −3,010 | dB | MODEL_SIM | PASS |
| DSP01 · 60 Hz cutoff, checkpoint 100 Hz | −1,335 | dB | MODEL_SIM | PASS |
| DSP01 · 10 checkpoint, sai lệch tối đa so với expected DERIVED | 2,44 × 10⁻¹⁵ | dB | MODEL_SIM | PASS, ≤ 10⁻¹⁰ dB |
| DSP01 · Sai lệch Python–MATLAB tối đa, toàn lưới và ba cutoff | 3,55 × 10⁻¹⁵ | dB | MODEL_SIM | PASS, ≤ 0,01 dB |
| DSP01 · Bước tăng gain nhỏ nhất trên 12 đường | 4,85 × 10⁻⁷ | dB | MODEL_SIM | PASS, > 0 dB |
| DSP01 · Fig. 5, số điểm đối chiếu | 206 | điểm | MODEL_SIM | REPORTED |
| DSP01 · Fig. 5, dải đối chiếu | 20,08–5000 | Hz | MODEL_SIM | REPORTED |
| DSP01 · Fig. 5, chênh lệch tuyệt đối lớn nhất tại 20,08 Hz | 1,261 | dB | MODEL_SIM | REPORTED |
| DSP01 · Fig. 5, RMSE trên các điểm số hóa trong lưới | 0,265 | dB | MODEL_SIM | REPORTED |
| T04–T06 · Đáp tuyến và phantom | — | — | NOT_RUN | NOT_RUN |

Các checkpoint trong bảng lấy từ đường biểu thức biên độ Python và quy chiếu mức tiệm cận 0 dB. Expected trong `checkpoints.csv` được tính riêng bằng `−10 log10(1 + (fc/f)²)`. Tại cutoff 60 Hz, gain tương đối so với 100 Hz là −8,665 dB tại 20 Hz và −1,675 dB tại 60 Hz. Hai cutoff khảo sát 40/80 Hz cho lần lượt −6,345/−10,156 dB tại 20 Hz và −0,952/−2,289 dB tại 60 Hz. Các giá trị này lấy từ `response.csv`. Sweep chỉ khảo sát độ nhạy theo cutoff.

## Nguồn và điểm mở

- DS-INMP441-00 Rev.1.1, trang 9, Fig. 5 là đáp tuyến đo điển hình. Gói fig5 tách đường vector từ PDF, với sai số đọc ước lượng 0,2 dB và 4,2% theo tần số. Metadata ghi phạm vi nguồn 20,08–17688,961 Hz và việc trang 9 thiếu Fs, SPL, gá đo và số mẫu. Hai đường được đưa về 0 dB tại 100 Hz trước khi so. Nội suy theo log(Hz) trong dải có mẫu. Đồ thị đánh dấu ngoại suy mô hình dưới 20,08 Hz, nên checkpoint 20 Hz chỉ có giá trị mô hình. Chênh lệch Fig. 5 được báo theo mô tả vì đặc tả chưa đặt ngưỡng nghiệm thu. [Metadata số hóa](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121758Z_DSP01_fig5digitize/datasheet_fig5_metadata.json)
- Trang 13 nêu điểm −3 dB tự nhiên của MEMS ở 60 Hz và HPF số −3 dB tại 3,7 Hz với Fs danh định 48 kHz. Tại Fs 16 kHz, các tần số DERIVED theo quy luật tỉ lệ là 1,233 Hz cho HPF số −3 dB, 6768 Hz cho mép passband LPF và 8000 Hz cho LPF −6 dB. Các tham số bộ lọc số được ghi riêng khỏi `H(s)`. [Datasheet cục bộ](E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/INMP441.pdf)

## Đề xuất cập nhật và Wave 2

- **STATUS/SESSION_STATE** ghi DSP01 đối chiếu hiện thực PASS (MODEL_SIM), Fig. 5 REPORTED trong dải số hóa giao với mô hình, kèm hai manifest. G2 vẫn mở để chờ T04–T06.
- **DECISIONS** bổ sung vào D14 quy ước dùng CSV có provenance, quy chiếu 100 Hz, công bố miền đối chiếu và vùng ngoại suy. Giữ cutoff 40/60/80 Hz là các kịch bản khảo sát.
- **Wave 2** dùng cutoff danh định 60 Hz cho DSP02, kiểm Fs và nguồn WAV trước replay. Dùng output sweep cho DSP03. Wave bench giữ chuẩn 100 Hz cho T04, lưu đáp tuyến của nguồn kích và thực hiện T04–T06 trên phantom trước G2.
