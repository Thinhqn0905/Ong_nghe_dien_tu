# ANA_SIM01–07 — A1 conditional

Chạy từ root worktree bằng Python 3.10:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/afe/run.py --label release1
```

Entry point tạo thư mục bất biến mới trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`, chép template/model, gọi `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe -b -ascii <case.cir>`, giữ `.raw/.log/.cir`, CSV và đồ thị. `a1.cir` là template, model vendor được lấy từ ZIP đã hash trong `docs/design/afe/sources.json`; không cần chép model có license vào git.

Mặc định dùng **opamp_assumed.lib / MODEL_SIM**, không phải model Microchip. `--opamp vendor` thử bản Microchip Rev.B nguyên gốc; các lần thử hiện tại không hội tụ và đã giữ log FAIL. Model thay thế chỉ hỗ trợ tính toán mạng điện, gain, loading, noise white giả định và clip; không xác minh THD, slew, ổn định hay PSRR thật. `--budget-only` xuất budget không chạy LTspice.

[`evidence/`](evidence/) chứa bảng/PNG/manifest, một `.cir/.log` đại diện cho mỗi ID và log FAIL. [Manifest](evidence/manifest.json) dẫn tới các case và raw của run gốc. [Runner Python](../../python/afe/README.md) · [Thiết kế và giới hạn AFE](../../../docs/design/afe/README.md) · [Handoff C1](../../../reports/handoff/v2_w1-afe.md)
