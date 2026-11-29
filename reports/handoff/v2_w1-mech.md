# Bàn giao V2 · adapter và bench

## Task ID / Branch / Commit

`W1E / w1-mech` · `v2w/w1-mech` · commit deliverables `3d115ba700ba8402e817d88cbceb35d4557c93dd`. Baseline `4d4ab228670fd5f9d9f0939013f9f76e0811011b`.

## Goal · Mục tiêu

Dùng FT-801 nguyên bản, một thân ghép PVC và hai cartridge thay lúc tắt nguồn cho INMP441 và ICS-40730. Bàn giao thao tác đo từng khối và A/B trên phantom theo §9 và §11.

## Inputs and source revisions · Đầu vào

- Master §§1–3, 9, 11, 15–16, quyết định D15–D36, output contract và handoff V1. Nguồn cơ khí là adapter và code V1, [hồ sơ adapter V1](wave3_adapter-v1.md), [hồ sơ CAD reuse](wave3_cad-reuse.md) và [phân tích nguồn](../../mechanical/cad_reuse_analysis.md).
- Giữ các kích thước barb V1 làm tham chiếu. M01–M03 đã có kiểm geometry/license ở V1. M04 Thingiverse 6069614 của INVESTEGATE, CC BY-NC-SA, là tham khảo vòng kẹp tròn và khe dây. File STL local có hash trong manifest. Dựng kẹp và base V2 từ primitives tham số của dự án để thêm mặt ép kín và một giao diện chung. [Cập nhật nguồn M04](../../mechanical/references/README.md#m04--thingiverse-thing6069614-người-dùng-tải-tay-2026-11-28)
- FT-801 bản Matsuyoshi tr. 1, INMP441 DS-INMP441-00 Rev. 1.1, AP2112 DS39724 Rev. 2-2 và ảnh HS1271V từ review V1. PDF local có hash tại manifest nguồn. [FT-801 đã đối chiếu](../../mechanical/references/ft801_verified_specs.md), [review nhãn HS1271V](../review/wave3_schematic_review_by_D.md)
- ICS-40730 DS-000139 Rev. 1.1 (19-05-2020). URL hãng được đọc qua web, tải trực tiếp tại máy trả 403. Dùng bản TDK cùng revision lưu qua mirror, kiểm `%PDF`, truy cập UTC 2026-11-28, SHA256 `143849018450b060f9802537fad51d7d1f385ae3d4d08aeb8a39be5b6dfeaf84`. [Datasheet hãng](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf), [bản tải local](https://assets.sourcengine.com/datasheets/355ffe10-ca6d-4fc7-b390-b6b4c8afe707.pdf)
- PCM1808 SLES177B của TI (08-2015). File local kiểm `%PDF`, truy cập UTC 2026-11-28, SHA256 `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547`. Hai file mới và sidecar URL/ngày/hash được lưu trong `references/datasheets/` ở repo chính. [Datasheet TI](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Commands executed / tool versions · Lệnh và công cụ

FreeCAD 1.1.4 với Python 3.11.14 để dựng, lưu, mở lại và kiểm hình học. Python 3.10.11, Matplotlib 3.10.8, NumPy 2.0.2 để render. Dùng Poppler để render trích đoạn PDF và Pillow để rà bốn sơ đồ đấu dây. Chạy từ gốc worktree.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
$run = Join-Path $runs "${stamp}_W1E-CAD_reproduce"
& $fc mechanical/adapter_v2_build.py --run $run
if ($LASTEXITCODE -ne 0) { throw 'Dựng hoặc kiểm CAD lỗi' }
py -3.10 mechanical/adapter_v2_build.py --render $run
if ($LASTEXITCODE -ne 0) { throw 'Render CAD lỗi' }
py -3.10 experiments/tools/check_bench.py
```

Ca đổi dày chạy cùng bước FreeCAD trong run mới với `--set "AnalogBoardT=1.7 mm"`. Ca kiểm chặn lỗ nhỏ dùng `--set "AnalogHole=1.6 mm"` và dự kiến mã thoát 1. Manifest từng run ghi lệnh và tham số.

## Artifacts and evidence paths · Tệp bàn giao

| Hạng mục | Tệp |
|---|---|
| CAD nguồn và tài liệu | [Source dựng/kiểm/render](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_build.py), [FCStd có spreadsheet VERIFIED/PROVISIONAL và nguồn](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2.FCStd), [G0 checklist](../../mechanical/measurement_checklist.md), [lắp ráp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md), [chế thử](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/print_specification.md), [A/B acoustic](../../mechanical/acoustic_test_protocol.md) |
| Hai cấu hình | INMP441 [tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_exploded.png) và [mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_section.png). ICS-40730 [tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_exploded.png) và [mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_section.png) |
| PROVISIONAL_PREVIEW | Base [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.step) và [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.stl). Gá INMP441 [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.step) và [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.stl). Gá ICS-40730 [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.step) và [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.stl) |
| Bench | [Setup/trình tự/expected result/capture](../../hardware/breadboard/README.md), [sơ đồ theo nhãn](../../hardware/breadboard/wiring.md), [BOM thử](../../hardware/breadboard/bom_thu.md), [phiếu đo](../../hardware/breadboard/phieu_do.md) |

Mỗi run dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/` có `manifest.json`. Run CAD có `results.json` ghi số đo danh nghĩa và `cad_render_data.json` chứa hình học dùng để render.

| Run | Vai trò |
|---|---|
| `20261128T171550Z_W1E-CAD_release`, `20261128T171550Z_W1E-CAD_release_replay` | Lượt giao và lượt lặp |
| `20261128T171159Z_W1E-CAD_carrier17`, `20261128T171159Z_W1E-CAD_hole_fail` | Thay một tham số. Giữ ca FAIL dự kiến có lỗ analog quá nhỏ |
| `20261128T170506Z_W1E_sources`, `20261128T171521Z_W1E-BENCH_visual` | Hash PDF, trang đối chiếu và ảnh bốn sơ đồ |
| `20261128T171323Z_TOOL_CHECK_bench_fw` | Kiểm pipeline capture/giải mã V1 với fixture dữ liệu tổng hợp có nhãn riêng |

## Results · Kết quả

| Hạng mục | Kết quả |
|---|---|
| CAD danh nghĩa | PASS kiểm tool trong phạm vi CAD. Cả hai mô hình lắp có overlap 0 mm³ theo OCC, đường âm và 2 khe dây thông trong hình học dựng, 2 lỗ bắt vít M3 xuyên qua base/kẹp. Cả 3 STEP mở lại là solid hợp lệ, cả 3 STL kín và một thành phần. |
| Gate E | CONDITIONAL. Đã giao concept, spreadsheet, hình và checklist. Kẹp vít giữ mép PCB; khóa hướng kẹp bằng cặp lỗ bất đối xứng, đánh dấu định hướng PCB tròn bằng ảnh G0. G0 PENDING_HARDWARE; carrier/ICS-40730 PENDING_PROCUREMENT. |
| Bench | D-B01/02, A-B01 phần điện, P-B01/02 và G1–G4 PENDING_HARDWARE. A-B02/03 BLOCKED theo topology Codex-C, A-B03 thêm carrier và backend. Phần capture analog của A-B01 chờ clock/backend hoặc thiết bị lab độc lập. |

## Scope of evidence · Phạm vi bằng chứng

`DESIGN_ASSUMPTION` cho cấu hình nominal và bench. `SYNTHETIC_TEST` cho regression pipeline host (manifest V1 ghi `TOOL_CHECK`, outcome PASS). Chưa có phép đo bench hay phantom. Các dòng VERIFIED của spreadsheet trích kích thước danh nghĩa từ tài liệu, fit vẫn PROVISIONAL.

## Limitations / assumptions · Giới hạn và giả định

Thân giữ barb V1 Ø5 mm, mở bore lên Ø2,6 mm, thành mỏng nhất 0,625 mm, gioăng ép danh nghĩa 20%. Đây là lựa chọn CAD để thử độ kín và căn lỗ hai nhánh. Cần thử coupon cho độ giữ và khả năng chế tạo. Carrier 14 × 16 × 1,6 mm và HS1271V Ø14 mm giả định, bao chân/đầu cắm/solder thực chờ đo. Tiếp xúc danh nghĩa trong CAD chưa phản ánh biến dạng, rò, mức giữ, nhiệt, độ bền hay đáp tuyến acoustic. Kích thước ống 15/30/60 mm là đoạn tự do. Phải đánh giá riêng khả năng lắp của L15.

## Impact on V1 and shared interface · Ảnh hưởng V1 và giao diện chung

V2 tham chiếu V1 ở barb, FT-801 và đường thu digital GPIO4/5/6. Phần V1 trong bốn tài liệu vẫn tra được bên dưới phần V2. Bench dùng 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V, RC EN 10 kΩ/1 µF và BOR 2,98 V theo D31–D36. Các chiều dài L15/L30/L60 là biến test âm. Pinout analog và connector chung chờ Codex-C/D và mẫu. Giữ nguồn cho PCM1808 riêng theo fixture kiểm.

## Open decisions / next step · Điểm mở và đề xuất

- **D-V2-09 đề xuất.** Chọn thân chung giữ FT-801 và barb V1 với lớp gioăng đồng tâm, hai kẹp thay khi tắt nguồn; giữ carrier, cữ, khe dây, lỗ vít, gioăng và fit PVC ở PROVISIONAL cho đến khi có G0/coupon. Xác minh hai hướng PCB và mức ép trước khi phát hành geometry chế thử.
- Owner đo và chụp ảnh FT-801/HS1271V/ICS-40730 theo G0, kiểm khả năng mua và lắp carrier. Codex-C chốt topology, BOM, rail/bias, điểm đo; Codex-D chốt clock/GPIO/packing analog. Điền sơ đồ theo nhãn thật, rồi chạy ca độc lập và G1–G4 trên phantom.

## Tự kiểm

| Dòng spec | Đối chiếu và điều kiện |
|---|---|
| §9.1 reuse/license | Handoff V1, M04 ở bản cập nhật 2026-11-28, STL local có hash. Dùng các nguồn để tham khảo; dựng CAD V2 mới theo giao diện V1, không nhập mesh/solid ngoài. |
| §9.2 FT-801 và three lengths | Matsuyoshi tr. 1, hình shaft gạt mode, ống Y-05 Ø4 mm, 600 mm và gọng Ø5 mm. Checklist tách shaft/OD/ID/độ ngập và ba chiều dài tự do. |
| §9.2 INMP441 | DS-INMP441-00 tr. 17 Hình 14/15 và tr. 19 Hình 16; port Ø0,25 mm, lỗ PCB tham chiếu Ø0,5–1 mm, bao breakout phải đo. Tr. 8/11/15 đối chiếu pin, SD pull-down, tụ và hướng slot. |
| §9.2 ICS-40730 | DS-000139 tr. 6 Bảng 4 đúng polarity, tr. 9 Hình 7 decouple, tr. 11 Hình 8/9 lỗ/body pad/stencil, tr. 12 handling, tr. 13 Hình 10/11 body/pin 1. Kiểm mặt kẹp, lỗ PCB Ø2 mm và package Ø1,5 mm theo CAD. |
| §9.2 bề mặt/strain relief và xuất | Mặt cắt có hốc, gioăng, cữ và đường âm. Hình tách lớp có cửa trên, khe dây, tai và lỗ buộc; code dò va chạm, lỗ vít và cửa dây. Các preview chỉ xuất ba phần cứng của CAD. |
| §11.1 D-B01/D-B02 | Đấu theo nhãn và D28, xem INMP441 tr. 8/11/15, timing I²S và mục 30 s/480.000 mẫu, quy trình trace/CRC/packing. Host regression tổng hợp PASS. |
| §11.1 A-B01/02/03 | PCM1808 tr. 3/4/7, Bảng 1–3 và Hình 26 tr. 14–16/19, §10.1 tr. 21. Đối chiếu rail, mode, clock ratio, lọc ghép AC, VINR và VREF. Thiếu C/D được gắn PLACEHOLDER/BLOCKED. |
| §11.1 P-B01/P-B02 | AP2112 tr. 1–2/8 pin SOT-25/tụ/điều kiện đặc tính, D25/D31–D36 và handoff nguồn. Có đo đồng thời VIN/3V3/EN, ramp/dip, reset reason, hồi phục và 4 tải. |
| §11.2 G1–G4 | Cùng mode/lực/hình học/nguồn, đổi thứ tự AB/BA, kiểm kín từng lượt và 8 tone. Có gain, reference, bất định, 3 lần gá, raw/DSP, SNR, handling và tiêu chí an toàn phantom. |

- Đã xem bốn PNG CAD ở kích thước đọc được và bốn sơ đồ dây đã render. Đối chiếu vị trí lỗ, cổng mic, gioăng, màu, mặt cắt, đơn vị và glyph tiếng Việt. Lượt render sơ đồ đầu có glyph thiếu. Lượt sau dùng Consolas và đã kiểm đủ bốn hình. Đã xem ảnh trang FT-801, INMP441, ICS-40730, AP2112 và PCM1808 được lưu trong hai run nguồn.
- Chạy mới hai lượt release cùng entry point. `results.json`, dữ liệu tessellation, 3 STL, 4 PNG và phần DATA của 3 STEP trùng giữa hai lượt. Các lượt đều mở lại FCStd và STEP để kiểm solid và kích thước. Kiểm độc lập binary STL cho đúng kích thước file và mỗi cạnh có đúng hai tam giác. Header thời gian của STEP và metadata của FCStd có thể đổi giữa lượt. Đã kiểm các liên kết và tiêu đề đích nội bộ.
- **Sai đường âm khi lệch tâm.** Đối chiếu Ø1,5/2 mm từ datasheet với biên lệch tâm 0,20 mm, chạy ca lỗ Ø1,6 mm và xác nhận kiểm hình chặn. Dò trục bằng solid probe qua lòng, vòng và PCB ở cả hai nhánh. Vẫn cần đo lệch tâm và kiểm biến dạng gioăng thực.
- **Sai chiều dày carrier hoặc đè mặt mép.** Ca override 1,7 mm giữ một khối hợp lệ và chỉ đổi thể tích mount analog, base và digital cùng số đo. Đối chiếu lại nominal bằng kiểm va chạm và diện tích tiếp xúc gối. Cổng cắm thực và linh kiện nhô vẫn chờ G0.
- **Nhầm pin/polarity hoặc cắm hai nguồn.** So nhãn HS1271V với ảnh D03, polarity ICS với Rev. 1.1 tr. 6/14, pin PCM1808 với bảng tr. 3, AP2112 với SOT-25 tr. 1. Rà sơ đồ theo hướng tín hiệu/mass, tách EN hai mạch và yêu cầu kiểm continuity khi chốt fixture.
- **Nhầm dữ liệu host với đo thật.** Regression chạy entry point V1 với đầu vào có nhãn tổng hợp. Phiếu bench để trống actual, lưu liên kết raw/trace/packing khi có phép đo.
