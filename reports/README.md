# Báo cáo, bàn giao và review

| Thư mục | Vai trò |
|---|---|
| [`handoff/`](handoff) | Phạm vi gói, lệnh tái lập, run, chỉ số và điểm mở |
| [`review/`](review) | Review độc lập, thử lại entry point và finding |
| [`evidence/setup_20261128/`](evidence/setup_20261128/README.md) | Log kiểm môi trường và smoke test ban đầu |

Bắt đầu từ test ID trong trạng thái (`STATUS.md`, local), mở handoff theo wave và tên gói, rồi tra manifest trong thư mục run cục bộ. Dùng lệnh tái lập và yêu cầu công cụ trong chính handoff. Đầu vào là log, raw, metrics và kết quả review. Đầu ra là kết luận có mức bằng chứng và đề xuất điều phối. Giữ các giới hạn và trạng thái của từng phép thử khi trích dẫn.

Các nhóm hiện có gồm [kiểm DSP](review/wave3_dsp_verify.md), [LTspice Rev.B](handoff/wave3_power-reset.md), [build và host bench](handoff/wave3_bench-fw.md), [CAD phantom](handoff/wave3_mech-phantom.md) và [schematic](handoff/wave3_sch-redraw.md). Kết quả công cụ và mô phỏng cần được nối tiếp bằng T01–T07 khi có phần cứng và fixture. Quy tắc bằng chứng (`Instruction/Evidence_Integrity.md`, local)

## Thư mục con

| Thư mục | Nội dung |
|---|---|
| `handoff/` | Báo cáo bàn giao theo wave (V1–V4); `v3_process/` chứa audit baseline, quyết định thiết kế và task graph của V3 |
| `review/` | Review độc lập các wave |
| `evidence/` | Bằng chứng tổng hợp có hash |

Báo cáo kiểm chứng PCB v1 nằm ở [hardware/pcb_v1/review](../hardware/pcb_v1/review/SUMMARY.md).
