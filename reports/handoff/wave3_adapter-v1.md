# Bàn giao Wave 3 · adapter-v1

**PROVISIONAL.** Gói bàn giao gồm [FreeCAD tham số](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v1.FCStd), [script dựng và kiểm](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v1_build.py), [hình tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/exploded_view.png), [mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/cross_section.png), [checklist đo](../../mechanical/measurement_checklist.md), [hướng dẫn lắp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md), [thông số chế thử](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/print_specification.md) và [protocol T04–T07](../../mechanical/acoustic_test_protocol.md). Các file `adapter_v1*_PROVISIONAL_PREVIEW` gồm STEP cụm và STL riêng của thân, kẹp trái, kẹp phải. Gioăng dùng vòng cắt, PCB/package và bao connector là chi tiết tham chiếu trong FCStd. Bản OpenSCAD r1 được giữ trong lịch sử thiết kế.

## Nguồn và quyết định cơ khí

- No.801C nhôm hai mặt, bell Ø30 mm, mặt diaphragm Ø47 mm, màng Ø44 mm, shaft xoay. PVC No.Y‑05 có ID 4 mm và chiều dài bộ 600 mm. Thiết kế nhận đầu cắt của đoạn thẳng Y‑05 phía sau đầu nghe, giữ nguyên mối ghép Y‑05 tại shaft. Bản Matsuyoshi tr. 1 có chữ ký `%PDF`, SHA256 `eda449ac27c9562fb37bcb915497241fe5795bc273d8201bfefc9d687dc3f194`. [ALPK2 No. FT‑801](https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/) · [Tài liệu kỹ thuật Matsuyoshi](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf).
- INMP441 DS‑INMP441‑00 Rev. 1.1 tr. 17 Fig. 14 và tr. 19 Fig. 16 xác nhận bottom port Ø0,25 mm danh nghĩa và khuyến nghị lỗ PCB Ø0,5–1 mm ở tr. 17. Tr. 18 yêu cầu tránh thổi/hút qua lỗ mic và mô tả ghép kín với đường âm ngắn. SHA256 PDF `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`, chữ ký `%PDF`. [Datasheet TDK/InvenSense](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf).
- Đã đọc `mechanical/cad_reuse_analysis.md` và `mechanical/references/ft801_verified_specs.md` từ worktree `cad-reuse`. Ảnh HS1271V xác nhận dạng tròn, hai khuyết, hai hàng 3 chân và lỗ gần tâm. Đường kính 14 mm là giá trị dựng thử dựa trên ước lượng ảnh của Codex‑D. Hốc và chốt hiện giả định hai khuyết đối diện, hai hàng đối xứng. Hash ảnh 0200 `2d98f5ef3851b22d22c4a04e62af633b84ff966b2dad1a3fd4f758ce4c7e1fd2`, 0201 `d0e59b534213df2580e0fc21b060131c8d2bc4d02b9fcd7c9a57fa315a8fe071`, lưu trong `runs/20261128T160043Z_CAD_REUSE_sources/`. [Ảnh mẫu D27](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone).
- **Attribution M01:** ccteng/Stethogram, commit `a13cefb8d09e1cca9bb6cc5093f7140df04ecf08`. `Inline Mic Capped v4.step` (SHA256 `fb3508d1c1f928bd3a166798744cd44ced5c40a6222a0902915ade07c7b7670c`) không nhập được thành solid. Khảo sát STL của Codex‑D đo đầu ống khoảng OD 8,50 mm, vượt xa ID 4 mm. `Mic Insert v3.step` (SHA256 `4b2027fd87b2e1be624cf9ef24936e066bdff7eebb2b5e11423460d2208ef19a`) nhập được một solid tròn, lỗ Ø8,20 mm, thiết kế cho mic/cáp TRRS. V1 tiếp thu nguyên lý tháo thay mic và giữ riêng dây, dùng barb ngắn và vòng kín tại PCB. Toàn bộ FCStd, STEP, STL và ảnh giao từ hình học tự dựng. Gói này không tạo geometry dẫn xuất M01. Rule `mechanical/derived_local/` đã có sẵn từ commit `764167d` và đã xác nhận bằng `git check-ignore`. [Stethogram tại commit đối chiếu](https://github.com/ccteng/Stethogram/tree/a13cefb8d09e1cca9bb6cc5093f7140df04ecf08).

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| AV1-01 · ID / chiều dài Y‑05 | 4 / 600 | mm | SOURCE_REPORTED, Matsuyoshi tr. 1 | VERIFIED danh nghĩa |
| AV1-02 · Đường âm đến miệng package | 1 khoang kiểm liên thông, giao vật rắn ≤10⁻⁶ | solid, mm³ | TOOL_CHECK, `results.json` và boolean CAD | PASS |
| AV1-03 · Thành tại đầu barb, ngưỡng 1,00 | 1,125 | mm | TOOL_CHECK, kiểm vòng thành và vách hốc bằng boolean | PASS cho mô hình |
| AV1-04 · Vòng kín và nén danh nghĩa | 2 mặt tựa đủ vành, 21,43 | mặt, % | TOOL_CHECK / DERIVED | PASS mặt tựa hình học, nén PROVISIONAL |
| AV1-05 · Hốc trước mic / toàn đường trước PCB / lỗ PCB | 3,456 / 23,059 / 0,804 | mm³ | DERIVED, thể tích CAD và đối chiếu giải tích | PROVISIONAL |
| AV1-06 · Helmholtz riêng hốc nhỏ | 12.493 | Hz | DERIVED, `L_eff=11,11 mm`, c=343 m/s, cổ–buồng lý tưởng | PROVISIONAL |
| AV1-07 · λ/4 với L15/L30/L60 | 3.317 / 2.099 / 1.210 | Hz | DERIVED, một đầu hở và một đầu kín lý tưởng | PROVISIONAL |
| AV1-08 · Mở và đổi tham số | ID lắp +0,10 → barb tip 3,95. PortX +0,20 → Xmin PCB −0,20 | mm | TOOL_CHECK, mở lại, đổi Spreadsheet, đo mặt tip và biên PCB | PASS |
| AV1-09 · Preview đọc lại | 3 STEP solids, 3 STL kín | số lượng | TOOL_CHECK, cùng thể tích STEP và STL trong 2% | PASS cho preview |
| AV1-10 · Fit, giữ ống, rò, độ ồn, T04–T07 | — | — | BLOCKED | Cần PVC/HS1271V thật, coupon và phantom có reference |

Hai xấp xỉ Helmholtz và λ/4 mô tả các điều kiện biên lý tưởng khác nhau. Ống mềm, đầu nghe và miệng mic tạo tải phân bố. T04/T07 quyết định có đỉnh hoặc suy hao thực trong 20–2000 Hz. Công thức và chiều dài hiệu dụng có ở [protocol, mục Ước tính từ CAD](../../mechanical/acoustic_test_protocol.md#ước-tính-từ-cad).

## Lệnh tái lập và run

Dùng Python 3.11 kèm FreeCAD 1.1.4 cho CAD headless và Python 3.10 với Matplotlib 3.10.8 cho render. Từ gốc worktree, đặt thư mục FreeCAD theo bản cài. Run tự tạo thư mục để bảo toàn kết quả cũ.

```powershell
$source = (Resolve-Path mechanical/adapter_v1_build.py).Path
$fcPy = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$root = 'E:/PROJECTS/ong_nghe_dien_tu'
$run = Join-Path "$root/runs" ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_ADAPTERV1_rebuild')
$log = & $fcPy $source --run $run --reference-root "$root/references" 2>&1
$code = $LASTEXITCODE
$log | Tee-Object -FilePath "$run/build.log"
if ($code -ne 0) { throw "FreeCAD exit $code" }
py -3.10 $source --render $run
if ($LASTEXITCODE -ne 0) { throw 'Render hoặc ghi manifest thất bại' }
```

Sau khi có số đo, chỉnh ô B trong **Tham số adapter V1**, hoặc thêm `--set 'TubeFitId=<số đo> mm' --set 'PortX=<số đo> mm'` với giá trị thực trên dòng chạy CAD. Ghi nguồn đo theo lô, chạy lại kiểm và nhìn mặt cắt trước khi dùng. Các lệnh đo và file dữ liệu có tại:

- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T161137Z_ADAPTERV1_cleanA/`
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T161207Z_ADAPTERV1_cleanB/` · bản giao lấy từ đây
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T160040Z_ADAPTERV1_source/` · PDF đã render, log đọc STEP M01

Hai run sạch có `results.json`, `metrics.csv`, `cad_render_data.json`, hai PNG và ba STL trùng SHA256. Đã xác minh mọi SHA256 khai báo trong cả hai manifest. FCStd và STEP được đối chiếu bằng hình học, số solid và thể tích khi đọc lại. Các tệp giao sao chép từ run B và đã so SHA256 với run B.

## Tự kiểm

| Dòng yêu cầu | Đã kiểm và bằng chứng | Kết quả / phần còn mở |
|---|---|---|
| Brief §0 và §6, giữ FT‑801 và INMP441 | Matsuyoshi tr. 1 và ALPK2. [Hướng dẫn lắp bước 1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md) nối Y‑05. | Giữ nguyên đầu, màng, shaft. MCU/main PCB ngoài phạm vi. |
| Spreadsheet một nơi, trạng thái và nguồn | Script dòng 103–129. Xem alias, giá trị, nhãn VERIFIED/PROVISIONAL và nguồn trong FCStd. | Kích thước lắp, độ cứng và dung sai cần bench. |
| Barb theo ID/OD và ba chiều dài | Script dòng 184–188, 250–257 và 394–409. Mặt cắt có PVC, barb và lỗ. [T07](../../mechanical/acoustic_test_protocol.md#ma-trận-so-sánh) dùng L15/L30/L60. | Kiểm hình học đạt. Độ ngập, lực giữ và chống gập BLOCKED. |
| Bottom port và gioăng kín | DS tr. 17–18. Script dòng 310–349 kiểm cả sai lệch tâm, phép giao boolean, thành và vành tựa PCB/thân. Mặt cắt Y=0 bằng hình học OCCT. | Hình học đạt. Kiểm nén, rò khí và đáp tuyến BLOCKED. |
| Gá PCB tháo, chừa dây và giảm lực | Script dòng 198–257 và 315–327, hai kẹp M3, hai chốt, hai bao dây và lỗ dây rút. Hình tách lớp cho thấy đủ chi tiết CAD. [Lắp bước 3–4](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md). | Đọc được B-rep, có bao tỳ vòng đệm và khoảng chừa. Chân hàn/connector thật và vòng uốn dây chờ thử. |
| Checklist đo, lắp, thông số in | Bốn tài liệu bàn giao, đo lặp, tọa độ port, mẫu độ cứng, nén, PETG/TPU, hướng in và dung sai. | Đủ thao tác chuẩn bị. Thông số in PROVISIONAL. |
| Brief §6, D18 và G2 | Protocol T04–T07 giữ chuẩn 100 Hz/−12 dB cho các điểm 20–60 Hz, xác minh nguồn thấp, lực, A/B kín/rò và có/không thân V1, S1/S2 và chu kỳ hô hấp. | Protocol sẵn. T04–T07 BLOCKED, G2 mở. |
| Brief §7–8, định dạng, tái lập và xem trực quan | Mở lại FCStd headless, ép recompute và mở lại STEP/STL. Đã mở xem hai PNG của từng run, PDF FT‑801 tr. 1 và INMP441 tr. 17–19 sau render. Kiểm trục X/Z theo mm, chữ, nhãn, mặt cắt và thứ tự lắp. | PASS TOOL_CHECK. Bố trí đã xem bằng PNG lấy từ FreeCAD, giữ mức PROVISIONAL. |

Các khả năng sai đã chủ động kiểm:

1. **Đảo trục hoặc che lỗ.** Đối chiếu datasheet, ảnh hai mặt PCB và mặt cắt. Đổi dấu mốc bằng phép tăng PortX và kiểm biên PCB dịch −0,20 mm. Thử PCBPort quá cỡ bị từ chối. PCB có thể lắp xoay 180° trên hai khuyết, nên đánh dấu hướng và soi port trên mẫu.
2. **Mỏng thành hoặc có đường rò ẩn trong CAD.** Dùng thể tích vòng kiểm quanh lỗ và hốc, kiểm hai mặt tựa dưới gioăng và thể tích đường âm. Thử tăng MinWall vượt thực tế bị từ chối. Rỗ lớp PETG, khe do vật liệu nén và mối PVC cần coupon/bench.
3. **Sai đơn vị mm/m hoặc nhầm tần số cộng hưởng với đáp tuyến.** Tính chéo thể tích và cả hai công thức bằng PowerShell ở hệ SI. Chênh dưới 10⁻⁸ Hz so với kết quả script ở bốn ca chiều dài và trường hợp hốc Helmholtz. Ghi điều kiện biên và giữ kết luận ở DERIVED.
4. **Kẹp đè đầu cắm hoặc chân vít tỳ thiếu.** So bao hai hàng chân với kẹp/package qua boolean và so bán kính vòng đệm với phần đỡ. Xem hai chốt và hai kẹp trên hình tách lớp. Chiều cao thiếc và cách uốn bó dây vẫn cần số đo/lắp thật.

## Điểm mở và chuyển tiếp

Đề xuất coordinator cập nhật STATUS/SESSION_STATE là adapter V1 có **TOOL_CHECK PASS** cho hình học, fit và chế thử **PROVISIONAL**, T04–T07 **BLOCKED** do thiếu mẫu/phantom/reference, G2 mở. Đề xuất ghi DECISIONS rằng V1 nối qua đoạn PVC Y‑05 nguyên bản, giữ cấu hình D15/D18/D27. Đo PVC và HS1271V theo checklist, dựng lại bằng kích thước đo, kiểm coupon về độ thông/giữ/kín và thực hiện T07 cùng bộ T04–T06 trên phantom. Dùng dữ liệu đó trước khi chọn chiều dài, chốt chế thử hoặc đánh giá lại G2.
