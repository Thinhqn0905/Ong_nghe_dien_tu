# Kiểm tra workspace · 28/11/2026

| Hạng mục | Kết quả |
|---|---|
| Workspace | `python scripts/check_workspace.py` chạy thành công. Cấu hình 16 kHz/1.024 MHz, SHA256 các nguồn đã tải và commit OMES khớp. [Log](workspace.txt) |
| Python | Đã đọc mẫu PhysioNet mono PCM16 2 kHz, chạy thử SOS trên đoạn 1 s và render canvas Agg. [Log](python.txt) |
| MATLAB | R2025a Update 1, Signal Processing Toolbox 25.1 có license. Lệnh batch gọi `butter(2,0.2)` và kiểm tra hệ số hữu hạn. [Log](matlab.log) |
| LTspice | Registry 24.0.12.0 trỏ đến executable đã thiếu. Môi trường chặn trích gói MSI vào thư mục tạm, batch chưa chạy. [Kiểm tra registry](ltspice.txt) |
| Đề bài | SHA256 trước và sau thiết lập là `478f933bb8cf3eab5f1c2ee7f25a9b7477cc4b54394609cb917f03685dbd08b5`. |

Phạm vi bằng chứng là TOOL_CHECK. Các bài Phase 1 và phép đo cảm biến giữ trạng thái NOT_RUN.
