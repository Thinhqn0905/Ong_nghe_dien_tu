# Quyết định Mechanical V3

Hồ sơ M-W0. Áp dụng [sổ quyết định repo](../../../decisions/DECISIONS.md) khi có quyết định mới hơn. D-V3M-12 thay phần lưu CAD V2 của D-V3M-03 bằng tag.

Bản chính ghi ở `decisions/DECISIONS.md`. Worker đề xuất trong handoff, coordinator cấp số.

| ID | Quyết định | Mức |
|---|---|---|
| D-V3M-01 | Supersede một phần D-V2-02/14 **chỉ cho cấu hình B trên main revision mới**: được lắp đồng thời 01 INMP441 + 01 ICS-40730 trên hai cổng điện độc lập (hai DIN riêng). Vẫn giữ: không nối chung SD/DOUT, không harness Y, không hot-swap. Legacy V2 (một cartridge, J7 dùng chung, cấm J2 + J7 đồng thời) giữ nguyên quy trình cho main V2 hiện tại | DESIGN_ASSUMPTION · CONDITIONAL_ELECTRICAL |
| D-V3M-02 | BOM lắp máy đúng **01 INMP441 + 01 ICS-40730**. A-D, A-A, B là cấu hình lắp thay thế của cùng bộ linh kiện; dự phòng ghi riêng | Owner (prompt §1) |
| D-V3M-03 | Artifact V3 nằm ở `mechanical/adapter/`; CAD/hình V2 giữ nguyên đường dẫn làm legacy | DESIGN_ASSUMPTION |
| D-V3M-04…09 | Quyết định owner 29/11: B2 ưu tiên, tái dùng gá, sửa main schematic hiện tại, BCLK/WS chung + 2 DIN (D chốt GPIO), USB cho dual / UART cho single, ngưỡng hỏi owner. Chi tiết ở [sổ quyết định](../../../decisions/DECISIONS.md) | Owner |
