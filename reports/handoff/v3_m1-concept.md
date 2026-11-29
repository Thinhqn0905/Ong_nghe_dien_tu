# M-W1 · Bàn giao m1-concept

**Task ID** M1_CONCEPT / m1-concept · **Branch** `m3w/m1-concept` · **Commit CAD** `d982126207e361aaa475183bf8074ba7bfc6846e` · **Baseline** `0e0b38885014eda4f5ddf7645ef532002120318b`.

## Mục tiêu (Goal)

Dựng bộ part FreeCAD V3 có một đế PVC/FT-801 dùng chung, top A và một manifold B, chuẩn bị cho A-D, A-A và B trên cùng một main PCB revision mới. Chuyển tọa độ, giữ chỗ, giới hạn và số liệu L/A/V hình học cho M-W2.

## Đầu vào (Inputs)

Spec §0–3, §5, §7, §13, audit/task graph M-W0, `decisions/DECISIONS.md`, D-V3M-01…03 và ICD V2 08/11. Builder V3 dùng lại `record`, `require`, `write_json` từ `mechanical/adapter_v2_build.py` tại baseline, và kế thừa cặp côn barb, guard kiểu B-rep, vòng gioăng chịu nén và quy trình export/reimport. M-W0 có hồi quy V2 184/184 khóa giống nhau.

Bốn PDF đã lưu ở repo chính `references/datasheets/`. Đối chiếu chữ ký `%PDF` và SHA-256 ghi trong manifest. FT-801 IFU tr.1 theo bản lưu đã kiểm ở M-W0/V2; INMP441 DS-INMP441-00 Rev.1.1 tr.17, 19; ICS-40730 DS-000139 Rev.1.1 tr.11, 13; JST eXH tr.1, 4–5. Dùng số đo thật khi có G0. [FT-801](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf) · [INMP441](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) · [JST eXH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)

## Lệnh (Commands)

Chạy tại thư mục gốc worktree với FreeCAD 1.1.4 / Python 3.11.14; render bằng Python 3.10.11 và Matplotlib 3.10.8.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$fc = 'C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '_M1_CONCEPT_nominal')
& $fc mechanical/adapter/adapter_build.py --run $run
py -3.10 mechanical/adapter/adapter_build.py --render $run
```

Đặt hậu tố run mới khi đổi tham số. Ví dụ thêm `--set Bore=2.0` vào lệnh build rồi render cùng đường dẫn đó. Manifest mỗi run lưu lệnh đã thực thi và SHA của source, CSV, baseline, PDF, kết quả.

## Hiện vật (Artifacts)

- [Concept và so sánh B1/B2](../../mechanical/adapter/concept_tradeoff.md) · [ICD](../../mechanical/adapter/interface_control.md) · [CSV](../../mechanical/adapter/parameters.csv).
- [Builder](../../mechanical/adapter/adapter_build.py) · [FreeCAD và Spreadsheet](../../mechanical/adapter/adapter.FCStd). Trong cây mô hình, `Parts` chứa các chi tiết, `References` chứa carrier/package proxy, gioăng ép và bao A1, `AirDomains` chứa miền khí. Dùng phím Space để bật/tắt từng chi tiết. Chỉnh CSV hoặc truyền `--set` rồi dựng lại; Spreadsheet là snapshot của run.
- [Hình top A và B1](../../mechanical/adapter/drawings/modular_preview.png) · [Mặt cắt qua hai port và so sánh khoang](../../mechanical/adapter/drawings/plenum_section.png).
- Run mã đã commit `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014101Z_M1_CONCEPT_committed/`. Có `manifest.json`, `results.json` chứa geometry từng solid và L/A/V, `self_check.json` lưu đối chiếu và FAIL lệch tâm biên, 15 STEP preview và hai PNG.

## Kết quả (Results)

| Hạng mục | Kết quả |
|---|---|
| Phương án PROVISIONAL | B1 rãnh mở và hai cổng đối xứng X=±12 mm. Top một cổng cho A-D/A-A. Hai lối dây D +Y và A −Y, mỗi lối có tai dây rút. |
| B-rep và STEP, TOOL_CHECK | 27 đối tượng B-rep hợp lệ sau lưu và mở lại FCStd, 15 STEP đọc lại, giữ số solid, sai khác thể tích ≤ 0,0001 mm³ và bbox ≤ 0,0001 mm theo ngưỡng kiểm. Mỗi gá gồm hai tai rời trong một đối tượng. |
| Đường âm, TOOL_CHECK | A-D/A-A/B/B bịt A mỗi miền khí có một solid. Miền B giao đế và top 0 mm³ theo kiểm Boolean, nối tới cả hai proxy cửa package. Blank chặn đầu nhánh A ở mặt carrier và giữ thể tích khí cụt 23,147 mm³. |
| L/A/V, DERIVED | Plenum rãnh 135,748 mm³. B1/B2 vùng từ mặt ghép đến đáy seat 169,727/158,180 mm³. A-D/A-A/B toàn miền 68,766/73,417/224,634 mm³ từ đầu barb tới cửa package proxy. Lỗ đứng B-D/B-A dài 3,20 mm. |
| Barb và gioăng | Ø2,05 cho thành 0,900 mm nominal; Ø2,60 V2 có coupon đối chứng. Nén nominal 20% ở gioăng ghép và từng gioăng mic. |

## Phạm vi bằng chứng (Scope of evidence)

TOOL_CHECK cho hình học danh định, DERIVED cho L/A/V và ước lượng quán tính. Gói M-W1 bàn giao part nominal và preview. MG1 vẫn CONDITIONAL_ELECTRICAL; MG2 chờ assembly, collision, sweep/negative đầy đủ và kiểm STEP/STL M-W2. MG4 PENDING_HARDWARE, MG5 PENDING_COUPON. Worker tự đọc hình và số liệu; review độc lập theo task graph M-W2/M-W3.

## Giới hạn (Limitations)

- G0 còn thiếu ID/OD và lực ống, hướng/bề mặt thật HS1271V/ICS-40730, carrier, độ phẳng, bề dày gioăng sau ép và giữ kín. ICS-40730 PENDING_PROCUREMENT; lắp analog PENDING_HARDWARE.
- Bao A1 minh họa 28 × 32 × 10 mm; outline, khả năng đặt AFE sát mic và giữ chỗ main/đầu cắm BLOCKED. Gá hiện dùng cữ cứng mép PCB và vít pilot mù. Phụ thuộc vùng trống PCB, vít đúng chiều dài, độ ăn ren, lực kẹp và độ phẳng sau in.
- Chỉ model blank tại A của B. M-W2 cần kiểm cả hai vị trí, va chạm đai ốc/đồ nghề, vòng rút phích, dây, gasket khi lệch và các tổ hợp dung sai. Miền khí lý tưởng bỏ khe quanh mặt ghép, tải package nội, PVC tự do và đầu nghe. Slicer, rò âm và âm học cần evidence riêng.

## Ảnh hưởng V2

D-V3M-01 giới hạn ngoại lệ D-V2-02/14 cho main revision mới với hai DIN. Main V2 chỉ có một DIN; cơ khí B ghép hai cảm biến nhưng dual capture cần dual ICD/nguồn/clock đã duyệt. D-V3M-02 chốt đúng hai mic, thay điều kiện số lượng còn mở ở D-V2-01. Quy tắc an toàn tắt nguồn, chờ xả và không ghép hai SD/DOUT giữ hiệu lực. Giao diện top V3 mới; legacy V2 dùng bộ gá/V2 J_CART riêng. Spec chương 11/13 mô tả nhiều deliverable cuối đợt; phân công M-W0 giao assembly, kiểm hoàn chỉnh và xuất mesh cho M-W2. D19 thuộc Wave 3 V1; phân công M-W0 của đợt V3 gọi profile E và giao kiểm độc lập cho B/D.

## Câu hỏi cho owner

1. **Bore và quy trình in.** Ø2,05 có đủ hai line 0,42 mm theo guard nhưng thu hẹp tiết diện 37,8%. Ø2,60 giữ tiết diện V2 nhưng thành 0,625 mm cần một quy trình thành mỏng được chứng minh hoặc insert. Khuyến nghị giữ cả hai coupon và dùng Ø2,05 cho preview trong lúc chờ G0, slicer, test rò/âm.
2. **Carrier chung với A1 hay carrier riêng gần A1.** Chung board có đường analog ngắn, cần outline mới và chốt vùng ép. Carrier rời giúp giữ nhỏ gá nhưng cần kiểm dài trace/dây, nhiễu và độ chắc mối nối. Khuyến nghị hỏi kỹ sư về outline chung và hai mặt PCB trước khi freeze; dùng carrier proxy và vùng A1 giữ chỗ trong M-W1.
3. **Cách ép và bảo trì.** Pilot M2.5 in sẵn gọn nhưng có rủi ro mòn ren. Insert/captive nut tăng thể tích và cần kiểm chạm plenum. Khuyến nghị thử coupon pilot trước, đo mô-men/độ lặp và chọn fastener sau khi biết vật liệu, chiều dài và số chu kỳ.

## Đề xuất quyết định D-V3M-xx

- Coordinator cấp ID cho đế V3 + một top A + B1 rãnh mặt ghép, gá rời D/A, dây ±Y. B mặc định giữ hai mic lắp nguyên khi đổi stream; A dùng top một cổng; blank chỉ dành cho thử riêng.
- Coordinator cấp ID cho thử barb V3 bore Ø2,05 và coupon đối chứng Ø2,60, giữ profile ngoài V2 đến G0. Chốt bore và line width theo fit, đường chạy slicer, rò và dữ liệu âm.

## Tự kiểm

| Dòng đối chiếu | Kiểm đã thực hiện |
|---|---|
| §0–2, D-V3M-01…03 | Kiểm branch/baseline và diff giới hạn phạm vi. So A-D/A-A/B, một main mới, đúng 01 INMP441 + 01 ICS-40730 dùng lại theo cấu hình. Đối chiếu legacy J2/J7, hot-swap và nguồn V2. |
| §3, §5 · PVC và barb | IFU tr.1 nêu PVC ID 4 mm danh nghĩa. Tính độc lập thành V2 (3,85 − 2,60)/2 = 0,625 mm. Run biên `20261129T013818Z_M1_CONCEPT_thin-wall` dùng tip 3,8 và bore 2,1, cho 0,85 ≥ 0,84 mm. Run `20261129T013818Z_M1_CONCEPT_bore-override` xác nhận CLI Bore=2,0 cho thành 0,925 mm. |
| §5 · Hai bottom-port và vị trí | INMP441 tr.17, Hình 14 và tr.19, Hình 16; ICS-40730 tr.11, Hình 8–9 và tr.13, Hình 10. Đối chiếu port so lỗ PCB. Lệch tâm biên 0,20 mm với port max và PCB hole min cho dư bán kính D +0,0125 mm; A −0,025 mm **FAIL** của tổ hợp biên độc lập. Đo G0 và siết ngân sách analog xuống ≤ 0,175 mm cho hai đường kính cực trị này, hoặc chọn lại lỗ carrier sau review. |
| §5 · Strain relief, đầu cắm, vùng lắp | Xem JST eXH tr.1, 4–5 và V2 ICD 11. So cột B XHP-6/8 và B6B/B8B, chiều cao 9,8 mm. Hai tai riêng trong hình axon. Fit main/housing TBD. |
| §7 · Gioăng, thất bại ở biên | Kiểm độc lập 1 − (0,80 + 0,20)/1,25 = 20%. Run `20261129T013818Z_M1_CONCEPT_compression-edge` giữ **FAIL** cho gioăng dày 1,20, cữ 0,85 và seat 0,25 (8,33% < 15%). |
| §7 · Thể tích, miền khí và blank | Phép tính tay (24 × 3,2 + π × 1,6²) × 1,6 = 135,747963509 mm³. Phần nhánh bịt π × (1,3² × 3,2 + 1,4² × 1,0) = 23,147254672 mm³. Cả hai trùng tích phân B-rep trong 10⁻⁹ mm³. STEP import lại độc lập xác nhận bbox, số solid và thể tích. |
| §7 và §13 · Render và chạy lại | Mở từng PNG của trial/nominal/repeat, sửa nhãn ICS đè lên package, thêm vòng kín mặt ghép vào hình cắt và đồng nhất tỷ lệ B1/B2. So `20261129T013819Z_M1_CONCEPT_nominal` với `20261129T013818Z_M1_CONCEPT_repeat`: cả `results.json`, `render_data.json` và hai PNG trùng SHA-256. Run trên commit CAD đối chiếu lại cùng dữ liệu. Phạm vi dừng M-W1 theo task graph. |
