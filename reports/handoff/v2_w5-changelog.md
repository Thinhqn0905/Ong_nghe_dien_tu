# Bàn giao w5-changelog · Trang vào V2

## Task ID / Branch / Commit

`w5-changelog` · Codex-E · `v2w/w5-changelog`. Baseline tích hợp `6fe5d89`, V1 `42378ba`. Lấy SHA bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-changelog.md`.

## Goal · Mục tiêu

Tóm tắt thay đổi V1 → V2 theo quyết định và merge. Tạo trang vào một trang cho kỹ sư phần cứng, có thứ tự đọc, gate và các việc cần chốt.

## Inputs and source revisions · Đầu vào

- Master §1–3, §13, §15–16, brief w5-changelog, quy cách đầu ra và D15–D36, D-V2-01–12/15/16 tại `6fe5d89`. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quy cách đầu ra](../../docs/02_output_contract.md) · [Quyết định](../../decisions/DECISIONS.md)
- Checklist §16 của merge `6beab20`, review F02/F03/F04 của `e643e6e`, FT-2R của `9438fde`, đổi reference J7 từ `1020ff4`, quyết định F1 tại `f209fee` sau merge `527cd42`. [Checklist](../../hardware/handoff/15_release_checklist.md) · [Review D](v2_w4-review-fix-d.md) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md)
- PDF hãng đã lưu tại repo chính. Xem tr./bảng trong phần Tự kiểm và mục dẫn nguồn của các gói đã tích hợp. [Bảng pin và rail](../../hardware/handoff/08_pin_map_icd.md) · [Nguồn F1](../../docs/design/power/f1_selection.md) · [Audit sourcing](../../docs/design/sourcing/source_audit.md)

## Commands executed / tool versions · Lệnh và công cụ

Git 2.53.0.windows.2, Python 3.10, Markdown 3.8.2, Playwright 1.65.2 với Edge và PyMuPDF 1.28.2. Phiên bản đầy đủ và SHA256 ở manifest.

```powershell
$env:PYTHONIOENCODING='utf-8'
git log --merges --oneline v2/dual-path
git log --oneline v2/dual-path..v2w/w4-fw-bench-bypass
py -3.10 <run>/check_w5_changelog.py <run>
git diff --cached --check
```

## Artifacts and evidence paths · Bằng chứng

- [Changelog V1 → V2](../../CHANGELOG.md) · [Trang vào cho kỹ sư](../../hardware/HANDOFF.md)
- Run `20261128T193713Z_W5_CHANGELOG_initial` và `20261128T193713Z_W5_CHANGELOG_replay` ở `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Mỗi run lưu script, `checks.json`, `manifest.json` và PDF/PNG của ba tệp Markdown. Run `20261128T193419Z_W5_CHANGELOG_initial` giữ lỗi kiểm từ khóa PCN. Tr. 1 có mã mic, tr. 2 ghi điều khoản mua/giao cuối.

## Results · Kết quả

`PASS` phạm vi tài liệu. Trang vào kế thừa `HANDOFF_DRAFT` và các trạng thái của 11 tiêu chí tại mốc tham chiếu. D-V2-16 chốt F1 mới. Schematic/PDF/BOM của mốc tham chiếu vẫn ghi 100 mA. Review F02/F03/F04 đã merge cho revision trước. Checklist còn yêu cầu ghi tiếp nhận theo SHA bàn giao.

## Scope of evidence · Phạm vi bằng chứng

Kiểm liên kết, provenance merge/quyết định, đối chiếu nguồn và trình bày. Các mức `MODEL_SIM`, `FIRMWARE_BUILD` và `SYNTHETIC_TEST` trong changelog đến từ các gói được dẫn. Trạng thái bench/phantom là `PENDING_HARDWARE`.

## Limitations / assumptions · Giới hạn

Hai chỉ mục mô tả mốc tích hợp `6fe5d89` để kỹ sư truy được từng thay đổi. `hardware` cục bộ tại `cbcb494` vẫn ở V1. Các đích liên kết V2 cần đi cùng bộ tài liệu khi coordinator cập nhật nhánh đó. Tại thời điểm kiểm, nhánh bench bypass mới có lịch sử đã nằm trong `v2/dual-path`. Capture qua preset khi FT-2R cấp thẳng TP2 còn `BLOCKED`.

## Impact on V1 and shared interface · Ảnh hưởng

Ba tệp mới mô tả regression và giao diện đã tích hợp. Digital kế thừa GPIO4/5/6, VBAT 160 kΩ/51 kΩ và 30 ms, dừng dưới 4,0 V, RC EN và brownout danh định 2,98 V. V2 thêm J7/J_CART với MCLK GPIO8 và 5V_ANA ở hốc 8. [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [ICD 08](../../hardware/handoff/08_pin_map_icd.md)

## Open decisions / next step · Quyết định mở

**Đề xuất D-V2-18, ID tạm.** Dùng `hardware/HANDOFF.md` làm trang vào khi cập nhật nhánh `hardware`. Kèm toàn bộ đích liên kết V2 và ghi SHA review đúng bản bàn giao trong checklist. Codex-D đang đồng bộ D-V2-16 trong hồ sơ handoff. Coordinator xác nhận CAD/PDF/BOM đã đồng bộ và đối chiếu trạng thái bench bypass trước khi cập nhật mốc. D-V2-18 chờ coordinator cấp ID.

## Tự kiểm

| Kết quả có thể sai do | Đối chiếu |
|---|---|
| Gán nhầm SHA thường cho merge hoặc nhầm số quyết định đề xuất với số đã ghi | So từng dòng changelog với `git log --merges --oneline v2/dual-path` và sổ quyết định. Đọc commit `f209fee`, `e31995a`, `40abf84` riêng. |
| Đọc nhầm J7, GPIO8/pad 12, strap hoặc cấp 5 V vào hốc clock | Đối chiếu main/A1, ICD 08 và FT-2R. WROOM v1.8 tr. 11 Bảng 3-1, JST eXH tr. 1 và 5, PCM1808 SLES177B tr. 3–4, tr. 14 Bảng 1, tr. 16 Bảng 2–3 và tr. 17. Đối chiếu INMP441 Rev. 1.1 tr. 10–11 cho I²S và trình tự clock. |
| Ghi nhầm A1, lifecycle hoặc mã F1 đã cập nhật vào CAD | ICS-40730 DS-000139 Rev. 1.1 tr. 3, 8, 12, PCN-000772 tr. 1–2, MCP6022 DS20001685F tr. 1, Bourns MF-NSMF tr. 1–3. So gain và rail theo D-V2-08, so hold/R1max hãng với tiêu chí R trong D-V2-16. Kiểm sheet 08, PDF main và dòng MAIN_F1 tại mốc tích hợp. |
| Nâng nhầm gate do thấy build, mô phỏng hoặc review trước | So từng dòng §16 với checklist. Đối chiếu phạm vi review của D, nhu cầu tiếp nhận theo SHA, phép đo G0–G4/T01–T07 và blocker TP2 theo FT-2R. |
| Link trỏ nhầm branch/meta hoặc trang vào tràn trang | Script kiểm đích tương đối, tránh các tệp meta và đối chiếu nguồn tích hợp. Render ba Markdown và xem từng trang. Chạy lại cùng entry point trong run mới, so kết quả kiểm và SHA256 ảnh render. |
