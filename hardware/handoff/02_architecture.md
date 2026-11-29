# Kiến trúc và cấu hình lắp

**CONDITIONAL_ELECTRICAL · PENDING_HARDWARE.** Adapter modular giữ FT-801 và một inlet PVC chung. Main ESP32-S3-WROOM-1-N8R8 cố định. Bộ lắp có đúng 01 INMP441 + 01 ICS-40730. Tái dùng hai gá mic giữa các cấu hình khi fit cho phép, với đúng một cartridge A1. [Quyết định D-V3M-01…12](../../decisions/DECISIONS.md)

| Cấu hình | Lắp trên adapter | Cổng main | Chế độ thu |
|---|---|---|---|
| A-D | Top một cổng, INMP441 | J2/J_DIG | DIGITAL_ONLY |
| A-A | Top một cổng, ICS-40730/A1 | J7/J_ANA | ANALOG_ONLY |
| B | Manifold B2 dạng T, hai nhánh âm ngắn, mỗi port có gioăng riêng | J2 và J7 | DIGITAL_ONLY, ANALOG_ONLY hoặc DUAL_CAPTURE |

Ba cấu hình lắp thay thế của cùng bộ linh kiện. Trong B, chọn một stream bằng phần mềm và giữ hai nhánh có nguồn. Hai bó dây có strain relief riêng, ngoài đường âm. Tắt mọi nguồn trước khi thay gá hoặc cáp. Cấm hot-swap, dây Y và nối chung SD/DOUT. [Giao diện cơ khí](../../mechanical/adapter/interface_control.md) · [Đầu nối](11_connector_mechanical.md)

```text
FT-801 → PVC → inlet → top một cổng (A) hoặc manifold B2 (B)
                      ├─ INMP441 SD → J2.5 → GPIO6 / DIN_DIG
                      └─ ICS-40730 → MCP6022 → PCM1808 DOUT
                          → A1.J1.6 → J7.6 → MAIN.R28 → GPIO21 / DIN_ANA + TP10
GPIO4/5 → R2/R3 → BCLK/WS đến cả hai cổng
GPIO8 → R27 → J7.7 → SCKI của PCM1808
```

I²S0 RX master phát clock. Khi thu dual, I²S1 RX slave đọc lại BCLK/WS qua GPIO matrix và nhận DIN analog. A1 dùng gain 10× và nằm sát mic analog; lấy 3,3 V từ main và 5 V qua J6/F1/Q2 đến J7.8. [ICD](08_pin_map_icd.md) · [Nguồn dual](../../docs/design/electrical/power_dual.md)

Giữ hai raw native và metadata riêng qua USB CDC-ACM (I2S5) trước DSP. UART dành cho hồi quy single trên fixture. Dùng raw DMA và PCM24 để đo, PCM16 để nghe. Dải phân tích tim 20–500 Hz và phổi 50–2000 Hz. [Firmware](12_firmware_handoff.md) · [Hợp đồng đầu ra](../../docs/02_output_contract.md)
