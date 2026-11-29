# Đối chiếu độc lập AFE

[`run.py`](run.py) chạy [mô hình Python](model.py) và MATLAB để đối chiếu gain, headroom, noise, coupling và clock. [Revision nguồn](sources.json) · [Phép tính](../../../docs/design/xcheck/tinh_doi_chung_afe.md) · [So với Gate C1](../../../docs/design/xcheck/doi_chieu_C.md)

Chạy từ gốc worktree với Python 3.10 và MATLAB. Run ghi CSV, log, đồ thị và manifest ở mức `MODEL_SIM`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case baseline --matlab E:/Programer/bin/matlab.exe
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case replay --matlab E:/Programer/bin/matlab.exe
```

[Lệnh và kết quả đã bàn giao](../../../reports/handoff/v2_w1-xcheck.md)
