# Gói `bench-fw` — profile codex-D — Firmware capture I²S + công cụ phân tích bench

Mục tiêu: sẵn sàng cho T01–T06 khi có phần cứng. Đọc mục 5 `docs/01_phase1_sensor_simulation.md`, mục Bench trong `docs/02_output_contract.md`, phần firmware/I²S/BLE và quy ước tên file (§13) trong `ong_nghe_dien_tu.md`. Đối chiếu cấu hình RX ở `E:/PROJECTS/ong_nghe_dien_tu/references/upstream/omes/Code/Device/Main.c` (CC BY-SA 4.0 — chỉ tham khảo; ghi attribution nếu dùng ý tưởng).
1. `firmware/capture_i2s/`: project ESP-IDF (CMakeLists, main/, sdkconfig.defaults) cho ESP32-S3: I²S std Philips, Fs 16 kHz, slot 32 bit, mono left, BCLK 1.024 MHz; stream raw int32 qua USB-CDC/UART với header khung (magic, seq, số mẫu, CRC) để phát hiện drop. Pin đặt trong Kconfig vì pin map chưa chốt (G0). Kiểm tra `idf.py` có trên máy không; nếu thiếu ghi build BLOCKED.
2. `experiments/tools/` (Python): (a) host capture serial → raw .bin + metadata JSON theo contract; (b) unpack int32 → signed 24-bit (xác minh shift), WAV, kiểm số mẫu/gaps/overflow/clipping (T02/T03: tone 1 kHz 30 s = 480000 mẫu); (c) T04 relative amplitude so 100 Hz qua nhiều lần gắn; (d) SNR T05/T06 theo công thức trong doc (trạng thái không ước lượng được khi P_on <= P_noise).
3. Test bằng dữ liệu tổng hợp (raw giả lập có drop/clipping cố ý) — pytest hoặc assert; ghi là TOOL_CHECK, không phải bench.
4. `experiments/README.md` ngắn: quy trình thu và đặt tên file theo §13.

Phạm vi ghi: `firmware/`, `experiments/tools/`, `experiments/README.md`, `reports/handoff/`.
