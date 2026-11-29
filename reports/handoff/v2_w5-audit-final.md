# Bàn giao audit trích dẫn cuối V2

**Task ID / Branch / Commit** · `w5-audit-final` (tiếp phiên `w5-audit-final-cont`), profile codex-A, nhánh `v2w/w5-audit-final`. Cây tích hợp kiểm tại `d4d21f19239bd8114e146358da748dd889483b8d`; tra SHA commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-audit-final.md`.

## Goal

Kiểm nguồn, revision, SHA256 và HTTP cho trích dẫn V2 trước bàn giao. Rà số liệu đã thay, đối chiếu main/A1, bench, quyết định owner, index 01–15 và D-V2-08…22. Sửa nội dung trong sourcing; ghi điểm còn mở ở file khác kèm vị trí.

## Inputs and source revisions

- Master §1–3, §5, §11, §13, §15–16; D15–D36 và D-V2-08…22; ICD 08, BOM 07, schematic KiCad, firmware preset, cold-read và review trước release. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Review D](../review/v2_prerelease_by_D.md)
- Nguồn chính đối chiếu gồm TI SLES177B/SLAS831D, TDK InvenSense DS-000139 Rev. 1.1/DS-INMP441-00 Rev. 1.1/PCN-000772, Microchip DS20001685F, Espressif WROOM v1.8, JST eXH, AOS AO3401A Rev. 3.1, Bourns MF-NSMF Rev. AF, Littelfuse RXEF, hai tài liệu Nichicon và bản đặc tuyến đúng mã TDK. SHA256 và locator ở manifest và bảng audit. [Nguồn V2](../../docs/design/sourcing/source_audit.md) · [Đối chiếu cuối](../../docs/design/sourcing/citation_audit.md#lần-chạy-cuối)

## Commands executed / tool versions

```powershell
git merge v2/dual-path
$env:PYTHONIOENCODING = 'utf-8'
$root = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 docs/design/sourcing/audit_citations.py --revision d4d21f1 --timeout 6 --workers 20 `
    --provenance "$root/20261128T160043Z_CAD_REUSE_sources/manifest.json" `
    --provenance "$root/20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json" `
    --provenance "$root/20261128T200020Z_V2-W2-CAP-MPN_selection/manifest.json"
$visual = "$root/20261128T222134Z_V2-W5A_final_visual"
$renderRun = Join-Path $root ("{0}_V2-W5A_final_visual" -f [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))
New-Item -ItemType Directory -Path $renderRun -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$visual/render.py" -Destination $renderRun
py -3.10 "$renderRun/render.py" (git rev-parse d4d21f1) $renderRun
py -3.10 hardware/breadboard/check_fixture_netlist.py
git diff --check
```

Lệnh audit chạy hai lần, đều exit 0. Python 3.10.11, PyMuPDF 1.28.2, Git 2.53.0.windows.2, KiCad 10.0.8 cho kiểm fixture. Lệnh render trên tái lập lần kiểm PDF đã lưu trong `$visual`.

## Artifacts and evidence paths

| Đầu ra | Vị trí |
|---|---|
| Audit, bảng kết quả và finding AF01–AF06 | [Lần chạy cuối](../../docs/design/sourcing/citation_audit.md#lần-chạy-cuối) |
| Review bench/cơ khí đã cập nhật | [Review sourcing](../../docs/design/sourcing/review_bench_mech.md) |
| Inventory/HTTP/SHA256, run mới A và B | [Manifest A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222041Z_V2-W5A_citations/manifest.json>) · [Manifest B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222101Z_V2-W5A_citations/manifest.json>) |
| 13 trang schematic render và các trang nguồn trích | [Manifest render](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222134Z_V2-W5A_final_visual/manifest.json>) |
| Ra lại netlist main/A1, so ICD và wiring | [Manifest fixture](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222528Z_V2_W5_FIXTURE_netlist/manifest.json>) |

## Results

**CONDITIONAL.** Hai lượt quét cùng 210 file, 3.384 bản ghi citation và 273 hit superseded thô. 41/41 nguồn local có pin SHA256 và 481/481 manifest run đối chiếu khớp. 247 URL gồm 196 OK, 48 chưa xác minh, 3 HTTP 404 đã phân loại theo ngữ cảnh. Kiểm netlist fixture đạt 8/8 circuit. Giữ mục 10 của release checklist **BLOCKED** đến khi đồng bộ chỉ dẫn thu FT-2R và ghi xác nhận tiếp nhận đúng SHA. [Checklist](../../hardware/handoff/15_release_checklist.md)

## Scope of evidence

Kiểm tài liệu, HTTP, hash, PDF và netlist ở mức `TOOL_CHECK`. Tình trạng F1/tụ và settling chỉ dùng mức bằng chứng đã ghi trong hồ sơ `MODEL_SIM`, `DESIGN_ASSUMPTION` hoặc `FIRMWARE_BUILD`. Mic/carrier analog, R nóng F1, fit, trace, raw và phantom còn `PENDING_PROCUREMENT` hoặc `PENDING_HARDWARE`.

## Limitations / assumptions

GET theo Range xác nhận HTTP và chữ ký phản hồi, có thể khác theo phiên. Bản pin là mốc đối chiếu revision. `MISSING` gồm shorthand/đầu ra mẫu; `UNPINNED` ghi file hiện diện thiếu hash tham chiếu trong metadata đã đọc. Inventory dùng text/URI của PDF; kiểm ảnh 13 trang schematic bằng mắt. Các kết quả thuộc snapshot đã ghi và có thể cần lặp lại khi chốt SHA release.

## Impact on V1 and shared interface

D31/32/35/36 vẫn là baseline V1. Giao diện chung 1:1 MAIN.J7/A1.J1, GPIO4/5/6/8, 5 V chỉ hốc 8; digital bỏ cos 7–8 khi dùng J7, J2 giữ vai trò fixture V1. D-V2-17 áp dụng riêng preset bench cấp TP2; preset mặc định giữ bảo vệ VBAT. Phạm vi commit gồm hồ sơ sourcing và handoff của gói.

## Open decisions / next step

Đề xuất **D-V2-23** (ID đề nghị) · Khi chốt SHA release, coordinator đọc audit nguồn và checksum trên SHA đó, dẫn nguồn pin cho URL kỹ thuật chưa xác minh, đóng AF01/AF03 trong hướng dẫn FT-2R và ghi người/ngày/phạm vi kỹ sư tiếp nhận. Giữ các gate vật lý pending theo bằng chứng. [Finding và vị trí](../../docs/design/sourcing/citation_audit.md#finding-còn-mở)

## Tự kiểm

| Cách kết quả có thể sai | Kiểm đã làm |
|---|---|
| Audit đọc sai revision hoặc lần hai cho số khác | So SHA revision/script và đủ bảy JSON giữa A/B, kiểm hash đầu ra theo từng manifest. Cả hai dùng đúng `d4d21f1` và cùng phiên bản script. |
| HTTP thành công nhưng tải HTML, hoặc dùng nhầm PDF lỗi | Đọc `pdf_signature` và mã HTTP. PCN-000772 bản local có hash khớp dù phản hồi thiếu chữ ký. `USBLC6-2.pdf` lỗi thuộc lịch sử; bản ST DS4260 Rev. 7 đối chiếu từ `USBLC6-2_ST.pdf`. |
| Ghép nhầm J7/J1, F1, strap hoặc R nối tiếp | Xem main tr. 1–9 và A1 tr. 1–4. Đối chiếu eXH tr. 3–5, SLES177B tr. 3–4/16–21, Bourns bảng MF-NSMF020X, bom/netlist và chạy fixture 8/8. |
| Kết luận nhầm trị số cũ còn dùng hoặc đồng nhất preset chuẩn với FT-2R | Tách dấu vết D23/D24, thử hồi quy, dòng derating và tên giao diện khỏi giá trị hiện hành. So Kconfig và mô tả I2S3/I2S4; ghi AF01 và AF02 khi thấy văn bản lệch. |
| Thiếu mục §13 hoặc vô tình nâng mức bằng chứng §16 | So index 01–15 và checklist trích dẫn theo từng dòng với trang/bảng datasheet; ghi rõ G0, rail, raw và phantom còn pending. [Checklist đối chiếu](../../docs/design/sourcing/citation_audit.md#đối-chiếu-trích-dẫn-mới) |
