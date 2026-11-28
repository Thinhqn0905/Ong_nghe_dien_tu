# Bàn giao Wave 3 · sch-redraw

Đã vẽ lại schematic tham chiếu V1 thành 8 trang A3 gồm trang đấu nối hệ thống và 7 sheet con. Mạch có dây tại đầu chân, chân phân cấp, ký hiệu nguồn local và ghi chú thiết kế. Bản giao gồm [project KiCad](../../hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_pro) và [PDF](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf).

## Kết quả và run

| ID | Giá trị | Đơn vị | Bằng chứng | Trạng thái |
|---|---:|---|---|---|
| HW-SCH-ERC | 0 lỗi, 0 cảnh báo | vi phạm | TOOL_CHECK, `erc.rpt` | PASS |
| HW-SCH-NET | 23 net, 110 đầu chân, 30 NC, 14 giá trị linh kiện | net / chân / giá trị | TOOL_CHECK, `stethoscope_v1.net` và `netlist-check.log` | PASS |
| HW-SCH-PDF | 8 ở 150 dpi | trang | TOOL_CHECK, `page-1.png` đến `page-8.png` | PASS |
| HW-SCH-REPEAT | 8 PNG và toàn bộ source giống SHA-256, nhóm net và giá trị linh kiện giống nhau | trang | TOOL_CHECK, `manifest.json` và `metrics.csv` | PASS |
| HW-SCH-ROOT-CUT | Tách nhánh 3V3_SYS của MCU khi bỏ một đoạn dây ở trang gốc | net | TOOL_CHECK, `root_cut.net` và `negative_check.log` | PASS đối chứng âm |
| HW-SCH-SUP | U3 / U_SUP SOT-23 open-drain, pad tạm | linh kiện | TOOL_CHECK ở mức placeholder | PROVISIONAL / BLOCKED chốt supervisor nguyên khối |
| HW-SCH-BENCH | — | — | T01–T03 và C07 | NOT_RUN / PENDING_HARDWARE |

- Run sạch lần 1 `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135902Z_HW_SCH_redraw/`.
- Run sạch lần 2 và PDF giao `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T140102Z_HW_SCH_redraw/`. PDF SHA-256 `63293053245a7530b6375ad640e3bfc324a4d3cac5d35334b5251a436d2fd8bd`.
- Run đối chứng `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T140124Z_HW_SCH_root_cut/`. Bỏ đoạn từ (161,29 mm, 104,14 mm) đến (120,65 mm, 104,14 mm) trên bản sao root. Netlist xuất riêng `/03_ESP32_S3/3V3_SYS` và trình kiểm báo net trùng tên ở hai nhánh.
- Dữ liệu nháp được giữ lại. Lượt `135306Z` còn 3 cảnh báo nguồn và lệch số chân R5. Lượt `135536Z` phát hiện lỗi đặt cạnh chân phân cấp. Lượt `135643Z` phát hiện dây CC chạy chồng qua thân R. Lượt `135700Z` cho bộ ảnh đã xem, trùng SHA-256 từng trang với hai lượt chạy sạch.

## Tái lập

Từ gốc worktree, dùng Python 3.10.11, KiCad CLI 10.0.8 ở `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe` và Poppler 24.04.0 (`pdftoppm`, MiKTeX).

```powershell
py -3.10 hardware/schematic/stethoscope_v1/verify.py
py -3.10 hardware/schematic/stethoscope_v1/verify.py --repeat-of <duong-dan-run-moi>
```

Mỗi run sạch giữ snapshot script, source, log, SHA-256 đầu vào/ra, `metrics.csv`, ERC, PDF, netlist và PNG. Manifest lượt 2 ghi thêm SHA-256 của thư viện standard. Khi so hai lượt, netlist được đọc theo nhóm chân và giá trị, còn bản PDF được so bằng hash từng PNG để bỏ qua metadata ngày xuất.

## Tự kiểm

### Đối chiếu brief và datasheet

| Yêu cầu | Trạng thái | Bằng chứng |
|---|---|---|
| Dây ra khỏi chân trước nhãn, lưới 50 mil, flag cho chân bỏ trống và không có đoạn dây chồng | PASS | `generate.py:268`, `check_netlist.py:42`, ERC và 8 PNG. Đã đọc nhãn, số chân và trường giá trị trên từng trang. |
| R, tụ, nút nối trực tiếp, tụ gần chân nguồn tương ứng, ký hiệu nguồn và chú thích mỗi trang | PASS CAD | PDF trang 2–8. C1–C4 nối VIN/VOUT, C5 tại VCC U3, C7/C8 tại pad 2 U1, C9/C11 tại pad 1 J2, C10 tại nút chia áp. |
| Trang gốc có chân phân cấp, nối dây và ghi chú khối | PASS | `generate.py:605`, PDF trang 1 và run `HW_SCH_root_cut`. Dùng nguồn local KiCad 10 để từng đường liên sheet đi qua chân phân cấp. |
| D23 · VBAT → 120 kΩ/47 kΩ 1%, 100 nF → GPIO1 | PASS CAD | `generate.py:558`, `check_netlist.py:11` và `:48`; VBAT = SW1.COM = U2.VIN/EN, VBAT_ADC = U1 pad 39, WROOM v1.8 tr. 12; AP2112 tr. 2. 6 dB, curve fitting và ≥ 20 ms được ghi trên PDF. |
| D24/D26 · Ngưỡng và chính sách pin yếu | PROVISIONAL | PDF trang 7 ghi > 4,0 V, 3,9–4,0 V và < 3,9 V, hiệu chuẩn nếu sai số > 0,1 V, startup và dừng thu. C07 chờ mẫu và công việc firmware. |
| D25 · AP2112 CONDITIONAL và envelope | PROVISIONAL | PDF trang 2, AP2112 tr. 1–2; SW1 giữ topology chọn nguồn, VIN ≥ 3,8 V khi tải, chỉ BLE. Giới hạn dòng/nhiệt theo [handoff power-reset](wave3_power-reset.md), C05–C08. |
| D27 · Hshop HS1271V, header 6 chân | PASS CAD / PROVISIONAL pin order | `generate.py:480`, PDF trang 5, INMP441 Rev. 1.1 tr. 8/hình 7 và hồ sơ Hshop. J2.6 L/R xuống GND, J2.2 GND, C9 100 nF; R4 100 kΩ chờ đối chiếu breakout. |
| D28 · I²S, USB, UART, ADC, BOOT | PASS CAD | `generate.py:398`, PDF trang 4, WROOM v1.8 tr. 11–13 và `firmware/capture_i2s/main/Kconfig.projbuild:3`. SCK/WS/SD = GPIO4/5/6, D−/D+ = GPIO19/20, UART0 TX/RX = GPIO43/44, UART1 TX = GPIO17, ADC = GPIO1, BOOT = GPIO0. |
| Reset · EN pull-up 10 kΩ, nút reset, supervisor | PASS CAD / PROVISIONAL IC | `generate.py:363` và `:697`, PDF trang 3. R14 nối 3V3_SYS → EN, SW2 nối EN → GND khi nhấn. Hồ sơ `reset-alt` đề xuất cặp TL431ACDR + LM393DR cho nguyên mẫu và giữ chốt BOM ở BLOCKED, nên U3 vẫn TBD/DNP. |
| USB-C · Hai Rd 5,1 kΩ riêng, ESD và backfeed | PASS CAD / PROVISIONAL bảo vệ | `generate.py:511`, PDF trang 6, GCT USB4105 tr. 1. A5/B5 qua R6/R7 riêng. Hai cặp A6/B6 và A7/B7 giữ đúng cực tính. Shield S1 là pad logic tạm cho vỏ connector. |
| Test points | PASS CAD | `generate.py:583`, PDF trang 8 và netlist TP1–TP7. TP_VBAT sau SW1. TP_BCLK/WS/SD phía breakout, sau R2/R3 đối với SCK/WS. |
| Lưu PDF vào git, 0 ERC, xuất netlist, chạy lại sạch | PASS | PDF trong project, hai run ở trên và bảng giá trị/net kỳ vọng tại `check_netlist.py:11`, lập trước khi vẽ. |

### Xem từng trang PNG ở 150 dpi

| Trang | Kiểm tra trực quan và phần đã sửa |
|---|---|
| 1 · Hệ thống | Có 7 khung có nội dung, nhãn chân quay vào khung. Theo dây nguồn, GND, EN, ADC, USB, I²S và test points. Ký hiệu 3V3_SYS cách đường VBUS, giao cắt có chấm tại nút nối. |
| 2 · Power Input | Có dây J1 → SW1 → VIN/EN AP2112, tụ ghép trực tiếp vào từng rail, cờ tại NC U2.4. VBAT tách riêng khỏi AA_PLUS và USB_VBUS. |
| 3 · Reset Supervisor | Đọc được R14 10 kΩ, SW2, tụ C5 và trạng thái DNP của U3/C6. Thấy rõ điểm EN chung. |
| 4 · ESP32-S3 | Tụ và BOOT đi dây trực tiếp. R2/R3/R8/R9 có trường nằm ngang. Tách nhánh UART1 TX khỏi đường USB_DM. Flag NC đọc được cạnh pad. |
| 5 · INMP441 | Một header 6 chân, C9/C11 nối VDD, R4 đi dây từ SD. Hai chân GND/L/R nhập cùng đường mass. |
| 6 · USB Programming | Số pad và tên chân tách khỏi label. D+/D− ghép theo từng cặp. R6/R7 đi dây riêng ở phía CC, nhập chung sau điện trở tại GND. Flag SBU1/SBU2 và shield rõ. |
| 7 · Battery Monitor | Đọc được 120 kΩ, 47 kΩ, 1% và 100 nF. Thấy rõ nút VBAT_ADC và ghi chú calibration/settling. |
| 8 · Testpoints | Đủ 7 TP, dây đến port có thể truy ngược qua trang gốc. Tên TP_BCLK giữ theo yêu cầu, net tương ứng là I2S_SCK. |

### Phản biện và giới hạn

1. **Nguồn trông nối nhưng bị nối tắt qua nhãn.** Dùng nguồn local và làm đối chứng bỏ dây root 3V3_SYS. WROOM tách sang net riêng, trình kiểm phát hiện. Netlist đầy đủ còn xác nhận AA_PLUS, USB_VBUS và VBAT ở ba nhóm node khác nhau.
2. **Đảo cực USB hoặc nối chung CC.** So pad A/B theo GCT và U1 pad 13/14 theo Espressif. Netlist có nhóm R6.1/A5 riêng R7.1/B5, D− đến GPIO19 và D+ đến GPIO20. Kiểm ảnh trang 6 ở điểm nối.
3. **ERC sạch khi thiếu pull-up, nhầm giá trị ADC hoặc thiếu tụ.** Bảng kỳ vọng kiểm cả membership chính xác và giá trị R14/R11/R12/C10 cùng các tụ nguồn. Kiểm ảnh trực tiếp các nhánh 3V3_SYS–R14–EN và VBAT–R11–VBAT_ADC–R12–GND.
4. **Map GPIO và thứ tự chân cơ khí có thể sai khi ráp.** Đối chiếu pad WROOM, Kconfig và 30 NC trong netlist. J2 giữ thứ tự đề xuất VDD/GND/SCK/WS/SD/L/R và cần xác nhận bằng mẫu. U3 chỉ thể hiện ba chân chức năng. Phương án thử TL431ACDR + LM393DR cần sơ đồ khối reset riêng, hiệu chỉnh ngưỡng và kiểm timing trước khi chốt.
5. **ESD/backfeed vẫn là vấn đề phần cứng.** USBLC6-2SC6 có nguồn niêm yết trong nước. Nếu dùng, cần kiểm đường diode từ D± tới VBUS khi MCU chạy pin và VBUS mất nguồn. Ứng viên TPD2EUSB30DRTR trong BOM handoff hiện có chỉ kẹp D± về GND. Kiểm chọn TVS, shield, VBUS, công tắc break-before-make và dòng ngược cả hai chiều khi chuyển nguồn. [ST USBLC6-2](https://www.st.com/en/protections-and-emi-filters/usblc6-2.html), [IC Đây Rồi](https://icdayroi.com/usblc6-2sc6-tvs-diode-5-25v-17v-sot23-6), [TI TPD2EUSB30](https://www.ti.com/product/TPD2EUSB30).

### Nguồn và tính toàn vẹn

Handoff reset đọc khi kết thúc tại `E:/PROJECTS/ong_nghe_wt/reset-alt/hardware/handoff/reset_alt_selection.md`, SHA-256 `c2a14c16761515c9405cc7f913469ba5de352e102c68c6a31b04ab627e6764c0`. Phương án rời với TL431ACDR + LM393DR là PROVISIONAL cho mẫu thử, LM385B-1.2 + LM393DR là dự phòng. Chốt BOM và các phép kiểm ngưỡng, nhiệt độ, ramp chậm và sụt ngắn đang BLOCKED. Sơ đồ V1 giữ U3 generic TBD/DNP trong khi chờ quyết định tích hợp.

Dùng bản PDF sẵn có trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. SHA-256 từng PDF, firmware Kconfig, brief và bảng quyết định nằm trong manifest. Phiên này dùng lại bố cục bảy sheet, tiêu đề các khối, helper S-expression và tham chiếu symbol từ `809d30e4c850fefe4375e64718cfe9d88fd60ab7:hardware/schematic/stethoscope_v1/generate.py`. Các symbol cài cùng KiCad 10.0.8 lấy từ `Device`, `Switch`, `Connector`, `RF_Module` và `power`, nhúng vào sheet. Hai ký hiệu nguồn local dẫn xuất từ GND và +3V3, trong `lib/Stetho.kicad_sym`. [Giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/), [hướng dẫn KiCad 10](https://docs.kicad.org/10.0/en/eeschema/eeschema.html).

- AP2112 tr. 1–2, sơ đồ ứng dụng và bảng chức năng chân; ESP32-S3-WROOM-1 v1.8 tr. 11–13, pad map và ghi chú PSRAM. [Diodes AP2112](https://www.diodes.com/datasheet/download/AP2112.pdf), [Espressif WROOM](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), [Schematic Checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html).
- INMP441 DS-INMP441-00 Rev. 1.1 tr. 8 và hình 7, VDD/decoupling, L/R và SD tri-state. GCT USB4105 bản vẽ tr. 1, pad USB-C. [Hshop HS1271V](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone), [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf).

## Đề xuất cập nhật và việc tiếp

- STATUS có thể ghi schematic 8 trang, ERC/netlist/kiểm PDF PASS ở mức TOOL_CHECK, kèm run cuối. G0 và T01–T03 tiếp tục chờ phần cứng.
- DECISIONS có thể ghi diễn giải VBAT là VIN sau SW1 cho ADC và test point, bao gồm chế độ USB. Ghi nhận phương án reset rời ở mức PROVISIONAL và giữ U3 TBD/DNP tới khi có phương án tích hợp được duyệt, giữ D29 cho ESD/backfeed và D25 CONDITIONAL.
- Bước tiếp là review mạch reset rời từ `reset-alt` cho mẫu thử, xác minh J2 trên mẫu, chốt connector và linh kiện bảo vệ, rồi đo rail/EN, tải/nhiệt, backfeed và ADC theo T01/C07. Tiếp tục T02–T03 bằng logic analyzer và raw.
