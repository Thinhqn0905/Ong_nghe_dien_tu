# Luồng làm việc

| Thư mục | Nội dung |
|---|---|
| `requirements/` | Checklist G0, mapping yêu cầu và test ID |
| `Instruction/`, `.claude/rules/` | Quy tắc phiên, phạm vi, roadmap và bằng chứng |
| `docs/` | Spec Phase 1 và contract xuất mô phỏng |
| `references/` | Datasheet, paper, nguồn upstream, sample và manifest tải |
| `simulation/python/`, `simulation/matlab/` | Mô hình cảm biến và replay, mỗi bài có entry point |
| `simulation/ltspice/` | Schematic/netlist điện, tệp model theo provenance |
| `mechanical/`, `hardware/schematic/`, `hardware/pcb_v1/` | Kích thước đo, adapter, reference schematic, PCB V1 |
| `firmware/`, `dsp/`, `app/` | Firmware ESP32-S3, thuật toán xử lý, app cuối |
| `experiments/raw/`, `experiments/processed/`, `experiments/reports/` | Capture gốc, dữ liệu dẫn xuất và báo cáo bench |
| `runs/` | Artifact mô phỏng theo run ID |
| `decisions/`, `reports/evidence/` | Quyết định, kết quả kiểm tra và bằng chứng giao phiên |

Thứ tự Phase 1: tài liệu và baseline → model cảm biến → replay DSP → mô phỏng điện → chuẩn bị phantom → kiểm tra trên fixture hoặc PCB V1.
