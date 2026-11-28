# Kiểm workspace

| Tệp | Vai trò |
|---|---|
| [`check_workspace.py`](check_workspace.py) | Kiểm cấu trúc, quan hệ Fs/BCLK, miền tần số, hash nguồn đã tải, commit OMES và khả năng tìm công cụ |

Chạy bằng Python 3.10 từ checkout chính đã chuẩn bị dữ liệu và các thư mục cục bộ theo [catalog](../references/README.md) và danh sách `REQUIRED_PATHS` trong script. Kiểm trên worktree hoặc bản clone mới có thể dừng sớm khi thiếu thư mục local. Script đọc [cấu hình Phase 1](../configs/phase1.json) và catalog nguồn, ghi kết quả ra console.

```powershell
python scripts/check_workspace.py
```

Dòng `TOOL_CHECK` xác nhận phần cấu trúc và hash mà script kiểm. Dòng `OPEN` cho biết catalog hoặc môi trường còn điểm mở. Đối chiếu nguồn bổ sung ở handoff mới vì catalog kiểm tra theo trạng thái đã đăng ký. [Log thiết lập](../reports/evidence/setup_20261128/README.md) · [Quy cách đầu ra](../docs/02_output_contract.md)
