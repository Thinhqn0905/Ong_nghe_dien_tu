# Trạng thái dự án

| Hạng mục | Trạng thái |
|---|---|
| Baseline | [ong_nghe_dien_tu.md](ong_nghe_dien_tu.md), [cập nhật quyết định](decisions/DECISIONS.md) và [truy vết](requirements/TRACEABILITY.md) |
| Harness | Cấu hình, thư mục source, quy tắc phiên, roadmap, test plan, script kiểm workspace |
| Toolchain | Python 3.10.11 và MATLAB R2025a đã kiểm tra. LTspice 24.0.12 có thông tin đăng ký Windows, đường dẫn thực thi đã đăng ký bị thiếu |
| Nguồn | INMP441, WROOM, AP2112, OMES, tài liệu AFE và sample PhysioNet lưu cục bộ. [Danh mục và mục còn mở](references/README.md) |
| Phase 1 | Đặc tả, quy cách xuất và quy trình bench sẵn sàng. DSP01–07, SIM01–06 và T01–T10 đang NOT_RUN |
| Gate | G0–G4 đang mở. G2 cần dữ liệu phantom; SIM06 phụ thuộc G2 |
| Task kế tiếp | `SIM_INMP441_Frequency_Response` khi người dùng giao implementation |

Xem [kế hoạch Phase 1](docs/01_phase1_sensor_simulation.md) và [bằng chứng thiết lập](reports/evidence/setup_20261128/README.md).
