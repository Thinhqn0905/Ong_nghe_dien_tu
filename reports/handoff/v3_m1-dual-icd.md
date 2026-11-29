# Bàn giao M-W1 — m1-dual-icd

## Task ID / Branch / Commit

- Task ID: **M-W1 / m1-dual-icd / codex-C**, spec §6.1–3,5–7,10.
- Branch: `m3w/m1-dual-icd`, worktree `E:/PROJECTS/ong_nghe_wt/m1-dual-icd`.
- Commit đầu vào: `0e0b38885014eda4f5ddf7645ef532002120318b` (M-W0); baseline hardware `263ed2e27dac2871ca623cdb3c4e1f977882f152`. Delta hai SHA chỉ thêm spec/audit/task graph/quyết định V3, không sửa điện V2.
- Commit bàn giao là commit chứa file này, tra bằng `git log -1 --format=%H -- reports/handoff/v3_m1-dual-icd.md`; không nhúng hash tự tham chiếu. Manifest run ghi SHA đầu vào và hash từng file chưa commit lúc kiểm.

## Goal

Đề xuất delta điện ít nhất để **một main PCB revision mới** hỗ trợ A-D/A-A/B, đúng **01 INMP441 + 01 ICS-40730**, giữ A1. **DIN_ANA ưu tiên GPIO9/pad17 PROVISIONAL**, DIN_DIG GPIO6. Chưa freeze pin, chưa duyệt nguồn pin analog/dual. Kết quả chung **CONDITIONAL_ELECTRICAL**.

## Inputs

Đọc meta chỉ tại repo chính: `AGENTS.md`, `STATUS.md`, `SESSION_STATE.md`, `Instruction/Session_Checklist.md`, `Instruction/Evidence_Integrity.md`; spec V3 §0–3/6/13 và baseline M-W0, D15–D36/D-V2-01…26/D-V3M-01…03. Các nguồn repo chính thắng prompt khi khác nhau; baseline một mic/electret trong meta cũ đã được quyết định hai mic hiện hành thay thế, không mở lại electret. Brief giới hạn phạm vi nên ghi trạng thái ở handoff thay cập nhật meta.

Đối chiếu ICD08 draft6, pinmap/netlist/main sheet08, BOM và power budget09; ICD cơ khí11, open issues14/checklist15/acceptance16; power_tree/FT-2R; A1 netlist/reference; firmware capture_backend/profile/Kconfig và capture_contract. Đọc kiến trúc/baseline/decision register/task graph/master/changelog/owner decisions V2, output contract/traceability; CAD V2 README/builder/handoff, measurement/assembly/print/acoustic protocol và nguồn cơ khí theo §2–3 để giữ đúng interface hai bó dây.

PDF đã lưu tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, không tải PDF mới. Bảy nguồn được kiểm `%PDF`/SHA256, revision/trang/URL ở [sources.json](../../docs/design/electrical/sources.json): WROOM v1.8 Bảng3-1; JST eXH tr.1–5; INMP441 Rev1.1; PCM1808 SLES177B; AP2112 DS39724; ICS-40730 DS-000139 Rev1.1; MCP6022 DS20001685F. Đã mở web đối chiếu hãng WROOM/JST/INMP441/PCM1808/AP2112 và listing connector VN; ICS/MCP dùng snapshot V2 pin hash. Không dùng listing generic làm nguồn thông số điện.

## Commands

```powershell
git status --short
git branch --show-current
git rev-parse HEAD
git diff 263ed2e HEAD --stat
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 docs/design/electrical/check_dual.py
py -3.10 docs/design/electrical/check_dual.py --case repeat
git diff --check
```

Lệnh checker chỉ đọc docs/reference/netlist/PDF, tạo run UTC mới ở repo chính. Render QA bằng Python Markdown + Playwright/Edge headless + PyMuPDF, lệnh/script/version/hash ở manifest QA riêng. Không cần FreeCAD/MATLAB/ESP-IDF/KiCad cho proposal tài liệu này; không báo build/ERC dual khi chưa chạy.

## Artifacts

| Artifact | Nội dung |
|---|---|
| [dual_icd.md](../../docs/design/electrical/dual_icd.md) | Bảng14 chân, connector exact, dây/nhãn, clock fan-out, stream/nguồn/sequencing |
| [pin_resource.md](../../docs/design/electrical/pin_resource.md) | GPIO9 ưu tiên ngay đầu; danh sách ứng viên, loại xung đột, contract W3 với codex-D |
| [power_dual.md](../../docs/design/electrical/power_dual.md) | DC/peak/inrush/nhiệt, FT-2R, reverse-current FAIL, ripple/return và blocker pin |
| [main_delta_for_engineer.md](../../docs/design/electrical/main_delta_for_engineer.md) | E01–E10, checklist từng yêu cầu + trang/bảng, điều kiện kỹ sư/W3 |
| [dual_reference.json](../../docs/design/electrical/dual_reference.json) | Reference logic tách riêng, không giả netlist KiCad |
| [check_dual.py](../../docs/design/electrical/check_dual.py) | Entry point kiểm38 mục +5 negative controls, manifest/source hashes |
| [sources.json](../../docs/design/electrical/sources.json) |07 PDF pin hash + listing và giới hạn mua hàng |

Run A: [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014736Z_M1_DUAL_ICD_baseline/manifest.json>), [results](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014736Z_M1_DUAL_ICD_baseline/results.json>).

Run B: [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014744Z_M1_DUAL_ICD_repeat/manifest.json>), [results](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014744Z_M1_DUAL_ICD_repeat/results.json>).

QA cuối: [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014752Z_M1_DUAL_ICD_QA_final/manifest.json>); PDF/PNG chỉ để tự kiểm tài liệu trong run, không phải bản vẽ chế tạo. Lượt QA đầu 20261129T014405Z giữ **FAIL** do mã E01–E10 bị ngắt dòng; bản cuối sửa CSS, giữ đầy đủ nội dung.

## Results

1. J2.5 giữ GPIO6 DIN_DIG; **J7.6 phải tách khỏi GPIO6**, chuyển GPIO9/pad17 DIN_ANA. J_ANA8P ↔ A1.J1 vẫn1:1, pin8=5V_ANA, pin3=BCLK3,3 V. Main V2 hiện tại không hỗ trợ B.
2. J2 thật là header trần2,54 mm, phải đổi footprint sang XH6P2,50 mm; J7 giữ XH8P. MPN JST B6B-XH-A(LF)(SN)/XHP-6 và B8B-XH-A(LF)(SN)/XHP-8, cos SXH-001T-P0.6/AWG26. VN có generic listing nhưng không chứng minh exact JST/lô/pitch; **PENDING_PROCUREMENT**, không tự thay mã hay mua.
3. Một master phát GPIO4/5 chung hai harness; GPIO8 MCLK256Fs chỉ A1. Hai DIN riêng, cấm SD Y. Damping0/22/33 Ω cần scope cả hai đầu nhận; common-clock matrix và init/stop chờ codex-D/W3.
4. B chọn stream bằng phần mềm, giữ nguồn cả hai nhánh; không power gating khi chưa chứng minh isolation/backfeed. INMP441 không được để WS/SCK hoạt động khi VDD tắt.
5. DUAL3V3 **110,475 mA typ /116,1 mA DC stress**; TX0/+20 dBm **203,1/360,1 mA** dự trù; nguồn≥516,1 mA theo ngân sách500 mA cho module. AP2112 còn≤191 mA liên tục tại góc D25; stress DC Tj mô hình≈83,85 °C, chưa là phép đo.
6. 5V_ANA giữ **10,85/14,2 mA**, bước thử20 mA, FT-2R **30 mA**. Direct caps nominal3V3/5 V là47,2/11,2 µF chưa bao hết startup; ví dụ nạp5 V trong1 ms đòi56 mA riêng tụ. D-V2-25/26 giữ FAIL reverse-current; CC không ngăn tụ nguồn đã nạp xả qua Q2. Pin analog/dual vẫn BLOCKED bởi ripple/headroom và bảo vệ chưa chốt.
7. Checker **PASS38/38** mỗi lượt;5/5 negative controls được phát hiện và lưu actual **FAIL** đúng expected. Results A/B byte-identical và toàn bộ input hashes A/B giống nhau; so sánh lưu ở comparison.json trong run B. Các lượt kiểm trước sửa encoding/metadata vẫn được giữ.

## Scope of evidence

`DATASHEET`: số hãng đúng revision/trang và điều kiện. `DERIVED`: tổng dòng, nhiệt DC, nạp tụ lý tưởng, clock ratio. `DESIGN_ASSUMPTION/PROVISIONAL`: dòng WROOM/phụ tải/stress, dây50–100 mm, DIN GPIO9, RC sweep. `TOOL_CHECK`: pin table/reference/netlist nguồn và PDF hash/negative controls. **Không có MEASURED, MODEL_SIM signal integrity, FIRMWARE_BUILD dual, ERC V3 hay bench mới trong gói này.** Mô hình V2 được dẫn là bằng chứng lịch sử, không tái gán thành kết quả V3.

## Limitations

- Kỹ sư chưa duyệt pin/connector/protection/main outline; source firmware dual và W3 cross-review thuộc gói codex-D, còn PENDING.
- Chưa có mẫu, rail/clock trace, actual Ceff/inrush, nhiệt, backfeed, raw/PCM hay alignment; mọi gate liên quan PENDING_HARDWARE. RC survey không mô phỏng dây truyền sóng/ringing.
- Chưa xác nhận hàng VN đúng MPN và carrier ICS; không chốt nguồn pin/threshold analog/dual. Giữ FAIL EN ramp50 ms,07 ca nhiệt V2, F1 cũ, reverse-current, ripple2 kHz/LC cộng hưởng và22/24 ca ngưỡng4,00 V.
- M-W0/ICD V2 ghi30net main nhưng file thực là31net; A1 thực21net. Checklist dựa kết nối file được hash, không dùng số tổng cũ để suy thiếu/thừa net.

## Ảnh hưởng V2

Không sửa firmware, schematic/BOM, CAD, quyết định chính hay meta V2; không chạy full regression V2 vì chỉ thêm proposal/checker trong phạm vi. V2 giữ J2 **hoặc** J7, DIN GPIO6, FT-2R và ba preset hiện có. V3 analog GPIO9 cần profile theo **revision main**, không nạp nhầm preset V2. D-V3M-01 chỉ cho phép đồng thời trên main revision mới. Không thêm sensor/A1 thứ hai, không routing/Gerber.

## Câu hỏi cho owner

| Câu hỏi / lựa chọn | Ưu / nhược | Khuyến nghị PROVISIONAL |
|---|---|---|
| Duyệt GPIO9 hay dự phòng2/21? |9 đang NC, không đụng baseline; tốn TOUCH9/ADC1_CH8/FSPIHD.2/21 cũng NC nhưng chưa review vị trí main |Giữ GPIO9 cho proposal; kỹ sư/codex-D xác nhận trước freeze |
| Connector exact JST hay generic VN sau đo? |Exact có datasheet/traceability nhưng cần báo giá/nguồn giao; generic có listing VN nhưng sai pitch/khóa/cos có thể gây lỗi |Hỏi nhà bán VN đúng MPN; chưa tự duyệt generic hoặc chi tiền nhập |
| Giải pháp cuối reverse-current J6? |LM66100 là ứng viên V2, cần mua/đánh giá; Schottky đã FAIL headroom; chỉ quy trình bench vẫn còn rủi ro thao tác |Giữ FT-2R có điều kiện; kỹ sư quyết bảo vệ cuối và chạy lại PWR_SIM05V_05 |
| Nếu matrix common-clock không thực hiện được? |Clock riêng tăng phức tạp/drift và tài nguyên; thay topology có thể ảnh hưởng main |Chờ proof codex-D/W3, ghi BLOCKED dual nếu fail; không tự bỏ B hoặc đổi kiến trúc |

Không yêu cầu owner quyết lại hai mic/A+B. Phần lựa chọn khó chưa chốt; có thể tiếp tục CAD preview và tài liệu với điều kiện trên.

## Đề xuất quyết định D-V3M-xx

Coordinator cấp số, chưa sửa sổ quyết định: (1) main V3 tách DIN_DIG6/DIN_ANA9 PROVISIONAL, J_DIG XH6P/J_ANA XH8P1:1; (2) B cấp nguồn cả hai nhánh và chọn stream bằng software, không gating; (3) ưu tiên một clock master64/256Fs, hai RX/two DIN sau proof matrix; (4) FT-2R giữ30 mA, analog/dual pin chưa freeze, D-V2-25/26 không được đóng bằng CC.

## Tự kiểm

| Cách kết quả có thể sai | Kiểm đã làm / giới hạn |
|---|---|
| Nhầm GPIO9 với pad9 hoặc GPIO17 |Đọc WROOM Bảng3-1 tr.11–12: GPIO9/pad17; netlist U1:17 NC; loại đầy đủ strap/PSRAM/USB/UART/VBAT/LED và chân dùng |
| Đảo pin3/8, nhầm J_DIG5/6 với J_ANA5/6, nối hai DIN |Đối chiếu14 dòng Markdown với reference, main/A1 netlist; negative5V_on_pin3/shared_DIN/broken_1_to_1 đều actual FAIL được phát hiện; chưa thay kiểm continuity mẫu |
| Hai driver clock hoặc BOM cộng mic giữa A/B |Reference một driver/3 clock,2 data output riêng, đúng1+1mic; negative second_clock_driver/extra_microphone đều FAIL được phát hiện |
| Cộng lại main/A1 hoặc dùng typ như max, bỏ tụ startup |Tổng lại từng thành phần; đọc bảng dòng hãng; parser cộng tụ rail–GND từ file thật; tính lý tưởng inrush riêng, không đoán max board |
| Lấy CC30 mA làm bảo vệ đảo cực hoặc xem DC đạt là pin đạt |Giữ D-V2-25/26 và FAIL ripple/thermal/EN/headroom; phân biệt tụ nguồn100 µF với tụ A1, không đề xuất nới CC |
| Nguồn PDF là HTML/khác revision |07 PDF có magic%PDF và SHA256 khớp; đọc trang/bảng liên quan; không tải PDF mới |
| Checker chạy một lần hoặc thay source âm thầm |Entry point chạy A/B run mới;38/38 mỗi lượt,5 caFAIL giữ nguyên; results trùng byte, manifest hash nguồn mỗi lượt |
| Bảng tiếng Việt bị tràn/cắt khi render |Render toàn bộ04 tài liệu và handoff; tự xem từng trang QA, ghi kết quả/đường dẫn trong manifest QA; sửa lỗi trình bày trước bàn giao |

Checklist từng dòng với spec và nguồn nằm ở main_delta §3. Final scope check: chỉ `docs/design/electrical/` và handoff này được stage; run/reference ngoài worktree không commit; không push/đổi branch/sửa worktree khác.
