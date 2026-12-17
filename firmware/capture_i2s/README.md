# capture_i2s (project ESP-IDF)

Cách chọn preset, build và định dạng frame xem ở [firmware/README.md](../README.md).

| Đường dẫn | Nội dung |
|---|---|
| `sdkconfig.defaults` | Cấu hình chung cho ESP32-S3 |
| `sdkconfig.defaults.<preset>` | Preset backend: `ics43434` (mặc định), `pcm1808`, `dual`, `ble`, `bench_ft2r`, `inmp441` (legacy) |
| `main/capture.c`, `capture_backend.c`, `capture_profile.c` | Vòng thu một backend, cấu hình I²S và stream qua USB Serial-JTAG hoặc UART1 |
| `main/capture_dual*.c` | Thu song song mic số và PCM1808, đóng gói frame `I2S5` |
| `main/ble_stetho.c`, `capture_ble_app.c` | BLE GATT `57E70001..0004` |
| `main/dsp_sos.c` | Lọc Butterworth SOS cho chế độ tim/phổi |
| `main/battery_adc.c`, `battery_state.c` | Đo VBAT (GPIO1, 160k/51k) và máy trạng thái pin |
| `main/Kconfig.projbuild` | Toàn bộ tùy chọn `CONFIG_CAPTURE_*` |
| `tests/build_gate_d.ps1` | Gate D: build các preset và kiểm macro/symbol |
| `tests/check_*.c`, `*_fixture.c` | Test chạy trên máy tính (C11) cho logic pin, DSP và frame |
