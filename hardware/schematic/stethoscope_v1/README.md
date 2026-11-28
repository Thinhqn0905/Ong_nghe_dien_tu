# Schematic main V2, kế thừa V1

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10 hoặc đọc [PDF A3, 9 trang](stethoscope_v1.pdf). Giữ tên project/path để tương thích, source hiện hành là main V2. Trang gốc nối trực tiếp tám sheet con bằng dây qua 43 chân phân cấp / 13 net, gồm 3V3_MIC và MCLK của cartridge; chấm là nút nối, giao không chấm không nối. `generate.py --case v1 --output-dir <thu-muc-moi>` tái tạo baseline V1 tám trang; `--case v2_main` là mặc định.

J_CART JST XH 8 chân theo ICD08: **3V3_MIC, GND, BCLK, WS, GND, DIN, MCLK GPIO8, 5V_ANA**. `3V3_MIC` là tên net V1 giữ nguyên, tương ứng 3V3_CART trên cartridge. MCLK nối U1 pad 12 tới J_CART.7 và TP8; TP9 đo 5V_ANA. Giữ J2 fixture V1; **chỉ gắn J2 hoặc J_CART**, một nguồn phát DIN, thay khi đã ngắt mọi nguồn.

J6 nhận CH2 5,00 V / 30 mA qua F1 Bourns MF-NSMF020X-2 (PTC 1206, giữ 200 mA tại 23 °C) và Q2 AO3401A chống đảo cực tới J_CART.8, chung GND. CH2 giới hạn dòng khi chập. Giữ rail này cách ly khỏi VBAT/USB_VBUS/3V3/GPIO. Đo rail và trình tự nguồn trước clock, chỉ cấp 5 V từ J6. Nguồn mua và đo R/inrush còn PENDING_PROCUREMENT / PENDING_HARDWARE theo [D-V2-16](../../../docs/v2/power/f1_selection.md). Q2 không bảo vệ quá áp hoặc backfeed từ cartridge. Nguồn 3V3 vẫn qua AP2112/R5 của V1, chưa thêm đầu inject lab 3,30 V; fixture cấp thẳng 3,30 V theo D-V2-10 cần cách ly đầu ra LDO trước khi nối. Pin/boost analog và ngưỡng dừng analog còn CONDITIONAL.

## Tái tạo và kiểm tra

Chạy từ gốc worktree trên Windows với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of <duong-dan-run-truoc>
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset
```

`verify.py` tạo run trong repo chính, sinh source sạch, kiểm tính liên tục của dây trang gốc bằng `check_root_wires.py` (bỏ qua nhãn/ký hiệu nguồn), chạy ERC, xuất netlist/PDF và render 150 dpi. Case `v2_main` kiểm 31 net/28 NC, gồm `MCLK_MCU` từ GPIO8 tới R27 và `MCLK` từ R27 tới TP8/J7.7 theo D-V2-20. Checker giữ đủ đầu chân 25 net V1, kiểm footprint và từ chối ba lỗi cố ý (GPIO MCLK, 5 V lên clock, sai chân bảo vệ). Case `rc_reset` kiểm đúng 25 net/29 NC V1. Manifest ghi lệnh, phiên bản và SHA-256. `--repeat-of` so source/net/PNG. Checker độc lập có `--case v1|v2_main`, mặc định V2.

## Các mục cần duyệt trước PCB

- D35 dùng R14 10 kΩ ±1% và C6 1 µF trên EN, SW2 reset tay, TP3 đo EN. Firmware bật brownout nội ESP32-S3 danh định 2,98 V. SIM02 RC-only FAIL ở ramp 50 ms. Đo VIN/3V3/EN và reset tại T01.
- VBAT và TP1 ở VIN AP2112 sau SW1. J1 JST-XH 2P cấp pack qua Q1 AO3401A, cổng Q1 qua R25 10 kΩ xuống GND. SW1 MTS-103 ON-OFF-ON nối dây vào ba pad. T01 kiểm break-before-make, backfeed, tải xung và nhiệt.
- J2 là header cho Hshop HS1271V. Xác minh thứ tự chân, tụ onboard và pull-down SD trên mẫu thật.
- R6/R7 kéo CC1/CC2 xuống GND độc lập. U5 USBLC6-2SC6 sát J3, shield S1 về GND. J4 có ba chân GND/TX/RX. Footprint chờ duyệt khi có mẫu.
- ERC và netlist thuộc TOOL_CHECK. Kiểm BOM và trạng thái mua trong [handoff D35](../../../reports/handoff/wave3_bom-fix.md).
- Sheet 06 dùng D32 và ghi ngưỡng D31. Xem [handoff cầu chia](../../../reports/handoff/wave3_sch-divider.md) để đối chiếu biên startup và các mục C07/T01.

Các symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
