# Bàn giao mẫu xác nhận tiếp nhận V2

## Task ID / Branch / Commit

`w5-acceptance` · Codex-A · `v2w/w5-acceptance` · baseline `0c9a3230425122ca390705ba1881bfd28baacb24`. Tra commit giao mẫu bằng `git log -1 --format=%H -- reports/handoff/v2_w5-acceptance.md`.

## Goal

Cung cấp phiếu để kỹ sư ghi phạm vi review, phản hồi từng điểm kỹ thuật và xác nhận tiếp nhận hồ sơ V2 trên SHA tích hợp cuối. [Master §13/15/16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- Baseline worktree nêu trên, D15–D36 và D-V2-01…22, thứ tự đọc trong Handoff V2, danh sách owner mục 14, điều kiện mục 15. Đọc thêm Handoff V1, quy cách xuất bằng chứng và meta ở repo chính. [Quyết định](../../decisions/DECISIONS.md) · [Handoff V2](../../hardware/HANDOFF.md) · [Mục 14](../../hardware/handoff/14_OPEN_ISSUES.md) · [Checklist 15](../../hardware/handoff/15_release_checklist.md)
- Review D tại `467696a3eb59c21bfb4053209f0894ac0d3878cd` và audit trên `d4d21f19239bd8114e146358da748dd889483b8d`. Datasheet bản local trong `references/datasheets/` ở repo chính, vị trí đối chiếu ghi dưới mục Tự kiểm. [Review D](../review/v2_prerelease_by_D.md) · [Audit](v2_w5-audit-final.md)

## Commands executed / tool versions

Windows PowerShell và Python 3.10.11. Entry point trong run review dùng markdown-it-py 4.0.0, Playwright 1.65.2 với Edge và PyMuPDF 1.28.2. Từ gốc worktree, đặt `PYTHONIOENCODING=utf-8` và chạy cùng script cho hai thư mục run.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$review = "$runs/20261128T230212Z_V2-W5A_acceptance_review"
$replay = "$runs/20261128T230212Z_V2-W5A_acceptance_replay"
py -3.10 "$review/verify_acceptance.py" $review
py -3.10 "$review/verify_acceptance.py" $replay
git diff --cached --check
```

## Artifacts and evidence paths

- [Phiếu tiếp nhận](../../hardware/handoff/16_engineer_acceptance.md).
- Run review và replay trong repo chính. Mỗi `manifest.json` ghi SHA baseline, hash đầu vào, phiên bản và đầu ra. `checks.json` ghi đối chiếu cấu trúc, liên kết và hash ảnh từng trang. PDF/PNG là bản render kiểm trình bày. [Manifest review](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230212Z_V2-W5A_acceptance_review/manifest.json>) · [Manifest replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230212Z_V2-W5A_acceptance_replay/manifest.json>)

## Results

**PASS trong phạm vi kiểm tài liệu.** Phiếu có đủ bốn nhóm tài liệu theo thứ tự bàn giao, 11 dòng review và tám câu hỏi do kỹ sư phụ trách hoặc đồng phụ trách. Hai run khớp kết quả kiểm và ảnh render từng trang. Lượt đầu sót F1 do đọc riêng cột owner. Bộ kiểm đã bổ sung trường hợp F1 ghi người phụ trách ở cột việc tiếp theo. Gate tiếp nhận còn `BLOCKED` đến khi có xác nhận của kỹ sư trên SHA tích hợp cuối.

## Scope of evidence

Kiểm nội dung, cấu trúc, liên kết và bản render ở mức kiểm tài liệu (`TOOL_CHECK` theo quy tắc bằng chứng repo). Trạng thái các phép đo bench, phantom và G0 theo checklist 15 và hồ sơ phép đo tương ứng.

## Limitations / assumptions

Tên, vai trò, ngày xác nhận, SHA và kết luận trong phiếu để trống cho người nhận. Phần câu hỏi lấy mọi mục có kỹ sư được ghi đích danh là người phụ trách hoặc đồng phụ trách, gồm mục theo dõi F1 và Q10 kế thừa V1. Việc xác nhận, xử lý hồ sơ tích hợp và thử thực trên mẫu nằm ngoài kết quả kiểm tài liệu này.

## Impact on V1 and shared interface

Hai file Markdown ghi lại điều kiện bàn giao. D31/D32/D35/D36, ICD, schematic, firmware và checklist 15 giữ theo revision tích hợp của coordinator.

## Open decisions / next step

**Đề xuất D-V2-25**, tiếp nối đề xuất cùng ID trong bản cập nhật cho owner. Dùng phiếu 16 làm bản ghi xác nhận gắn với SHA cuối được review. Coordinator ghi tham chiếu từ checklist 15 khi đã đủ điều kiện phát hành. Phạm vi analog có thể được tiếp nhận với trạng thái `CONDITIONAL` theo §16. [Đề xuất trước](v2_w5-owner-update.md) · [Phiếu 16](../../hardware/handoff/16_engineer_acceptance.md)

## Tự kiểm

| Có thể sai khi | Kiểm đã làm |
|---|---|
| Thiếu tài liệu, đảo thứ tự hoặc trỏ sai file | So danh sách liên kết theo đúng bốn mục ở `HANDOFF_V2.md`. Kiểm đường dẫn trong hai file mới và đích fragment firmware FT-2R. Render và xem từng trang của hai tài liệu. |
| Bỏ sót câu hỏi có kỹ sư đồng phụ trách | So từng dòng với cột owner của mục 14, gồm V2-03/04/08, CR11/12/15, D-V2-16 và Q10. |
| Ghép nhầm cổng, linh kiện hoặc định mức nguồn | Đối chiếu dòng 5V_ANA và J7↔J1 với D-V2-12/15/16, ICD, Bourns MF-NSMF Rev. AF tr. 1–3 (bảng MF-NSMF020X), AOS AO3401A tr. 1 và TI SLES177B tr. 4 §6.3. Dòng MAIN.J1/J6 đối chiếu D-V2-18 và JST eXH tr. 4–5. |
| Sai strap, clock hoặc đường hồi | So từng dòng với D-V2-09/12/20, ICD và ràng buộc PCB. TI SLES177B tr. 3 (chân), tr. 14–16 (clock, Bảng 2–3) và tr. 21–22 §10.1 (hồi dòng). |
| Đọc footprint hoặc tụ tham chiếu thành thiết kế đã duyệt | So riêng keep-out, footprint và tụ với WROOM v1.8 tr. 45–46, TDK DS-000139 Rev. 1.1 tr. 11–13, TDK C2012X7R1E225K125AB tr. 1–2, Nichicon UWT tr. 1–2 và Recommended Land Size tr. 1. |
| Dùng nhầm trị số cũ hoặc hiểu sai giá trị xác nhận | So riêng VBAT và reset với D31/D32/D35/D36, hướng dẫn Espressif mục ADC và CHIP_PU, ESP-IDF `Kconfig.power` và cấu hình V2. Kiểm trường xác nhận để trống, quy tắc SHA và giới hạn của phiếu theo master §16. |

[Ràng buộc PCB](../../hardware/handoff/10_pcb_constraints.md) · [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Đối chiếu trích dẫn hãng](../../docs/design/sourcing/citation_audit.md)
