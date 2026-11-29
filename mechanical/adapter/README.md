# Adapter FT-801

Mở [adapter.FCStd](adapter.FCStd) bằng FreeCAD 1.1.4. Trong `Configurations`, bật một nhóm A-D, A-A hoặc B2. Gốc `Z = 0` nằm tại mặt ghép đế/top. `AirDomains` chứa các miền khí. Các nhóm assembly có bao dây, phích XH, hành trình tháo và bao A1 dự trù.

| Assembly | Chi tiết ghép với đế `common_inlet` | Hình |
|---|---|---|
| A-D | `single_top`, `digital_mount` và 01 INMP441/HS1271V | [Cụm lắp](drawings/slides/ad_assembly.png) |
| A-A | Cùng `single_top`, `analog_mount` và 01 ICS-40730/A1 | [Cụm lắp](drawings/slides/aa_assembly.png) |
| B (B2) | `dual_manifold_B2`, cùng hai bộ gá và chính hai mic trên. Một main dùng hai bó dây, DIN_DIG GPIO6 và DIN_ANA GPIO21 | [Cụm lắp](drawings/slides/b2_assembly.png) · [Hệ thống](drawings/slides/system_overview.png) · [Hình tách](drawings/slides/b2_exploded.png) · [Mặt cắt](drawings/slides/b2_section.png) · [Kích thước](drawings/slides/b2_dimensions.png) |

B2 là cấu hình B theo D-V3M-11. `dual_manifold_B1` giữ để đối chứng. [So sánh B1/B2](concept_tradeoff.md) · [ICD cơ khí](interface_control.md) · [Hướng dẫn lắp](assembly_guide.md)

| Tệp | Cách dùng |
|---|---|
| [STEP/STL preview](exports/preview/) | Nhập STL theo mm. Hai tệp `digital_mount` và `analog_mount` chứa hai tai rời mỗi bộ. `blank_insert` bịt một cổng khi thử rò. |
| [Mẫu gioăng và coupon](coupons/) | Kiểm bore Ø2,05/2,60 mm, seat/kẹp và rãnh B2. Các tệp `seal_template`, `face_seal_template`, `single_face_seal_template` trong bộ preview mô tả profile tham chiếu của silicone. Đo biến dạng thực khi nén. [Đặc tả in](print_specification.md) |
| [Miền khí và L/A/V](results.json) | `single_D`, `single_A`, `B1`, `B2` trong STEP/STL là solid miền khí. `shared_segments` đi từ tip barb đến đoạn chia. `branches` đi đến từng port package proxy. L/A/V dùng mm, mm², mm³. Kiểm khép kín bằng `segment_sum_mm3` và `air_volume_mm3`. [Mô hình âm học](acoustic_model/README.md) |
| [Tham số](parameters.csv) · [Ma trận](verification_matrix.csv) · [Manifest](manifest.json) | Đọc kích thước danh định và giới hạn quét. Spreadsheet trong FCStd ghi bộ tham số của lượt dựng. |

## Dựng, render và kiểm

Chạy PowerShell từ gốc worktree, với HEAD chứa phiên bản tài liệu này. Builder còn đọc hồ sơ quyết định tại đường dẫn cũ khi lập manifest. Khối lệnh lấy snapshot từ HEAD và đặt bản sao hồ sơ tại đường dẫn builder cần trong thư mục run. FreeCAD Python dùng cho B-rep và checker. Python 3.10 với Matplotlib dùng để render.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$fc = 'C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$run = Join-Path $runs "${stamp}_M4_CAD_nominal"
$sourceRun = Join-Path $runs "${stamp}_M4_CAD_source"
$snapshot = Join-Path $sourceRun 'source'
$archive = Join-Path $sourceRun 'source.zip'
New-Item -ItemType Directory -Path $sourceRun -ErrorAction Stop | Out-Null
git archive --format=zip -o $archive HEAD mechanical/adapter docs/design/MASTER_PROMPT_MECH_V3.md docs/design/electrical/dual_icd.md decisions/DECISIONS.md reports/handoff/v3_process/design_decisions.md
if ($LASTEXITCODE -ne 0) { throw 'Không tạo được snapshot CAD' }
Expand-Archive -LiteralPath $archive -DestinationPath $snapshot
Copy-Item (Join-Path $snapshot 'reports/handoff/v3_process/design_decisions.md') (Join-Path $snapshot 'mechanical/adapter/design_decisions.md')
$builder = Join-Path $snapshot 'mechanical/adapter/adapter_build.py'
$previousGitDir = $env:GIT_DIR
$env:GIT_DIR = git rev-parse --absolute-git-dir
try {
    & $fc $builder --run $run
    if ($LASTEXITCODE -ne 0) { throw "Lỗi dựng CAD tại $run" }
} finally {
    $env:GIT_DIR = $previousGitDir
}
py -3.10 $builder --render $run
if ($LASTEXITCODE -ne 0) { throw "Lỗi render tại $run" }
& $fc mechanical/adapter/tools/independent_check.py --run $run
if ($LASTEXITCODE -ne 0) { throw "Xem run kiểm độc lập cạnh $run" }
```

Dùng tên run mới cho mỗi lượt. `--set NAME=VALUE` chỉ nhận tham số PROVISIONAL trong dải CSV. `--nominal-only` bỏ quét B-rep và giữ kết quả CONDITIONAL. So SHA-256 của `results.json`, `verification_matrix.csv`, `render_data.json` và các PNG qua hai lượt. Khi metadata đổi, đối chiếu phần DATA của STEP và hình học đọc lại từ FCStd.

## Gate MG0–MG8

| Gate | Hiện trạng |
|---|---|
| MG0 | **TOOL_CHECK** · Regression baseline 184/184 khóa. |
| MG1 | **CONDITIONAL_ELECTRICAL** · D-V3M-10 chốt DIN_ANA GPIO21. Clock, nguồn và timing chờ kiểm trên mẫu. |
| MG2 | **CAD_PREVIEW_READY** · Ba assembly và 512 phép kiểm độc lập mỗi lượt danh định theo bàn giao CAD. |
| MG3 | **MODEL_SIM** · So L/A/V và model 1D, có đối chiếu MATLAB. B2 được chọn, rò từng port chờ thử. |
| MG4 | **PENDING_HARDWARE** · Chờ G0, carrier/A1, main envelope và hai bó dây. |
| MG5 | **PENDING_COUPON** · Chờ G0, duyệt chi phí và kiểm mẫu coupon. |
| MG6 | **BLOCKED** · Cần số đo để cập nhật CAD và xưởng xác nhận đường chạy. |
| MG7 | **PENDING_HARDWARE** · Chờ kiểm điện, lắp/rò và phantom. |
| MG8 | **HANDOFF_DRAFT** · Chờ kỹ sư ký tiếp nhận đúng revision và phạm vi. |

Cửa sổ CAD analog có carrier Ø2,04 mm min, port Ø1,60 mm max và lệch tâm 0,20 mm, dư 0,020 mm. Stack danh định quét nén 16,26–23,62% ở gioăng mic và 15,45–24,41% ở gioăng mặt ghép. Đo trên carrier đã hàn và kiểm lỗ thông, mặt tỳ 360°, rò và hồi phục qua ≥3 lượt ép–nhả. [G0](../measurement_checklist.md) · [Checklist và người duyệt](release_checklist.md) · [Điểm mở và ca FAIL](OPEN_ISSUES.md)
