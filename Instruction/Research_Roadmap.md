# Roadmap đồ án

| Mốc | A chủ trì | B chủ trì | Đầu ra để chuyển mốc |
|---|---|---|---|
| P0 Phạm vi và tài liệu | Đối chiếu yêu cầu giảng viên, loại board và breakout | Chốt danh mục nguồn và dataset | G0 xác nhận WROOM, số cảm biến, breakout/fixture; tách việc mô phỏng khỏi quyết định mua/in |
| P1 Kiểm tra cảm biến và mô phỏng | Kiểm hàng, đo port/adapter và chuẩn bị phantom; SIM01–05 theo điều kiện | DSP01–07, plan capture và I²S decode | Model INMP441 có manifest và đối chiếu MATLAB; nguồn/reset có baseline mô hình; sẵn quy trình T02–T07 |
| P2 Reference schematic và review | Sơ đồ nguồn, MCU, mic, USB; pin map, footprint, selector nguồn | Kiểm hợp đồng I²S và đường export | G1 schematic/ERC, review nguồn và bench khả thi |
| P3 PCB V1 | Tự chế tạo/hàn; đo rail, EN, pin và logic analyzer | Chuẩn bị firmware thu raw và capture host | T01–T03; log VIN/3V3, BCLK/WS/SD, tone và mẫu |
| P4 Chọn cảm biến | Chuẩn hóa fixture và so adapter | T04–T07, phân tích âm tim/phổi và độ lặp | G2 trên phantom. Đo và sửa ghép âm/nguồn/clock trước nhánh dự phòng |
| P5 DSP | Đối chiếu nhiễu nguồn và lắp cơ | Lọc causal SOS, FFT/STFT, SNR, đối chiếu raw và replay | G3 dựa vào T08 và kết quả điện/âm đo thực tế |
| P6 BLE, app, báo cáo | Đo nguồn, nhiệt, pin | PCM16, GATT, seq/drop, app của nhóm, latency | T09–T10/G4, demo và hồ sơ đầy đủ |

Nếu fixture được phép, thực hiện T02–T07 sớm trong P1. Khi chỉ có PCB V1 hợp lệ, thực hiện sau bring-up. Task đầu tiên khi bắt đầu implementation là `SIM_INMP441_Frequency_Response`, sau đó DSP replay, nguồn/reset, chuẩn bị ghép âm. Theo dõi backlog ở [NeedtoDo.md](NeedtoDo.md).

Dàn ý báo cáo: yêu cầu và công trình liên quan → kiến trúc và lựa chọn cảm biến → phương pháp mô hình và phantom → thiết kế điện/cơ/I²S → kết quả đáp tuyến, SNR, độ lặp → DSP A/B và BLE → chi phí, giới hạn, source tái lập.
