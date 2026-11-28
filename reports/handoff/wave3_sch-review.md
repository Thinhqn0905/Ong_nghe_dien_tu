# Bàn giao Wave 3 · sch-review

**Schematic chưa sẵn sàng bàn giao để layout hoặc chế tạo.** Review hoàn tất, ghi **2 blocker, 4 major, 4 minor**. Ưu tiên đóng reset khi rail thấp và đường cấp ngược nguồn. Các kết nối EN, BOOT, GPIO I²S, USB, UART và cầu chia D32 khớp ở mức CAD. [Bảng finding và checklist từng trang](../review/wave3_schematic_review_by_D.md)

Bản review là schematic và PDF trong `wave3/sch-review`, baseline `fbedf0c70d1f9898b208ca2bfcd0a3fa33921403`. Khi rà tích hợp, repo chính đã có `263c653` bỏ R13 DNP và `d80b2ce` bỏ nhắc R1 trong tài liệu. Hai lượt kiểm chạy trên snapshot được giao, trong đó R13 và C6 vẫn DNP. D01 liên quan tới R14/U4 và rail thấp, nên việc bỏ R13 DNP riêng lẻ chưa đóng D01. Coordinator cần chạy lại ERC/netlist/PDF trên revision chuẩn bị phát hành.

## Run và lệnh tái lập

Gốc run là `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

- `20261128T143813Z_HW_SCH_review_D`: lượt chính, `expected.md`, netlist KiCad native và XML, `erc.rpt`, PDF xuất lại, PNG trang 1–8, crop findings, ảnh nhà bán HS1271V, `checks.tsv`, `nets.tsv`, `analysis.json`, `manifest.json`.
- `20261128T143829Z_HW_SCH_review_D`: lượt sạch thứ hai, có `replay.json`. 8/8 PNG trùng SHA-256 giữa hai lượt và 8/8 ảnh PDF checkout trùng với PDF xuất lại trong từng lượt. Các phần XML về linh kiện, thư viện và net trùng, các bảng so và toàn bộ crop trùng.
- Hai lượt chẩn đoán `20261128T143709Z_HW_SCH_review_D`, `20261128T143745Z_HW_SCH_review_D` được giữ. Bước xuất và render đã tạo file. Ghi phiên bản bị dừng do PowerShell coi stderr từ `pdftoppm -v` là lỗi. Hai lượt chính dùng script đã khắc phục và exit code 0.

Từ gốc worktree có source reviewed, tái lập theo lệnh dưới đây. `run.ps1` tạo bản sao source vào từng thư mục run và gọi KiCad CLI 10.0.8, MiKTeX `pdftoppm` 24.04.0 ở 150 dpi. `audit.py` dùng Python 3.10.11 và Pillow 12.3.0. `record.py` ghi SHA-256, nguồn, tool và phép so lặp. Giữ thư mục cũ để truy vết.

```powershell
$main = 'E:/PROJECTS/ong_nghe_dien_tu'
$seed = Join-Path "$main/runs" '20261128T143813Z_HW_SCH_review_D'
$runs = foreach ($i in 1..2) {
    $stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
    $run = Join-Path "$main/runs" ("${stamp}_HW_SCH_review_D")
    New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
    Copy-Item "$seed/run.ps1","$seed/audit.py","$seed/record.py","$seed/expected.md" $run
    Copy-Item "$seed/Hshop-HS1271V-0200.jpg","$seed/Hshop-HS1271V-0201.jpg" $run
    & "$run/run.ps1" $run | Out-Host
    python "$run/audit.py" $run | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "Audit thất bại tại $run" }
    $run
}
python "$($runs[0])/record.py" $runs[0] $runs[1] (Get-Location).Path $main
```

Các entry point bên trong script, chạy tại `<run>/source`.

```powershell
$k = 'C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe'
& $k sch export netlist -o "$run/stethoscope_v1.net" stethoscope_v1.kicad_sch
& $k sch export netlist --format kicadxml -o "$run/stethoscope_v1.xml" stethoscope_v1.kicad_sch
& $k sch erc -o "$run/erc.rpt" stethoscope_v1.kicad_sch
pdftoppm -r 150 -png stethoscope_v1.pdf "$run/page"
& $k sch export pdf -o "$run/reexport.pdf" stethoscope_v1.kicad_sch
pdftoppm -r 150 -png "$run/reexport.pdf" "$run/reexport"
```

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái và dấu vết |
|---|---:|---|---|---|
| SCH-D-VIS | 8, 150 | trang, dpi | TOOL_CHECK | Đã đọc 8/8 trang A3. Có lỗi xuất bản D06–D09. |
| SCH-D-ERC | 0 / 0 | lỗi / cảnh báo | TOOL_CHECK | PASS cấu hình hiện hành, 4 rule bỏ qua. `erc.rpt` cả hai lượt. |
| SCH-D-NET | 31 / 155 / 33 / 0 | net sử dụng / đầu chân sử dụng / NC một đầu / net sử dụng một đầu | TOOL_CHECK | PASS tập đầu chân độc lập. `expected.md`, `nets.tsv`. |
| SCH-D-PIN | 159 / 159 | phép đối chiếu | TOOL_CHECK | PASS net, pin, value và DNP. Tính đúng vật lý J2 theo D27 và footprint chưa gán vẫn mở. `checks.tsv`. |
| SCH-D-REPLAY | 8 / 8 | trang | TOOL_CHECK | PASS SHA-256 giữa hai lượt và giữa PDF bàn giao/PDF xuất lại ở mỗi lượt. `replay.json`. |
| SCH-D-ADC | 1,34965 | V tại ADC | DERIVED | PASS bài toán DC ở VIN 5,5 V, biên R ±1%, tải/rò ADC bằng 0. C07/T01 còn mở. `analysis.json`. |
| SCH-D-RESET | −21,219 / −348,485 | µs / ms margin nhả | CIRCUIT_SIM kế thừa | FAIL với LOW=0 Hi-Z ở ramp 0,1 ms và 500 ms. Rev.D `20261128T141833Z_SIM02_revd_discrete` case001 và `20261128T143601Z_SIM02_revd_discrete` case011. Bao reset của linh kiện thật BLOCKED. |
| SCH-D-HW | — | — | NOT_RUN | T01–T03, nhiệt, mẫu HS1271V, USB attach/backfeed, EN theo ramp và in A3 thật chưa thực hiện. |
| SCH-D-RELEASE | 2 / 4 / 4 | blocker / major / minor | TOOL_CHECK + SOURCE_REPORTED + DERIVED + CIRCUIT_SIM kế thừa | BLOCKED bàn giao cho layout/chế tạo. [Review D01–D10](../review/wave3_schematic_review_by_D.md#findings) |

## Tự kiểm

- **Đọc trực quan.** Mở trực tiếp cả tám PNG và chín crop của lượt chính ở 150 dpi, đối chiếu A3, ref/value, dây/chấm nối và các dấu NC. Đã mở hai ảnh của HS1271V từ trang nhà bán để đối chiếu hình dạng và nhóm tín hiệu. Phần ảnh ở lượt sạch có cùng SHA-256. Bản in giấy chưa kiểm.
- **Đối chiếu từng mục.** Tạo danh sách `expected.md` trước lần xuất đầu tiên. Sau khi xuất XML, đối chiếu cả tập đầu chân của 31 net, pinout, R/C, cờ NC/DNP, nguồn, USB, supervisor, D23–D32, firmware, handoff và từng trang. Checklist và trạng thái từng cụm nằm trong [review](../review/wave3_schematic_review_by_D.md#checklist-điện-và-đối-chiếu-nguồn).
- **Chạy lại sạch.** Xuất netlist, ERC, PDF và render trong hai thư mục nguồn sao chép độc lập. So nội dung XML có liên quan và SHA-256 từng ảnh. 0 lỗi ở phép so lặp. Hai lượt chẩn đoán vẫn có dấu vết.
- **Phản biện 1 · nhầm pad hoặc góc nhìn.** So Bảng 3-1 WROOM với pad 19/20 theo GPIO và 13/14 theo pad, UART pad 37/36 và pad GND 40/41. So tiếp GCT gộp cặp A/B theo đúng cực và BAT54S pin 3 là điểm giữa. Pinout chức năng khớp, hướng lắp J2 và footprint J3 còn chờ.
- **Phản biện 2 · ERC sạch dù thiếu kéo hoặc hở nguồn.** So toàn bộ tập đầu chân EN, GOOD, TD, GND, VIN, 3V3 và vị trí PWR_FLAG trên ảnh/source. R14, R21, SW2 và C5 có đủ. Đọc hai ngõ ra open-collector, tính tải pull-up và kiểm hành vi ngoài common-mode bằng datasheet và case Hi-Z Rev.D, còn D01.
- **Phản biện 3 · đảo chiều diode, nhầm mV/V và timing ADC.** So anode D1.1/cathode D1.3 và đường R24 theo source. Tính lại R trên thấp/R dưới cao cho 1,34965 V, so mốc 5 ms của EN với ≥20 ms chờ ADC và kiểm firmware lưu trạng thái STOP trong phiên. Sai số động và hành vi qua reset còn mở.
- **Phản biện 4 · PDF và source khác revision.** Xuất lại PDF từ bản sao source rồi so 8/8 PNG trùng PDF bàn giao. Đối chiếu R13 DNP ở baseline với commit bỏ R13 sau đó trong repo chính.

## Datasheet và nguồn

Các PDF đã có tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Đã kiểm chữ ký `%PDF` trước trích xuất. Không cần tải thêm datasheet. Hai JPG Hshop lưu trong run, có hash và URL trong manifest.

| Tệp | Trang sử dụng | SHA-256 và nguồn |
|---|---|---|
| `ESP32-S3-WROOM-1.pdf` v1.8 | 11–16, 27–28, Fig. 9-1 | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` · [Espressif WROOM](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| `INMP441.pdf` Rev.1.1 | 4–6, 8, 10–12, 15 | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` · [TDK InvenSense](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf) |
| `AP2112.pdf` DS39724 Rev.2-2 | 1–3, 8 | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` · [Diodes AP2112](https://www.diodes.com/datasheet/download/AP2112.pdf) |
| `TL431_TI.pdf` SLVS543S | 4, 9 | `ed2e90697de4e2c553195514adf1ee59cda42863716b6ef702b8304a5b921d22` · [TI TL431](https://www.ti.com/lit/ds/symlink/tl431.pdf) |
| `LM393_TI.pdf` SLCS005AH | 3–4, 8, 10 | `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` · [TI LM393](https://www.ti.com/lit/ds/symlink/lm393.pdf) |
| `BAT54S_Diodes.pdf` DS11005 Rev.35-2 | 1–2 | `60fc13d1c6e1086759bfbb91871c1a4648db7464461d3904a539d5c52a668bfa` · [Diodes BAT54S](https://www.diodes.com/datasheet/download/BAT54S.pdf) |
| `GCT_USB4105.pdf` Rev. B4 | 1 | `fb331fbabee8392ed2937ed757c1610cb0f174b84625147c0b580a18eea8c0e5` · [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf) |
| `TPD2EUSB30.pdf` | 3, 5 | `0598c5db22020f75981a25648f963d7065f76d9a3635c2bacb98cbfc49884d33` · [TI TPD2EUSB30](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) |

## Điểm mở và đề xuất điều phối

- **STATUS/SESSION_STATE.** Ghi review độc lập hoàn tất trên baseline `fbedf0c`, 2 blocker, 4 major, 4 minor. CAD/TOOL_CHECK ghi riêng với Rev.D và T01–T03. Giữ các case FAIL trước đó.
- **DECISIONS.** Giữ D25 CONDITIONAL và D30 PROVISIONAL đến khi đóng D01/D02. Nếu đổi topology/linh kiện chính, trình trước phương án và bằng chứng. Làm rõ D26 qua brownout và phạm vi áp ngưỡng VIN ở cả hai vị trí SW1, giữ D31/D32 cho tới khi có ngân sách đo mới.
- **Bước tiếp theo.** Đóng D01/D02 trước khi giao layout, xác nhận mẫu J2 và triển khai J3/ESD, chốt rail mic và chính sách D26. Sửa trình bày trong source rồi chạy lại kiểm PDF/netlist trên commit phát hành. Gắn mã lô, bản build và trace T01–T03 trước khi cập nhật mức bằng chứng.
