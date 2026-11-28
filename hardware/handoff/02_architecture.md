# Kiến trúc và chọn nhánh

**Phiên bản** V2 draft 1 · **Owner** E / C / D · **Đầu vào** master §3, D15/D28, w1-mech · **Điểm mở** ICD analog `PENDING_C1` / `PENDING_FW` · **Ngày** 2026-11-29

```text
FT-801 → ống PVC → thân adapter chung
    ├─ cartridge INMP441 ────────── I²S ─┐
    └─ cartridge ICS-40730 → AFE → ADC ──┴→ ESP32-S3 → PCM mono 16 kHz → DSP → WAV
```

Tắt nguồn, rút nhánh đang lắp, đối chiếu cực tính và cắm nhánh mới trước khi cấp điện. Hai đầu ra push-pull dùng DIN theo từng phiên. Cấu hình firmware tương ứng được chọn trước khi lắp. Không hot-swap.

Main PCB chung là DESIGN_ASSUMPTION. Giao diện cần GND hồi, BCLK/WS, DIN, 3V3 và xem xét MCLK/5 V cho ADC ứng viên. Chốt chân, mức, chiều, cable và trạng thái unused trong [pin map/ICD](pinmap.md). Ưu tiên AFE/ADC sát mic trên carrier/board riêng nếu review noise cho phép. [Nguồn](09_power_budget.md) · [Cơ khí](../../reports/handoff/v2_w1-mech.md)

Giữ capture native và metadata trước DSP. Heart 20–500 Hz, lung 50–2000 Hz. PCM16 dùng khi xuất WAV và làm đầu vào giao diện BLE/APP phase cuối. [Contract](../../docs/02_output_contract.md) · [Firmware](12_firmware_handoff.md)
