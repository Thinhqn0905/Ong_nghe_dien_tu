# Bàn giao M-W2 · Kiểm độc lập CAD và chuẩn bị in

**Task ID** `M2_PRINT_PREP / codex-A` · **Branch** `m3w/m2-print-prep` · **Commit đầu vào** `1acc26e` · **Commit gói** tra bằng `git log -1 --format=%H -- reports/handoff/v3_m2-print-prep.md`.

## Mục tiêu và đầu vào

Đo lại STEP/STL, lập khung in và RFQ, ghi gate và điểm mở của một adapter FT-801 với đúng 01 INMP441, 01 ICS-40730 và một main. Dùng spec §0–3, §5, §7, §9, §13, baseline M-W0, D15–D36, D-V2-01…26 và D-V3M-01…09, bốn handoff M-W1. Bản concept M-W1 dùng B1. D-V3M-04 chọn B2 làm thiết kế ưu tiên; giữ B1 để đối chiếu. Phân công mới giao kiểm độc lập và chuẩn bị in cho gói này. Cập nhật phiên tại đây theo phạm vi brief. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Quyết định](../../decisions/DECISIONS.md) · [Task graph](../../mechanical/adapter/task_graph.md)

## Lệnh

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = 'C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$src = Join-Path $runs '20261129T014101Z_M1_CONCEPT_committed'
& $fc mechanical/adapter/tools/independent_check.py --run $src
```

Để lặp, dùng một giây UTC khác hoặc chỉ định `--out` là thư mục mới cạnh run nguồn. Thay `$src` bằng run CAD M-W2 khi kiểm B2. Script chỉ đọc run nguồn, tìm STEP/STL trùng tên trong các thư mục con, nhận `single_D`, `single_A`, `dual` kiểu M-W1 và `B1`, `B2` kiểu M-W2. Manifest ghi lệnh, version, HEAD, SHA-256 checker và mọi đầu vào đọc, ngưỡng và kết quả. Exit 2 báo có **FAIL**. Xem thêm **BLOCKED/CONDITIONAL** trong JSON khi thiếu bằng chứng.

## Hiện vật

[Checker](../../mechanical/adapter/tools/independent_check.py) · [Đặc tả in](../../mechanical/adapter/print_specification.md) · [RFQ](../../mechanical/adapter/print_shop_rfq.md) · [Checklist MG0–MG8](../../mechanical/adapter/release_checklist.md) · [Điểm mở](../../mechanical/adapter/OPEN_ISSUES.md)

- M-W1 `20261129T014101Z_M1_CONCEPT_committed`, commit CAD `d982126`. Hai lần kiểm `20261129T021834Z_M2_PRINT_PREP_baseline` và `20261129T021834Z_M2_PRINT_PREP_repeat` cho cùng SHA-256 kết quả, 208 PASS và 2 BLOCKED. [Kết quả M-W1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021834Z_M2_PRINT_PREP_baseline/results.json>)
- M-W2 nominal `20261129T021623Z_M2_CAD_render_trial`. Kiểm độc lập 512 PASS, ΔV STL–STEP lớn nhất 0,166%. [Kết quả M-W2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021830Z_M2_PRINT_PREP_m2recent_final/results.json>)
- Run kiểm riêng giữ cả 3 ca âm tính và phép tính tay. [Manifest đối chứng](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021829Z_M2_PRINT_PREP_controls/manifest.json>)

## Kết quả

| Phép kiểm STEP M-W1 | Số đo độc lập từ hình học |
|---|---|
| 15 STEP, thể tích/bbox/số solid | Các số khớp báo cáo E. ΔV lớn nhất 6,28×10⁻¹¹ mm³. Bbox khớp ≤ 10⁻⁶ mm. Mỗi gá chứa hai tai rời. |
| Đế và coupon | Bore đế và coupon V3 Ø2,05 mm, thành hướng kính nhỏ nhất 0,900 mm. Coupon V2 Ø2,60 mm, 0,625 mm. Đo bán kính ở các biên côn và mặt trụ đồng trục; điểm nhỏ nhất tại Z = −11 mm. |
| Miền khí | A-D 68,766, A-A 73,417, B1 224,634 mm³. Mỗi miền là một solid, thể tích giao với đế/top bằng 0. Hai lỗ đứng B1 mỗi lỗ L/A/V = 3,200 mm / 5,309 mm² / 16,990 mm³. Inlet L/A/V = 11,000 / 3,301 / 36,307 theo các đơn vị trên. |
| B1 và blank A | Khoang B1 135,748 mm³, mặt cắt giữa 5,120 mm², bao X 27,2 mm. Thể tích từ mặt ghép đến seat 169,727 mm³. Blank A giữ đoạn khí cụt 23,147 mm³, bỏ 5,468 mm³ phần carrier/cửa package A. |
| Tâm và vòng kín | Seat A-D/A-A tại (0; 0; 4,8), B1-D/A tại (−12/+12; 0; 4,8), mm. Cửa package proxy Z = 7,65 mm. Tâm đến mép trong gioăng mic 1,4 mm; từ mép lỗ đứng đến mép trong gioăng 0,10 mm, từ mép ngoài gioăng đến vách seat 0,10 mm. Biên gioăng mặt ghép đến khoang B1 0,40 mm, dải nhựa giữa rãnh và khoang **0,30 mm** tại lát cắt Z = 0,625 mm. |
| Chênh lệch và đầu vào thiếu | Không có số đo được lệch >1%. B2 phác 158,180 mm³ **BLOCKED** do thiếu export. Kiểm STL M-W1 **BLOCKED** do run chỉ có STEP. |

Bản B2 nominal M-W2 dùng rãnh mở, tâm seat X = ±12,25 mm, Y = 0 và Z = 4,8 mm. Toàn miền khí 176,107 mm³, từ mặt ghép đến seat 120,945 mm³, riêng rãnh dưới 85,373 mm³. L/A/V nhánh ngang tại mỗi bên là 9,650 mm / 3,118 mm² / 30,084 mm³; nhánh đứng Ø2,60 có L/A/V 3,350 mm / 5,309 mm² / 17,786 mm³. Ở Z = 0,625 mm, mép gioăng mặt ghép cách đường âm 0,70 mm và dải nhựa đến rãnh gioăng 0,60 mm. Mốc B2 nominal này theo đúng revision M-W2, hình phác B2 M-W1 là geometry khác.

Lượt thử M-W2 trước đó `20261129T021241Z_M2_CAD_integration` có **FAIL** ở STL của miền khí B1/B2/A-D. FreeCAD báo lần lượt 4/4/8 giao giữa các tam giác gần vành cửa proxy digital tại Z = 7,65 mm. Lượt `render_trial` qua cùng phép dò. Lượt checker cũ còn gặp **BLOCKED** vì mặt trụ B2 gộp xuống tới Z=0. Bản bàn giao lấy độ sâu từ mặt trần rãnh và tính lại L/A/V. [Run lưu FAIL](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021702Z_M2_PRINT_PREP_m2integration/results.json>)

Ảnh của `render_trial` cần lưu ý ở MG2: ảnh lắp tách đặt barb ngoài khung panel, ảnh miền khí B cắt cửa proxy D ở mép trên, nhãn X và tiêu đề hàng dưới ảnh mặt cắt quá sát. Đây là ảnh thử của gói CAD E. Cần review bản render tích hợp trước khi chuyển gate.

## Phạm vi bằng chứng và giới hạn

**TOOL_CHECK/DERIVED** trên B-rep và mesh nominal. Diện tích và thể tích dựa mặt giải tích/lát cắt Boolean. Với schema M-W2, L hiệu dụng vùng giao/khuỷu dùng quy ước chia đoạn của CAD, A lấy V/L. Bề dày đo ở barb và các lát cắt interface. Kiểm độ dày toàn bộ chi tiết, tolerance, lắp/phích, đường chạy và rò cần bằng chứng riêng. Carrier/package là proxy. Rủi ro fit còn ở dải 0,30 mm B1, lệch tâm analog và nén gioăng biên. PETG, nozzle 0,4 mm, line 0,42 mm, layer 0,16 mm, hướng in và số lượng RFQ là kịch bản PROVISIONAL.

## Ảnh hưởng V2

Giữ đường dẫn và quy trình cartridge V2. D-V3M-01 chỉ mở B trên revision main mới với hai DIN. Coupon Ø2,60 là đối chứng tiết diện V2, Ø2,05 là ứng viên V3. G0 tiếp tục trước khi chốt barb. Phiếu 16 bản hiện có dành cho V2. MG8 cần xác nhận áp dụng tới đúng SHA và phạm vi V3 khi nhận.

## Câu hỏi cho owner

| Khi cần chốt | Lựa chọn và đánh đổi | Khuyến nghị PROVISIONAL |
|---|---|---|
| Kinh phí coupon sau G0 | Hai bore và seat cùng PETG giúp so trực tiếp. PLA khảo sát nhanh có thể giảm chi phí thử ban đầu, sau đó vẫn cần PETG để kiểm fit/rò. | Xin báo riêng từng đợt. Duyệt coupon PETG cho hai bore và seat trước, A trước B sau. |
| Nếu coupon Ø2,60 cần insert hoặc xưởng khác | Insert có thể giữ bore nhưng thêm chi phí, mối kín và công lắp. Ø2,05 có dải thành lớn hơn và tiết diện nhỏ hơn 37,83%. | Giữ Ø2,05 ở preview, ghi chi phí sau RFQ và chỉ chốt khi có fit, rò và số liệu âm học. |

## Đề xuất quyết định D-V3M-xx

Coordinator cấp ID nếu duyệt. Giữ cặp coupon Ø2,05/Ø2,60 và kiểm dải thành tại slicer trước thử rò; cập nhật danh mục RFQ theo B2 M-W2. Đóng MG5/MG6 theo revision đã đo G0, coupon và xưởng xác nhận.

## Tự kiểm

| Dòng spec / cách sai | Đối chiếu thực hiện |
|---|---|
| §0–3, §5, §13 · Nhầm B1 là B2, cộng mic, nhầm main | Đối chiếu D-V3M-01…09 và danh mục STEP. RFQ đếm một đế, hai cặp gá dùng lại, đúng hai mic. Checklist đủ MG0–MG8 và reviewer. |
| §5, §7 · Nhầm 4 mm với shaft hoặc đường kính package với lỗ PCB | IFU FT-801 tr.1 ghi Y-05 ID 4 mm; G0 đo shaft/PVC thật. INMP441 DS-INMP441-00 tr.17 Hình 14 và tr.19 Hình 16 ghi lỗ PCB khuyến nghị Ø0,5–1 và port Ø0,25 ±0,025. ICS-40730 DS-000139 tr.11 Hình 8–9 và tr.13 Hình 10 ghi PCB Ø2 khuyến nghị, port Ø1,5 và dung sai chung **±0,10 mm** cho kích thước không có chỉ định riêng. M-W1 dùng ±0,05. M-W2 đã sửa dải. JST eXH tr.1/4/5 phân biệt pitch 2,50, housing D/A 17,3/22,3 và header 17,4/22,4 mm. [Chỉ mục nguồn và hash](../../mechanical/adapter/source_references.md) |
| §7 · Nhầm bao B1 hoặc giao đoạn làm tăng V | Tính tay (24 × 3,2 + π × 1,6²) × 1,6 khớp B1 135,748 mm³. Kiểm booleans trên STEP. Phân biệt bao X 27,2 và khoảng tâm 24 mm. |
| §7 · Đường âm có thể bị che sau ép | Biên lệch 0,20 mm: D +0,0125 mm; A −0,025 mm theo dải cũ M-W1 và **−0,050 mm FAIL** theo port max Ø1,60 mm của Hình 10 với carrier min Ø1,90. M-W2 thử carrier min Ø2,04, dư +0,020 mm ở biên tính. Nén gioăng biên `1 − (0,85 + 0,25)/1,20` cho 8,33% **FAIL** so với cửa sổ 15–25%. Giữ run gốc và [handoff E](v3_m1-concept.md). |
| §7, §9 · Bbox/đơn vị và mesh có thể sai dù STEP hợp lệ | Kiểm trực tiếp mesh, so từng tọa độ bbox ≤ 0,02 mm và ΔV ≤ 1%. Ca sai số đối chứng 2%, STL scale ×10 và STL hở giữ **FAIL**. |
| §9, §13 · Nhầm preview với đơn đặt hoặc số nominal với số đo | RFQ ghi chỉ hỏi giá và chia coupon/A/B, tài liệu không điền nominal vào phiếu G0. MG4/MG7 PENDING_HARDWARE, MG5 PENDING_COUPON và MG6 BLOCKED. |
| §7, §13 · Render và chạy lại | Mở hai hình M-W1 và các hình CAD của run M-W2 được kiểm. Render và xem từng trang của 5 tài liệu Markdown. Giữ lượt đầu có cột hẹp, bản sau sửa trình bày. Hai lần chạy M-W1 cho kết quả trùng SHA-256. [Manifest QA hình](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T022222Z_M2_PRINT_PREP_visual_reviewed/manifest.json>) |
