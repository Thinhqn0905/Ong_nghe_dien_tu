# Schematic KiCad V1

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10 hoặc đọc [PDF A3, 8 trang](stethoscope_v1.pdf). Trang gốc nối bảy sheet con bằng chân phân cấp và dây. Các ký hiệu nguồn local chỉ có hiệu lực trong từng sheet. Các mạch nguồn, reset, I²S, USB và ADC có ghi chú ngay trên bản vẽ.

## Tái tạo và kiểm tra

Chạy từ gốc worktree trên Windows với Python 3.10, KiCad 10 và `pdftoppm` trên PATH.

```powershell
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case divider
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case divider --repeat-of <duong-dan-run-truoc>
```

`verify.py --case divider` tạo run `HW_SCH_divider` trong repo chính, sinh source vào thư mục sạch, chạy ERC, xuất netlist/PDF và render 150 dpi. Manifest ghi đầu vào, lệnh, phiên bản và SHA-256 đầu ra. `check_netlist.py` đối chiếu đầu chân, cờ NC, DNP, các giá trị điện (gồm R11, R12, C10) và footprint của U3, U4, D1. Dùng `generate.py --output-dir <thu-muc>` để tạo source. Generator đọc các symbol chuẩn từ bộ cài KiCad 10 hoặc thư mục `KICAD10_SYMBOL_DIR` và nhúng vào từng sheet.

## Các mục cần duyệt trước PCB

- U3 TL431ACDR và U4 LM393DR dùng SOIC-8. Chỉnh RV1 theo cạnh rơi của GOOD, đo lại cạnh tăng và timing EN. Các giá trị reset đang PROVISIONAL, chờ SIM02 Rev.D và T01. R13 và C6 ở trạng thái DNP. TP8–TP12 nằm trên sheet 02, thứ tự K, VREF, S, GOOD, TD.
- VBAT và TP_VBAT nằm sau SW1 ngay tại VIN AP2112. Vị trí USB đo VIN từ VBUS. Kiểm ADC và VIN thực tại C07/T01, đồng thời xác minh bộ chọn AA–OFF–USB break-before-make, backfeed, tải xung và nhiệt LDO.
- J2 là header cho Hshop HS1271V. Xác minh thứ tự chân, tụ onboard và pull-down SD trên mẫu thật.
- R6/R7 kéo CC1/CC2 xuống GND độc lập. ESD, shield và bảo vệ VBUS ở trạng thái PROVISIONAL.
- Kết quả ERC và netlist ở mức TOOL_CHECK. Xem [handoff và checklist supervisor](../../../reports/handoff/wave3_sch-supervisor.md) để kiểm lại nguồn, số liệu và các mục bench còn mở.
- Sheet 06 dùng D32 và ghi ngưỡng D31. Xem [handoff cầu chia](../../../reports/handoff/wave3_sch-divider.md) để đối chiếu biên startup và các mục C07/T01.

Các symbol chuẩn dùng thư viện KiCad 10.0.8 theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/).
