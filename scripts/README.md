# Kiểm workspace

| Tệp | Vai trò |
|---|---|
| [`check_workspace.py`](check_workspace.py) | Kiểm cấu trúc, quan hệ Fs/BCLK, miền tần số, hash nguồn đã tải, commit OMES và khả năng tìm công cụ |

Chạy bằng Python 3.10 từ checkout chính đã chuẩn bị dữ liệu và các thư mục cục bộ theo [catalog](../references/README.md) và danh sách `REQUIRED_PATHS` trong script. Kiểm trên worktree hoặc bản clone mới có thể dừng sớm khi thiếu thư mục local. Script đọc [cấu hình Phase 1](../configs/phase1.json) và catalog nguồn, ghi kết quả ra console.

```powershell
python scripts/check_workspace.py
```

Dòng `TOOL_CHECK` xác nhận phần cấu trúc và hash mà script kiểm. Dòng `OPEN` cho biết catalog hoặc môi trường còn điểm mở. Đối chiếu nguồn bổ sung ở handoff mới vì catalog kiểm tra theo trạng thái đã đăng ký. [Log thiết lập](../reports/evidence/setup_20261128/README.md) · [Quy cách đầu ra](../docs/02_output_contract.md)

## Hồi quy V2

Chạy từ gốc worktree V2 bằng Windows PowerShell 5.1. Dự trù khoảng 15 phút, có thể hơn 20 phút tùy máy và thời gian build. Giữ `HEAD` cố định trong suốt lượt chạy. Runner kiểm commit nguồn trong các manifest con và so lại `HEAD` khi kết thúc. [regress_v2.ps1](regress.ps1) · [Thời gian các lượt tham chiếu](../reports/handoff/v2_w5-regress-all.md)

```powershell
powershell.exe -NoProfile -File .\scripts\regress_v2.ps1
```

Run mới ở `E:/PROJECTS/ong_nghe_dien_tu/runs/<UTC>_REGRESS_V2/`. Xem `summary.csv` để tra trạng thái và thời gian từng bước. `manifest.json` lưu SHA nguồn, log, hash và đường dẫn manifest con. Mã thoát `0` cho `PASS`, `1` cho `FAIL`, `2` cho `BLOCKED`. Với `-SkipAdapter`, nếu các bước còn lại đạt, kết quả là `CONDITIONAL` với mã `0`. [Chi tiết hồi quy](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md#regression-một-lệnh)
