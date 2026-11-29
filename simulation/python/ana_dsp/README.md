# Mô hình DSP nhánh analog

| Entry point | Kết quả |
|---|---|
| [`digitize.py`](digitize.py) | ANA_DSP01, số hóa DS-000139 Rev. 1.1 trang 7 Hình 3 từ PDF local |
| [`check_matlab.py`](check_matlab.py), [`model.py`](model.py) | ANA_DSP02, đối chiếu đáp tuyến HPF giả định bằng Python và MATLAB |
| [`integrate_afe.py`](integrate_afe.py) | ANA_DSP03, kiểm hash và ghép transfer/noise từ bộ bằng chứng Gate C1 |

Chạy từ gốc worktree. Các lệnh dùng nguồn local hoặc artifact đã merge tương ứng và ghi run riêng. [Nguồn, đơn vị và kết quả](../../../docs/design/dsp/README.md) · [Handoff S05/ANA_DSP03](../../../reports/handoff/v2_w2-fix-s05.md)

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/ana_dsp/digitize.py
py -3.10 simulation/python/ana_dsp/check_matlab.py
py -3.10 simulation/python/ana_dsp/integrate_afe.py
```

[`afe_profile.json`](afe_profile.json) là profile xấp xỉ cho regression. Đối chiếu transfer phức và noise từng dải bằng ANA_DSP03 ở mức `MODEL_SIM`. [Hợp đồng regression](../../../docs/design/dsp/regression_contract.md)
