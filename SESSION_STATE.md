# Bàn giao phiên thiết lập

- Dùng cấu trúc `AGENTS.md`, `CLAUDE.md`, `.claude/rules`, `Instruction`, `STATUS.md`, `SESSION_STATE.md`, `flow` và `reports/evidence` theo repo mẫu `E:/ResearchOnWork/multisingal_accelerator`, HEAD `0b2278a` lúc đối chiếu. Chuyển thể quy tắc phiên và provenance cho dự án ống nghe.
- Đề bài gốc lưu nguyên bản v0.1. Mở `decisions/DECISIONS.md` cho cập nhật bộ công cụ, mã mô phỏng và phase.
- `references/downloads.json` ghi lần tải, hash và lỗi. `configs/phase1.json` ràng buộc baseline dùng chung và commit OMES.
- Máy báo registry LTspice 24.0.12 trỏ đến `D:/AnalogDesign/LTspice.exe`. Đường dẫn đó vắng. Khi chạy nhóm SIM điện cần bind tới executable hoạt động.
- Nhận task implementation từ người dùng. Bắt đầu DSP01 trong `simulation/python/` và `simulation/matlab/` theo đặc tả. Ghi kết quả mới ở `runs/` và cập nhật status.
