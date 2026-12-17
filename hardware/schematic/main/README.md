# Schematic main V3

> **Đã thay thế (2026-12-17):** board hiện hành là [PCB v1 Main_board](../../pcb_v1/review/SUMMARY.md) với mic số ICS-43434 (D-V4-01). Schematic V3 này còn sheet INMP441 và chỉ giữ làm lịch sử; không dùng để đặt mạch.

Mở [main.kicad_pro](main.kicad_pro) bằng KiCad 10 hoặc đọc [PDF A3, 9 trang](main.pdf). Đây là main duy nhất cho A-D, A-A và B theo D-V3M-06. Schematic ở mức **CONDITIONAL_ELECTRICAL**. Trang gốc nối dây thật giữa 44 chân phân cấp trên 14 net.

- **J2/J_DIG** B6B-XH-A(LF)(SN), XH6P bước 2,50 mm. J2.5 → GPIO6/pad 6, R4 100 kΩ và TP7 trên `I2S_SD` (DIN_DIG).
- **J7/J_ANA** B8B-XH-A(LF)(SN), XH8P nối 1:1 với A1.J1. J7.6 → MAIN.R28 (0 Ω, 0603WAF0000T5E) → GPIO21/pad 23 và TP10. D-V3M-10 chốt GPIO21, kỹ sư duyệt trước chốt PCB. A1.R28 nằm riêng tại DOUT của PCM1808.
- **Clock chung.** GPIO4/5 → R2/R3 → cả J2/J7 và TP5/TP6. GPIO8 → R27 → J7.7/TP8 cho PCM1808. Native USB tại J3 dùng raw I2S5, UART giữ hồi quy single. [ICD](../../handoff/08_pin_map_icd.md) · [Delta main](../../../docs/design/electrical/main_delta_for_engineer.md)

Tra theo refdes J2 và J7 trong KiCad/PDF. Value `J_CART` ở trang 9 là cổng J7/J_ANA của ICD.

J6 nhận CH2 5,00 V / 30 mA qua F1 Bourns MF-NSMF020X-2 (PTC 1206, hold 200 mA tại 23 °C) và Q2 AO3401A đến J7.8/TP9. Đường cấp 3,3 V qua AP2112/R5. Fixture cấp thẳng 3,30 V vào TP2 cần cách ly VOUT LDO. Kiểm rail, R F1, inrush và backfeed trước clock. D-V2-25 giữ ca cắm ngược J6 khi tụ còn điện ở mức FAIL. Nguồn pin/boost cho analog còn CONDITIONAL. [Chọn F1](../../../docs/design/power/f1_selection.md) · [Nguồn và fixture](../../breadboard/fixture_two_rail.md)

## Tái tạo và kiểm tra

Chạy từ gốc worktree với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/main/verify.py --case v3_dual
py -3.10 hardware/schematic/main/verify.py --case v3_dual --repeat-of <duong-dan-run-truoc>
```

Verifier tạo run mới với source, ERC, netlist, PDF và PNG 150 dpi. Kỳ vọng ERC 0/0, 33 net, 27 NC và sáu ca lỗi cố ý, gồm nối chung DIN, lỗi danh sách NC và mất TP10. `--repeat-of` so source, net và PNG. Case generator `v1` và `v2_main` dùng cho hồi quy generator. [Kết quả kiểm lưu trong repo](verification.json) · [Handoff kiểm schematic](../../../reports/handoff/v3_m2-sch-dual.md)

## Các mục cần duyệt trước PCB

- D35 dùng R14 10 kΩ ±1%, C6 1 µF trên EN và SW2 reset tay. Brownout nội danh định 2,98 V. SIM02 RC-only FAIL ở ramp 50 ms; đo VIN/3V3/EN tại T01. [Mô phỏng](../../handoff/06_simulation_summary.md)
- VBAT/TP1 ở VIN sau SW1, trước AP2112. J1 XH 2P cấp pack qua Q1 AO3401A có R25 10 kΩ kéo gate xuống GND. SW1 MTS-103 ON-OFF-ON nối dây vào ba pad. Kiểm break-before-make, backfeed, tải xung và nhiệt T01. Sheet 06 dùng cầu chia D32 và ngưỡng D31. [Cầu chia](../../../reports/handoff/wave3_sch-divider.md)
- R6/R7 kéo CC1/CC2 xuống GND độc lập. U5 USBLC6-2SC6 sát J3, shield S1 về GND. J4 GND/TX/RX. Xác minh footprint và kiểm pinout/decoupling/pull-down SD của HS1271V trên mẫu. [Ràng buộc PCB](../../handoff/10_pcb_constraints.md)

Symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
