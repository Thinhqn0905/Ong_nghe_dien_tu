# Ống nghe điện tử Bluetooth

Prototype đồ án dùng một INMP441, ESP32-S3-WROOM-1 và BLE để thu âm tim/phổi. Điểm xuất phát là [đề bài gốc](ong_nghe_dien_tu.md). [Quyết định triển khai](decisions/DECISIONS.md) ghi cập nhật và cách đối chiếu với đề bài.

- [Trạng thái và task kế tiếp](STATUS.md)
- [Roadmap và các gate G0–G4](Instruction/Research_Roadmap.md)
- [Phase 1 và hướng dẫn kiểm tra cảm biến](docs/01_phase1_sensor_simulation.md)
- [Quy cách xuất mô phỏng và kết quả đo](docs/02_output_contract.md)
- [Nguồn tham khảo và thư viện](references/README.md)
- [Luồng thư mục và nơi đặt source](flow/README.md)

Kiểm tra cấu trúc, file tham chiếu và môi trường từ thư mục gốc.

```powershell
python scripts/check_workspace.py
```

Dùng Python cho mô hình tái lập và phân tích batch, MATLAB đối chiếu độc lập, LTspice cho netlist điện. Bắt đầu mô phỏng theo đặc tả `SIM_INMP441_Frequency_Response` khi có task implementation.
