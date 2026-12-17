# Kiểm workspace

| Tệp | Vai trò |
|---|---|
| [`check_workspace.py`](check_workspace.py) | Kiểm cấu trúc, quan hệ Fs/BCLK, miền tần số, hash nguồn đã tải, commit OMES và khả năng tìm công cụ |

Chạy bằng Python 3.10 từ checkout chính đã chuẩn bị dữ liệu và các thư mục cục bộ theo [catalog](../references/README.md) và danh sách `REQUIRED_PATHS` trong script. Kiểm trên worktree hoặc bản clone mới có thể dừng sớm khi thiếu thư mục local. Script đọc [cấu hình Phase 1](../configs/phase1.json) và catalog nguồn, ghi kết quả ra console.

```powershell
python scripts/check_workspace.py
```

Dòng `TOOL_CHECK` xác nhận phần cấu trúc và hash mà script kiểm. Dòng `OPEN` cho biết catalog hoặc môi trường còn điểm mở. Đối chiếu nguồn bổ sung ở handoff mới vì catalog kiểm tra theo trạng thái đã đăng ký. [Log thiết lập](../reports/evidence/setup_20261128/README.md) · [Quy cách đầu ra](../docs/02_output_contract.md)

## Hồi quy

Chạy từ gốc repo bằng Windows PowerShell 5.1, khoảng 15–20 phút. Giữ `HEAD` cố định trong lượt chạy; runner kiểm commit nguồn trong manifest con và so lại `HEAD` khi kết thúc. [regress.ps1](regress.ps1)

```powershell
powershell.exe -NoProfile -File .\scriptsegress.ps1
```

| Bước | Kiểm |
|---|---|
| `dsp`, `bench_v1`, `bench_v2` | DSP tổng hợp, công cụ bench host |
| `esp_idf`, `fw_ics43434`, `fw_pcm1808`, `battery_*` | Build ESP-IDF hai preset, logic VBAT 54/54 |
| `schematic_v1`, `schematic_v2` | Hồi quy generator (case `rc_reset`, `v2_main`) |
| `schematic_v3_dual`, `schematic_analog` | Main dual hiện hành và cartridge A1: ERC, netlist, PDF |
| `adapter` | CAD adapter A-D/A-A/B2 + kiểm độc lập |

Run mới ở `E:/PROJECTS/ong_nghe_dien_tu/runs/<UTC>_REGRESS/`, xem `summary.csv` và `manifest.json`. Mã thoát `0` PASS, `1` FAIL, `2` BLOCKED. `-SkipAdapter` cho kết quả `CONDITIONAL` nếu các bước còn lại đạt.
