# Mô phỏng và tái lập

**Phiên bản** V2 draft 1 · **Owner** C / reviewer · **Đầu vào** SIM01–05, Rev.B/Rev.D, D35 · **Điểm mở** T01/T02, mô phỏng analog `PENDING_C1` · **Ngày** 2026-11-29

Kết quả kế thừa ở mức MODEL_SIM (CIRCUIT_SIM trong manifest gốc). ID thư mục thuộc `E:/PROJECTS/ong_nghe_dien_tu/runs/`; đọc `manifest.json`, `metrics.csv` và raw/log theo handoff nguồn. [Wave 1 và hash](../../reports/handoff/wave1_ltspice.md) · [Rev.B](../../reports/handoff/wave3_power-reset.md) · [Rev.D](../../reports/handoff/wave3_sup-discrete-sim.md)

| Ca | Thư mục run | Kết quả / giới hạn |
|---|---|---|
| SIM01 | `20261128T122559Z_SIM01_wave1` | Rail 3,29670–3,29967 V, 25/25 trong cửa sổ model. 0,852 W ở xung 500 mA/VIN 5 V; nghiệm thu nhiệt BLOCKED. |
| SIM02 RC-only | `20261128T122117Z_SIM02_wave1` | **FAIL** ramp 50 ms: 18/18 vi phạm tại biên EN thấp; margin nhỏ nhất −40,025 ms. Ramp 1 µs đạt 18/18 theo model. BOR D35 cần T01. |
| SIM03 | `20261128T122544Z_SIM03_wave1` | Đối chiếu Z phức 2/2. Kết quả phụ thuộc ký sinh giả định và thiếu target PDN. |
| SIM04 | `20261128T122333Z_SIM04_wave1` | Sáu case mô hình đường truyền. Damping và độ dài dây chờ scope/LA trên fixture thật. |
| SIM05 | `20261128T122627Z_SIM05_wave1` | **FAIL** AA steady 9/27, chuyển nguồn 18/27. USB steady 27/27 trong 3,0–3,6 V của model. |
| SIM05 Rev.B | `20261128T125736Z_SIM05_revb` | 117 PASS_IN_ENVELOPE, **7 FAIL_IN_ENVELOPE** do nhiệt, 168 OUT_OF_ENVELOPE. Behavioral dùng cho DC/dropout/ước lượng nhiệt. |
| SIM02 Rev.D | `20261128T144804Z_SIM02_revd_discrete` | HISTORY, **FAIL** nhả EN sớm ở ramp chậm, bỏ lỡ dip; xem D35 và báo cáo gốc về góc model, dữ liệu thiếu. Lượt 145653Z có raw/log một phần, thiếu manifest. |
| Analog AFE/ADC | `PENDING_C1` | Chờ netlist, model hãng/behavioral và provenance, sweep gain/bandwidth, noise, headroom/clipping, startup/rail và manifest. |

Từ gốc worktree, dùng LTspice 24.0.12 với `py -3.10 simulation/ltspice/tools/run.py self-check` rồi `py -3.10 simulation/ltspice/tools/run.py all`. Lệnh revision và tiêu chí đối chiếu ở [Rev.B](../../simulation/ltspice/REVB.md), [Rev.D](../../simulation/ltspice/REVD.md) và các handoff nguồn. Giữ từng run mới và các FAIL cũ. [Giới hạn model](../../simulation/ltspice/README.md)
