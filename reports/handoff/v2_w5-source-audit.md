# Bàn giao audit trích dẫn V2

## Task ID / Branch / Commit
+- Task `V2-W5A` · branch `v2w/w5-source-audit`.
- Commit đầu vào đã audit `fdecd1317e01452eb8f92458110736be4aece64c`. Commit bàn giao là commit thêm file này.

## Goal

Kiểm kê trích dẫn, xác minh provenance và đối chiếu thông số ưu tiên trong tài liệu V2 đã merge. Rà giá trị bị thay theo D31–D36 và D-V2-09 trước bàn giao.

## Inputs and source revisions

- [Master §1–3, §14–16](../../docs/design/MASTER_PROMPT_V2.md), [D15–D36, D-V2-01–09](../../decisions/DECISIONS.md), [quy cách đầu ra](../../docs/02_output_contract.md) và `Instruction/Evidence_Integrity.md` tại repo chính.
- Các file Git trong phạm vi tại commit đầu vào. Bảng đối chiếu ghi tên PDF, revision và trang cùng 42 mục kiểm. SHA256 của PDF thực dùng, cấu hình ESP-IDF và nguồn đã pin nằm trong manifest. [Báo cáo](../../docs/design/sourcing/citation_audit.md)

## Commands executed / tool versions

Python 3.10.11, PyMuPDF 1.28.2, Git 2.53.0.windows.2. Chạy hai lần cùng lệnh dưới đây và so SHA256 đầu ra thực với manifest từng run.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 docs/design/sourcing/audit_citations.py --revision fdecd13 --provenance E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T160043Z_CAD_REUSE_sources/manifest.json
git diff --check
```

Run spot-check lưu `verify.py`, lệnh tái chạy trong manifest, trích text theo trang, PNG tr. 1 FT-801, log kiểm dạng URL/hash và xác minh hai URL đã sửa.

## Artifacts and evidence paths

- [Script](../../docs/design/sourcing/audit_citations.py) và [báo cáo](../../docs/design/sourcing/citation_audit.md).
- `E:/PROJECTS/ong_nghe_dien_tu/runs/` chứa `20261128T180017Z_V2-W5A_citations` (A), `20261128T180231Z_V2-W5A_citations` (B) và `20261128T180505Z_V2-W5A_spotcheck` (trang nguồn và kiểm fixture). Mỗi run có `manifest.json`.
- Hai sửa trích dẫn gồm bảng ordering DevKitC-1 v1.0 tại `docs/design/sourcing/g0_shopping_list.md:19` và PDF AN-1165 Rev. 1.0 tại `docs/design/sourcing/sensor_specs.md:82`. Cả hai URL đích trả HTTP 206 trong spot-check. [DevKitC-1 v1.0](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html#ordering-information)

## Results

**CONDITIONAL.** Audit trên 83 file, 201 đích HTTP và 42 mục spot-check. 29 file nguồn có SHA256 trùng manifest. Kiểm được 153 đích HTTP, 40 `UNVERIFIED`, 8 trả 404. Finding mức cao gồm VBAT ở Master §10.2, GPIO7 MCLK trong tài liệu chuyển giao cũ và diễn giải Ø5 mm của FT-801. Báo cáo ghi dòng và đề xuất cho từng owner.

## Scope of evidence

Kiểm tài liệu công bố và dữ liệu nguồn, kèm kiểm công cụ và fixture HTTP cục bộ. Mức brownout danh định 2,98 V được truy về Kconfig ESP-IDF, cấu hình firmware và D35. Sourcing còn `PENDING_PROCUREMENT` và các điểm fit, clock, brownout silicon, bench/phantom còn `PENDING_HARDWARE`.

## Limitations / assumptions

GET chỉ phản ánh thời điểm chạy và phản hồi của đường mạng. `MISSING` cần đọc ngữ cảnh khi tài liệu dùng tên rút gọn, mẫu đầu ra hoặc đường dẫn worktree cũ. Phạm vi PDF tự động là lớp text và liên kết nhúng. Ảnh raster được ghi trong manifest và spot-check FT-801 dùng đọc ảnh. Các chỉ mục trang/bảng/hình được ghi cùng dòng, đối chiếu nội dung thủ công theo bảng 42 mục. AN-000012 truy cập được qua mirror bằng web, còn thiếu bản đã pin cục bộ.

## Impact on V1 and shared interface

Các thay đổi chỉ gồm script, báo cáo và hai URL. Áp dụng D31/D32/D35/D36 khi dùng baseline V1. GPIO8/pad 12 là MCLK analog có điều kiện theo D-V2-09, GPIO4/5/6 giữ giao tiếp chung và GPIO7 dành cho LED tùy chọn V1. Kết quả FT-801 yêu cầu G0 xác nhận kích thước ghép barb.

## Open decisions / next step

**D-V2-xx đề xuất, coordinator cấp ID.** Trước khi chốt gói tài liệu, đồng bộ các đoạn đang dùng với D31–D36 và D-V2-09. Gắn mốc thay thế cho hướng dẫn lịch sử có thể bị dùng khi lắp. Ghi barb Ø5 mm là `DESIGN_ASSUMPTION` đến khi có số đo G0. Với mỗi thông số đi vào pin map, BOM hoặc phép tính, lưu revision, vị trí trang/bảng/hình, tên file và SHA256 của bản thực dùng.

## Tự kiểm

| Yêu cầu / rủi ro | Kiểm đã thực hiện |
|---|---|
| Phạm vi đã merge và quyết định đúng revision | Dùng commit cố định, đối chiếu 83 file và chỉ lấy các dòng D-V2-* cho inventory. Đọc D15–D36 để lọc hit lịch sử. Tách GPIO7 LED, PCM186x TSSOP-30 và điện trở 47 kΩ của AFE khỏi finding hiện hành. |
| Sai PDF cùng hãng hoặc cùng con số | So SHA256, đọc mã/revision, điều kiện và trang theo từng dòng bảng. Render và xem tr. 8 AP2112-3.3 để xác nhận bảng đúng variant, ICS tr. 6–7 cho chân/đáp tuyến, INMP441 tr. 11 cho timing và FT-801 tr. 1 cho vị trí 5/4 mm. Xem PNG và PDF một trang của đồ thị ICS đã merge để đối chiếu trục và chuẩn hóa. |
| Nhầm cột CSV hoặc né ký hiệu citation | Fixture kiểm URL ngay trước dấu phẩy CSV, URL Markdown có fragment, đường dẫn tương đối và trang/bảng/hình. |
| Nhầm 403/HTML hoặc file local sai hash | Fixture kiểm 403 → `UNVERIFIED`, 404 → `HTTP_NOT_FOUND`, PDF 206 → `HTTP_OK`, HTML 200 ở URL PDF → `UNVERIFIED`, cùng ba trường hợp SHA mismatch, file thiếu và file thiếu hash gốc. Đọc PDF USBLC6-2 cục bộ phát hiện trang chặn có vỏ PDF. |
| Tái chạy cùng entry point | `citations.json`, `local.json`, `old_values.json`, `pinned_refs.json` và `summary.json` trùng SHA256 giữa A/B. `http.json` khác ở một URL CloudFront timeout/403, cùng trạng thái. Kiểm SHA256 với manifest cho 50 đầu ra của ba run. |
| So checklist Master §16 với phạm vi W5A | Nguồn ICS/PCN EOL, hai cảm biến, tài liệu AFE/MCU và chuẩn cơ khí đã truy xuất. Bảng kết quả ghi mở các điểm thiếu provenance, chờ G0/bench và giữ lại hồ sơ FAIL lịch sử. |
