# Runner mô phỏng AFE A1

[`run.py`](run.py) sinh ca ANA_SIM01–07 từ template, chạy LTspice với model op-amp hành vi và giữ netlist, log, raw, CSV, đồ thị và manifest trong run mới. Kết quả ở mức `MODEL_SIM`; các ca vendor không hội tụ và ca clip được lưu trong [bộ bằng chứng](../../ltspice/analog/evidence/).

Chạy từ gốc worktree bằng Python 3.10. `--budget-only` chỉ tính ngân sách, không gọi LTspice. Đổi label khi lặp nhằm dễ truy vết.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/afe/run.py --label release1
```

[Tùy chọn LTspice và model](../../ltspice/analog/README.md) · [Thiết kế AFE](../../../docs/design/afe/README.md) · [Handoff Gate C1](../../../reports/handoff/v2_w1-afe.md)
