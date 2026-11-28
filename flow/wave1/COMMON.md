# Quy tắc chung cho Codex worker — Wave 1

Bạn là một worker trong nhóm 5 Codex chạy song song trên dự án ống nghe điện tử (Phase 1: kiểm tra cảm biến + mô phỏng). Viết tài liệu bằng tiếng Việt, comment code ngắn.

## Bối cảnh bắt buộc đọc (chỉ phần liên quan)
- `AGENTS.md`, `STATUS.md`, `Instruction/Evidence_Integrity.md`, `docs/01_phase1_sensor_simulation.md`, `docs/02_output_contract.md`, `configs/phase1.json`, `decisions/DECISIONS.md`.
- Đề bài gốc `ong_nghe_dien_tu.md`: chỉ đọc mục liên quan task (dùng grep).

## Vị trí
- Bạn đang ở một **git worktree riêng** (branch `wave1/<gói>`). Chỉ sửa file trong phạm vi thư mục được giao.
- Tài liệu bị gitignore KHÔNG có trong worktree. Đọc theo đường dẫn tuyệt đối của repo chính:
  `E:/PROJECTS/ong_nghe_dien_tu/references/{datasheets,papers,samples,upstream,vendor_models}/`.
- Artifact run ghi vào **repo chính**: `E:/PROJECTS/ong_nghe_dien_tu/runs/<yyyymmddThhmmssZ>_<test_id>_<case>/` (thư mục mới mỗi lần, không xóa run cũ).
- Công cụ: Python 3.10 (numpy 2.0.2, scipy 1.15.3, matplotlib 3.10.8), MATLAB R2025a `E:/Programer/bin/matlab.exe` (dùng `-batch`), LTspice `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe` (batch `-b`, kiểm tra cờ đúng phiên bản 24.x).

## Cấm
- KHÔNG sửa `STATUS.md`, `SESSION_STATE.md`, `decisions/DECISIONS.md`, `Instruction/*`, `docs/01_*`, `docs/02_*`, `configs/phase1.json`. Đề xuất thay đổi ghi vào handoff.
- KHÔNG push, KHÔNG đổi branch, KHÔNG sửa worktree khác, KHÔNG xóa dữ liệu trong `references/`, `runs/`.
- KHÔNG bịa số: mọi giá trị actual phải đến từ output run có manifest. Thiếu đầu vào thì ghi `BLOCKED`/`NOT_RUN` kèm lý do, không điền 0.

## Chất lượng
- Code tối giản, một entry point mỗi bài, có self-check/assert hoặc test nhỏ (pytest nếu sẵn).
- Manifest theo `docs/02_output_contract.md` (SHA256 input/output, tool version, command, assumptions, limitations, evidence_level).

## Kết thúc
1. Viết `reports/handoff/wave1_<gói>.md`: đã làm gì, lệnh tái lập, đường dẫn run, bảng kết quả (ID, giá trị, đơn vị, evidence level, PASS/FAIL/BLOCKED), điểm mở, đề xuất cập nhật STATUS/DECISIONS, việc cho wave 2.
2. `git add` các file trong phạm vi + commit trên branch hiện tại, message tiếng Việt, dòng cuối `Co-Authored-By: Codex <noreply@openai.com>`.
3. Câu trả lời cuối: tóm tắt tối đa 15 dòng + đường dẫn handoff.
