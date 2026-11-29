# Bàn giao M-W4 · m4-mech-docs

| Trường | Giá trị |
|---|---|
| Task ID | M-W4 · D-V3M-12 · profile codex-A |
| Branch | `m3w/m4-mech-docs` |
| Commit | Baseline `eccbdf5d43f0f9465b65b260845409a80717ed27`. Commit bàn giao tra bằng `git log -1 --format=%H -- reports/handoff/v3_m4-mech-docs.md`. |
| Mức bằng chứng | TOOL_CHECK · CAD_PREVIEW_READY cho hình học · MODEL_SIM cho mô hình. G0 và MG7 PENDING_HARDWARE, MG5 PENDING_COUPON, MG6 BLOCKED. |

## Mục tiêu

Dùng một điểm vào cho cơ khí FT-801 hiện hành. Giữ ba cấu hình thay thế A-D, A-A và B2 trên đúng một main và một bộ 01 INMP441 + 01 ICS-40730. Đưa hồ sơ phân công và quyết định M-W0 ra khỏi thư mục thiết kế.

## Đầu vào

- Đọc spec §0–3, §5, §7–10, §13 tại đường dẫn repo `docs/design/`. Đối chiếu D15–D36, D-V2-01…26 và D-V3M-01…12. D-V3M-06 xác định đường dẫn schematic main, D-V3M-10 chốt GPIO21, D-V3M-11 chọn B2, D-V3M-12 chuyển lịch sử về tag. Các quyết định này cập nhật phần đường dẫn, legacy và trạng thái lựa chọn trong spec, brief chung và M-W0. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Sổ quyết định](../../decisions/DECISIONS.md)
- Hồ sơ M-W0, CAD M-W3, dual ICD, mô hình M-W2, CSV G0/BOM, 12 hình CAD và bảng nguồn hãng. Đọc file meta và yêu cầu bằng chứng từ repo chính. [Baseline](v3_process/audit_baseline.md) · [Task graph](v3_process/task_graph.md) · [Quyết định M-W0](v3_process/design_decisions.md) · [Nguồn hãng](../../mechanical/adapter/source_references.md)

## Lệnh và bằng chứng

Các đường dẫn run bên dưới tính từ `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Manifest ghi lệnh, công cụ, commit nguồn, SHA256 và kết quả.

| Kiểm | Lệnh | Run |
|---|---|---|
| Liên kết Markdown và CLI | `py -3.10 <check_docs.py> <run>`. Script đọc Markdown bằng markdown-it, kiểm tệp/thư mục và fragment, gọi nguyên lệnh `py -3.10 mechanical/adapter/tools/independent_check.py --help` rồi gọi lại bằng FreeCAD Python. | `20261129T032013Z_M4_DOCS_check`, `20261129T032619Z_M4_DOCS_check`. |
| Dựng, render, kiểm độc lập | Khối PowerShell trong README adapter. Hai lượt trước commit dùng cây Git đã stage thay cho HEAD trong `git archive`. FreeCAD 1.1.4 dựng và kiểm, Python 3.10 render. [Lệnh](../../mechanical/adapter/README.md#dựng-render-và-kiểm) | `20261129T031937Z_M4_CAD_nominal`, `20261129T032028Z_M4_CAD_nominal` và hai snapshot cùng timestamp hậu tố `_M4_CAD_source`. |
| Mô hình danh định | `py -3.10` chạy `run.py`, `plots.py`, `xcheck.py` với `--geometry mechanical/adapter`, dùng MATLAB R2025a đối chiếu. [Lệnh mô hình](../../mechanical/adapter/acoustic_model/README.md#lệnh) | `20261129T032305Z_M4_ACOUSTIC_nominal`. |
| Render tài liệu | `py -3.10 <render_docs.py> <run> <thư mục ảnh>` qua Edge headless. Các script kiểm lưu cạnh bằng chứng tại `20261129T032013Z_M4_DOCS_scripts`. | Lượt đầu `20261129T032113Z_M4_DOCS_visual`, lượt rà cuối `20261129T032619Z_M4_DOCS_visual`. |

## Tệp bàn giao và kết quả

- [Điểm vào cơ khí](../../mechanical/README.md) dẫn tới CAD, kiểm, âm học, in, G0, mua vật tư, phantom, nguồn và công cụ. [README adapter](../../mechanical/adapter/README.md) có bảng part/assembly, hình slide và gate MG0–MG8. [Ma trận phantom](../../mechanical/acoustic_test_protocol.md) so A-D/B-D, A-A/B-A và hai kênh B2 cùng phiên. [Checklist G0](../../mechanical/measurement_checklist.md) dùng M0-01…10.
- RFQ trỏ đúng part B2 và coupon rãnh. B1 giữ cho đối chứng. Bản ghi nén 8,33%, lệch tâm analog và reverse-current FAIL còn trong [điểm mở](../../mechanical/adapter/OPEN_ISSUES.md).
- 195/195 liên kết tương đối trong 25 tệp Markdown trỏ đúng đích. CSV đo G0 giữ 107 dòng và các ô measured trống. BOM có 01 mic mỗi loại.
- Hai lượt CAD đạt 512/512 phép kiểm độc lập mỗi lượt trong `20261129T032258Z_M2_PRINT_PREP_independent` và `20261129T032427Z_M2_PRINT_PREP_independent`. Đối chiếu `20261129T032534Z_M4_DOCS_compare` cho JSON, ma trận CSV, 12 PNG và 18 STL trùng SHA256, phần DATA của 18 STEP trùng và 11 ca đối chứng được phát hiện. 12 PNG dựng lại trùng SHA256 với ảnh repo. Hash builder, tham số và dữ liệu CAD trong Git khớp baseline.
- Mô hình chạy 200 ca, 3.120 dòng sweep, các tự kiểm đạt. MATLAB đối chiếu 80/80 điểm, sai lệch tương đối lớn nhất 9,40 × 10⁻¹⁶. Bằng chứng áp dụng cho hình học và tải mô hình.

## Phạm vi bằng chứng và giới hạn

- Lệnh `--help` với `py -3.10` trả mã 1, thiếu module FreeCAD. Checker nạp FreeCAD ở đầu tệp và FreeCAD 1.1 dùng Python 3.11.14. Lệnh tương ứng với Python của FreeCAD trả mã 0, hiển thị `--run` và `--out`. Để lệnh Python 3.10 đạt đúng yêu cầu cần tách import CAD ra sau bước parse trong gói được phép sửa code.
- Builder hiện băm cứng `mechanical/adapter/design_decisions.md`. Sau `git mv`, tái dựng bằng snapshot trong run với bản sao ADR và giữ SHA của nguồn. Coordinator cần đồng bộ đường dẫn trong builder và `docs/design/electrical/check_dual.py`. Checker điện hiện bỏ qua tệp thiếu khi lập hash. Còn liên kết cũ ở `docs/design/fw/dual_capture_feasibility.md` và sáu handoff trước M-W4, ngoài phạm vi ghi của gói.
- CAD và mô hình dùng nominal/proxy. Fit, độ kín từng port, độ nén/độ bền, khả năng in, nguồn và timing/alignment dual chờ kiểm trên mẫu. BOM CSV giữ dự toán phần cứng ban đầu. Ba vị trí M3 mỗi top và vít kẹp cần xác nhận số lượng sau G0/coupon. [MG0–MG8](../../mechanical/adapter/release_checklist.md) · [ME-06](../../mechanical/adapter/OPEN_ISSUES.md)

## Ảnh hưởng V2

Lệnh, CAD và số liệu hồi quy V2 truy được từ tag `v2-handoff` (`263ed2e`). MG0 giữ kết quả lịch sử 184/184 khóa. Quy trình đo hiện hành dùng ICD hai DIN tách biệt và mô hình adapter B2. [Audit M-W0](v3_process/audit_baseline.md)

## Câu hỏi cho owner

Gói tài liệu đã áp dụng D-V3M-12. Các quyết định đã mở về chi phí coupon và mua đúng ICS-40730 nằm tại ME-02, ME-05, ME-06. Hai lựa chọn cho coupon là duyệt một bộ sau số đo G0 để đánh giá đường đùn và độ kín, hoặc giữ preview trong khi chờ số đo và báo giá. Chờ G0 và RFQ có hash trước khi duyệt để tránh in theo kích thước danh định. [Điểm mở](../../mechanical/adapter/OPEN_ISSUES.md)

## Đề xuất quyết định D-V3M-xx

Dùng D-V3M-12 hiện có. Khi tích hợp, giao sửa các tham chiếu đường dẫn và tách import của checker cho gói code, sau đó bỏ khối snapshot khỏi hướng dẫn CAD.

## Tự kiểm

| Rủi ro | Cách kiểm |
|---|---|
| Dùng sai phiên bản CAD, part hoặc chân | So tên STEP/STL với export, GPIO21/pad 23 với D-V3M-10 và ICD, B2 với D-V3M-11. Kiểm đúng 01 mỗi mic trong BOM, hai bó dây và USB cho dual. |
| Nominal bị đọc như số đo | Đọc từng dòng M0-01…10 đối chiếu spec §9 và CSV. FT-801/Y-05 theo IFU tr. 1 và bảng hãng. INMP441 theo tr. 17–19, Hình 14–16. ICS-40730 theo tr. 6 Bảng 4, tr. 11–13 Hình 8–11. JST XH theo tr. 1, 3–5 và PCM1808 theo tr. 14, 16–17 Bảng 2–3. Kiểm các ô measured trống và gate MG0–MG8 theo §13. |
| Link, bảng hoặc hình gặp lỗi trình bày | Chạy script kiểm toàn bộ Markdown đã sửa, render từng tệp và xem từng hình CAD/đồ thị trong run. |
| Đổi hình học hoặc mất ca lỗi khi dọn tệp | Kiểm diff theo phạm vi, đối chiếu SHA256 nguồn CAD và tham số với baseline. Chạy lại builder, render và checker trong run mới. Đối chiếu JSON, CSV, PNG, STL, phần DATA của STEP và ca đối chứng. |
