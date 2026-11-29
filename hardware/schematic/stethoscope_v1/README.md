# Schematic main V3 dual, kế thừa V1/V2

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10 hoặc đọc [PDF A3, 9 trang](stethoscope_v1.pdf). Giữ cùng tên project/path theo D-V3M-06, **CONDITIONAL_ELECTRICAL**. Mặc định `--case v3_dual`: J2 digital XH6P, J7 analog XH8P, hai DIN độc lập, một nguồn clock. Trang gốc có44 chân phân cấp/14net nối bằng dây thật. `--case v1` (8trang) và `--case v2_main` (9trang) tái tạo legacy vào run riêng để hồi quy, không tạo main PCB thứ hai.

J7 giữ 8P1:1 A1.J1: **3V3_MIC, GND, BCLK, WS, GND, DIN_ANA, MCLK GPIO8, 5V_ANA**. J7.6 → R28(0Ω) → GPIO21/pad23 + TP10; **GPIO21 chốt D-V3M-10 (codex-D), chờ kỹ sư duyệt**, đổi tại một hằng `DIN_ANA_GPIO` trong `generate.py` (checker có kỳ vọng pad độc lập cần review cùng ICD). J2.5 → GPIO6/R4/TP7 giữ net `I2S_SD` (DIN_DIG). MAIN.R28 khác A1.R28; cùng MPN0603WAF0000T5E như R2/R3/R27. BCLK/WS GPIO4/5 qua R2/R3 trước fan-out hai cổng; MCLK chỉ J7.7/TP8. TP9 đo5V_ANA. J2 đổi sang B6B-XH-A(LF)(SN)/pitch2,50mm, không drop-in header2,54mm cũ.

V3 được gắn J2+J7 với đúng01 INMP441+01 ICS-40730 dùng chung bộ A/B. Hai harness riêng, cấm SD/DOUT nối chung, harness Y và hot-swap. Legacy V2 vẫn cấm J2+J7 vì chung GPIO6. Analog V2/GPIO6 không dùng cho analog V3/GPIO21. USB dual raw, UART single regression; gói này không sửa firmware. [ICD V3/legacy](../../handoff/08_pin_map_icd.md) · [Delta và nguồn](../../../docs/v3m/electrical/main_delta_for_engineer.md).

J6 nhận CH2 5,00 V / 30 mA qua F1 Bourns MF-NSMF020X-2 (PTC 1206, giữ 200 mA tại 23 °C) và Q2 AO3401A chống đảo cực tới J_CART.8, chung GND. CH2 giới hạn dòng khi chập. Giữ rail này cách ly khỏi VBAT/USB_VBUS/3V3/GPIO. Đo rail và trình tự nguồn trước clock, chỉ cấp 5 V từ J6. Nguồn mua và đo R/inrush còn PENDING_PROCUREMENT / PENDING_HARDWARE theo [D-V2-16](../../../docs/v2/power/f1_selection.md). Q2 không bảo vệ quá áp hoặc backfeed từ cartridge. Nguồn 3V3 vẫn qua AP2112/R5 của V1, chưa thêm đầu inject lab 3,30 V; fixture cấp thẳng 3,30 V theo D-V2-10 cần cách ly đầu ra LDO trước khi nối. Pin/boost analog và ngưỡng dừng analog còn CONDITIONAL.

## Tái tạo và kiểm tra

Chạy từ gốc worktree trên Windows với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v3_dual
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v3_dual --repeat-of <duong-dan-run-truoc>
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset
```

`verify.py` sinh source sạch, kiểm dây gốc (không dựa nhãn), ERC0/0, mọi footprint, netlist, PDF và PNG150dpi. V3:33net/27NC, giữ25net V1;6negative controls (ba ca V2 + nối chung DIN/sai pad analog/mất TP10), lưu net FAIL và log. V2:31net/28NC,3negative; `rc_reset`:25net/29NC. Manifest ghi command/version/commit/hash nguồn; `--repeat-of` so source/net/PNG. `scripts/regress_v2.ps1` kiểm cả ba main và A1.

## Các mục cần duyệt trước PCB

- D35 dùng R14 10 kΩ ±1% và C6 1 µF trên EN, SW2 reset tay, TP3 đo EN. Firmware bật brownout nội ESP32-S3 danh định 2,98 V. SIM02 RC-only FAIL ở ramp 50 ms. Đo VIN/3V3/EN và reset tại T01.
- VBAT và TP1 ở VIN AP2112 sau SW1. J1 JST-XH 2P cấp pack qua Q1 AO3401A, cổng Q1 qua R25 10 kΩ xuống GND. SW1 MTS-103 ON-OFF-ON nối dây vào ba pad. T01 kiểm break-before-make, backfeed, tải xung và nhiệt.
- J2 là header cho Hshop HS1271V. Xác minh thứ tự chân, tụ onboard và pull-down SD trên mẫu thật.
- R6/R7 kéo CC1/CC2 xuống GND độc lập. U5 USBLC6-2SC6 sát J3, shield S1 về GND. J4 có ba chân GND/TX/RX. Footprint chờ duyệt khi có mẫu.
- ERC và netlist thuộc TOOL_CHECK. Kiểm BOM và trạng thái mua trong [handoff D35](../../../reports/handoff/wave3_bom-fix.md).
- Sheet 06 dùng D32 và ghi ngưỡng D31. Xem [handoff cầu chia](../../../reports/handoff/wave3_sch-divider.md) để đối chiếu biên startup và các mục C07/T01.

Các symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
