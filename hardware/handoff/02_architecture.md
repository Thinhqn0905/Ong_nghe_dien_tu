# Kiến trúc và chọn nhánh

**Phiên bản** V2 draft 3 · **Owner** E / C / D · **Đầu vào** master §3, D15/D28, D-V2-08/09/12/15/17, w1-mech · **Điểm mở** fit J_CART, capture và nguồn pin analog · **Ngày** 2026-11-29

| Thuật ngữ | Nghĩa trong hồ sơ |
|---|---|
| A1 | Cartridge analog gồm mic ICS-40730, tiền khuếch đại MCP6022 và ADC PCM1808. |
| FT-2R r2 | Đồ gá lab hai rail 3,30 V và 5,00 V. Dùng preset `bench_ft2r` theo D-V2-17 khi cấp CH1 thẳng TP2 đã cách ly. [Hướng dẫn đồ gá](../breadboard/fixture_two_rail.md) |
| ICD | Tài liệu kiểm soát giao diện, quy định số chân, tên net, hướng tín hiệu và mức điện. [ICD 08](08_pin_map_icd.md) |
| 1:1 theo số circuit | Nối cùng số hốc JST ở hai đầu, ví dụ MAIN.J7.1 → A1.J1.1. Hai mặt phích nhìn trực diện phản chiếu nhau. Xác định hốc 1 theo hướng nhìn ICD rồi đo continuity từng dây khi tắt nguồn. |
| J7 = J_CART | J7 là refdes trên schematic/netlist main. J_CART là Value của J7. Đầu tương ứng trên A1 có refdes J1. |
| MAIN.x / A1.x | Tiền tố chỉ board chứa linh kiện hoặc điểm đo `x`. MAIN.TP2 là 3V3_SYS, A1.TP2 là AMP_OUT. Với đầu nối, hậu tố chỉ số circuit, ví dụ MAIN.J7.8. |

```text
FT-801 → ống PVC → thân adapter chung
    ├─ cartridge INMP441 ──────────────────────┐
    └─ cartridge ICS-40730 → MCP6022 → PCM1808 ┴─ I²S → ESP32-S3 → PCM mono 16 kHz → DSP → WAV
```

Tắt nguồn, rút nhánh đang lắp, đối chiếu cực tính và cắm nhánh mới trước khi cấp điện. Hai đầu ra push-pull dùng DIN theo từng phiên. Cấu hình firmware tương ứng được chọn trước khi lắp. Không hot-swap.

Main PCB chung là DESIGN_ASSUMPTION. J_CART main và J1 của A1 dùng cùng số circuit 1:1 theo ICD, với BCLK ở chân 3, MCLK từ GPIO8 ở chân 7 và 5 V chỉ ở chân 8. A1 đặt mic/AFE/ADC gần nhau. Kiểm continuity và điện áp từng hốc theo cảnh báo ICD trước khi cấp điện cho cartridge. Fixture digital V1 dùng bảng J2 sáu chân riêng. [ICD J_CART](08_pin_map_icd.md) · [Nguồn](09_power_budget.md) · [Cơ khí](../../reports/handoff/v2_w1-mech.md)

Giữ capture native và metadata trước DSP. Heart 20–500 Hz, lung 50–2000 Hz. Raw DMA và WAV PCM24 dùng để đo, PCM16 dùng để nghe và cho hợp đồng BLE/APP phase cuối. [Contract](../../docs/02_output_contract.md) · [Firmware](12_firmware_handoff.md)
