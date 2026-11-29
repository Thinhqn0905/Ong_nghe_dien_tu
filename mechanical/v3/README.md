# CAD preview FT-801 Mechanical V3

Mở [adapter_v3.FCStd](adapter_v3.FCStd) bằng FreeCAD 1.1.4. Trong nhóm `Configurations`, bật đúng một nhóm **A-D**, **A-A** hoặc **B**. Nhóm **B1** là mô hình đối chứng. Hai microphone tham chiếu và hai loại gá là nguồn của các liên kết trong cả ba assembly. Nhóm `AirDomains` chứa miền khí và nhóm con của mỗi assembly chứa bao dây, XH, thao tác tháo và vùng A1 dự trù. Bật riêng nhóm cần xem. Gốc `Z = 0` ở mặt ghép đế/top.

- [Hướng dẫn lắp](assembly_guide.md) và [ICD](interface_control.md)
- [Hình tách](drawings/modular_preview.png), [mặt cắt](drawings/plenum_section.png), [hình chiếu có kích thước](drawings/orthographic.png), [miền khí](drawings/air_domain.png) và [mặt ghép/coupon](drawings/parts_coupons.png)
- [Part và miền khí STEP/STL](exports/preview/), [coupon STEP/STL](coupons/), [ma trận kiểm](verification_matrix.csv) và [manifest](manifest.json)
- [So sánh B1/B2](concept_tradeoff.md) và [dữ liệu chuyển W3](results.json)

## Chạy lại trên PowerShell

Từ gốc worktree. FreeCAD Python dựng CAD và kiểm file. Python 3.10 với Matplotlib dựng PNG.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$fc = 'C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '_M2_CAD_nominal')
& $fc mechanical/v3/adapter_v3_build.py --run $run
if ($LASTEXITCODE -ne 0) { throw "Xem manifest.json và verification_matrix.csv tại $run" }
py -3.10 mechanical/v3/adapter_v3_build.py --render $run
```

Dùng tên run mới để chạy lại. Ví dụ đặt hậu tố `_M2_CAD_bore2` rồi thêm `--set Bore=2.0` vào lệnh dựng. Builder chỉ nhận override trong dải PROVISIONAL của [CSV](parameters.csv). Spreadsheet trong FCStd là ảnh chụp bộ tham số đã dựng. `--nominal-only` phục vụ lặp thiết kế, bỏ sweep B-rep và giữ gate CONDITIONAL. So run bằng SHA-256 của `results.json`, `verification_matrix.csv`, `render_data.json` và năm PNG. Dùng tiêu chí hình học đã kiểm trong `results.json` khi byte của STEP/FCStd đổi do metadata.

## Dữ liệu cho mô hình âm học

`acoustic_geometry` có bốn khóa `A-D`, `A-A`, `B1`, `B2`. Mỗi cấu hình có `shared_segments` theo thứ tự inlet → junction (ở B) và `branches` đi từ junction đến từng package. Trường `length_mm`, `area_mm2`, `volume_mm3` là mm, mm², mm³. Diện tích vùng giao là **V/L hữu hiệu**. Khuỷu lấy L là phần chạy ngang từ biên lát tới tâm port cộng nửa chiều sâu rãnh. `segment_sum_mm3` kiểm khép kín với `air_volume_mm3`. Tệp STEP `single_D`, `single_A`, `B1`, `B2` là solid **miền khí**. Chi tiết in có tên `single_top` hoặc `dual_manifold_B1/B2` và tên chức năng tương ứng.

Miền khí bắt đầu từ tip barb, kết thúc trong cửa package proxy. W3 cần thêm PVC tự do, tải shaft/màng, hiệu chỉnh đầu ống, tổn hao, rò và tải mic. Giữ `area_mm2` của hai port package tách biệt. `results.json` có volume tổng và phần phân phối tới đáy hốc gioăng cho cả hai lựa chọn B.

Khi nhập STL, chọn mm. `digital_mount` và `analog_mount` mỗi tệp chứa hai solid tai rời. Tệp `seal_template`, `face_seal_template` và `single_face_seal_template` là hình tham chiếu để làm vòng silicone. Hình vòng tự do dùng đường kính dự kiến sau nén như proxy. Cần đo biến dạng thật.
