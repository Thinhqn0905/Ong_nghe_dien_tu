# Bàn giao V2-W2-CAP-ALT

## Task ID / Branch / Commit

**Task** `w2-cap-alt` và `w2-cap-alt-fix` · profile default · **Branch** `v2w/w2-cap-alt`. Baseline chọn tụ `4fd410a00d230aa71fc25bda79c96fbe59341ff3`, baseline sửa bộ sinh `6a1a09e2e4f31da4c4314bfb7fe10ce57f96bc9a`. Tra commit bàn giao bản sửa bằng `git log -1 --format=%H -- reports/handoff/v2_w2-cap-alt.md`.

## Goal

Tìm mã thay thế có tồn niêm yết cho A1.C2/C7 khi TDK C2170308 hết hàng tại LCSC. Kiểm Ceff ≥1,1 µF tại điện áp giữa hai pad, cỡ 0805, vật liệu X7R, định mức 25 V và điều kiện nguồn mua. Đưa ghi chú alternate đã ghi trong BOM vào bộ sinh A1 và đồng bộ bản BOM trong tài liệu AFE để verifier kiểm được toàn văn.

## Inputs and source revisions

- Master V2 §1–3, §5.1, §6, §15–16. D-V2-04, D-V2-08, D-V2-21 và D-V2-22 áp dụng cho nguồn mua, ngưỡng Ceff và mã chính. Điểm DC lấy từ lần chạy `.op` CR12, đối chiếu hiệu hai pad từ `dc_bias.csv`, SHA256 `654fb901a1b50fa697d4648d8a0a534f5374b8580ac5d35553b08f224445c8c0`. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Handoff CR12](v2_w2-cap-mpn.md)
- Samsung Reference Sheet 17/07/2020, tr. 1 §A/B (điện, vỏ và chân), tr. 2 §C (điều kiện đo danh định), tr. 34 §5-4 (land), tr. 38 (giới hạn áp dụng). Dữ liệu DeltaC từ Product Center đúng biến thể `CL21B225KAFNNN#`, mục DC Bias Characteristics, 25 °C, 1 kHz, 1 Vrms. [PDF Samsung qua LCSC](https://atta.szlcsc.com/upload/public/pdf/source/20230905/19223CF6CCAD7669DE904C0A86BE3BAD.pdf) · [Đặc tuyến Samsung](https://product.samsungsem.com/mlcc/CL21B225KAFNNN.do)
- Yageo spec sheet sinh 28/11/2026, tr. 1 Dimensions/Specifications, tr. 2 đồ thị Capacitance Change vs. DC Voltage Bias, tr. 4 giới hạn mô hình. Hai PDF có chữ ký `%PDF-`, URL, SHA256 và ngày truy cập trong bảng tài liệu. [PDF Yageo](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225) · [Danh mục PDF](../../docs/design/afe/cap_selection.md#tài-liệu-tải-về)
- Giá và tồn ngày 29/11/2026 ICT. LCSC và JLC Việt Nam dùng bản HTML lưu trực tiếp. element14 Việt Nam lấy qua bản trang do công cụ web đọc được vì tải trực tiếp trả HTTP 403. [Bảng nguồn mua](../../docs/design/afe/cap_selection.md#tồn-và-giá-mã-thay-thế)
- Bản sửa dùng BOM KiCad đã commit tại `6a1a09e`, BOM tài liệu AFE và các điều kiện của verifier A1. Hai PDF tụ lưu tại repo chính được kiểm lại chữ ký và SHA256 theo danh mục tải. [BOM AFE](../../docs/design/afe/bom_analog.csv) · [Verifier A1](../../hardware/schematic/cartridge_a1/verify.py)

## Commands executed / tool versions

Python 3.10.11, requests 2.31.0, NumPy 2.0.2, Pillow 12.3.0, PyMuPDF 1.28.2, thư viện footprint KiCad 10.0.8. Render ba tệp Markdown bằng Python-Markdown 3.8.2 và Edge qua Playwright. Chạy từ gốc worktree, đặt `$run`, `$repeat`, `$cad` theo các đường dẫn bên dưới. Tái lập phép tính bằng bản đầu vào đã lưu.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 "$run/fetch.py" $run
py -3.10 "$run/fetch_supplemental.py" $run
py -3.10 "$run/verify.py" $run $run
py -3.10 "$run/verify.py" $run $repeat
py -3.10 "$run/verify_delivery.py" $run $repeat
py -3.10 "$run/render_docs.py" $run
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py "$cad/analog_v2.net" --bom hardware/schematic/cartridge_a1/bom_analog.csv
git diff --check
```

Lượt sửa dùng Python 3.10.11, KiCad 10.0.8, PyMuPDF 1.28.2, ESP-IDF v6.1.1 và FreeCAD 1.1.4. Chạy từ gốc worktree, với `$a1` là run A1 đầu tiên của bản sửa bên dưới.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 hardware/schematic/cartridge_a1/generate.py
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of $a1
& scripts/regress.ps1
git diff --check
```

## Artifacts and evidence paths

- [Bảng chọn tụ và nguồn mua](../../docs/design/afe/cap_selection.md) · [BOM handoff](../../hardware/handoff/07_bom.csv) · [BOM A1](../../hardware/schematic/cartridge_a1/bom_analog.csv) · [Tờ trình chủ dự án](../../docs/design/OWNER_DECISIONS.md)
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223936Z_V2-W2-CAP-ALT_selection/` có manifest, nguồn HTML/PDF, log tải, dãy số Samsung, vệt ảnh Yageo, bảng Ceff, snapshot tồn/giá và bản render.
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T224633Z_V2-W2-CAP-ALT_recheck/` đọc lại đầu vào đã lưu. Bảy đầu ra tính toán/trích xuất khớp SHA256. `checkpoints.csv` có SHA256 `66ea0a8bb747693b7751fddea72f0e56f25881c62a34160eab07ef6b31d68658`.
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225035Z_V2-W2C_schematic/` lưu ERC, netlist, BOM sinh lại và manifest ca FAIL của verifier BOM.
- Các run của bản sửa tại `E:/PROJECTS/ong_nghe_dien_tu/runs/` gồm lượt A1 `20261128T225532Z_V2-W2C_schematic/`, lượt lặp `20261128T225606Z_V2-W2C_schematic/` và đối chiếu `20261128T225709Z_V2-W2-CAP-ALT-FIX_review/`. Manifest ghi snapshot nguồn, hash, đầu ra và kết quả. [Bộ sinh A1](../../hardware/schematic/cartridge_a1/generate.py)
- Hồi quy đầy đủ tại `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225605Z_REGRESS_V2/`. `manifest.json` dẫn tới manifest con, lệnh, log và hash; `summary.csv` tóm tắt từng bước.

## Results

| Hạng mục | Kết quả |
|---|---|
| Samsung `CL21B225KAFNNNE` | `CONDITIONAL`. Ceff sàng lọc **1,515 µF**, dư 0,415 µF. LCSC C19110 hiển thị **700.840** cái, **0,0238 USD/cái** từ 10. JLC Việt Nam niêm yết **1.300 đ/cái** từ 1, tồn hiển thị 767.489, giao 2–3 tuần. Samsung đánh dấu NRND. |
| Yageo `CC0805KKX7R8BB225` | `CONDITIONAL`. Ceff sàng lọc **1,599 µF**, dư 0,499 µF. LCSC C277470 hiển thị **417.650** cái, **0,0556 USD/cái** từ 10. element14 Việt Nam có nguồn từ kho Singapore/Anh. |
| TDK `C2012X7R1E225K125AB` và Murata `GRM21BR71E225KA73L` | `PENDING_PROCUREMENT`. LCSC hiển thị 0 cho cả hai đúng SKU. DigiKey có listing TDK đúng mã. Cước, tồn khả dụng và lịch giao VN cho đơn cụ thể còn mở. [TDK tại DigiKey](https://www.digikey.com/en/products/detail/tdk-corporation/C2012X7R1E225K125AB/2619201) |

Ca cũ `20261128T225035Z` ghi `FAIL` ở bước so toàn văn vì bộ sinh còn ghi chú cũ. Bản sửa **PASS cả hai lượt**. ERC 0 lỗi/0 cảnh báo, 21 net với 95 đầu chân nối và 1 NC, 42/42 linh kiện khớp BOM/footprint, 34 chân custom và 8 chân header khớp kỳ vọng. Cả 9 ca lỗi cố ý bị từ chối. BOM sinh lại khớp từng byte với BOM KiCad trong worktree, SHA256 `cf2af97f98e77f6e9f4ec68e6a2a9acbb613619f73f67f085b3b9b6f59e2f45f` (CRLF). Bốn trang PDF lưu trong repo khớp từng pixel ở 150 dpi với cả hai lượt xuất mới. Bản xuất lượt đầu khớp byte với PDF repo sau khi chuẩn hóa timestamp KiCad.

`regress_v2.ps1` **PASS 11/11, exit 0**, chạy đủ bước adapter. Hai preset firmware build thành công, test pin đạt 54/54 bước mỗi preset, DSP và hai bộ bench tổng hợp đều PASS. Schematic V1, A1 và kiểm hình học CAD đều PASS. A1 trong hồi quy dùng run `20261128T230458Z_V2-W2C_schematic` với BOM, bốn PNG và ảnh footprint cùng SHA256 với lượt A1 đầu. Manifest hồi quy ghi HEAD `6a1a09e` và bản sửa trong worktree, trước commit bàn giao.

## Scope of evidence

`DESIGN_ASSUMPTION` cho sàng lọc Ceff, kiểm CAD và tính nhất quán của BOM. `MODEL_SIM` cho điện áp DC A1 kế thừa CR12. Hồi quy dùng `FIRMWARE_BUILD` cho hai ảnh ESP32-S3 và `SYNTHETIC_TEST` cho DSP, bench và test pin trên máy. Nguồn mua ở mức tồn/giá niêm yết và `PENDING_PROCUREMENT`. Ceff trên linh kiện và kiểm lắp trên board ở mức `PENDING_HARDWARE`.

## Limitations / assumptions

- Cửa sổ 0–3 V bao phủ |V_DC| C2 1,53–2,03 V và C7 0–0,025 V trong các ca mô hình. Offset thực và quá độ bật/tắt cần kiểm trên board. Biên nhiệt −15% nhân với dung sai và hệ số bias là giả định sàng lọc. Kết hợp bias–nhiệt, kích thích nhỏ và lão hóa phụ thuộc mẫu/lô.
- Pad KiCad khớp hình học 0805 theo thân và đầu mạ. Ba kích thước land KiCad vượt bảng Samsung. PDF đúng mã Yageo công bố thân và đầu mạ. Duyệt land, stencil và quá trình hàn còn mở.
- Snapshot nhà bán có thể đổi theo thời điểm. Vị trí kho JLC Việt Nam, giá giao và ngày nhận cần xác nhận. Trang DigiKey chi tiết trả 403 khi tải trực tiếp. Lần tra ghi nhận listing chính xác, mã chính theo D-V2-22.

## Tự kiểm

| Điều có thể sai | Cách kiểm và kết quả |
|---|---|
| Dùng điện áp một nút hoặc lấy nhầm dấu C2 | Tính hiệu từng cặp pad từ cả năm ca CR12. C2 bench −1,780 V, góc nguồn cao −2,030 V. C7 gần 0 V và đổi dấu theo offset. Dùng trị tuyệt đối khi tra đường bias. |
| Dùng sai mã, sai trục %, hoặc hết điểm trước 3 V | Kiểm mã đầy đủ và nhãn `DeltaC` của Samsung, kiểm trang Yageo cùng trục V/% và màu nét. Lần dò ban đầu dừng ảnh ở 2,92 V. Lưu lần đó tại `calibration_probe/`, mở rộng đến ≥3 V và đối chiếu lại. Hệ số 0,60 trong phép thử âm cho 1,010 µF, thấp hơn tiêu chí. |
| Nhầm kích thước thân với land hoặc dùng bảng Samsung sai dung sai | Tra tr. 1 Samsung §B, tr. 34 dòng 2012 ±0,10 và Yageo tr. 1. Đọc hai pad 1,00 × 1,45 mm, tâm ±0,95 mm từ footprint. Kiểm chênh lệch land và cực tính của cả hai MLCC. |
| Lấy tồn SKU tương tự hoặc nhầm kho ngoại thành kho VN | So MPN/SKU trong JSON-LD gốc với cấu trúc tồn LCSC, giá bậc MOQ và HTML JLC. Ghi riêng kho Singapore/Anh theo element14. Hshop và Linh Kiện Đây Rồi trả tìm kiếm rỗng cho đúng mã. |
| Ghi nhầm C2/C7 của V1 hoặc đổi MPN chính trong BOM | So mọi cột của hai CSV với git baseline theo ID dòng. Thay đổi giới hạn ở cột ghi chú của `ANA_C2` và `C2`/`C7` A1. Kiểm một dòng trong OWNER_DECISIONS và kiểm đủ năm tệp được giao. |
| Tài liệu cắt bảng hoặc sai dấu khi render | Render và xem từng trang của ba Markdown trong run. Kiểm đủ trang PDF Samsung/Yageo và xem phóng lớn trang có đặc tuyến, thông số thân và bảng land. |
| Bộ sinh chép sai ghi chú hoặc verifier dừng ở bản BOM AFE | So toàn văn với BOM A1 ở `6a1a09e`, có chuẩn hóa CRLF/LF khi đọc blob Git. So từng cột theo ref với run FAIL, chỉ hai ô `note` của C2 và C7 đổi. Các dòng C2/C7/C10/C12/C14 khớp giữa BOM AFE và BOM KiCad. |
| Sai thông số của mã thay thế hoặc nhầm Ceff sàng lọc thành định mức | So từng MPN, cỡ 0805, X7R, 2,2 µF ±10% và 25 V theo Samsung tr. 1 §A/B, Yageo tr. 1 Dimensions/Specifications. Kiểm điều kiện đo ở Samsung tr. 2 §C, land 2012 ±0,10 ở tr. 34 §5-4 và giới hạn đường bias ở Yageo tr. 2/4. Đối chiếu 1,515/1,599 µF với bảng sàng lọc 0–3 V và mốc ≥1,1 µF của D-V2-08. |
| Ghi chú BOM làm trôi schematic, netlist hoặc PDF | So netlist mới với bản lưu và chạy lặp bằng `--repeat-of`. Source, netlist đã phân tích, bốn PNG và PNG footprint khớp hai lượt. Tự xem trang 1 giao diện, trang 2 vị trí C2, trang 3 vị trí C7, trang 4 ADC và footprint mic, rồi đối chiếu pixel PDF lưu trong repo. |
| Hồi quy chỉ hoàn tất một phần hoặc ảnh xuất thiếu nội dung | Đọc trạng thái 11 bước và manifest con, xác nhận adapter được chạy. Tự xem tám trang PDF V1 và bốn hình CAD (tách lớp và mặt cắt của hai cartridge). Render lại và xem từng trang handoff bản sửa. |

## Impact on V1 and shared interface

Phạm vi áp dụng là phương án linh kiện cho tụ ghép mic/AFE và AFE/ADC trên A1. Diff tài liệu và ghi chú BOM xác nhận cấu hình hiện hành của V1/INMP441, ICD J_CART và D31–D36. Mã chính TDK và footprint A1 theo D-V2-22.

## Open decisions / next step

**Đề xuất D-V2-23 (ID tạm)**. Ghi Samsung `CL21B225KAFNNNE` và Yageo `CC0805KKX7R8BB225` là alternate có điều kiện cho A1.C2/C7. Dùng bộ sinh A1 làm nguồn của ghi chú BOM KiCad và đồng bộ các dòng tụ trong BOM AFE theo verifier. Owner chọn đầu mối sau khi xác nhận lô, tồn khả dụng và giao VN. Kỹ sư duyệt land/stencil cho mã chọn. Khi có mẫu, đo điện dung tín hiệu nhỏ tại DC bias giữa hai pad và xác nhận ≥1,1 µF trước khi dùng kết quả thu để đánh giá dải trầm.
