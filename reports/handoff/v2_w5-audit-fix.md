# Bàn giao sửa finding trích dẫn V2

## Task ID / Branch / Commit

- Task `V2-W5AF` · branch `v2w/w5-audit-fix`.
- Baseline `474e445` đã xử lý F01–F03. Snapshot sửa sourcing được audit tại `4c8c32ca2bde7cadbc616f963a6daff6c9184f25`. Commit thêm handoff ghi kết quả của hai run trên snapshot đó.

## Goal

Đóng finding thuộc sourcing, ghim bản AN-000012 Rev. 1.4, rà nguồn MCP6002 và chuyển các đề xuất ngoài phạm vi tới owner qua bảng “Còn mở”. [Audit trích dẫn](../../docs/design/sourcing/citation_audit.md#còn-mở)

## Inputs and source revisions

- Master §1–3, §5, §13, §15–16, D15–D36 và quyết định V2 hiện hành, quy cách đầu ra, meta và `Instruction/Evidence_Integrity.md` từ repo chính. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách đầu ra](../../docs/02_output_contract.md)
- TDK InvenSense AN-000012 Rev. 1.4 ngày 17/07/2020, DS-000139 Rev. 1.1 và AN-1165 Rev. 1.0. TI SLAS831D tr. 136 và Microchip DS20001733L tr. 47 dùng để đối chiếu package. [Kiểm kê nguồn](../../docs/design/sourcing/source_audit.md)

## Commands executed / tool versions

Python 3.10.11, PyMuPDF 1.28.2, Git 2.53.0.windows.2. Chạy entry point audit hai lần với cùng snapshot. Các run tải nguồn lưu cùng script, gọi `py -3.10 <run>/verify_sources.py` trong thư mục run mới để tái lập.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 docs/design/sourcing/audit_citations.py --revision 4c8c32c --provenance E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T160043Z_CAD_REUSE_sources/manifest.json
git diff --check
```

## Artifacts and evidence paths

- PDF `references/datasheets/AN-000012_Rev1.4.pdf` và metadata `references/datasheets/AN-000012_Rev1.4.provenance.json` tại repo chính. SHA256 `73e50b5509409381b11e808d680bf4707f77cf24d2a4dc8e71a281fee857978c`. GET ngày 29/11/2026 giờ Bangkok, 28/11/2026 UTC. [Bản hãng qua Mouser](https://www.mouser.cn/datasheet/2/400/AN_000012_v1_4-2307930.pdf)
- `E:/PROJECTS/ong_nghe_dien_tu/runs/` chứa `20261128T181128Z_V2-W5AF_sources` và `20261128T181440Z_V2-W5AF_sources` với manifest, HTTP log, text và 5 ảnh render. Hai lượt audit `20261128T181419Z_V2-W5A_citations` và `20261128T181442Z_V2-W5A_citations` có manifest và kết quả đầy đủ.
- [Tờ trình mua](../../docs/design/sourcing/procurement_decision.md) · [Review provenance](../../docs/design/sourcing/provenance_review.md) · [CSV nguồn mua](../../docs/design/sourcing/sourcing_v2.csv) · [Dự toán](../../docs/design/sourcing/bom_budget.md)

## Results

| Mục | Kết quả |
|---|---|
| F05 | Đóng ở sourcing. Mirror Mouser trả HTTP 200 ở lượt tải toàn bộ, có `%PDF`, đúng revision, 376.934 byte và trùng SHA256 giữa hai lượt. Cả hai lượt audit ghi `MATCH` và GET 206 có `%PDF`. |
| F11 | Hai link 404 của MCP6002 đã ra khỏi CSV. Trang Shopee trả 200 và tiêu đề ghi T-E/SN, SOIC-8 cùng nhiều biến thể. Giữ `PENDING_PROCUREMENT` vì SKU chọn được, giá đúng SKU, tồn và giao hàng chưa xác minh. URL combo cân 1 kg/HX711/gá mica trả 200 và được ghi trong bảng đề xuất cho owner cơ khí. |
| F04, F06–F10 | F04/F06 chuyển owner. F07/F08 đã sửa từ audit trước và hai nguồn hiện hành truy cập được. F09 gắn mốc `40abf84` ở review sourcing. F10 ghi cách đọc brief lịch sử và dẫn đúng tài liệu đã pin cho số liệu kỹ thuật. |
| Audit | `CONDITIONAL`. Cả hai lượt có 206 đích HTTP và 4 phản hồi 404. `UNVERIFIED` lần lượt 39 và 40. Cả hai xác nhận 30 bản nguồn `MATCH`. [Số liệu và vị trí 404](../../docs/design/sourcing/citation_audit.md#kết-quả-chạy-lại-sau-audit-fix) |

## Scope of evidence

Đối chiếu tài liệu công bố, byte tải, checksum, trạng thái HTTP và quy cách niêm yết. Fit flex, lỗ âm, độ kín và lực ép ở G0 giữ `PENDING_HARDWARE`. Nguồn mẫu analog vẫn `PENDING_PROCUREMENT`.

## Limitations / assumptions

Link Shopee hữu ích để tra cứu theo mã chính xác, với xác nhận biến thể và báo giá còn mở. Trang PDF 5 là phụ lục liên kết của Mouser. Hai lượt audit bắt đầu từ cùng snapshot với khác biệt TLS ở một URL điện trở 160 kΩ. Trong bốn phản hồi 404 có một tiền tố TI do scanner đếm, hai URL dùng ở file ngoài phạm vi và một URL AN-1165 legacy còn xuất hiện trong danh sách truy xuất. Bản AN-1165 Rev. 1.0 đang trích có chữ ký PDF.

## Impact on V1 and shared interface

Gói cập nhật hồ sơ nguồn. V1 tiếp tục áp dụng D31/D32/D35/D36 với VBAT 160 kΩ/51 kΩ, chờ 30 ms, dừng thu dưới 4,0 V, reset RC và brownout danh định 2,98 V. Kiểm thử phần cứng và firmware thuộc các gói triển khai liên quan.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp ID.** Dùng AN-000012 Rev. 1.4 đã ghim làm nguồn flex EV_ICS-40730-FX và yêu cầu G0 xác nhận fit riêng nếu chọn phương án D. Áp dụng D-V2-04 cho MCP6002T-E/SN và giữ `PENDING_PROCUREMENT` đến khi bên bán xác nhận đúng SKU, giá, số lượng và giao hàng. Chuyển các đề xuất còn mở cho owner theo file và dòng. [Bảng đề xuất](../../docs/design/sourcing/citation_audit.md#còn-mở)

## Tự kiểm

| Rủi ro hoặc yêu cầu | Kiểm đã thực hiện |
|---|---|
| HTML chặn truy cập có đuôi PDF | Mirror .com trả HTML trong kiểm tải. Bản .cn qua kiểm `%PDF`, kích thước, mở bằng PyMuPDF và cùng SHA256 khi tải lại. Kiểm lại checksum mọi đầu ra theo manifest của hai run nguồn và hai run audit. |
| Nhầm revision, board, kích thước hoặc chức năng dây | Render và xem từng trang 1–5. Trang 1 Hình 1 xác nhận bypass 0,1 µF, Hình 5 xác nhận 13,5 × 5,0 mm cho đúng flex, Bảng 1 xác nhận bốn dây, Bảng 2 ghi port đáy. Trang 2 Hình 9 cho ảnh board, tr. 3 xác nhận Rev. 1.4 và ngày, tr. 4 là ghi chú tuân thủ, tr. 5 là phụ lục Mouser. Text và cả 5 ảnh trùng SHA256 giữa hai lần chạy. |
| Nhầm biến thể hoặc lệch cột CSV | Microchip DS20001733L tr. 47 xác nhận mã T là tape-and-reel, E là dải −40 đến +125 °C và SN là SOIC 8 chân. Bảng ordering hãng có exact MPN. Kiểm 31 hàng, header 15 cột, hai dòng MCP6002 giữ trạng thái pending và giá trống. So các dòng khác với baseline. [Microchip MCP6002](https://www.microchip.com/en-us/product/MCP6002) |
| Dùng nhầm kết luận AFE cũ | TI SLAS831D tr. 136 xác nhận hai mã DBT 30 chân. So với hàng A3 ở `design.md:14` và commit `40abf84`. |
| Đếm nhầm URL hoặc nhầm lỗi mạng thành 404 | So hai lượt audit trên đúng snapshot. Bốn JSON inventory và provenance trùng SHA256, tập 404 trùng nhau, một URL điện trở chuyển sang `UNVERIFIED` do TLS. Đối chiếu URL bị đếm với file và dòng. |
| So Master §5/§15/§16 và phạm vi | Có mã, revision, trang, SHA256, ngày truy cập và trạng thái mua theo bằng chứng. Hai nhánh cảm biến và mốc quyết định hiện hành được dẫn trong hồ sơ. Các file của owner khác được ghi vào bảng đề xuất. |
