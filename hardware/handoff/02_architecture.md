# Kiến trúc và chọn nhánh

**Phiên bản** V2 draft 2 · **Owner** E / C / D · **Đầu vào** master §3, D15/D28, w1-mech · **Điểm mở** fit J_CART, capture và nguồn pin analog · **Ngày** 2026-11-29

```text
FT-801 → ống PVC → thân adapter chung
    ├─ cartridge INMP441 ────────── I²S ─┐
    └─ cartridge ICS-40730 → MCP6022 → PCM1808 ──┴→ ESP32-S3 → PCM mono 16 kHz → DSP → WAV
```

Tắt nguồn, rút nhánh đang lắp, đối chiếu cực tính và cắm nhánh mới trước khi cấp điện. Hai đầu ra push-pull dùng DIN theo từng phiên. Cấu hình firmware tương ứng được chọn trước khi lắp. Không hot-swap.

Main PCB chung là DESIGN_ASSUMPTION. [ICD J_CART](08_pin_map_icd.md) đề xuất cổng 8 chân với hồi GND, BCLK/WS/DIN, 3V3, MCLK GPIO8 và 5V_ANA theo D-V2-09/10. A1 đặt mic/AFE/ADC gần nhau. J2 digital V1 và header A1 dùng dây chuyển theo tên net. [Nguồn](09_power_budget.md) · [Cơ khí](../../reports/handoff/v2_w1-mech.md)

Giữ capture native và metadata trước DSP. Heart 20–500 Hz, lung 50–2000 Hz. Raw DMA và WAV PCM24 dùng để đo, PCM16 dùng để nghe và cho hợp đồng BLE/APP phase cuối. [Contract](../../docs/02_output_contract.md) · [Firmware](12_firmware_handoff.md)
