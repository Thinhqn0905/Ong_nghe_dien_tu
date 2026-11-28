# Gói `review-b` — profile codex-B — Review chéo wave 1 (chỉ đọc + báo cáo)

Review 3 branch đã xong, KHÔNG sửa code của họ. Xem bằng `git -C E:/PROJECTS/ong_nghe_dien_tu diff main..<branch>` hoặc đọc trực tiếp worktree:
- `wave1/dsp01` (E:/PROJECTS/ong_nghe_wt/dsp01) — DSP01 Python/MATLAB.
- `wave1/fig5` (E:/PROJECTS/ong_nghe_wt/fig5) — số hóa Fig.5 + ghi chú digital filter.
- `wave1/bench-fw` (E:/PROJECTS/ong_nghe_wt/bench-fw) — firmware I²S + tools bench.
Run tương ứng trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

Kiểm:
1. Đúng spec (`docs/01_*`, `docs/02_output_contract.md`): cột CSV, manifest đủ trường, SHA256 khớp file thật (tự tính lại).
2. Tính độc lập Python vs MATLAB của DSP01 (có thật sự tính riêng không, hay copy số).
3. Fig.5: kiểm ngẫu nhiên vài điểm số hóa bằng cách xem ảnh overlay; quy chiếu 100 Hz; có ngoại suy trái quy tắc không.
4. Firmware: cấu hình I²S (Philips, 16 kHz, 32-bit slot, left, BCLK 1.024 MHz), xử lý shift 24-bit, framing/CRC, rủi ro DMA/overflow; tools: công thức SNR đúng doc, xử lý P_on<=P_noise.
5. Tái chạy entry point của từng gói một lần (ghi run mới) và xác nhận kết quả khớp.
6. Lỗi evidence integrity (số không có nguồn, PASS không có expected độc lập).

Đầu ra: `reports/review/wave1_review_by_B.md` — bảng finding (branch, file:line, mức độ: blocker/major/minor, mô tả, đề xuất sửa), kết luận merge được hay không cho từng branch. Commit trên branch hiện tại.
Phạm vi ghi: `reports/review/`.
