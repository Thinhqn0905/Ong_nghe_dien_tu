# Gói `dsp01` — profile default — DSP01 SIM_INMP441_Frequency_Response

Thực hiện đầy đủ mục 2 của `docs/01_phase1_sensor_simulation.md`.
- Python: `simulation/python/dsp01/` (entry point). MATLAB: `simulation/matlab/dsp01/` (chạy độc lập bằng `matlab -batch`). Hai bên tự tính từ `configs/phase1.json`, không đọc kết quả của nhau; chỉ bước so sánh đọc CSV hai bên.
- Mô hình H(s)=s/(s+2*pi*fc), fc=60 Hz; tính theo hai cách độc lập (biểu thức biên độ và hàm truyền phức `scipy.signal.freqs` / `freqs` MATLAB). Lưới log 10–5000 Hz + các checkpoint tường minh.
- Kiểm: mốc -10.000/-5.119/-3.010/-1.335 dB tại 20/40/60/100 Hz (expected tự suy độc lập từ công thức, ghi DERIVED), |Python-MATLAB| <= 0.01 dB toàn lưới, đơn điệu tăng; cột relative_to_100hz_db.
- Sweep cutoff 40/60/80 Hz (khảo sát, không phải tolerance hãng).
- Đầu ra: `response.csv`, `checkpoints.csv`, `metrics.csv`, `frequency_response.png` (300 dpi) + `.pdf` có panel phóng to 20–60 Hz, `manifest.json` (MODEL_SIM). Thêm tham số tùy chọn đường dẫn `datasheet_fig5_points.csv` để overlay khi gói `fig5` (codex-A) xong — không tự số hóa.
- Đọc phụ: datasheet INMP441 trang 9/13 chỉ để ghi giả định.

Phạm vi ghi: `simulation/python/dsp01/`, `simulation/matlab/dsp01/`, `reports/handoff/`.
