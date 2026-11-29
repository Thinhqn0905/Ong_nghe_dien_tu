# Bàn giao CAD adapter V2 · JST XH 8 chân

## Task ID / Branch / Commit

`W2-CAD / w2-cad-connector` · `v2w/w2-cad-connector` · commit CAD và tài liệu lắp `6b13c2585c79f58d18c3b20a7bbbbcfc1eea493f`. Baseline có ICD đã merge `a1b8ef8c5e5d626627fb5643058b38e5445d3a85`.

## Goal

Cập nhật gá FT-801 cho J_CART ở ngoài gá và cho bó dây qua khe mở +Y 7 mm. Dùng cùng thân và hai cartridge thay khi tắt nguồn. Kiểm đường âm từ đoạn PVC tới cổng mỗi mic và kiểm vùng bó dây, tai giữ dây, đầu cắm trong mô hình danh nghĩa.

## Inputs and source revisions

- Master Prompt §1–3, §9.2, §15–16, D15–D36 và ICD 08/11 tại baseline. CAD tham chiếu W1E ở commit `3d115ba700ba8402e817d88cbceb35d4557c93dd`, run `20261128T171550Z_W1E-CAD_release`. [Master Prompt](../../docs/design/MASTER_PROMPT_V2.md) · [ICD 08](../../hardware/handoff/08_pin_map_icd.md) · [ICD 11](../../hardware/handoff/11_connector_mechanical.md) · [Handoff W1E](v2_w1-mech.md)
- JST XH catalog tải trực tiếp ngày 2026-11-29 theo giờ địa phương, kiểm `%PDF` và byte trùng bản tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/JST_XH_eXH.pdf`. SHA256 `9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90`. URL, thời điểm UTC và hash lưu tại `JST_XH_eXH.v2-w2-cad-connector.json` cùng thư mục. [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)
- Tài liệu FT-801 Matsuyoshi tr. 1, INMP441 DS-INMP441-00 Rev. 1.1 tr. 17–19 và ICS-40730 DS-000139 Rev. 1.1 tr. 11, 13. PDF nguồn và hash riêng có trong manifest. Các package dùng kích thước danh nghĩa từ tài liệu, còn bao breakout/carrier chờ đo.

## Commands executed / tool versions

FreeCAD 1.1.4 (Python 3.11.14) dựng và kiểm. Python 3.10.11, Matplotlib 3.10.8, NumPy 2.0.2 render. Lệnh từ gốc worktree, dùng một thư mục mới cho mỗi lượt.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')+'_W2-CAD_nominal')
& $fc mechanical/adapter_v2_build.py --run $run
py -3.10 mechanical/adapter_v2_build.py --render $run
```

Ca đối chứng chạy lại `--run` với `--set` như bảng Tự kiểm. Lượt export review dùng `audit.py` trong run với Python FreeCAD để nhập lại STEP/STL và so CAD W1, rồi `render.py` trong cùng run với Python 3.10 để render. Lệnh, phiên bản, hash đầu vào/ra, tham số và kết quả ghi trong manifest các run.

## Artifacts and evidence paths

| Đầu ra | Đường dẫn |
|---|---|
| Source và model tham số | [adapter_v2_build.py](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_build.py), [adapter_v2.FCStd](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2.FCStd) |
| INMP441 | [Tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_exploded.png), [mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_section.png) |
| ICS-40730 | [Tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_exploded.png), [mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_section.png) |
| PROVISIONAL_PREVIEW | Thân [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.step)/[STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.stl), kẹp INMP441 [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.step)/[STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.stl), kẹp ICS-40730 [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.step)/[STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.stl) |
| Lắp và đo mẫu | [Hướng dẫn](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md), [checklist G0](../../mechanical/measurement_checklist.md) |

Run cục bộ dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

| Run | Bằng chứng |
|---|---|
| `20261128T174257Z_W2-CAD_datasheets` | Manifest nguồn, ảnh JST tr. 1–5, FT-801 tr. 1, INMP441 tr. 17–19 và ICS-40730 tr. 11, 13 |
| `20261128T174618Z_W2-CAD_nominal`, `20261128T174618Z_W2-CAD_repeat` | `results.json`, `cad_render_data.json`, FCStd, PNG, STEP/STL và SHA256 |
| `20261128T174720Z_W2-CAD_export_review` | `exports_preview.png` có sáu hình đọc lại, `results.json` so W1 và so lặp |
| `20261128T174618Z_W2-CAD_{slot_guard,withdrawal_guard,acoustic_guard,chip_guard}` | Bốn ca FAIL có chủ đích, giữ manifest và log |

## Results

**PASS kiểm CAD danh nghĩa** với ngưỡng thể tích giao nhau nhỏ hơn 0,000001 mm³. Gate E **CONDITIONAL**, G0 **PENDING_HARDWARE**.

| Đại lượng | INMP441 | ICS-40730 |
|---|---:|---:|
| Bao bó dây tại khe, rộng × cao (mm) | 4,5 × 3 | 6 × 3 |
| Hở mỗi bên trong khe 7 mm (mm) | 1,25 | 0,50 |
| Hở từ đáy bó dây đến bậc khe (mm) | 1,60 | 1,60 |
| Hở ngang giữa bó và mép lỗ dây rút (mm) | 1,25 | 0,50 |
| Thể tích giao lớn nhất giữa chi tiết CAD (mm³) | 0 | 0 |
| Đầu dò đường âm, số solid nối liền / thể tích cản (mm³) | 1 / 0 | 1 / 0 |
| Khoảng hở nhỏ nhất từ bao rút 8 mm tới gá (mm) | 3,20 | 3,20 |

Bó dây tỳ trực tiếp lên tai và hai lỗ dây rút thông. Housing bắt đầu cách mép +Y của kẹp 20,2 mm khi ghép. Hai bao lồng tại vùng ghép JST, phép kiểm va chạm dùng từng bao đầy đủ với gá và dây. Mô hình kiểm đầu dò theo từng đoạn từ PVC qua thân, gioăng, PCB tới cửa mic, cùng mặt tỳ vòng gioăng 360°. Nén gioăng theo mô hình bằng 20%. STEP nhập lại mỗi chi tiết là một solid hợp lệ. STL nhập lại kín, một thành phần và sai khác thể tích với STEP nhỏ hơn 1%.

## Scope of evidence

**DESIGN_ASSUMPTION** cho kích thước lắp và phép kiểm B-rep danh nghĩa. Kích thước danh nghĩa của JST và mic có nguồn trang/hình. Trạng thái lắp mẫu, đo lực, phép đo âm và đánh giá phantom **PENDING_HARDWARE**.

## Limitations / assumptions

- Main ở mặt Y = 41 mm dựng đứng, rút housing theo −Y. Hành trình 8 mm, gờ XHP-8 và vị trí pad ra dây là giả định **PROVISIONAL**. Phần gờ vẽ minh họa, clearance kiểm theo bao đầy đủ. Bao thao tác chưa tính ngón tay, linh kiện/vỏ main và đường uốn tức thời khi rút. Vùng ghép giữa housing và header được biểu diễn bằng hai bao chồng nhau.
- Dây là bao theo đoạn thẳng, gom OD giả định 1,5 mm, sáu hoặc tám sợi. Bán kính uốn, độ chùng, bọc bảo vệ, lực giữ dây rút và tải kéo tại pad chưa có dữ liệu. M0-09/10 yêu cầu đo riêng từng cartridge.
- Đường âm là hình học danh nghĩa. Độ kín, dung sai PCB/lỗ/gioăng, biến dạng thật và nhiễu do cáp cần G0/coupon và T07. HS1271V và vùng carrier/AFE quanh gá chờ đo.

## Impact on V1 and shared interface

Phép cắt hai chiều so với W1E cho sai khác 0 mm³ trên hai kẹp, PVC, gioăng, hai PCB và hai bao mic. Trên thân, phần sai khác tập trung ở tai +Y và lỗ dây rút. Tai tăng từ 13 lên 15 mm, tâm hai lỗ đổi từ ±4 sang ±5 mm để bó analog tránh mép lỗ. Hình học thân trong miền Y ≤ 11 mm trùng W1E. J_CART vẫn dùng pin map ICD 08. Bản giao chỉ chạm CAD và tài liệu lắp V2.

## Open decisions / next step

**D-V2-11 đề xuất, coordinator cấp số.** Giữ khe mở +Y 7 mm cho bó dây, XHP-8/B8B-XH-A nằm trên main ngoài gá; đưa cấu hình giữ dây ở tai 15 mm và hành trình tham chiếu vào G0. Duyệt vị trí main, gờ, bán kính uốn, tải kéo và vùng thao tác từ số đo M0-09/10 trước khi chốt; nếu bó vượt khe hoặc va trong hành trình, cập nhật CAD và chạy lại cả hai nhánh.

## Tự kiểm

| Đối chiếu từng mục | Kết quả |
|---|---|
| Master §1–3, §9.2, §16 và ICD 08/11 | Hai cartridge tháo lắp nguội, chung FT-801/đường âm, J_CART ngoài gá, khe cho dây. Bản xuất mang nhãn PROVISIONAL_PREVIEW, G0 còn mở |
| JST tr. 1–2, layout Top entry | Bước 2,50 mm, chiều cao ghép danh nghĩa 9,8 mm theo trục lắp của main |
| JST tr. 3, Contact | SXH-001T-P0.6, OD cách điện 0,9–1,9 mm. Bó mô hình chọn OD 1,5 mm và được đánh dấu PROVISIONAL |
| JST tr. 4, Housing | XHP-8, A = 17,5 mm, B = 22,3 mm, ngang 5,7 mm; dùng bao dọc 7,5 + 0,25 mm để kiểm. Gờ và pin 1 cần đối chiếu mẫu |
| JST tr. 5, Header | B8B-XH-A top entry, A = 17,5 mm, B = 22,4 mm, ngang 5,75 mm, cao thân 7 mm |
| FT-801 tr. 1, INMP441 tr. 17/19 Hình 14–16, ICS-40730 tr. 11/13 Hình 8–10 | Giữ PVC danh nghĩa Ø4 mm, port Ø0,25/1,5 mm, lỗ PCB Ø0,8/2 mm và mặt kín vòng gioăng. Bao PCB, fit barb và cữ vẫn PROVISIONAL |
| Render mọi đầu ra trực quan | Đã xem 11 trang tài liệu nguồn đã render, bốn PNG CAD từ FCStd mở lại và sáu khung STEP/STL nhập lại. Kiểm chữ, chú giải, mặt cắt cổng âm, hai lỗ dây rút và bao JST |
| Chạy lại entry point | Hai run cho `results.json`, `cad_render_data.json` và cả bốn PNG giống byte. Đối chiếu hash artifact bàn giao với manifest danh nghĩa |
| Bó analog nở hoặc có bọc dày | `AnalogBundleW=8 mm` bị phát hiện xuyên kẹp 1,04 mm³ |
| Phích cấn tai khi rút | `UnplugTravel=13 mm` bị phát hiện chạm gá |
| Ngân sách đồng tâm đường âm thiếu | `AnalogHole=2.5 mm` chỉ còn biên hở 0,05 mm theo bán kính tại lỗ thân Ø2,6 mm, bị phát hiện vì yêu cầu mô hình là 0,2 mm |
| Bó dây đặt quá gần mic digital | `DigitalCableStart=0.8 mm` bị phát hiện xuyên bao mic 2,15136 mm³ |
