# Bàn giao Wave 0 · Audit V1 và kiến trúc V2

**Task ID / Branch / Commit** — `w0-audit` · `v2w/w0-audit`. Baseline nguồn đã chạy `4d4ab228670fd5f9d9f0939013f9f76e0811011b`. SHA commit bàn giao lấy bằng `git log -1 --format=%H -- reports/handoff/v2_w0-audit.md` trên branch này.

## Mục tiêu

Xác lập baseline tái lập cho INMP441 V1, rà giao diện V2 với ICS-40730, giao phụ thuộc và các quyết định cần coordinator duyệt cho Wave 1.

## Đầu vào và phiên bản nguồn

- Master §1–4, §15–16; `flow/v2/w0-audit.md` và `COMMON.md` ở repo chính; D15–D36 tại baseline; output contract, handoff V1, STATUS, SESSION_STATE và Evidence_Integrity tại `E:/PROJECTS/ong_nghe_dien_tu`. [Spec](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Hợp đồng đầu ra](../../docs/02_output_contract.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md).
- WROOM v1.8, ESP32-S3 v2.2, INMP441 DS-INMP441-00 Rev. 1.1, AP2112 và tài liệu Matsuyoshi FT-801 từ kho nguồn local. Đã kiểm chữ ký `%PDF` và SHA256. ICS-40730 DS-000139 Rev. 1.1, danh mục EOL TDK, PCM1808 SLES177B và hướng dẫn I²S v6.1.1 được đối chiếu trực tuyến ngày 2026-11-29 (UTC+7). [Nguồn theo từng claim kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md) · [SHA256 nguồn local](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/replay_comparison.json>).

## Lệnh đã chạy và phiên bản công cụ

Từ gốc worktree, với PowerShell mới. Hai run firmware dùng đường dẫn `-B` và `SDKCONFIG` mới. Lệnh phiên bản từng công cụ và giá trị thực tế nằm trong baseline. [Baseline và phiên bản](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md).

```powershell
git rev-parse v2/dual-path
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 experiments/tools/check_bench.py
py -3.10 simulation/python/dsp01/dsp01.py --case w0_regression_a
py -3.10 hardware/schematic/main/verify.py --case rc_reset
py -3.10 simulation/ltspice/tools/run.py SMOKE
```

Lượt B lặp toàn bộ, đổi DSP01 thành `--case w0_regression_b` và thêm `--repeat-of <run schematic A>` cho verify KiCad. Python 3.10.11 gọi MATLAB R2025a Update 1 (Signal 25.1), KiCad 10.0.8 và LTspice 24.0.12. FreeCAD 1.1.4 được kiểm phiên bản và xem lại hai preview CAD V1.

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
$env:PYTHONIOENCODING = 'utf-8'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'
$fw = 'firmware/capture_i2s'
$stamp = [datetime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
$run = "E:/PROJECTS/ong_nghe_dien_tu/runs/${stamp}_V2W0_FW_manual"
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
python $idf --version
python $idf -C $fw -B "$run/build" -D "SDKCONFIG=$run/sdkconfig" set-target esp32s3 build
gcc -std=c11 -Wall -Wextra -Werror -pedantic -I "$fw/main" -I "$run/build/config" `
  "$fw/main/battery_state.c" "$fw/tests/check_battery_state.c" -o "$run/battery_state.exe"
& "$run/battery_state.exe"
python -m esptool --chip esp32s3 image-info "$run/build/capture_i2s.bin"
```

Run audit giữ `reproduce-fw.ps1`, `reproduce-host.ps1`, `check_replays.py` và `render_review.py`, kèm log tên run, phiên bản, probe cấu hình và artifacts. [Manifest tổng](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/manifest.json>).

## Tệp bàn giao và đường dẫn bằng chứng

| Tài liệu | Nội dung |
|---|---|
| [00 Baseline và scope](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md) | SHA, phiên bản, 10 manifest run, kết quả V1, nguồn DSP và bảng reuse. |
| [01 Kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md) | Dual-path, raw native → DSP → PCM16, nguồn/clock, pin map và ứng viên MCLK. |
| [02 Đề xuất quyết định](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/02_decision_register.md) | D-V2-01…07 và D22/D23/D24/D30 đã được thay thế. |
| [03 Đồ thị công việc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/03_task_graph.md) | Phụ thuộc A–E, điều kiện cho ICD, bench, phantom và blocker hiện tại. |

Manifest tổng trỏ đến log, binary, CSV, raw mô phỏng, PDF/PNG, ba render Mermaid và ảnh review schematic/CAD. Hậu kiểm tính lại hash input/output của hai run KiCad (54 mục/lượt), DSP01 (14 mục/lượt), `check_bench` (124 mục/lượt) và smoke (25 mục/lượt). [So sánh A/B và hash chi tiết](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/replay_comparison.json>).

## Kết quả

- **PASS · FIRMWARE_BUILD.** Hai build sạch ESP32-S3, app 224.016 byte/lượt và `image-info` đọc đúng ESP32-S3. Hai ảnh chỉ khác 67 byte ở thời gian build, SHA ELF, checksum và digest ảnh; cấu hình sinh trùng hash.
- **PASS · SYNTHETIC_TEST.** GCC chạy 54/54 bước trong 10 ca ở mỗi lượt. Pipeline host có 25 dòng giống nhau khi bỏ đường dẫn run, gồm 24 PASS và một `BLOCKED` đúng kỳ vọng cho SNR tại `P_on = P_noise`.
- **PASS · MODEL_SIM.** DSP01 khớp Python–MATLAB trong 3,55×10⁻¹⁵ dB, dưới giới hạn 0,01 dB. 7.332 dòng gain và ảnh PNG trùng hai lượt.
- **PASS · ERC/netlist.** 0 lỗi và 0 cảnh báo; 25 net, 29 no-connect; 8/8 trang PNG hai lượt trùng hash. Tám tệp source tái sinh trùng SHA với tám tệp theo dõi. Chú thích trang VBAT còn chờ đồng bộ D36.
- **CONDITIONAL / PENDING_HARDWARE / PENDING_PROCUREMENT.** Giữ case SIM02 RC slow ramp FAIL và SIM05 thermal FAIL lịch sử. Chưa có mẫu, phép đo V2 hoặc xác nhận nguồn đặt ICS-40730/carrier. [Blocker theo đầu mối](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/03_task_graph.md).

## Phạm vi bằng chứng

`FIRMWARE_BUILD` áp dụng cho image ESP32-S3. `SYNTHETIC_TEST` áp dụng cho state machine và fixture software. `MODEL_SIM` áp dụng cho DSP01. KiCad và LTspice smoke chỉ kiểm công cụ, source và khả năng tái lập theo tiêu chí của từng run. `DESIGN_ASSUMPTION` áp dụng cho kiến trúc, interface và pin đề xuất. `BENCH_MEASURED` và `PHANTOM_MEASURED` còn chờ G0–G3.

## Giới hạn và giả định

Ngân sách VBAT 117,1 mV tại 4,0 V/30 ms và biên nhiệt AP2112 là tính toán theo điều kiện D36/C06. Thiếu ramp nguồn, dòng/nhiệt thực, hiệu chuẩn ADC, xác nhận clock/packing, kích thước ống/board và phép thử kín. Dữ liệu PhysioNet/KAUH dùng cho replay; ICBHI vẫn `BLOCKED`. Sourcing và yêu cầu học phần cần A/owner xác nhận. [V1 và điều kiện kiểm](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md) · [Blocker](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/03_task_graph.md).

## Ảnh hưởng V1 và giao diện dùng chung

Diff bàn giao gồm bốn tài liệu Wave 0 và handoff. D28 pin map digital, D31–D36 và UART V1 tiếp tục làm baseline so sánh. Profile D sẽ giữ raw native cho cả hai backend và đưa tín hiệu về mono 16 kHz trước DSP; PCM16 ở bước xuất. GPIO8 và GPIO18 là ứng viên MCLK, cần chọn sau khi xác định ADC và rà ICD với A/C/D/E. [Kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md).

## Quyết định mở và bước tiếp theo

Coordinator rà và ghi D-V2-01…07 nếu duyệt. Chạy song song A sourcing, B dựng DSP, C topology, D interface và E cơ khí theo phụ thuộc. Giao owner xác nhận học phần và ngoại lệ sourcing nếu cần. Trước khi phát hành schematic, giao gói schematic cập nhật sheet `06_Battery_Monitor` và `generate.py` sang 30 ms, cùng giả định trong `verify.py` cho case `rc_reset`. Các điểm lệch nằm ở chú thích. [Sổ đề xuất](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/02_decision_register.md) · [Đồ thị phụ thuộc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/03_task_graph.md).

## Tự kiểm

| Checklist / nguy cơ sai | Kiểm tra và kết quả |
|---|---|
| §2/§4 · Build nhầm target hoặc tái dùng `sdkconfig` cũ | Hai thư mục build trống với `set-target esp32s3`, hai image-info đúng header và 8 MB flash. `sdkconfig`, header và binary size được so lại. |
| D31–D36 · Nhầm ngưỡng, giá trị cầu chia hoặc delay cũ | Đọc header sinh và test C quanh 3.999/4.000/4.100/4.101 mV, thử debounce, hồi từ WARN và STOP khi ADC lỗi. 160 kΩ/51 kΩ, 30 ms và brownout level 3 đúng ở build. R11/R12/C10 và EN đúng ở netlist/render. Phát hiện chú thích sheet 7 ghi ≥20 ms. SoC v2.2 Bảng 2-8/5-6, WROOM v1.8 Bảng 3-1 và Espressif ADC/CHIP_PU checklist là nguồn pin, dải ADC và mốc khởi động. [Espressif checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html). |
| §3–4 · MCLK đè lên strap, LED hoặc Octal PSRAM | WROOM v1.8 Bảng 1-1, Fig. 3-1, Bảng 3-1 chú thích b, Bảng 4-1 và §4: kiểm GPIO0/3/45/46, 35–37, pad USB/UART/EN. U1 pad 12 và 11 đều no-connect ở V1. GPIO7 có đề xuất LED nên dùng GPIO8/18 làm ứng viên. [WROOM v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). |
| §3 · Sai bit packing hoặc bội MCLK | INMP441 Rev. 1.1 tr. 11–12, Fig. 6–10: đối chiếu I²S 24 bit, 64 BCLK/frame, slot trái L/R thấp. Đọc code capture và kết quả fixture 1 kHz/30 s. Kiểm riêng PCM1808 Rev. B §7.3.2–7.3.5, Bảng 1–3 và IDF I²S v6.1.1 cho ví dụ 64 BCLK, MCLK 256×Fs và ràng buộc 48 BCLK tại 384×Fs. Clock và pack board chờ LA. [Kiến trúc và datasheet](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md). |
| §4/§16 · Gán nhầm dataset hoặc nâng mô hình thành phép đo | Đọc WAV header, SHA256 của 5 PhysioNet và 8 KAUH, ZIP, bảng nhãn và 4 WAV tổng hợp. INMP441 Rev. 1.1 Fig. 5 tr. 9 và tr. 13 giới hạn diễn giải cutoff. IC analog theo DS-000139 Rev. 1.1 tr. 1, 5, 8–9; gate mua dựa EOL và khả năng đặt thực. G0–G4 vẫn mở. |
| §4/§15 · Sai bố cục hoặc ẩn trang khi export | Render và xem 8 trang schematic, kiểm 8 SHA PNG trùng ở lượt B, xem cả PDF/PNG DSP01 A/B và smoke A/B, ba Mermaid và hai preview adapter V1. Kiểm nhãn, đầu nối, nguồn, dấu tiếng Việt, trục và legend. [Thư mục review](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/review-final/>). |
| §2/§15–16 · Mất bằng chứng khi chạy lại hoặc vượt phạm vi | Mỗi entry point chạy hai thư mục mới. So metrics, SHA256 và source như trên. Lịch sử Rev.D/RC và các ca thermal FAIL được giữ. Rà danh sách 5 file diff trước commit. |
