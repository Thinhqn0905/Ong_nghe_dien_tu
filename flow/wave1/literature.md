# Gói `literature` — profile codex-A — Tài liệu tham khảo + chuẩn bị phantom/adapter

Danh sách bài ở `ong_nghe_dien_tu.md` dòng ~618–621 và `references/README.md` (R01–R04). Chỉ R01 OMES đã có PDF local (`E:/PROJECTS/ong_nghe_dien_tu/references/papers/OMES_2025.pdf`).
1. Thử tải PDF hợp pháp (open access / accepted manuscript) cho R02 (ruja.ujaen.es accepted manuscript), R03 (BMJ Innovations), R04 (PMC12363398 / Europe PMC). Máy Claude bị timeout/403 khi tải; thử nguồn khác hợp pháp (Europe PMC API, PMC OA, Unpaywall). Lưu vào `E:/PROJECTS/ong_nghe_dien_tu/references/papers/` (kiểm chữ ký `%PDF`, không lưu trang HTML). Ghi lần tải, URL, byte, SHA256, lỗi vào `references/papers_download_log.json` (file mới trong worktree, git track). Bài không tải được: đọc bản HTML trực tuyến nếu có và ghi rõ nguồn.
2. Ghi chú đọc `references/notes/R0x_*.md` cho R01–R04: chỉ phần dùng cho dự án — kiến trúc cảm biến, Fs/băng thông, test fixture, phantom, màng nghe/ghép âm, kết quả SNR/đáp tuyến (giá trị kèm trang/hình/bảng, SOURCE_REPORTED). Không chép đoạn dài.
3. Từ R01/R04 + mục 1.2 đề bài: đề xuất thiết kế phantom tim/phổi và adapter ống nghe cho T04–T07 tại `mechanical/phantom_adapter_plan.md` (vật liệu, kích thước, nguồn kích, biến điều khiển, danh sách mua, rủi ro). Đánh dấu rõ giá trị nào từ bài báo, giá trị nào là đề xuất.
4. Handoff: `reports/handoff/wave2_literature.md` (kèm đề xuất cập nhật `references/README.md`).

Phạm vi ghi: `references/notes/`, `references/papers_download_log.json`, `mechanical/`, `reports/handoff/`, và file PDF trong `E:/PROJECTS/ong_nghe_dien_tu/references/papers/`.
