# Firmware thu I²S

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`capture_i2s/`](capture_i2s) | Dự án ESP-IDF đích `esp32s3` |
| [`main/capture.c`](capture_i2s/main/capture.c), [`main/Kconfig.projbuild`](capture_i2s/main/Kconfig.projbuild) | Thu DMA từ hai slot I²S 32 bit ở 16 kHz, chuyển từ slot trái qua UART1, khai báo GPIO và tham số |
| [`battery_adc.c`](capture_i2s/main/battery_adc.c), [`battery_state.c`](capture_i2s/main/battery_state.c) | Đọc VIN qua ADC và quyết định cảnh báo/dừng thu |
| [`tests/check_battery_state.c`](capture_i2s/tests/check_battery_state.c) | Kiểm trạng thái pin phía host |

Trong PowerShell tại gốc repo đã cài ESP-IDF v6.1.1, kích hoạt môi trường và kiểm phiên bản.

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
. E:\Espressif\esp-idf-v6.1.1\export.ps1
idf.py --version
```

Dùng mục **Tái lập** của [handoff bench-fw](../reports/handoff/wave3_bench-fw.md) để đặt build và sdkconfig trong thư mục run mới. Đầu vào là source, sdkconfig mặc định và toolchain. Đầu ra của build gồm firmware, bootloader, partition table, log và hash. Trên fixture, luồng UART1 có sequence và CRC, với raw DMA để host xác minh packing rồi xuất PCM16. [Quy trình thu](../experiments/README.md)

Handoff Wave 3 ghi `BUILD_PASS` với ESP-IDF v6.1.1 và `TOOL_CHECK` cho host. C07 và T01–T03 cần board/fixture và trace. D31 quy định dừng thu dưới 4,0 V, cảnh báo từ 4,0 đến 4,1 V và bình thường trên 4,1 V. Đối chiếu Kconfig và bàn giao `fw-thresh` với firmware sẽ nạp. [Handoff giám sát pin](../reports/handoff/wave3_fw-power.md) · [D23/D26/D31](../decisions/DECISIONS.md) · Brief fw-thresh (`flow/wave3/fw-thresh.md`, local)
