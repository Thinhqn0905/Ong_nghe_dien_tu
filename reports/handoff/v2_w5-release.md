# Bàn giao w5-release · Đối chiếu phát hành V2

## Task ID / Branch / Commit

`w5-release` · Codex-E · `v2w/w5-release`. Đầu nhánh gói khi bắt đầu là `5f189b0d3efb71eaa2ffac3dc50d9eac9105b4d5`. Baseline tích hợp đã kiểm là `1cdbc6f7ff2f6542432d976a62db5cb9c6c91e6d`. Lấy SHA bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-release.md`.

## Goal · Mục tiêu

Đối chiếu đủ 11 dòng DoD, lập chỉ mục tiếp nhận cho kỹ sư, gắn owner và việc tiếp theo cho bảy điểm mở bắt buộc, kiểm mốc sửa cho review D và audit trích dẫn.

## Inputs and source revisions · Đầu vào

- Master §1–3, §13, §15–16, D15–D36 và D-V2-01–12/15, output contract, meta và `Instruction/Evidence_Integrity.md` ở repo chính, baseline V1 `42378ba`, review độc lập `982b253` và review bench `61b0db6`. D-V2-12/15 đọc tại `git show 1cdbc6f:decisions/DECISIONS.md`. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách đầu ra](../../docs/02_output_contract.md) · [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Codex-C làm F02/F04 tại `E:/PROJECTS/ong_nghe_wt/w2-main-v2/`, giao `6f008fa` trong lúc kiểm. `git show 6f008fa:reports/handoff/v2_w2-main-v2.md` trả báo cáo và runs chính thức. Codex-D review lại tại `v2w/w4-review-fix-d`. Kết quả review tại `982b253` bám revision cũ.
- Bản PDF địa phương đã ghim: PCN-000772 tr. 1–2, AN-000012 Rev. 1.4 tr. 1–2, PCM1808 SLES177B tr. 3–4, 16 và 20, WROOM v1.8 tr. 11–12, JST eXH tr. 3–5, DS-000139 Rev. 1.1 và DS-INMP441-00 Rev. 1.1. [Kiểm kê nguồn](../../docs/design/sourcing/source_audit.md) · [Bảng pin hãng](../../docs/design/sourcing/sensor_specs.md)

## Commands executed / tool versions · Lệnh và công cụ

Python 3.10.11, Git 2.53.0.windows.2. Lượt audit bổ sung dùng Python Markdown, Playwright, Edge và PyMuPDF, phiên bản trong manifest. Các script trong run được gọi từ gốc worktree.

```powershell
$env:PYTHONIOENCODING='utf-8'
git rev-parse HEAD v2/dual-path v2w/w2-main-v2 v2w/w4-review-fix-d
git diff --check
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes_replay
py -3.10 <run>/check_release.py <run>
```

## Artifacts and evidence paths · Bằng chứng

- [Checklist 11 tiêu chí](../../hardware/handoff/15_release_checklist.md) · [Thứ tự đọc](../../hardware/handoff/README.md) · [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) · [BOM](../../hardware/handoff/07_bom.csv) · [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Mạch tham chiếu](../../hardware/handoff/reference_circuits.md)
- Run ở `E:/PROJECTS/ong_nghe_dien_tu/runs/`. `20261128T185500Z_W5_RELEASE_f` và `20261128T185500Z_W5_RELEASE_g` lưu kiểm commit/link/run, đối chiếu nguồn, PDF/PNG xem trước, log và manifest. Lượt `20261128T184821Z_W5_RELEASE_a` giữ lỗi phạm vi dòng, mẫu đọc tên net/ERC và grep. Các lượt grep ban đầu đếm cả đích link thuộc mục HISTORY. Bằng chứng CAD tích hợp ở `20261128T183750Z_HW_SCH_v2_main` và `20261128T183751Z_V2-W2C_schematic`.
- Hai lượt checker repo `20261128T184959Z_W5_HANDOFF_doc_fixes` và `20261128T185002Z_W5_HANDOFF_doc_fixes_replay` kiểm 363 link của gói và cho `checks.json` trùng SHA256. Checker này chạy trên worktree gói, với CAD cũ tại HEAD. Hai lượt kiểm bổ sung đọc CAD từ baseline tích hợp.

## Results · Kết quả

`HANDOFF_DRAFT`. 6 `DONE` ở phạm vi hồ sơ, 3 `CONDITIONAL`, 1 `PENDING_HARDWARE` và 1 `BLOCKED`. F02/F04 đã giao source CAD, BOM/ICD/mạch tham chiếu của gói này theo `6f008fa`. Báo cáo review lại đúng revision, hướng dẫn wiring/reference netlist đã cập nhật và fixture hai rail với phương án cách ly 3,30 V trực tiếp còn thiếu. Bảng 14 ghi đủ bảy nhóm tối thiểu §13, bảy finding review D, 11 finding audit và mốc commit đã xử lý. [Điều kiện tiếp nhận](../../hardware/handoff/15_release_checklist.md) · [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md)

## Scope of evidence · Phạm vi bằng chứng

Kiểm tài liệu, provenance, tính nhất quán theo revision và artifact. Checklist dẫn các run `MODEL_SIM`, `FIRMWARE_BUILD` và `SYNTHETIC_TEST` của worker tương ứng. G0–G4 và T01–T07 giữ `PENDING_HARDWARE`; A-B03 còn chờ mẫu và carrier.

## Limitations / assumptions · Giới hạn

Worker bắt đầu trên `5f189b0`. Các liên kết CAD trong chỉ mục phải đọc ở baseline tích hợp `1cdbc6f` hoặc revision bàn giao sau khi coordinator tích hợp gói này. Dùng bản PDF hãng đã ghim, xác nhận nguồn cung và giao hàng thuộc owner. Fixture cấp thẳng 3,30 V còn phụ thuộc phương án cách ly LDO. Review độc lập sau sửa cần ghi SHA và phạm vi chấp nhận.

## Impact on V1 and shared interface · Ảnh hưởng

D31/D32/D35/D36 giữ VBAT 160 kΩ/51 kΩ, chờ 30 ms, dừng thu dưới 4,0 V, RC EN 10 kΩ/1 µF và brownout danh định 2,98 V. Hồ sơ supervisor rời giữ HISTORY. Codex-C đã kiểm case `rc_reset`, 25 net và 42 linh kiện V1. J_CART.3/.4/.6/.7 dùng GPIO4/5/6/8, chân 8 dành 5V_ANA, J2 chỉ dùng khi J_CART rời.

## Open decisions / next step · Quyết định mở

**Đề xuất D-V2-xx, coordinator cấp ID.** Lấy commit tích hợp main/A1 làm đầu vào review lại và giữ `HANDOFF_DRAFT` đến khi đóng điều kiện tiếp nhận. Nếu provenance analog mua hàng vẫn mở sau review, xét `HANDOFF_READY` cho bộ tài liệu digital và analog `CONDITIONAL` theo §16. Giữ chặn nguồn pin standalone và từng gate vật lý theo bằng chứng.

## Tự kiểm

| Kết quả có thể sai do | Kiểm đã thực hiện |
|---|---|
| Đếm thiếu DoD, nhóm điểm mở hoặc lẫn hai hệ finding | So thứ tự 11 dòng theo master §16, bảy mục tối thiểu theo §13, hai bảng finding theo nguồn gốc và từng mốc commit có trong lịch sử baseline. |
| Link đúng tên nhưng sai revision hoặc run thiếu | Kiểm file và dòng, commit chứa source, manifest và đường dẫn các run. So main/A1 ở `6f008fa` với BOM/ICD. Giữ chờ đối với review tại nhánh D đang làm. |
| MCLK, rail hoặc strap ánh xạ sai | So PCM1808 SLES177B tr. 3–4, 16 Bảng 2/3, 20 §8.2.2.1, WROOM tr. 11–12 Bảng 3-1 và JST tr. 3–5 với XML A1, netlist main và BOM/ICD. |
| Số liệu cũ lọt vào hướng dẫn hiện hành | Quét cầu chia, ngưỡng, settle, MCLK và supervisor. Xác nhận D31/D32/D35/D36, D-V2-09/11 và ba tệp HISTORY. Ghi điểm lệch strap còn lại ngoài phạm vi tại mục 14. |
| Đọc nhầm lifecycle hoặc biến thể flex | Kiểm PDF/hash và tr. 1–2 PCN-000772/AN-000012 Rev. 1.4; tách bằng chứng tài liệu khỏi tồn/giá/mẫu thực. |

Chạy hai lượt entry point trong run mới và đối chiếu kết quả, nguồn đầu vào và raster. Xem từng trang PDF/PNG của bản bàn giao render. Giữ versioned Markdown và CSV làm nguồn bàn giao.
