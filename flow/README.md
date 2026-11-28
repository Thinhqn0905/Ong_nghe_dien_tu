# Điều phối worker

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [`wave1/launch.ps1`](wave1/launch.ps1) | Đọc quy tắc chung và brief, chạy Codex trong worktree của gói |
| [`wave1/COMMON.md`](wave1/COMMON.md), [`wave3/COMMON.md`](wave3/COMMON.md) | Phạm vi ghi, vị trí nguồn local và yêu cầu bàn giao của mỗi wave |
| [`wave3/WAVE3_BRIEF.md`](wave3/WAVE3_BRIEF.md), [`wave3/docs.md`](wave3/docs.md) | Phân công Wave 3 và brief của gói docs |
| [`install_esp_idf.ps1`](install_esp_idf.ps1) | Cài ESP-IDF v6.1.1 và toolchain ESP32-S3 trên ổ E |

Coordinator chuẩn bị profile Codex, brief và worktree tại `E:/PROJECTS/ong_nghe_wt/<gói>`. Lệnh cho gói `fig5` của Wave 1 chạy từ gốc repo trên Windows có Codex CLI và profile `.codex-A`.

```powershell
.\flow\wave1\launch.ps1 -Profile .codex-A -Pkg fig5
```

Tham số `-Wave` chọn thư mục brief, mặc định là `wave1`. `-Brief` dùng khi tên tệp brief khác tên gói. Launcher đọc brief từ checkout chính `E:/PROJECTS/ong_nghe_dien_tu` và ghi log cùng tệp `.last.md` dưới `runs/_<wave>_logs/`. Wave 3 dùng profile default cho gói docs.

Worker tự kiểm theo brief, ghi run và [handoff](../reports/handoff), rồi commit file trong phạm vi. Coordinator kiểm lại, xử lý tích hợp và cập nhật trạng thái chung (`STATUS.md`, local) cùng [quyết định](../decisions/DECISIONS.md). Bằng chứng và các blocker được giữ theo từng gói và test ID. Xem quy tắc phiên (`Instruction/README.md`, local) và [bảng thư mục ở README gốc](../README.md).
