# CAD preview FT-801 Mechanical V3

Mở [adapter_v3.FCStd](adapter.FCStd) bằng FreeCAD 1.1.4. Trong `Configurations`, bật đúng một nhóm **A-D**, **A-A** hoặc **B2**. B2 là cấu hình B mặc định theo D-V3M-04 và kết quả MODEL_SIM M-W2. B1 là đối chứng. Ba cấu hình dùng chung các liên kết tới hai gá và đúng 01 INMP441 + 01 ICS-40730. Nhóm `AirDomains` chứa miền khí. Nhóm con mỗi assembly chứa bao dây, XH, thao tác tháo và vùng A1 dự trù. Gốc `Z = 0` ở mặt ghép đế/top.

- [Hướng dẫn lắp](assembly_guide.md) và [ICD](interface_control.md)
- [Hình tách](drawings/modular_preview.png), [mặt cắt](drawings/plenum_section.png), [hình chiếu có kích thước](drawings/orthographic.png), [miền khí](drawings/air_domain.png) và [mặt ghép/coupon](drawings/parts_coupons.png)
- [Part và miền khí STEP/STL](exports/preview/), [coupon STEP/STL](coupons/), [ma trận kiểm](verification_matrix.csv) và [manifest](manifest.json)
- [So sánh B1/B2](concept_tradeoff.md), [dữ liệu L/A/V](results.json) và [bàn giao M-W3](../../reports/handoff/v3_m3-cad-fix.md)
- Slide PNG nền trắng 180 dpi. Cụm lắp [A-D](drawings/slides/ad_assembly.png), [A-A](drawings/slides/aa_assembly.png), [B2](drawings/slides/b2_assembly.png), [hình tách B2](drawings/slides/b2_exploded.png), [mặt cắt hai cổng](drawings/slides/b2_section.png), [kích thước B2](drawings/slides/b2_dimensions.png) và [một main với hai bó dây](drawings/slides/system_overview.png).

## Chạy lại trên PowerShell

Từ gốc worktree. FreeCAD Python dựng CAD và kiểm file. Python 3.10 với Matplotlib dựng PNG.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$fc = 'C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '_M3_CAD_FIX_nominal')
& $fc mechanical/adapter/adapter_build.py --run $run
if ($LASTEXITCODE -ne 0) { throw "Xem manifest.json và verification_matrix.csv tại $run" }
py -3.10 mechanical/adapter/adapter_build.py --render $run
if ($LASTEXITCODE -ne 0) { throw "Lỗi render tại $run" }
& $fc mechanical/adapter/tools/independent_check.py --run $run
```

Dùng tên run mới để chạy lại. Builder chỉ nhận override trong dải PROVISIONAL của [CSV](parameters.csv). Spreadsheet trong FCStd là ảnh chụp bộ tham số đã dựng. `--nominal-only` bỏ sweep B-rep và giữ gate CONDITIONAL. So SHA-256 của `results.json`, `verification_matrix.csv`, `render_data.json` và 12 PNG. Đối chiếu phần DATA của STEP và hình học đã đọc lại từ FCStd khi metadata đổi. Checker độc lập ghi PASS, FAIL hoặc CONDITIONAL trong `results.json` của run kiểm.

## Biên hình học và G0

Ma trận `csv_extrema` kiểm carrier analog Ø2,04 mm min với port Ø1,60 mm max theo DS-000139 Hình 10 và lệch tâm tương đối 0,20 mm, cho dư bán kính 0,020 mm. Stack cữ/hốc/gioăng M-W2 cho nén gioăng mic 16,26–23,62% và gioăng mặt ghép 15,45–24,41%. Giữ các ca W1 lỗi để hồi quy. G0 cần đo carrier sau hàn, độ lệch từng mối, cữ/hốc và dày silicone theo lô. Coupon xác nhận mặt tỳ 360°, độ nén, lỗ còn thông và rò sau ≥3 lượt ép–nhả. MG2 ở mức CAD_PREVIEW_READY. MG4 và MG5 lần lượt PENDING_HARDWARE và PENDING_COUPON.

## Dữ liệu cho mô hình âm học

`acoustic_geometry` có bốn khóa `A-D`, `A-A`, `B1`, `B2`. Mỗi cấu hình có `shared_segments` theo thứ tự inlet → junction (ở B) và `branches` đi từ junction đến từng package. Trường `length_mm`, `area_mm2`, `volume_mm3` là mm, mm², mm³. Diện tích vùng giao là **V/L hữu hiệu**. Khuỷu lấy L là phần chạy ngang từ biên lát tới tâm port cộng nửa chiều sâu rãnh. `segment_sum_mm3` kiểm khép kín với `air_volume_mm3`. Tệp STEP `single_D`, `single_A`, `B1`, `B2` là solid **miền khí**. Chi tiết in có tên `single_top` hoặc `dual_manifold_B1/B2` và tên chức năng tương ứng.

Miền khí bắt đầu từ tip barb, kết thúc trong cửa package proxy. W3 cần thêm PVC tự do, tải shaft/màng, hiệu chỉnh đầu ống, tổn hao, rò và tải mic. Giữ `area_mm2` của hai port package tách biệt. `results.json` có volume tổng và phần phân phối tới đáy hốc gioăng cho cả hai lựa chọn B.

Khi nhập STL, chọn mm. `digital_mount` và `analog_mount` mỗi tệp chứa hai solid tai rời. Tệp `seal_template`, `face_seal_template` và `single_face_seal_template` là hình tham chiếu để làm vòng silicone. Hình vòng tự do dùng đường kính dự kiến sau nén như proxy. Cần đo biến dạng thật.
