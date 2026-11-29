# Bàn giao V2 · Đóng các mục citation audit được giao

## Task ID / Branch / Commit

`V2-W5A / w5-audit-open` · `v2w/w5-audit-open` · baseline `19c0232` · snapshot được audit `62b38f94a74ecc1ddf72a140a8b8ba6e7df58a6a` · commit bàn giao là commit chứa tệp này.

## Goal · Mục tiêu

Đóng F04, F05, F06, F09 và phần kit cân của F11. Chạy lại audit từ cùng snapshot, giữ lịch sử lỗi tải và ghi việc còn mở cho đúng người phụ trách.

## Inputs and source revisions · Đầu vào

- Master §§1–3, 13–16, D15–D36, hợp đồng đầu ra, quy định bằng chứng và bảng [Citation audit](../../docs/design/sourcing/citation_audit.md#còn-mở).
- ALPK2 FT-801 mục Description → Y-Tube, hướng dẫn FT-801 bản 5 ngày 17/05/2008 lưu tại Matsuyoshi. [ALPK2](https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/) · [PDF tr. 1](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf#page=1)
- TDK AN-000012 Rev. 1.4 ngày 17/07/2020, ST DS4260 Rev. 7 tháng 12/2021, TI SLAS831D và Package Option Addendum trong bản lưu ngày 10/11/2025. [Provenance TDK và TI](../../docs/design/sourcing/source_audit.md) · [Datasheet ST](https://www.st.com/content/st_com/en/technical-documents/DS4260.html)
- Schematic USB V1 (symbol U5), diff `40abf84` tại AFE A3, listing Đức Huy và GET đối chứng link Hshop cũ. [Schematic](../../hardware/schematic/main/05_USB_Programming.kicad_sch) · [Listing Đức Huy](https://dientuduchuy.com/products/combo-loadcell-1kg-hx711-loadcell-khung-mica)

## Commands executed / tool versions · Lệnh và công cụ

Python 3.10.11, PyMuPDF 1.28.2, Markdown 3.8.2, Git 2.53.0.windows.2 và Microsoft Edge để render Markdown. Chạy lệnh audit dưới đây hai lần từ gốc worktree.

~~~powershell
$env:PYTHONIOENCODING = 'utf-8'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$proof = Join-Path $runs '20261128T182018Z_V2-W5A_open_review'
$rerunName = "$([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))_V2-W5A_open_review"
$rerun = New-Item -ItemType Directory -Path (Join-Path $runs $rerunName)
Copy-Item "$proof/review_sources.py" $rerun.FullName
py -3.10 (Join-Path $rerun.FullName 'review_sources.py')
py -3.10 docs/design/sourcing/audit_citations.py --revision 62b38f9 `
  --provenance "$runs/20261128T160043Z_CAD_REUSE_sources/manifest.json" `
  --provenance "$runs/20261128T153231Z_BOM_FIX_d35/manifest.json"
git show 40abf84 -- docs/design/afe/design.md
git diff --check
~~~

Lệnh render và SHA256 nằm trong manifest của run rà nguồn.

## Artifacts and evidence paths · Bằng chứng

| Đầu ra | Đường dẫn tại repo chính |
|---|---|
| Audit và lượt lặp | `runs/20261128T182301Z_V2-W5A_citations` và `runs/20261128T182349Z_V2-W5A_citations`. Xem `manifest.json`, `summary.json`, `pinned_refs.json`, `http.json` và `local.json`. |
| Rà trực tiếp nguồn | `runs/20261128T182018Z_V2-W5A_open_review`. Xem `manifest.json`, `sources.json`, PNG trang nguồn, snapshot HTML của listing và render Markdown. |
| Lượt kiểm chữ ký dừng ở tệp cũ | `runs/20261128T182008Z_V2-W5A_open_review`. `USBLC6-2.pdf` thiếu `%PDF`. Lượt sau ghi tệp này là `UNVERIFIED` và tiếp tục kiểm các nguồn khác. |

## Results · Kết quả

| ID | Kết quả trong phạm vi tài liệu |
|---|---|
| F04 | PASS. Trang ALPK2 xác nhận PVC No.Y-05. PDF tr. 1, dòng Yチューブ, xác nhận ID 4 mm và chiều dài 60 cm. |
| F05 | PASS. Handoff Wave 2 ghi mốc pin AN-000012 Rev. 1.4, tr. 1 Hình 1/5 và Bảng 1–2, tr. 2 Hình 9. Lỗi tải ban đầu vẫn hiện trong lịch sử. |
| F06 | PASS. `references/datasheets/USBLC6-2_ST.pdf` có `%PDF`, SHA256 trùng manifest BOM V1, tr. 1 khớp sáu chân symbol U5. Marking và hướng chân 1 trên mẫu là `PENDING_HARDWARE`. |
| F09 | PASS. Finding 28 chân thuộc snapshot AFE cũ. `40abf84` sửa thành TSSOP-30, đúng với bảng PCM1860DBT và PCM1861DBT tại tr. PDF 136 của bản SLAS831D đã lưu. |
| F11 · kit cân | PASS. Hshop trả 404 trong GET trực tiếp. Listing Đức Huy trả 200 trong GET trực tiếp và cả hai lượt audit, tiêu đề ghi load cell 1 kg, HX711 và khung mica. Tồn kho và giao hàng `PENDING_PROCUREMENT`. |
| Audit toàn cây | `CONDITIONAL`. Hai lượt có 106 file, 1.681 citation, 64 hit rà số cũ, 31 PDF/tệp nguồn đã pin đều `MATCH`. HTTP lần lượt 162/163 OK, 42/41 chưa xác minh và 3 phản hồi 404 mỗi lượt. |

## Scope of evidence · Phạm vi bằng chứng

Đối chiếu tài liệu hãng, revision và mã thương mại, lịch sử Git, HTTP và kiểm tra công cụ. Trạng thái PASS ở trên áp dụng cho citation, pin nguồn và nội dung listing tại thời điểm kiểm.

## Limitations / assumptions · Giới hạn

GET trực tiếp hai URL PDF ST timeout. Dùng bản ST cục bộ có chứng cứ SHA256 từ manifest BOM V1, đối chiếu trang ST chính hãng. HTTP và tồn kho có thể thay đổi. Checklist G0, kiểm linh kiện thật và bench/phantom vẫn `PENDING_HARDWARE`.

## Impact on V1 and shared interface · Tác động

Handoff V1 có căn cứ cho pinout U5 theo D33/D34. D31/D32/D35/D36 vẫn là căn cứ cho dừng dưới 4,0 V, cầu chia 160 kΩ/51 kΩ, RC EN và brownout 2,98 V, chờ ADC 30 ms. Nhánh digital dùng INMP441 và nhánh analog dùng ICS-40730 theo kiến trúc V2.

## Open decisions / next step · Điểm chuyển tiếp

**Đề xuất D-V2-12, số tạm để coordinator cấp.** Chấp nhận đóng năm mục trích dẫn ở phạm vi kiểm tài liệu. Dùng nguồn đã pin theo revision, trang/bảng/hình và SHA256 cho handoff. Coordinator/owner xử lý seed MCP6002 của F11 theo [CSV sourcing](../../docs/design/sourcing/sourcing_v2.csv), ở mức `PENDING_PROCUREMENT`. Codex-C xử lý F10 và coordinator phân công #34 theo [bảng Còn mở](../../docs/design/sourcing/citation_audit.md#còn-mở).

## Tự kiểm

| Nguy cơ sai hoặc yêu cầu | Đối chiếu đã thực hiện |
|---|---|
| Nhầm tên ống với kích thước | Đọc mục Y-Tube trên ALPK2 và xem riêng dòng Yチューブ của PDF tr. 1. Số 5 mm ở mục 耳金具 thuộc ống kim loại của gọng tai. |
| Nhầm flex ICS-40730 với flex khác | Kiểm đúng tên EV_ICS-40730-FX, 13,5 × 5,0 mm ở AN-000012 tr. 1 Hình 5, bốn dây và bypass 0,1 µF ở Hình 1/Bảng 1, cổng đáy ở Bảng 2 và ảnh tr. 2 Hình 9. |
| Nhầm phần mở rộng PDF, revision hoặc biến thể U5 | Kiểm byte đầu, SHA256 và tr. 1 ST. So 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS với symbol schematic. Lượt đầu phát hiện bản HTML có đuôi PDF và được giữ để truy nguyên. |
| Nhầm revision AFE hoặc package ADC | Đọc diff `40abf84` và tr. PDF 136 của bản SLAS831D đã lưu. Hai dòng DBT đều ghi 30 chân. |
| Nhầm HTTP 200 là hàng sẵn | Kiểm trực tiếp 404 và 200, so tiêu đề listing với ba món của combo và giữ `PENDING_PROCUREMENT`. |
| Chạy lại và so kết quả | So SHA256 của `citations.json`, `local.json`, `old_values.json`, `pinned_refs.json` giữa hai run, đều trùng. Ba URL đổi nhóm HTTP; đích 404 giữ nguyên. |
| Trình bày và Master §§15–16 | Xem các trang nguồn đã trích và từng trang render Markdown. Đối chiếu phạm vi diff, run manifest, đường dẫn bằng chứng, trạng thái và giới hạn. |
