# Bàn giao Wave 3 · bom-review

Review trên `wave3/bom-review`, nền `fbedf0c` (xem SHA đầy đủ trong manifest). Schematic tham chiếu khớp D30–D32 trong các kiểm tra CAD. **BOM đặt hàng còn PROVISIONAL** vì còn thiếu footprint, mã mua, giá và xác nhận mẫu. Kết quả gồm [báo cáo 11 finding](../review/wave3_bom_review_by_default.md) và [BOM tổng cho 1 bộ và 3 bộ](../../hardware/handoff/bom_v1_summary.csv).

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---|---|---|---|
| BR-01 | 59 dòng KiCad, 61 designator kể cả 12 TP và 2 DNP | dòng / vị trí | TOOL_CHECK, `bom_raw.csv`, `cad_instances.csv` | PASS đối chiếu số lượng. 54/59 dòng thiếu MPN và footprint |
| BR-02 | 17 dòng ứng viên, 96 dòng nguồn, 61 designator có truy vết | dòng / vị trí | TOOL_CHECK, `source_crosswalk.csv`, review và BOM tổng | Đã đối chiếu. Chi tiết thiếu/lệch ở BOM-01–09 |
| BR-03 | 57 HTTP 200, 7 HTTP 403, 0 HTTP 404/410 trên 64 URL trong hai lần GET | URL | TOOL_CHECK cho HTTP, SOURCE_REPORTED cho danh tính/giá, HTML và `http_status.csv` | PROVISIONAL giá và giao. Có 200 trả chặn/khung hoặc sai biến thể |
| BR-04 | 51/51 đích, 5/5 anchor trong 10 Markdown handoff | link / anchor / tệp | TOOL_CHECK, `relative_links.csv` | PASS link tương đối. Nội dung cũ và ghi chú R12 ở BOM-04/05/10 |
| BR-05 | 160/51 ±1%, 100 nF. Biên VADC 1,34965 tại VIN 5,5. Ngưỡng D31 4,0/4,1 | kΩ, %, nF, V | TOOL_CHECK sơ đồ/source firmware và DERIVED ở tải/rò ADC bằng 0 | PASS đối chiếu D31/D32. C07/T01 chờ mẫu |
| BR-06 | 26 nhóm có giá, 12 nhóm cần giá. Chi 661.030 + 2,37 cho 1 bộ và 1.871.090 + 4,53 cho 3 bộ | nhóm, VND + USD | SOURCE_REPORTED giá và DERIVED nhân số gói, `bom_totals.json` | PROVISIONAL. Tổng bán phần theo gói, chưa gồm phí giao, thuế ngoài niêm yết và công lắp |
| BR-07 | 19/19 đầu ra CAD/link nội bộ tất định và 3/3 đầu ra tổng hợp trùng SHA-256 | tệp | TOOL_CHECK hai run sạch | PASS. So HTTP theo mã và nội dung từng lần, dữ liệu nhà bán có thể đổi |
| BR-08 | 8/8 trang PDF đã mở PNG 130 dpi | trang | TOOL_CHECK bằng mắt, `sheet-1.png` đến `sheet-8.png` | PASS đọc được các trang và nhãn kiểm. Thiếu ESD và footprint là finding thiết kế |
| BR-09 | T01 và giá/tồn tại checkout | — | NOT_RUN | PENDING_HARDWARE / PROVISIONAL |

## Run và tái lập

Gốc run là `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Entry point và script tính BOM nằm tại `20261128T143648Z_BOM_REVIEW_default/`. Kết quả chốt ở **`20261128T144103Z_BOM_REVIEW_default`** và lần lặp sạch **`20261128T144153Z_BOM_REVIEW_default`**. Run trung gian giữ export thăm dò, thử parsing và lần tra phát hiện URL LCSC nháp trỏ sang cầu chì, sau đó đã sửa thành C83574. Hai run chốt dùng link Diodes đúng mã.

Chạy từ gốc worktree với KiCad 10.0.8, Python 3.10, curl và MiKTeX pdftoppm. Mỗi lần gọi audit tạo thư mục mới và ghi lệnh đầy đủ vào manifest.

```powershell
$tool = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T143648Z_BOM_REVIEW_default'
$first = py -3.10 -X utf8 "$tool/audit_bom.py"
if ($LASTEXITCODE -ne 0) { throw 'Audit 1 lỗi' }
$again = py -3.10 -X utf8 "$tool/audit_bom.py" --repeat-of $first
if ($LASTEXITCODE -ne 0) { throw 'Audit 2 lỗi hoặc lệch kết quả CAD' }
py -3.10 -X utf8 "$tool/summarize_bom.py" $first
if ($LASTEXITCODE -ne 0) { throw 'Tổng hợp 1 lỗi' }
py -3.10 -X utf8 "$tool/summarize_bom.py" $again
if ($LASTEXITCODE -ne 0) { throw 'Tổng hợp 2 lỗi' }
foreach ($name in @('bom_v1_summary.csv', 'bom_totals.json', 'source_crosswalk.csv')) {
    if ((Get-FileHash "$first/$name").Hash -ne (Get-FileHash "$again/$name").Hash) {
        throw "Hai run lệch $name"
    }
}
git diff --check
```

`manifest.json` ghi SHA-256 schematic, netlist, BOM KiCad, PDF, PNG, trang HTML và tài liệu dùng. `bom_summary_verification.json` ghi SHA-256 nguồn và kết quả tổng hợp. Lệnh xuất dùng `kicad-cli.exe sch export bom --fields 'Reference,Value,MPN,Datasheet,Footprint,QUANTITY,DNP'` và netlist lấy từ cùng project. Giá LCSC lấy từ bậc MOQ trong HTML và được kiểm lại khi tổng hợp. Giá các nguồn còn lại chốt theo bằng chứng ghi trên mỗi dòng CSV. Khi kiểm giá ở thời điểm mới, rà lại báo giá VND/USD và MOQ.

## Tự kiểm

| Checklist brief và tài liệu hãng | Bằng chứng và kết quả |
|---|---|
| Brief §0/§5 và gói BOM-1, đối chiếu từ CAD sang nguồn và chiều ngược | Reference, Value, MPN, Datasheet, Footprint, DNP và Quantity có trong `bom_raw.csv`. `source_crosswalk.csv` và `bom_v1_summary.csv` khép đủ hai phía. Lịch sử MAX809T/TLV803 và ADC cũ được phân loại. Tồn tại 1 ghi chú R12 sai ở sourcing dòng 69. |
| Gói BOM-2, kiểm GET và nội dung nhà bán | Kiểm các mã bắt buộc theo bảng link trong review. Mỗi run giữ response headers và body. Trạng thái 403 hoặc 200 kèm trang chặn được ghi PROVISIONAL. Các lựa chọn sai mã và khác dung sai có finding. |
| Gói BOM-3, D15–D32 và link | Kiểm từng quyết định ở báo cáo và 51 link/5 anchor trong run. D31/D32 khớp schematic và mặc định firmware. Chờ đo C07/T01, và cập nhật dẫn nguồn SIM05 Rev.B trong handoff. |
| Gói BOM-4, tổng và giá | Kiểm có nguồn cho 26 dòng giá, giữ riêng VND/USD. So chi gói nguyên trên 1/3 bộ, kiểm DNP bằng 0 và không nhân giá gói như giá từng cái. |
| Brief §7–8, giới hạn bằng chứng | Hai run sạch có raw, hash, tool và command. Các case FAIL cũ giữ nguyên. Nhiệt nguồn và reset chờ phép đo T01. |
| Datasheet WROOM-1 v1.8 tr.3/10–12, AP2112 DS39724 tr.2/12 | Đối chiếu U1 N8R8, GPIO1/pad 39, AP2112K-3.3TRG1 SOT-25/G3P, chân 1 VIN, chân 3 EN, chân 4 NC, chân 5 VOUT. PDF tr.2/4/7 và netlist. |
| TI TL431 SLVS543S tr.4 và LM393 SLCS005AH tr.3, Diodes BAT54S DS11005 tr.1–2 | So SOIC D và thứ tự pin. LM393 OUT A/B 1/7 và VCC/GND 8/4, C5 bypass. TL431 nối K 1/8, GND 2/3/6/7, NC 4/5. BAT54S pin 1 anode nhận xả TD qua R24, pin 3 về GOOD, pin 2 NC. PDF tr.3 và netlist. |
| INMP441 DS-INMP441-00 Rev.1.1 tr.8/11 và GCT USB4105 bản vẽ tr.1 | Mic bottom port, L/R về GND, pull-down SD cần đối chiếu có sẵn trên breakout. Kiểm GCT D+/D− theo cặp A/B và CC1/CC2 có hai Rd 5,1 kΩ. Footprint, shield và ESD chờ review. |
| Espressif mục ADC | GPIO1 là ADC1_CH0, C10 100 nF, yêu cầu ≤1,4 V trong 5 ms đầu sau EN đạt 0,75×VDD cho nhánh áp thấp D32. Tính lại `5,5 × 51,51 / (158,4 + 51,51) = 1,34965 V`. Chờ trace để xác nhận trên board. [Hướng dẫn Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc) |

Đã mở đọc tám PNG trang A3 ở 130 dpi. Các PNG đọc trực tiếp từ bản render trung gian trùng SHA-256 từng trang với cả hai run chốt.

| Trang | Quan sát |
|---|---|
| 1 | Bảy sheet, net VBAT sau SW1, USB, EN và đường I²S. |
| 2 | J1 3×AA, selector SW1, pin U2, C1–C4 và ghi chú D25. |
| 3 | U3/U4, pin bypass C5, xả D1 và timer TD, RV1, R14/R21, cờ DNP và TP8–TP12. |
| 4 | U1 N8R8, EN/pad 3, ADC/pad 39, UART0/1, BOOT và điện trở series. |
| 5 | J2 HS1271V, L/R nối GND, R4, C9 và C11. |
| 6 | J3, CC1/CC2 5,1 kΩ, D±, cờ NC shield và SBU, ghi chú ESD. |
| 7 | R11 160 kΩ trên, R12 51 kΩ dưới, C10 100 nF, ghi chú hai biên D31 và startup D32. |
| 8 | Đủ TP1–TP7 và chú thích dẫn TP8–TP12 về sheet reset. |

Các cách kết quả có thể sai đã được kiểm.

1. **Mất DNP khi chỉ đọc CSV KiCad.** So netlist và PNG tr.3. C6/R13 bật cả hai cờ, dòng BOM tổng có số lượng 0. R4 100 kΩ vẫn là một vị trí lắp.
2. **Đảo cầu chia hoặc nhầm 47 kΩ là giá trị ADC.** So `VBAT.pins`, `VBAT_ADC.pins`, `GND.pins`, `TD.pins` và Kconfig. R11 nối VIN, R12 xuống GND, C10 song song R12. R23 thuộc TD, D32 khớp source.
3. **Đúng tên họ nhưng sai chân, thiếu bypass hoặc kéo lên.** So datasheet U3/U4/D1, `3V3_SYS.pins`, `GND.pins`, `GOOD.pins`, `EN.pins` và PNG tr.3. C5, R14 và R21 có đủ, hướng D1 khớp đường xả. ESD USB vẫn là thiếu sót riêng ở BOM-07.
4. **HTTP 200 tưởng mua được linh kiện đúng.** So title, hãng, grade, chân, dung sai và bao gói. Mouser trả Access Denied, Shopee trả khung, Hshop mô tả họ WROOM, DevKit N16R8 sai đối tượng, R19 VN ±5% sai yêu cầu. Nguồn chính và phương án xác nhận đã ghi trong review.
5. **Nhầm giá từng cái với giá gói, hoặc đếm 12 TP như 12 terminal mua.** So trực tiếp HTML và tính lại số gói. R11/R12/R19 mua tối thiểu 100 chiếc mỗi mã ở nguồn dùng cho dự toán, BAT54S-7-F tối thiểu 5 chiếc. TP mặc định là pad, AA cần 3 viên/bộ, header UART 6 chân/bộ. Tồn/giá giao và footprint thật vẫn chờ xác nhận.

Các PDF hãng đều lấy từ `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/` đã có sẵn. Đã kiểm chữ ký `%PDF` và ghi SHA-256 trong manifest hai run. Không phát sinh tệp datasheet tải mới. Không có thay đổi schematic, topology hoặc quyết định. T01–T03, độ đúng package vật lý, nhiệt, reset và ADC động vẫn chờ phần cứng.

## Đề xuất điều phối

- **STATUS/SESSION_STATE:** ghi đã review 61 designator, BOM mua PROVISIONAL và 12 nhóm chưa có giá. Cập nhật dẫn chứng SIM05 Rev.B 117/7/168 và giữ bảy FAIL nhiệt, T01 vẫn NOT_RUN. Dẫn BOM tổng và hai run.
- **DECISIONS:** giữ D30–D32. Đề nghị ghi D32 đã khớp schematic và mặc định firmware. Ghi riêng các điểm chưa chốt gồm ngân sách sai số C07, footprint/procurement, ESD USB và mẫu D30.
- **Việc tiếp theo:** kỹ sư đối chiếu footprint, pinout và nguồn chính xác. Đồng bộ BOM ứng viên và sourcing với D30/D32, sửa chú thích R12. Hỏi giá các nhóm còn thiếu, xác nhận giá/tồn, rồi kiểm T01 với revision và mẫu đã truy vết.
