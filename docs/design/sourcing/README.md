# Nguồn tài liệu và linh kiện V2

| Cần tra cứu | Tài liệu |
|---|---|
| Datasheet hai mic, revision, trang, hash và sai khác | [Thông số](sensor_specs.md) · [Kiểm kê nguồn](source_audit.md) · [Review provenance](provenance_review.md) |
| Literature, mô hình và giới hạn áp dụng | [Literature V2](literature_v2.md) |
| Listing đã khảo sát, dự toán và quyết định mua còn mở | [CSV sourcing](sourcing_v2.csv) · [Ngân sách](bom_budget.md) · [Phương án procurement](procurement_decision.md) |
| Chuẩn bị và xác nhận mẫu thật | [Danh sách G0](g0_shopping_list.md) · [CSV G0](g0_shopping_list.csv) · [Kiểm tra khi nhận](incoming_inspection.md) |

PCN-000772 tr. 1–2 liệt kê cả ICS-40730 và EV_ICS-40730-FX. Hồ sơ Gate A đạt `HANDOFF_READY` cho tra cứu tài liệu. Mẫu analog còn `PENDING_PROCUREMENT`; thứ tự khảo sát là Hshop → Linh Kiện Đây Rồi → Shopee Việt Nam. [Gate A](../../../reports/handoff/v2_w1-sourcing.md)

Kiểm và render các bản PDF local từ gốc worktree bằng Python 3.10, PyMuPDF và Requests. Xem manifest trong run mới để biết nguồn thiếu và đối chiếu SHA256 với kiểm kê nguồn.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 docs/design/sourcing/audit_sources.py --render
```
