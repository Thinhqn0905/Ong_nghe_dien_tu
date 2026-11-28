# Schematic KiCad V1

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10 hoặc đọc [PDF A3, 8 trang](stethoscope_v1.pdf). Trang gốc nối bảy sheet con bằng chân phân cấp và dây. Các ký hiệu nguồn local chỉ có hiệu lực trong từng sheet. Các mạch nguồn, reset, I²S, USB và ADC có ghi chú ngay trên bản vẽ.

## Tái tạo và kiểm tra

Chạy từ gốc worktree trên Windows với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset --repeat-of <duong-dan-run-truoc>
```

`verify.py --case rc_reset` tạo run trong repo chính, sinh source vào thư mục sạch, chạy ERC, xuất netlist/PDF và render 150 dpi. Manifest ghi đầu vào, lệnh, phiên bản và SHA-256 đầu ra. Checker đối chiếu chân, NC/DNP, giá trị điện và footprint Q1/U5. Generator đọc symbol chuẩn từ KiCad 10 hoặc KICAD10_SYMBOL_DIR.

## Các mục cần duyệt trước PCB

- D35 dùng R14 10 kΩ ±1% và C6 1 µF trên EN, SW2 reset tay, TP3 đo EN. Firmware bật brownout nội ESP32-S3 danh định 2,98 V. SIM02 RC-only FAIL ở ramp 50 ms. Đo VIN/3V3/EN và reset tại T01.
- VBAT và TP1 ở VIN AP2112 sau SW1. J1 JST-XH 2P cấp pack qua Q1 AO3401A, cổng Q1 qua R25 10 kΩ xuống GND. SW1 MTS-103 ON-OFF-ON nối dây vào ba pad. T01 kiểm break-before-make, backfeed, tải xung và nhiệt.
- J2 là header cho Hshop HS1271V. Xác minh thứ tự chân, tụ onboard và pull-down SD trên mẫu thật.
- R6/R7 kéo CC1/CC2 xuống GND độc lập. U5 USBLC6-2SC6 sát J3, shield S1 về GND. J4 có ba chân GND/TX/RX. Footprint chờ duyệt khi có mẫu.
- ERC và netlist thuộc TOOL_CHECK. Kiểm BOM và trạng thái mua trong [handoff D35](../../../reports/handoff/wave3_bom-fix.md).
- Sheet 06 dùng D32 và ghi ngưỡng D31. Xem [handoff cầu chia](../../../reports/handoff/wave3_sch-divider.md) để đối chiếu biên startup và các mục C07/T01.

Các symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
