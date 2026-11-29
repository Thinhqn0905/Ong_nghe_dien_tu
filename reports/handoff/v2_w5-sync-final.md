# Bàn giao V2 W5 · Đồng bộ tài liệu và bằng chứng 5V_ANA

## Task ID / Branch / Commit

**Task** `w5-sync-final`, profile Codex-A. **Branch** `v2w/w5-sync-final`, baseline `28704ff56ce036d3638247faf6b54283c1d3d963`. Tra SHA bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-sync-final.md`.

## Goal

Đồng bộ D-V2-22…25, đường dẫn phiếu 16, quy trình xả rail khi thao tác J6 và bằng chứng PWR_SIM05V_01–04 cho hồ sơ kỹ sư.

## Inputs and source revisions

- Master §1–3, §10, §13, §15–16, quy cách output, D31/D32/D35/D36 và D-V2-16/18/22/24/25. D-V2-23 được ghi trên nhánh tích hợp tại `2d0d721` trong lúc thực hiện, sau merge `84a26f8` của gói `w2-cap-alt`. Changelog dẫn đúng mốc tích hợp. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách output](../../docs/02_output_contract.md)
- Phiếu 16 từ `28704ff`, PR01–PR07 từ `8ad5c9e`, mô hình Codex-C từ `248ce00`, kiểm F1 độc lập và lượt review lại PWR_SIM05V tại baseline `86d2d58`. [Phiếu 16](../../hardware/handoff/16_engineer_acceptance.md) · [Kiểm F1](../../docs/design/xcheck/f1_verify.md) · [Mô phỏng gốc](v2_w2-pwr-5v-sim.md) · [Manifest review độc lập](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent/manifest.json>)

## Commands executed / tool versions

Python 3.10.11, LTspice 24.0.12.0, PyMuPDF 1.28.2. Chạy từ gốc worktree.

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
$audit='E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230720Z_V2_W5_SYNC_FINAL_audit'
py -3.10 simulation/python/power_v2/j6_5v.py --case replay
py -3.10 "$audit/j6_5v_replay.py" --case replay
py -3.10 "$audit/stage.py"
py -3.10 reports/handoff/check_w5_handoff.py replay
py -3.10 "$audit/verify.py"
git diff --check
```

Runner nguyên bản dừng vào lúc kiểm C10. Bản sao audit trỏ về worktree hiện tại và kiểm `10uF 16V` theo netlist đã áp D-V2-22. `stage.py` là lệnh cập nhật một lần từ INDEX trước đồng bộ. `verify.py` kiểm lại staging, liên kết và tái lập.

## Artifacts and evidence paths

- [Trang bàn giao](../../hardware/HANDOFF.md) · [Checklist](../../hardware/handoff/15_release_checklist.md) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md) · [Changelog](../../CHANGELOG.md) · [Tờ trình owner](../../docs/design/OWNER_DECISIONS.md) · [Ngân sách nguồn](../../hardware/handoff/09_power_budget.md) · [Power tree](../../docs/design/power/power_tree.md)
- [INDEX staging](<E:/PROJECTS/ong_nghe_dien_tu/runs/_hw_evidence_v2/INDEX.md>) giữ 30 tệp nhẹ mới từ bốn run review hoàn tất `20261128T230151Z_PWR_SIM05V_01_replay`, `20261128T230339Z_PWR_SIM05V_02_replay`, `20261128T230438Z_PWR_SIM05V_03_replay`, `20261128T230449Z_PWR_SIM05V_04_replay`. Đường dẫn về raw theo manifest nguồn.
- [Manifest audit](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230720Z_V2_W5_SYNC_FINAL_audit/manifest.json>) · [Đối chiếu staged/replay và liên kết](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230720Z_V2_W5_SYNC_FINAL_audit/verification.json>) · [Kiểm handoff](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231239Z_W5_HANDOFF_replay/manifest.json>)

## Results

- **PASS kiểm tài liệu và staging.** 175 liên kết repo trong tám tài liệu, 452 liên kết qua checker bàn giao và 128 SHA256 theo INDEX. Checklist chỉ còn xác nhận hồ sơ qua phiếu 16. FT-2R dùng CH2 CC 30 mA, XH có khóa, nhãn/màu dây, tắt nguồn rồi chờ xả và đo MAIN.TP9 < 0,5 V so với GND trước khi rút/cắm J6. Staging bổ sung 1.495.427 byte.
- **CONDITIONAL · MODEL_SIM.** Ca góc nóng F1 5 Ω cho VCC thấp nhất 4,62772 V, ca F1 cũ 15 Ω cho 4,42969 V `FAIL`, cùng nguồn 4,75 V/dây vòng 1 Ω/xung 1 ms. Ca đảo cực tụ còn điện giữ `FAIL` chặn ngược, khoảng 1,6728 A qua kênh Q2 với F1 5 Ω và nguồn lý tưởng. Replay audit chạy 75 ca, giữ 21 metric `FAIL`, khớp các bảng chỉ số và đồ thị với bốn run staged.
- **BLOCKED cho phát hành hồ sơ.** Chờ kỹ sư điền phiếu 16 với họ tên, ngày, phạm vi và SHA tích hợp cuối. Giữ `HANDOFF_DRAFT`. G0–G4 và phép đo phần cứng còn `PENDING_HARDWARE`.

## Scope of evidence

`MODEL_SIM` cho LTspice/Python. `DESIGN_ASSUMPTION` cho nhất quán tài liệu, thao tác xả rail và phép kiểm staging. Điều kiện nguồn mua và land tụ giữ `CONDITIONAL`/ `PENDING_PROCUREMENT`.

## Limitations / assumptions

Mô hình giữ C10 danh định 10 µF, R/ESR và RON ở các góc giả định. Vòng CC thực, R nóng sau trip, đặc tính mẫu, inrush, backfeed và phương án bảo vệ cuối chờ kỹ sư hoặc bench. Giá trị TP9 là tiêu chí thao tác được giao cho FT-2R.

Chế độ `doc_fixes_replay` của checker cũ còn kiểm mô tả BOM tụ trước D-V2-22, báo `bom_tu` FAIL. Checker README toàn repo báo 14 đích local trong `flow/` và `references/`. Các lượt đó nằm ngoài kiểm PASS cho liên kết gói này. [Manifest kiểm BOM lịch sử](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230852Z_W5_HANDOFF_doc_fixes_replay/manifest.json>)

## Impact on V1 and shared interface

Giữ INMP441 và ICS-40730, J7 ↔ A1.J1 nối 1:1 với 5V_ANA tại hốc 8. V1 kế thừa D31 dừng dưới 4,0 V, D32 160 kΩ/51 kΩ, D36 chờ 30 ms và D35 EN RC 10 kΩ/1 µF với brownout 2,98 V. Supervisor rời thuộc HISTORY.

## Open decisions / next step

Đề xuất **D-V2-xx**, coordinator cấp số. Cụ thể hóa D-V2-25 khi dùng FT-2R bằng DMM xác nhận TP9 < 0,5 V so với GND trước khi rút/cắm J6, ghi giá trị vào hồ sơ bench và giữ CC 30 mA. Kỹ sư xác nhận ngưỡng thao tác trên mẫu, giải pháp bảo vệ cuối và phạm vi tiếp nhận ở phiếu 16.

## Tự kiểm

| Mục đối chiếu | Kết quả |
|---|---|
| Master §1–3, D31/D32/D35/D36 và ICD | Đúng hai mic, GPIO4/5/6/8, J7.8 là 5V_ANA và giữ baseline VBAT/reset. Checker bàn giao kiểm cấu trúc, refdes, ngưỡng C07 và các link. |
| D-V2-22/23, TDK tr. 1–2, Nichicon UWT tr. 1–2, TI SLES177B tr. 19 H. 26 / tr. 21 | BOM giữ TDK và Nichicon chính, C10/C12/C14 đúng 10 µF/16 V và cực tính. Đối chiếu hai mã alternate và Ceff với quyết định trên `2d0d721` và hồ sơ đề xuất, điều kiện land/mua còn mở. |
| D-V2-24, Bourns Rev. AF tr. 1, 3, 7, PCM1808 SLES177B tr. 4 §6.3 và MCP6022 DS20001685F tr. 3 | Đúng biến thể X/-2, 200 mA và R1max 3,3 Ω tại 23 °C, 140 mA tại 60 °C. So đúng ngưỡng VCC ADC 4,50 V và giữ FAIL của F1 cũ. |
| D-V2-25, AO3401A tr. 1–2 và JST XH tr. 1, 3–5 | Đối chiếu D/G/S, đường dòng kênh, giắc có khóa và hướng chân. Ghi đủ CC 30 mA, kiểm cực/nhãn, tắt nguồn, chờ xả và đo TP9 < 0,5 V trước khi thao tác. |
| Master §13/15/16 | Rà phiếu 16 và hai chiều liên kết với checklist. Giữ gate đo ở `PENDING_HARDWARE`. Hai lượt kiểm link theo phạm vi tương ứng với audit và checker bàn giao. |
| Đồ thị và tái lập | Render đủ bốn trang PDF và xem cùng bốn PNG. Đối chiếu PDF theo pixel sau render 150 dpi và PNG theo SHA256 với replay. So từng metrics/summary/xcheck CSV, gồm cả 21 metric FAIL. |

Các lỗi đã kiểm gồm nhầm xung 1 ms với 100 µs (so khóa ca và cột `pulse_min`), nhầm dòng kênh Q2 với xung tại J6 (so metric `charged_reverse_blocking` tại đúng ca), nhầm mã F1 theo tên gần giống (so bảng Bourns và BOM), nhầm baseline của replay (so ancestry, snapshot và SHA đầu vào) và mất ca FAIL khi staging (đếm theo manifest và CSV).
