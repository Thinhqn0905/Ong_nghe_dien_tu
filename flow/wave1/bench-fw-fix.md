# Gói `bench-fw` (lượt 2) — profile codex-D — Sửa review B1/B2 + build firmware

Bạn tiếp tục trên branch `wave1/bench-fw` (worktree hiện tại). Đọc `E:/PROJECTS/ong_nghe_dien_tu/reports/review/wave1_review_by_B.md` (finding B1, B2) và handoff cũ của bạn.
1. B1: proof packing phải gắn với raw capture cụ thể — proof ghi hash raw + offset/sequence; `verify_packing` đọc đúng word tại offset trong raw đang giải mã, so `dma_word_hex`, rồi đối chiếu LA. Thêm test: proof của capture khác phải bị bác bỏ.
2. B2: ESP-IDF v6.1.1 đã cài. Kích hoạt trong PowerShell:
   `$env:IDF_TOOLS_PATH='E:\Espressif\tools'; . E:\Espressif\esp-idf-v6.1.1\export.ps1`
   rồi trong `firmware/capture_i2s`: `idf.py set-target esp32s3` và `idf.py build`. Sửa lỗi compile cho API v6.1.1 (cập nhật mọi chỗ ghi v5.4.2). Lưu log build, kích thước và SHA256 binary vào run `<ts>_TOOL_CHECK_fw_build` có manifest. Không commit thư mục `build/` (thêm `.gitignore` cục bộ nếu cần).
3. Chạy lại `python experiments/tools/check_bench.py` sau khi sửa.
4. Cập nhật `reports/handoff/wave1_bench-fw.md` (thêm mục lượt 2), commit.
Phạm vi ghi: `firmware/`, `experiments/tools/`, `experiments/README.md`, `reports/handoff/`.
