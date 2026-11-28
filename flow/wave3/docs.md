# Gói `docs` — profile default — README cho từng folder + README gốc

Người dùng yêu cầu (workflow /documentation, Phase 5 README/Getting started + Phase 3 sơ đồ kiến trúc): viết doc cho từng folder và README gốc phù hợp, rồi coordinator push.

## Phạm vi
Viết hoặc cập nhật `README.md` cho: `configs/`, `decisions/`, `docs/`, `dsp/`, `experiments/` (cập nhật), `firmware/`, `flow/` (cập nhật), `hardware/` (README tổng, trỏ tới `handoff/`, `schematic/`), `mechanical/`, `reports/`, `requirements/`, `scripts/`, `simulation/` (cập nhật), `simulation/python/`, `simulation/matlab/`, `Instruction/`, `app/` (ghi rõ phase cuối, chưa có code), `runs/` (chỉ nói trong README gốc: local, gitignore, cấu trúc run ID — không tạo file trong runs/), và **README gốc** `README.md`.
**Không sửa**: `hardware/schematic/**` và `simulation/ltspice/**` (Codex-A, Codex-C đang ghi), `references/README.md` (chỉ đọc), `hardware/handoff/**` (chỉ trỏ link), `STATUS.md`, `SESSION_STATE.md`, `decisions/DECISIONS.md` nội dung (README của decisions chỉ giải thích cách đọc).

## Nội dung mỗi README (ngắn, tiếng Việt, đúng thực tế)
- Mục đích folder; bảng file/thư mục con chính và vai trò; entry point + lệnh chạy thật (copy đúng từ handoff/code, đã thử chạy được hoặc ghi rõ cần công cụ gì); input/output; mức bằng chứng hiện tại; liên kết tới handoff/run/decision liên quan; điểm còn mở.
- KHÔNG bịa: mọi lệnh, đường dẫn, số liệu phải lấy từ file thật trong repo (STATUS, handoff trong `reports/handoff/`, code). Nếu không chắc, ghi "xem <file>" thay vì đoán.
- README gốc: tổng quan dự án, sơ đồ kiến trúc hệ thống bằng Mermaid (FT-801 → adapter → INMP441 → I²S → ESP32-S3 → UART/USB → host; nguồn 3×AA/USB → AP2112 → 3V3; supervisor TL431+LM393 → EN; BLE/APP phase cuối), bản đồ thư mục, trạng thái Phase 1 tóm tắt (trỏ STATUS.md), cách bắt đầu (cài Python deps `simulation/python/requirements.txt`, `python scripts/check_workspace.py`, ESP-IDF v6.1.1 qua `flow/install_esp_idf.ps1`, LTspice/MATLAB/KiCad đường dẫn), quy trình làm việc với worker (`flow/wave1/launch.ps1`, worktree, handoff), mức bằng chứng, nơi lấy bàn giao phần cứng (branch `hardware/v1-handoff`).

## Tự kiểm
- Chạy thử mọi lệnh "cách chạy" ghi trong README (lệnh nhẹ; lệnh nặng như LTspice suite/ESP-IDF build chỉ kiểm cú pháp/đường dẫn tồn tại) và ghi kết quả vào handoff.
- Kiểm mọi link tương đối trong các README trỏ tới file tồn tại (viết script nhỏ kiểm link Markdown, chạy và ghi kết quả). Render Mermaid không bắt buộc nhưng cú pháp phải hợp lệ (kiểm bằng mắt).

Phạm vi ghi: các README nêu trên, `reports/handoff/`. Handoff: `reports/handoff/wave3_docs.md`.
