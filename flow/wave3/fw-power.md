# Gói `fw-power` — profile codex-D — Firmware: đo pin, xử lý pin yếu, tắt Wi-Fi (D23–D26, D28)

Đọc `decisions/DECISIONS.md` D23–D28 (quyết định người dùng, bắt buộc theo đúng). Tiếp tục trên code đã merge `firmware/capture_i2s/` (đọc `reports/handoff/wave3_bench-fw.md`).
1. **Đo VBAT (D23):** GPIO1 = ADC1_CH0, cầu chia 120 kΩ/47 kΩ (hệ số 47/167), atten 6 dB, dùng ESP-IDF v6.1.1 `adc_oneshot` + `adc_cali` (curve fitting nếu chip hỗ trợ, fallback và báo rõ nếu không). Chờ ≥ 20 ms sau khởi động trước lần đọc đầu; lấy trung bình nhiều mẫu; đổi ra mV VBAT. Hằng số đặt trong Kconfig.
2. **Ngưỡng và trạng thái (D24, D26):** > 4.0 V NORMAL; 3.9–4.0 V WARN; < 3.9 V STOP. Debounce (N lần đọc liên tiếp) + hysteresis cho phép về NORMAL. Khởi động: chỉ cho thu khi VBAT đủ. Đang thu mà xuống STOP → dừng I²S/stream, gửi thông báo trạng thái qua UART (khung riêng hoặc trường trong header, cập nhật parser `experiments/tools/` tương ứng), **không tự thu lại** cho tới khi reset/thay pin. Ghi rõ: trạng thái trong RAM mất khi MCU reset — đó là giới hạn đã biết (C07 = PENDING_HARDWARE).
3. **Tắt Wi-Fi (D25):** đảm bảo Wi-Fi không được khởi tạo/link (sdkconfig.defaults), BLE để phase sau (không thêm BLE ở gói này).
4. **Pin map (D28):** đối chiếu Kconfig với D28 (SCK 4, WS 5, SD 6, ADC 1, UART1 TX 17, console 43/44); tránh GPIO0/3/45/46, 35–37.
5. **Kiểm:** clean build ESP-IDF v6.1.1 (`$env:IDF_TOOLS_PATH='E:\Espressif\tools'; $env:PIP_CONFIG_FILE='nul'; . E:\Espressif\esp-idf-v6.1.1\export.ps1`) → BUILD_PASS, run `<ts>_TOOL_CHECK_fw_power` có manifest + SHA256 binary. Logic ngưỡng/debounce/hysteresis tách thành hàm C thuần và test trên host (biên dịch bằng gcc/clang nếu có, hoặc mô phỏng tương đương bằng Python có test cùng bảng ca) với các ca: đúng biên 3.9/4.0 V, dao động quanh biên, sụt rồi hồi áp (phải không tự thu lại). Chạy lại `python experiments/tools/check_bench.py`.
Mức bằng chứng tối đa: BUILD_PASS / TOOL_CHECK. Không có HARDWARE_TEST.

Phạm vi ghi: `firmware/`, `experiments/tools/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_fw-power.md`.
