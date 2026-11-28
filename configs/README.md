# Cấu hình Phase 1

| Tệp | Vai trò |
|---|---|
| [`phase1.json`](phase1.json) | Baseline cho thu I²S, dải DSP, lưới đáp tuyến, nguồn và commit OMES |

DSP01 Python và MATLAB đọc cùng tệp JSON. Giá trị danh định gồm Fs 16.000 Hz, hai slot 32 bit, kênh trái, BCLK 1.024.000 Hz và chuẩn hóa đáp tuyến tại 100 Hz. Dùng [kiểm workspace](../scripts/README.md) để kiểm các quan hệ và miền giá trị, hoặc [chạy DSP01](../simulation/python/README.md) để xuất cấu hình chụp lại, CSV, đồ thị và manifest.

Các kiểm tra cấu hình ở mức `TOOL_CHECK`. Đáp tuyến từ cấu hình là `MODEL_SIM`. Các cutoff 40/60/80 Hz là kịch bản khảo sát. Xác nhận đáp tuyến trên phantom ở T04 và dùng T04–T06 cho G2. [Đặc tả](../docs/01_phase1_sensor_simulation.md) · [D09–D18](../decisions/DECISIONS.md)
