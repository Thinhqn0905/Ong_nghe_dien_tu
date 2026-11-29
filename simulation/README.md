# Mô phỏng Phase 1

| Thư mục | Công cụ, đầu vào và đầu ra |
|---|---|
| [`python/`](python/README.md) | Python cho mô hình cảm biến và replay DSP. Đọc JSON, WAV hoặc CSV Fig. 5, xuất CSV, WAV, PNG/PDF và manifest theo bài. |
| [`matlab/`](matlab/README.md) | MATLAB và Signal Processing Toolbox đối chiếu độc lập DSP01. Đọc cùng JSON, xuất CSV và phiên bản công cụ. |
| [`ltspice/`](ltspice/README.md) | LTspice cho SIM01–05. Đọc netlist/model, giữ `.cir/.raw/.log`, trích CSV và đồ thị. [SIM02/SIM05 Rev.B](ltspice/REVB.md) |

Bắt đầu từ test ID trong [đặc tả](../docs/01_phase1_sensor_simulation.md) và dùng entry point của nhóm. Lệnh sau kiểm parser và đối chứng RC từ gốc worktree đã có các gói Python theo [requirements](python/requirements.txt).

```powershell
python simulation/ltspice/tools/run.py self-check
```

Self-check là `TOOL_CHECK`. DSP01–07 có `MODEL_SIM`, SIM01–05 có `CIRCUIT_SIM`. Giữ các case FAIL của reset và nguồn khi đọc Rev.B. SIM06 phụ thuộc G2, nghiệm thu PDN/clock, reset và tải/nhiệt chờ PCB/bench. [Handoff SIM01–05](../reports/handoff/wave1_ltspice.md) · [Kết quả Rev.B](../reports/handoff/wave3_power-reset.md) · [Quy cách đầu ra](../docs/02_output_contract.md)

## V2 dual-path

- LTspice mô phỏng AFE analog A1 theo ma trận ANA_SIM01–07 và nguồn V2 qua các netlist `power_v2`. [Analog A1](ltspice/analog/README.md) · [Netlist power_v2](ltspice/power_v2/) · [Cách chạy nguồn](../docs/design/power/README.md)
- Python đối chứng độc lập AFE và rail 5 V. [xcheck_afe](python/xcheck_afe/README.md) · [xcheck_5v](python/xcheck_5v/run.py) · [Đối chứng 5 V](../docs/design/xcheck/5v_ana.md)
- `regress_all.py` kiểm DSP bằng tín hiệu tổng hợp. `regress_v2.ps1` chạy bộ hồi quy V2, gồm kiểm DSP, bench tổng hợp, build và CAD. [Runner DSP](python/regress_all.py) · [Runner V2](../scripts/regress.ps1) · [Cách chạy](../scripts/README.md#hồi-quy-v2)
