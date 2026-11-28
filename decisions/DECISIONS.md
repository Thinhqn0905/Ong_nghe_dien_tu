# Nhật ký quyết định

| ID | Quyết định | Nguồn/trạng thái |
|---|---|---|
| D09 | MATLAB, Python và LTspice là bộ công cụ mô phỏng. Python chính, MATLAB đối chiếu và LTspice mô hình điện | Chỉ đạo phiên thiết lập |
| D10 | Phase 1 bắt đầu kiểm tra cảm biến và chuẩn bị mô phỏng. Giữ các gate G0–G4 của đề bài | Chỉ đạo phiên thiết lập |
| D11 | Dùng nhóm ID SIM01–06 cho điện và DSP01–07 cho cảm biến/DSP, có bảng đối chiếu ID cũ | Áp dụng bảng mới người dùng gửi |
| D12 | SIM05 khảo sát chọn nguồn 3×AA alkaline/USB và giới hạn pin của V1 | Bám mục 6.4 của đề bài. Mạch sạc thuộc phạm vi nâng cấp nếu baseline pin đổi |
| D13 | OMES pin theo commit và giữ ở khu tham khảo | Xác minh từ bản clone, chưa dùng code upstream trong source của dự án |
| D14 | Dạng đầu ra mặc định là CSV, PNG, PDF vector và run manifest. Dùng đầu ra số hóa từ Fig.5 kèm provenance khi task DSP01 triển khai | Quy ước Phase 1 để so sánh mô hình và đo đạc |

Các quyết định D01–D08 nằm trong mục 13 của đề bài. Mốc 16 kHz, một kênh trái, INMP441 ưu tiên và ESP32-S3-WROOM-1-N8R8 dự kiến theo đề bài. Xác nhận mẫu và G0 trước khi đóng pin map/footprint.
