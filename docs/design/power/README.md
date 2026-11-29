# Nguồn, reset và đo pin V2

[Power tree](power_tree.md) ghi tải, dự trù nhiệt, các ca ripple 5 V và ngưỡng analog đang khảo sát. [Kiểm kê nguồn](sources.json) · [Handoff nguồn](../../../reports/handoff/v2_w2-power.md)

- Digital theo D31/D32/D35/D36: cầu đo pin 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V, reset RC 10 kΩ/1 µF và brownout 2,98 V. Supervisor rời thuộc lịch sử thiết kế.
- Analog A1 dùng nguồn lab 3,30 V và 5,00 V cho bench. MCP6022 và VCC PCM1808 thuộc rail 5 V. Nguồn pin analog và ngưỡng dừng chế độ analog còn `CONDITIONAL` theo D-V2-10. [Quyết định](../../../decisions/DECISIONS.md) · [Hồ sơ nguồn V2](../../../hardware/handoff/09_power_budget.md)

Chạy từ gốc worktree với Python 3.10 và LTspice. Kết quả là `MODEL_SIM`; lặp với case mới và đối chiếu bảng kết quả trong hai manifest.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 simulation/python/power_v2/run.py --case baseline
py -3.10 simulation/python/power_v2/run.py --case replay
```
