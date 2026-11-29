# Bàn giao W5 · Trang quyết định dành cho owner

## Task ID / Branch / Commit

`V2_W5_OWNER_BRIEF` · `v2w/w5-owner-brief` · commit bàn giao xác định bằng `git log -1 -- docs/design/OWNER_DECISIONS.md`. Snapshot tích hợp `a456b0eefa74a153e24f83e68625cca0a7083702` trên `v2/dual-path`, worktree xuất phát từ `94e297b`.

## Goal

Gói các lựa chọn cần owner chốt thành một trang tiếng Việt. Chủ động lên lịch G0 digital, nêu điều kiện mở lại việc mua ICS-40730 và tách quyết định bench analog khỏi quyết định chạy pin hoặc chọn cấu hình cuối.

## Inputs and source revisions

- Master §1–3, §5.1, §11–12, §15–16, hợp đồng đầu ra, handoff V1 và D15–D36, D-V2-01–11. Dùng quyết định repo khi văn bản cũ khác. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md)
- Tờ trình ngoại lệ ICS-40730, giỏ G0, ngân sách nguồn, audit F11, review schematic và danh sách điểm mở. Gói bench analog `b9f60e1` vừa merge, đọc `reports/handoff/v2_w3-bench-analog.md:42–55` ở snapshot `a456b0e`. [Tờ trình](../../docs/design/sourcing/procurement_decision.md) · [G0](../../docs/design/sourcing/g0_shopping_list.md) · [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md)
- Đối chiếu EOL ở PCN-000772 tr. 1–2 và flex ở AN-000012 Rev. 1.4 tr. 1 Hình 5, Bảng 1–2. Kiểm chân và lắp ICS-40730 ở DS-000139 Rev. 1.1 tr. 6 Bảng 4 và tr. 11–14. Kiểm INMP441 Rev. 1.1 tr. 4 Bảng 1 và cấu hình ESP32-S3-WROOM-1 tr. 3. Đối chiếu rail/mode ADC ở PCM1808 SLES177B tr. 3 Pin Functions và tr. 16 Bảng 2–3, rail op-amp ở MCP6022 DS20001685F tr. 3. Hash các bản đã đọc nằm trong manifest.

## Commands executed / tool versions

- `git status`, `git log`, `git diff`, `git show <snapshot>:<file>` và `rg -in 'owner|PENDING_INSTRUCTOR_CONFIRMATION'` trên handoff V2, review D và `14_OPEN_ISSUES.md`. Dùng `pdftotext -layout` và PyMuPDF để đối chiếu các trang hãng.
- Từ root worktree, chạy `py -3.10 <run A>/check_brief.py <run A>`, rồi `py -3.10 <run A>/check_brief.py <run B> --repeat-of <run A> --handoff` với `PYTHONIOENCODING=utf-8`. Manifest ghi phiên bản Python, Markdown, Chromium và PyMuPDF.

## Artifacts and evidence paths

- [Trang quyết định](../../docs/design/OWNER_DECISIONS.md). Mỗi lựa chọn có nguồn tương đối và dòng. Liên kết bench A1 có trong nhánh tích hợp và sẽ có trong worktree sau merge.
- Entry point, dẫn dòng trích từ Git, HTML, PDF A4 và ảnh 150 dpi nằm cùng manifest. [Run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183538Z_V2_W5_OWNER_BRIEF_a/manifest.json>) · [Run B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183745Z_V2_W5_OWNER_BRIEF_b/manifest.json>)

## Results

**PASS** cho trang quyết định, truy nguồn và bố cục. Khuyến nghị gom G0 digital và xác nhận học phần, chọn C cho ICS-40730, lấy chuẩn analog bằng nguồn lab hai rail, giữ nguồn pin analog `CONDITIONAL`. Trang có đủ A, B, C1, D, E và G0–G4. Bench A-B03 còn `BLOCKED` bởi mic/carrier. A-B01/02 chờ linh kiện và fixture phù hợp.

## Scope of evidence

`TOOL_CHECK` cho kiểm tài liệu. Mức `MODEL_SIM`, `FIRMWARE_BUILD`, `SYNTHETIC_TEST` và `DESIGN_ASSUMPTION` được dẫn về hồ sơ gốc. `BENCH_MEASURED` và `PHANTOM_MEASURED` chưa có trong snapshot.

## Limitations / assumptions

Giá và ETA ghi theo snapshot sourcing, phí và tình trạng đặt hàng cần báo giá thực. Xác nhận học phần, mức noise/ripple/settling thật, nguồn pin và fit đều còn chờ đầu vào. PDF là bản render kiểm bố cục, dùng Markdown để mở link theo dòng trong repo. Kết quả lần đầu bị ngắt vì nhánh tích hợp nhận thêm gói bench A1. Bản in thử tiếp theo tràn ba hàng gate sang trang 2. Giữ cả hai run FAIL và thu gọn khoảng cách in trước khi chạy lại.

## Impact on V1 and shared interface

Phạm vi diff gồm hai tài liệu. Nhánh digital áp dụng D31 dừng dưới 4,0 V, D32 cầu chia 160 kΩ/51 kΩ, D36 chờ 30 ms và D35 RC 10 kΩ/1 µF + brownout nội 2,98 V. Supervisor rời là HISTORY. Gate C1 dẫn schematic cartridge đã merge, main/fixture V2 vẫn là việc mở.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp ID.** Trình owner duyệt C và giỏ G0 digital độc lập. Ghi xác nhận giảng viên trước khi chốt host và module, duyệt tiêu chí A-B01/02 theo fixture, mở lại mua mic nếu đủ lô, giá giao, ETA và cách lắp. Giữ D-V2-10 và quyết định G4 chờ trace/phantom tương ứng. Với F11, duyệt nguồn MCP6002 đối chứng khi có đúng SKU và nhu cầu. Combo cân là đầu mối mua vật tư, ưu tiên khả năng mượn theo BOM phantom. #34 là việc trích dẫn ICD của coordinator.

## Tự kiểm

| Cách kết quả có thể sai | Đã đối chiếu |
|---|---|
| Bỏ sót mục cần owner hoặc dùng handoff cũ | Đọc kết quả `rg`, phân biệt việc owner xác nhận với việc đo và sửa tài liệu. Đưa điều khoản ADC, F11, gá/demo và tiêu chí bench A1 mới vào trang. F04/F06/F10 trích dẫn dựa trên cập nhật sau audit. |
| Nhầm giá cả setup với riêng đường mic hoặc coi tồn EOL là hàng đặt được | So bốn phương án và điều kiện ở tờ trình dòng 13–20, tổng từng host ở giỏ dòng 57–63, PCN tr. 1–2 và flex tr. 1. Làm tròn các khoảng tiền để đọc nhanh. |
| Hoán đổi rail hoặc coi mốc stress là ngưỡng firmware | So D-V2-10 và ngân sách nguồn với SLES177B tr. 3, DS20001685F tr. 3 và D31–D36. Giữ riêng hai mốc 4,05/4,25 V chờ trace và ngưỡng D31. |
| Nhầm kết quả ERC/build/synthetic với đo thật | Kiểm đủ 10 gate theo Master §11, hồ sơ A–E và review D. Giữ cả năm gate G0–G4 ở `PENDING_HARDWARE`. Dẫn đúng source C1 mới và điểm mở main/fixture. |
| Dẫn sai dòng, tràn trang hoặc render khác lần chạy trước | Runner kiểm phạm vi và nội dung dẫn dòng tại snapshot. So hash HTML, PNG một trang và JSON trích dẫn giữa hai run. Tự xem từng trang PDF render của brief và handoff. |
