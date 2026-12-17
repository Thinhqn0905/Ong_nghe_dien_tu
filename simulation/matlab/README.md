# Đối chiếu DSP01 bằng MATLAB

| Tệp | Vai trò |
|---|---|
| [`dsp01/dsp01.m`](dsp01/dsp01.m) | Hàm `dsp01(configPath, outputDir)` đọc JSON, tính đáp tuyến bằng biểu thức và `freqs` |
| [`configs/phase1.json`](../../configs/phase1.json) | Lưới 10–5.000 Hz, checkpoint, cutoff và tần số quy chiếu |

Lệnh độc lập dùng MATLAB R2025a và Signal Processing Toolbox, chạy từ gốc worktree trên Windows.

```powershell
$src = (Resolve-Path simulation/matlab/dsp01).Path.Replace('\','/')
$cfg = (Resolve-Path configs/phase1.json).Path.Replace('\','/')
$id = [datetime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$out = "E:/PROJECTS/ong_nghe_dien_tu/runs/${id}_DSP01_matlab_only"
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null
& 'E:/Programer/bin/matlab.exe' -batch "addpath('$src'); dsp01('$cfg','$out');"
```

Lệnh MATLAB lưu `response_matlab.csv` và `matlab_version.json`. Dùng [runner DSP01 Python](../python/README.md) để xuất bộ đối chiếu và manifest đầy đủ. Hai triển khai đã khớp trong dung sai đặc tả ở mức `MODEL_SIM`. Đáp tuyến lắp thật cần T04. [Handoff DSP01](../../reports/handoff/wave1_dsp01.md)

## Đối chiếu DSP04 và DSP02/03

Chạy từ gốc worktree với Python 3.10 và MATLAB R2025a + Signal Processing Toolbox.

```powershell
py -3.10 -B simulation/matlab/run_xcheck.py
```

Runner tạo thư mục `runs/<UTC>_DSP_MATLAB_xcheck` trong repo chính và gọi MATLAB `-batch` tại đó. MATLAB tính từ cấu hình và WAV gốc. Python chỉ mở CSV đối chiếu và các WAV replay tham chiếu sau khi MATLAB thoát. Mặc định dùng run DSP04 mới nhất. Dùng `--dsp04-run <thư-mục-run>` để cố định baseline. [Handoff DSP04 và DSP02/03](../../reports/handoff/wave3_matlab-xcheck.md)

## Thư mục con

| Thư mục | Nội dung |
|---|---|
| `dsp01/` | Đáp tuyến INMP441 (DSP01) |
| `ana_dsp/` | `ana_dsp_check.m`: kiểm DSP nhánh analog |
| `xcheck_afe/` | `xcheck_afe_check.m`: đối chiếu độ lợi và dải thông AFE với Python |
