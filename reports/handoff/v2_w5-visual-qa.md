# Bàn giao w5-visual-qa · Codex-E

## Task ID / Branch / Commit

- Task `V2_VISUAL_QA`, branch `v2w/w5-visual-qa`.
- Commit đầu vào `9438fde96f33156032adc417fcee69e1b5193b46` trên `v2/dual-path`. Ref đã tới `3448329b7678c0aab5bbdf99dc1f0c2e5c20faad` khi chốt. So `git diff` hai revision cho thấy không đổi danh sách hoặc nội dung PNG/PDF.
- Commit bàn giao là commit thêm báo cáo và handoff này. Tra bằng `git log -1 --format=%H v2w/w5-visual-qa -- reports/handoff/v2_w5-visual-qa.md`.

## Goal

Soát toàn bộ PNG/PDF track tại bản tích hợp V2, ghi lỗi trình bày có crop và owner. Ưu tiên khả năng đọc schematic khi in, khả năng lần dây và nhận biết nguồn, điều kiện và trạng thái của hình.

## Inputs and source revisions

- [Master Prompt §§1–3, 13, 15–16](../../docs/design/MASTER_PROMPT_V2.md), [quy cách đầu ra](../../docs/02_output_contract.md), [D15–D36 và quyết định V2](../../decisions/DECISIONS.md), [handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md), [review W4](v2_w4-review-fix-d.md), cùng quy tắc/chốt phiên ở repo chính.
- 26 PNG/PDF theo `git ls-files '*.png' '*.pdf'` và cây `v2/dual-path`. Nội dung blob bản merge và byte trong worktree có cùng SHA256 cho mọi tệp. [Danh mục, SHA256, kích thước trang, text PDF](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/manifest.json)
- Chín PDF hãng tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Đối chiếu trang theo bảng tự kiểm, kiểm chữ ký `%PDF` và ghi SHA256 ở manifest. Dùng bản local đã lưu. [Manifest và danh mục nguồn](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/manifest.json)

## Commands executed / tool versions

PowerShell, Git, Python 3.10.11, PyMuPDF 1.28.2, Pillow 12.3.0. Entry point render PDF 180 dpi, giữ byte gốc cho PNG, xuất preview và crop, trích trang nguồn liên quan. Lệnh thực thi và tham số đi kèm manifest.

```powershell
git ls-files '*.png' '*.pdf'
git ls-tree -r --name-only v2/dual-path
git diff --name-status 9438fde 3448329 -- '*.png' '*.pdf'
$env:PYTHONIOENCODING = 'utf-8'
$qa = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review'
$crops = Join-Path $env:TEMP 'v2_visual_qa_crops.json'
$manifest = Get-Content -Raw -Encoding UTF8 "$qa/manifest.json" | ConvertFrom-Json
$manifest.parameters.crops | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 -LiteralPath $crops
python "$qa/render_qa.py" reproduced $crops
```

Lệnh cuối tạo run mới từ ref `v2/dual-path` đang có và kiểm ảnh trong worktree khớp ref. Để so với hai lượt đã ghi, đối chiếu danh sách tệp và SHA256. Lượt quan sát ban đầu có đầu ra render/preview, hai lượt đầy đủ dùng cùng script và tọa độ crop.

## Artifacts and evidence paths

| Sản phẩm | Vị trí |
|---|---|
| Bảng phát hiện, owner và sổ kiểm từng trang | [v2_visual_qa_by_E.md](../review/v2_visual_qa_by_E.md) |
| 37 render và 37 preview ban đầu | [20261128T190827Z_V2_VISUAL_QA_initial](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190827Z_V2_VISUAL_QA_initial/manifest.json) |
| Run đầy đủ, gồm 22 crop, trích trang nguồn và entry point | [20261128T190959Z_V2_VISUAL_QA_review](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/manifest.json) |
| Run đầy đủ lặp lại | [20261128T191039Z_V2_VISUAL_QA_repeat](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191039Z_V2_VISUAL_QA_repeat/manifest.json) |
| So sánh SHA256 | [reproduction.json](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/reproduction.json) |

## Results

- **FAIL ở tiêu chí trình bày** trên snapshot. 14 phát hiện, gồm 2 cao, 6 vừa, 6 thấp. `ADC_L` vượt khung ở analog trang 3 và reference `J_CART` xuất hiện ở main trang 9. Cả hai ghi **D đang sửa**.
- **Đủ phạm vi:** 26/26 tệp, 37/37 ảnh/trang, 13/13 trang schematic và 1/1 trang PDF đồ thị có nội dung. Schematic đều A3 và có Rev PROVISIONAL. Sáu hình CAD adapter có PROVISIONAL ở tựa hoặc panel. Preview footprint thiếu nhãn này khi tách khỏi README.
- **PASS đối với chạy lặp:** 74/74 ảnh ban đầu khớp lượt đầy đủ. 124/124 tệp của hai lượt đầy đủ khớp SHA256, gồm 22 crop và trích trang nguồn. Kiểm lại hash của từng đầu ra trên đĩa.

## Scope of evidence

`SYNTHETIC_TEST` cho render, đối chiếu blob và chạy lặp. Các nhận xét hình là kiểm trực quan của bản track. Đồ thị mô phỏng mang mức `MODEL_SIM` như nguồn. Trạng thái phần cứng, footprint thực và G0 vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

Ước lượng kích thước in A3/A4 trên màn hình, chưa kiểm giấy hay ngưỡng đọc trong bản in đơn sắc. PNG tài liệu tham chiếu được xem theo đúng tỷ lệ ảnh. Tên thư mục `stethoscope_v1` chứa PDF main V2 9 trang, trong khi chỉ mục V1 mô tả baseline 8 trang. Phân công owner theo gói đang quản lý tệp và chỉ định Codex-D của task. Kiểm ảnh CAD theo PNG track và kiểm PDF theo byte bản merge. Chưa chạy lại ERC, LTspice hoặc FreeCAD để sinh lại thiết kế.

## Impact on V1 and shared interface

Diff chỉ chứa hai Markdown trong phạm vi worker. D31/D32/D36 và D35 được đối chiếu ở trang 7/3. D-V2-09, D-V2-12 và D-V2-15 là mốc đối chiếu dây/GPIO và giao diện J_CART–J1. Việc đổi reference khi xử lý QA02 cần đồng bộ qua BOM, netlist và ICD.

## Open decisions / next step

**Đề xuất D-V2-17, số dự kiến để coordinator chốt.** Gắn soát trực quan vào tiêu chí bàn giao bộ hình tham chiếu. Bản merge cần đóng QA01–QA02, render cả bộ ở ≥150 dpi, xem lại từng trang và lưu crop trước/sau. Cùng lúc đối chiếu reference điện với BOM/ICD/netlist, làm rõ nhãn/legend cần thiết ở các hình dùng độc lập. Owner từng tệp ở bảng review. Chỉ thông qua ở phạm vi trình bày.

## Tự kiểm

| Hạng mục | Đối chiếu và kết quả |
|---|---|
| Hai cảm biến, nguồn và giao diện đúng phạm vi §§1–3 | Main tr. 1, 4, 5, 9 và A1 tr. 1–4 trình bày INMP441 và ICS-40730. A1 J1 và J_CART có tám chân, nguồn lab 5 V vào J6. Đối chiếu JST eXH tr. 5 (hàng B8B-XH-A), ICD 08 và D-V2-12/15. |
| Nguồn, reset và pin monitor | Main tr. 2, 3, 7 đối chiếu AP2112 tr. 2 (pin/ứng dụng) và ESP32-S3-WROOM-1 Bảng 3-1 tr. 11–13 (GPIO1/ADC1_CH0 và số pad). Cầu chia 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V. RC 10 kΩ/1 µF và brownout 2,98 V nằm trong ghi chú. Supervisor rời được nhắc trong lịch sử FAIL. |
| INMP441 và hình CAD | Main tr. 5, J2 L/R xuống GND, R4 100 kΩ và khung timing đối chiếu DS-INMP441-00 Rev. 1.1 tr. 8 và 11 Hình 7. Mặt cắt PCB/lỗ kiểm theo hình CAD và package Hình 16 tr. 19. Pinout/kích thước HS1271V phải đối chiếu mẫu thật. |
| Mic analog và footprint | A1 tr. 2, OUT+ có coupling, OUT− có dấu NC. DS-000139 Rev. 1.1 tr. 6 Bảng 4 và tr. 8 khớp cách dùng single-ended. Preview có hướng tương ứng Hình 2 xoay 90°, vòng GND và ba pad đối chiếu Hình 8–9 tr. 11, package Hình 10 tr. 13. QA06 yêu cầu ghi trạng thái và hướng ngay trên ảnh. |
| Gain, ADC và cổng analog | A1 tr. 3 đối chiếu chân MCP6022 DS20001685F tr. 15. A1 tr. 4 đối chiếu SLES177B tr. 15–16 (slave, clock và Bảng 2), Hình 26 tr. 19 (nguồn, input), §8.2.2.1 tr. 20 (strap 10 kΩ). VINL nhận tên ADC_L, đầu phía sau C7 ở tr. 3 dính QA01. |
| USB/ESD | Main tr. 6 đối chiếu USB4105 tr. 1 và ST DS4260 Rev. 7 tr. 1 cho các cặp 1/6, 3/4 và chân 2/5. Theo netlist có các net USB_DP, USB_DM, USB_VBUS. QA03 là khả năng lần đường nối qua nhãn. |
| Nguồn và cách đọc đồ thị | DS-000139 Rev. 1.1 tr. 7 Hình 3 có đáp tuyến typical tham chiếu 1 kHz. Cặp PDF/PNG của repo ghi chuẩn hóa lại 100 Hz. Đối chiếu 20–60 Hz với mã tạo hình. So các plot AFE với mã và SLES177B Hình 26 để tách scope MODEL_SIM và mốc đầu vào danh định 3 Vpp (QA11). |
| Nhãn, trục, đơn vị và kích thước in | So từng ảnh/trang theo bảng review. Đọc nhãn trục/legend áp dụng cho đồ thị và mặt cắt. Phối cảnh dùng legend bộ phận. Kiểm chữ, giao dây, dấu NC, test point và khung tên schematic ở toàn trang và crop. |
| Tái lập và phạm vi thay đổi | HASH tệp nguồn so Git, số trang và SHA256 đầu ra so hai lượt chạy. Diff chỉ hai tệp báo cáo, theo §15–16. |

| Kết quả có thể sai nếu | Đã kiểm |
|---|---|
| Dùng nhầm PDF trước merge hoặc PDF vừa được worker khác tạo | Đọc blob SHA đầu vào, so toàn bộ byte worktree và diff ref tích hợp cuối. QA01/02 dựa trên ảnh của snapshot đã pin. |
| Preview thu nhỏ làm chữ biến mất hoặc tạo cảm giác cắt khung | Xem toàn trang và crop 180 dpi ở tọa độ gốc. ADC_L vượt hai nét khung ngay ở crop, TP2/TP3 có dây cắt qua đầu chữ. |
| Nối qua nhãn bị hiểu nhầm thành net đứt | Dò các stub và tên net PDF, kiểm netlist và sơ đồ ST ở U5. Các test point theo cổng/nhãn có chủ đích, QA04 chỉ ghi nơi dây đè chữ. |
| Hiểu nhầm ngưỡng hoặc số đo trong đồ thị | Kiểm source các plot, datasheet và handoff AFE. Đường đỏ các ca 047/048 là dải ±10 mV. Đỉnh mô hình SIM04 cao hơn mốc full-scale danh định của ADC. |
| Hình CAD rời mất ngữ cảnh hướng nhìn hoặc mức chốt | Kiểm chữ PROVISIONAL ngay trên sáu ảnh adapter, đối chiếu legend, pin 1 và hướng nhìn footprint với DS-000139 và README. Ghi riêng QA06 khi giao ảnh độc lập. |
