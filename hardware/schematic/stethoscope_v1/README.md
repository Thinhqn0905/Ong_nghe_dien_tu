# Schematic KiCad V1

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10 hoặc đọc [PDF A3, 8 trang](stethoscope_v1.pdf). Trang gốc nối bảy sheet con bằng chân phân cấp và dây. Các ký hiệu nguồn local chỉ có hiệu lực trong từng sheet. Các mạch nguồn, reset, I²S, USB và ADC có ghi chú ngay trên bản vẽ.

## Tái tạo và kiểm tra

Chạy từ gốc worktree trên Windows với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
py -3.10 hardware/schematic/stethoscope_v1/verify.py
py -3.10 hardware/schematic/stethoscope_v1/verify.py --repeat-of <duong-dan-run-truoc>
```

`verify.py` tạo run mới trong repo chính, sinh source vào thư mục sạch, chạy ERC, xuất netlist/PDF và render 150 dpi. Manifest ghi đầu vào, lệnh, phiên bản và SHA-256 đầu ra. `check_netlist.py` đối chiếu đầy đủ đầu chân, cờ NC và các giá trị điện quan trọng. Dùng `generate.py --output-dir <thu-muc>` nếu chỉ cần tạo source. Generator đọc các symbol chuẩn từ bộ cài KiCad 10 hoặc thư mục `KICAD10_SYMBOL_DIR` và nhúng vào từng sheet.

## Các mục cần duyệt trước PCB

- U3 dùng symbol `U_SUP` open-drain SOT-23 ở trạng thái TBD/DNP. R14 10 kΩ kéo EN lên. SW2 kéo EN xuống, C6 là tùy chọn 1 nF DNP. Hồ sơ reset-alt đề xuất TL431ACDR + LM393DR cho mẫu thử. Chờ duyệt mạch rời, sơ đồ chân, timing EN và brownout tại T01.
- VBAT và TP_VBAT nằm sau SW1 ngay tại VIN AP2112. Vị trí USB đo VIN từ VBUS. Kiểm ADC và VIN thực tại C07/T01, đồng thời xác minh bộ chọn AA–OFF–USB break-before-make, backfeed, tải xung và nhiệt LDO.
- J2 là header cho Hshop HS1271V. Xác minh thứ tự chân, tụ onboard và pull-down SD trên mẫu thật.
- R6/R7 kéo CC1/CC2 xuống GND độc lập. ESD, shield và bảo vệ VBUS ở trạng thái PROVISIONAL.
- Kết quả ERC và netlist ở mức TOOL_CHECK. Xem [handoff và checklist](../../../reports/handoff/wave3_sch-redraw.md) để kiểm lại nguồn, số liệu và các mục bench còn mở.

Các symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
