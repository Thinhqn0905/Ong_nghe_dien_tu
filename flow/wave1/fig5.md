# Gói `fig5` — profile codex-A — Số hóa Fig.5 + digital filter INMP441

Nguồn: `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/INMP441.pdf` (DS-INMP441-00 Rev.1.1). Xác minh SHA256 với `references/downloads.json`.
1. Tìm Fig.4/Fig.5 (đáp tuyến tần số, khoảng trang 9) và bảng đặc tính digital filter (khoảng trang 13). Render ảnh trang (PyMuPDF; nếu thiếu có thể `pip install pymupdf`) và lưu ảnh nguồn vào run.
2. Số hóa đường cong: hiệu chỉnh trục từ tick (log-x, dB-y), trích điểm (tự động theo màu pixel nếu khả thi, nếu không thì thủ công có ghi), ước lượng sai số đọc (dB và % tần số). Ghi rõ vùng có dữ liệu, KHÔNG ngoại suy ngoài dải đồ thị.
3. Run `<ts>_DSP01_fig5digitize`: `datasheet_fig5_points.csv` (`frequency_hz,source_gain_db`), ảnh overlay điểm số hóa lên ảnh gốc để kiểm mắt, `manifest.json` (SOURCE_REPORTED cho đồ thị, DERIVED cho số hóa), metadata: PDF hash, trang, hình, phương pháp, trục, uncertainty, dải bao phủ, mốc chuẩn hóa của đồ thị.
4. Ghi chú digital filter: passband/ripple/stopband/group delay/HPF nội bộ theo Fs và điều kiện datasheet → `references/digitized/INMP441_digital_filter_notes.md` (trích trang/bảng). Nhận xét nguy cơ tính hai lần roll-off với mô hình fc=60 Hz.
5. Copy CSV điểm + metadata vào `references/digitized/` (được git track) để gói khác dùng.

Phạm vi ghi: `references/digitized/`, `simulation/python/fig5/`, `reports/handoff/`.
