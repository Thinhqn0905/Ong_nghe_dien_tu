# Wave 3 · schematic-src · bàn giao source KiCad V1

## Phạm vi và kết quả

Đã tạo project tại `hardware/schematic/stethoscope_v1/`: sheet gốc và 7 sheet con hierarchical (nguồn/AP2112K-3.3, reset/supervisor, ESP32-S3-WROOM-1-N8R8, INMP441, USB/nạp, đo pin, test point/connector). Kết nối xuyên sheet dùng global label; file `.kicad_sch` và netlist là source điện. Dừng tại schematic; không có PCB, Gerber hay footprint đã chốt. `README.md` trong project ghi cách mở và các điều kiện review.

Pin map lấy từ `E:/PROJECTS/ong_nghe_wt/bench-fw/firmware/capture_i2s/main/Kconfig.projbuild`, worktree commit `ff15885089c8fbab9fc9188d0a1ec6aba2986625`: GPIO4 BCLK, GPIO5 WS, GPIO6 SD, GPIO17 UART1 TX. WROOM pad 13/14 là USB D−/D+, pad 39 là GPIO1 ADC1_CH0. GPIO0/3/45/46 là strap; IO35–37 của N8R8 không dùng vì PSRAM. Kiểm tra pad theo ESP32-S3-WROOM-1 v1.8 tr.11–13 và [checklist Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html). GPIO0 có 10 kΩ lên 3V3 và nút BOOT; EN được kéo lên 10 kΩ, supervisor open-drain và nút RESET kéo xuống GND. C_EN DNP.

Supervisor dựa trên `E:/PROJECTS/ong_nghe_wt/power-reset/hardware/schematic/reset_power_notes/C02_reset_reference.md` (handoff `wave3_power-reset.md` chưa có lúc dựng): TLV803EA30DBZR pin 1 GND, pin 2 RESET_N, pin 3 VDD, theo TI tr.4/26. Mic IC trần U4 là DNP và J2 breakout là baseline. Symbol U4 theo INMP441 DS-INMP441-00 Rev1.1 tr.8; J2 có thứ tự pin **PROVISIONAL**, phải kiểm module mua được. Nguồn chọn AA–OFF–USB qua SW1 center-off break-before-make, AP2112K-3.3 theo Diodes tr.2; đây vẫn là thiết kế sơ bộ cần review bảo vệ và nhiệt.

## Lệnh tái lập và run

```powershell
python hardware/schematic/stethoscope_v1/generate.py
$cli = 'C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe'
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/<yyyymmddThhmmssZ>_HW_SCH_erc'
New-Item -ItemType Directory -Path $run
& $cli sch erc hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o "$run/erc.rpt"
& $cli sch export pdf hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o "$run/stethoscope_v1.pdf"
& $cli sch export netlist hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o "$run/stethoscope_v1.net"
python hardware/schematic/stethoscope_v1/check_netlist.py "$run/stethoscope_v1.net"
```

Run cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130032Z_HW_SCH_erc/`. Có `manifest.json`, SHA256 input/output, `tool_version.txt`, lệnh/log, ERC, PDF và netlist. KiCad CLI 10.0.8 ở đường dẫn trên. Các run kiểm tra trong quá trình sửa được giữ nguyên: `20261128T125547Z_HW_SCH_erc` (82 vi phạm), `20261128T125639Z_HW_SCH_erc` (33), `20261128T125745Z_HW_SCH_erc` (51), `20261128T125825Z_HW_SCH_erc` (0); lỗi cũ là lưới và symbol/label trước khi sửa, không phải kết quả cuối.

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| HW-SCH-01 | 7 sheet con, 44 symbol | sheet/symbol | TOOL_CHECK | PASS, PDF 8 trang gồm sheet gốc |
| HW-SCH-02 | 0 lỗi, 0 cảnh báo ERC | vi phạm | TOOL_CHECK | PASS theo cấu hình KiCad mặc định |
| HW-SCH-03 | 9 net then chốt đối chiếu, 53 net xuất | net | TOOL_CHECK | PASS; `check_netlist.py` và netlist trong run |
| HW-SCH-04 | GPIO 4/5/6/17 | pin | SOURCE_REPORTED + TOOL_CHECK | PASS đối chiếu firmware/pad, chưa kiểm phần cứng |
| HW-SCH-05 | TLV803 pin 1/2/3 = GND/RESET_N/VDD | pad | SOURCE_REPORTED + TOOL_CHECK | PASS đối chiếu datasheet và net EN |
| HW-SCH-06 | R11/R12 = 36/10 kΩ, C10 = 100 nF | kΩ/nF | DERIVED | PROVISIONAL, ADC/threshold cần đo |
| HW-SCH-07 | 0 | phép đo bench | NOT_RUN | Chưa có PCB hoặc mẫu lắp |

## Nguồn, thư viện và tính toàn vẹn

PDF local tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`:

| Tài liệu | Trang sử dụng | SHA256 |
|---|---|---|
| `ESP32-S3-WROOM-1.pdf` | 11–13, pin/strap | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` |
| `INMP441.pdf` | 8, pin/decoupling | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` |
| `AP2112.pdf` | 2, SOT-23-5 | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` |
| `TLV803E.pdf` | 4/26, suffix/pinout | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` |

Symbol chuẩn nhúng từ bản cài KiCad 10.0.8: `Device:R/C`, `Switch:SW_Push`, `Connector:TestPoint`, `RF_Module:ESP32-S3-WROOM-1` trong `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/share/kicad/symbols/`. Nguồn upstream thư viện: [tag 10.0.8, commit `45efbd93be87e365a21d743daf9b8a07e6414df6`](https://gitlab.com/kicad/libraries/kicad-symbols/-/tags/10.0.8); [CC-BY-SA 4.0 kèm ngoại lệ KiCad](https://www.kicad.org/libraries/license/). SHA256 file local: Device `beff265799f83e87b41fde2d56a384e48c191e66bfbb3b06e404501cfd3fc149`, Switch `e29b9ef9a0a1ae63e3a87e6dcec46ca30325eb6335fa9b8a2257c02bd891cc5e`, Connector `1596718c70ff14cc217a9297dcb48bad23bdffcca0881600e9e66be16953bf59`, RF_Module `4729266f50d22561a41c6e868e66457f3c8eaf05106c8f3c75d1be375adc8d00`. Không tái sử dụng code trong `references/upstream/`.

## Điểm mở và việc tiếp theo

1. ERC không chứng minh khả năng hoạt động. KiCad mặc định bỏ qua global label xuất hiện một lần, phép kiểm footprint filter và SPICE; netlist script kiểm tra riêng 9 net quan trọng. Cần review độc lập toàn bộ điện, nguồn và chức năng trước PCB.
2. Chọn đúng MPN/footprint J2, J3, J1, SW1, nút và linh kiện thụ động; xác minh thứ tự chân breakout INMP441. U4 là DNP khi dùng J2. Chưa đặt TVS/ESD cho USB, bảo vệ VBUS/AA, chống backfeed và cách nối shield vì gói bàn giao phần cứng còn để kỹ sư chọn; phải bổ sung trước release. Chưa xác minh tự nạp DTR/RTS; hiện dùng nút BOOT/RESET và native USB/UART header.
3. C05/SIM05 Rev.B, tải thật và nhiệt AP2112, ngưỡng VIN/ADC, thời gian reset và rung I²S/USB phải kiểm trên bench. C6 DNP trước, thử 1 nF nếu cần. Các giá trị/footprint còn PROVISIONAL được ghi trong field; không coi 0 ERC là HARDWARE_TEST.
4. Đề xuất coordinator cập nhật `STATUS.md`: source schematic 7 sheet, ERC TOOL_CHECK 0 vi phạm, run cuối ở trên; phần cứng và G0/T01 vẫn NOT_RUN. Đề xuất `decisions/DECISIONS.md`: ghi user đã giao riêng source schematic KiCad và dừng trước PCB, làm rõ phạm vi mới so với D21; giữ các linh kiện chưa chốt là PROVISIONAL. Worker không sửa hai file đó.
5. Kỹ sư phần cứng nhận source, kiểm datasheet/footprint/ESD/protection/antenna và kết quả SIM02/SIM05 Rev.B khi có, rồi mới quyết định PCB. Sau đó đo T01–T03 trên fixture/phantom; không nâng mức bằng chứng từ ERC.
