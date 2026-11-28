# Quy tắc chung cho Codex worker — Wave 3

Bạn là một worker trong nhóm Codex chạy song song trên dự án ống nghe điện tử. Viết tài liệu bằng tiếng Việt, comment code ngắn. Spec đầy đủ của wave nằm ở `flow/wave3/WAVE3_BRIEF.md` (đọc mục 0, 7, 8 và mục của bạn).

## Bối cảnh
- Đọc: `AGENTS.md`, `STATUS.md`, `SESSION_STATE.md`, `decisions/DECISIONS.md`, `Instruction/Evidence_Integrity.md`, `docs/02_output_contract.md`, handoff liên quan trong `reports/handoff/` và `reports/review/`.
- Bạn ở git worktree riêng `E:/PROJECTS/ong_nghe_wt/<gói>` (branch `wave3/<gói>` hoặc branch được nêu). Chỉ sửa file trong phạm vi được giao.
- Tài liệu bị gitignore đọc từ repo chính: `E:/PROJECTS/ong_nghe_dien_tu/references/{datasheets,papers,samples,upstream,vendor_models}/`. Datasheet mới tải về thì lưu vào đó (kiểm chữ ký `%PDF`, ghi URL + SHA256 trong handoff).
- Run ghi vào `E:/PROJECTS/ong_nghe_dien_tu/runs/<yyyymmddThhmmssZ>_<test_id>_<case>/`, thư mục mới mỗi lần.
- Công cụ: Python 3.10 (numpy/scipy/matplotlib), MATLAB `E:/Programer/bin/matlab.exe`, LTspice `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe` (`-b`), ESP-IDF v6.1.1 (`$env:IDF_TOOLS_PATH='E:\Espressif\tools'; . E:\Espressif\esp-idf-v6.1.1\export.ps1`), KiCad 10 (nếu đã cài: `kicad-cli`).

## Cấm
- KHÔNG sửa `STATUS.md`, `SESSION_STATE.md`, `decisions/DECISIONS.md`, `Instruction/*`, `docs/01_*`, `docs/02_*`, `configs/phase1.json`. Đề xuất ghi trong handoff.
- KHÔNG push, KHÔNG đổi branch, KHÔNG sửa worktree khác, KHÔNG xóa dữ liệu trong `references/`, `runs/`.
- KHÔNG bịa số; KHÔNG tự nâng mức bằng chứng; thiếu đầu vào → BLOCKED/PROVISIONAL kèm lý do. Không xóa case FAIL cũ.
- Thay đổi cảm biến chính, MCU, topology nguồn hoặc phạm vi → chỉ đề xuất trong handoff, không tự làm.

## Kết thúc
1. Tự kiểm kết quả, rồi viết `reports/handoff/wave3_<gói>.md`: đã làm gì, lệnh tái lập, đường dẫn run, bảng kết quả (ID, giá trị, đơn vị, mức bằng chứng, trạng thái), điểm mở, đề xuất cập nhật STATUS/DECISIONS, việc tiếp theo.
2. `git add` file trong phạm vi + commit, message tiếng Việt, dòng cuối `Co-Authored-By: Codex <noreply@openai.com>`.
3. Câu trả lời cuối: tóm tắt tối đa 15 dòng + đường dẫn handoff.
