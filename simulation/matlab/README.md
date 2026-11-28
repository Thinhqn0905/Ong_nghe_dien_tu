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
