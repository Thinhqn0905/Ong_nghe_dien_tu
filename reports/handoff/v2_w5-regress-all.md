# Bàn giao Wave 5 · Regression một lệnh

## Task ID / Branch / Commit

`w5-regress-all` · profile default · `v2w/w5-regress-all`. Baseline tích hợp `a456b0eefa74a153e24f83e68625cca0a7083702`, trùng `v2/dual-path` khi khởi chạy cả hai lượt. Commit bàn giao tra bằng `git log -1 --format=%H -- reports/handoff/v2_w5-regress-all.md`. Manifest tổng ghi cả SHA baseline và SHA256 runner đã chạy.

## Goal

Chạy các kiểm tra release V2 bằng một lệnh PowerShell 5.1, giữ log và manifest theo lượt, trả mã thoát để coordinator dùng trước khi push. [Master V2 §1–3, §8.2, §15–16](../../docs/design/MASTER_PROMPT_V2.md) · [Hướng dẫn sử dụng](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md#regression-một-lệnh)

## Inputs and source revisions

- Git baseline chứa bản sửa schematic analog kiểm thêm tám chân connector theo ICD. D31/D32/D35/D36 chi phối cấu hình kiểm pin và reset. D-V2-08/09 chi phối AFE/PCM1808 và chân clock. D-V2-10 để ngưỡng vận hành analog mở. [Quyết định](../../decisions/DECISIONS.md) · [Handoff schematic](v2_w2-sch-analog-fix.md)
- DSP nạp `simulation/python/ana_dsp/afe_profile.json` theo mặc định. Hai preset thêm lựa chọn backend vào `sdkconfig.defaults` dùng chung. Manifest con lưu hash của cấu hình và các nguồn đã dùng theo từng trình kiểm. [Hợp đồng DSP](../../docs/design/dsp/regression_contract.md) · [Lần đối chiếu độc lập Wave 2](v2_w2-xcheck-compare.md)
- Hai trình kiểm schematic đọc PDF và thư viện KiCad cục bộ. Analog so chữ ký `%PDF` và SHA256 của ICS-40730 DS-000139 Rev. 1.1, MCP6022 DS20001685F và PCM1808 SLES177B theo catalog. [Catalog nguồn AFE](../../docs/design/afe/sources.json) · [Quy cách bằng chứng](../../docs/02_output_contract.md)

## Commands executed / tool versions

```powershell
powershell.exe -NoProfile -File .\scripts\regress_v2.ps1
powershell.exe -NoProfile -File .\scripts\regress_v2.ps1
```

Windows PowerShell 5.1, Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, pytest 9.1.1 và pyserial 3.5. Firmware dùng ESP-IDF v6.1.1, Xtensa GCC 15.2.0, esptool 5.7.0 và GCC host MinGW 6.3.0. Schematic dùng KiCad 10.0.8, Poppler 24.04.0 và PyMuPDF 1.28.2. Adapter dựng bằng FreeCAD 1.1.4 và render bằng Python hệ thống. Bảng lệnh và log từng tiến trình có trong manifest tổng.

## Artifacts and evidence paths

| Lượt | Tổng hợp | Manifest |
|---|---|---|
| A · `20261128T183315Z_REGRESS_V2` | [summary.csv](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183315Z_REGRESS_V2/summary.csv>) | [manifest.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183315Z_REGRESS_V2/manifest.json>) |
| B · `20261128T183407Z_REGRESS_V2` | [summary.csv](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183407Z_REGRESS_V2/summary.csv>) | [manifest.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183407Z_REGRESS_V2/manifest.json>) |

Các bản build, `sdkconfig`, log, test pin và bản dựng FreeCAD nằm trong thư mục bước. Manifest tổng dẫn tới manifest con của DSP, hai bộ bench và hai schematic, kèm SHA256. Các lượt chẩn đoán trên baseline trước khi merge schematic được giữ lại kèm lý do dừng. [Lịch sử lượt chẩn đoán](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182254Z_REGRESS_V2/review/superseded.json>)

Trong khi A/B chạy, `v2/dual-path` tích hợp commit `72f3a93073892e62b4768d66131ba820cac234e7` với thay đổi trình kiểm schematic. Tôi chạy lại riêng hai entry point CAD từ checkout tích hợp ở commit đó. Cả hai PASS, ERC 0 lỗi/0 cảnh báo. Analog lên 20 net, 41 linh kiện và 6 ca cài lỗi sau khi thêm ba điện trở strap 10 kΩ. Đã xem tám trang V1, bốn trang analog và ảnh footprint của lượt bổ sung. [Manifest kiểm bổ sung](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T184648Z_REGRESS_V2_CAD_latest/manifest.json>) · [Handoff thay đổi phần cứng](<E:/PROJECTS/ong_nghe_dien_tu/reports/handoff/v2_w2-main-v2.md>)

## Results

**Hai lượt PASS 11/11, mã thoát 0.** Thời gian toàn lượt A là 20 phút 09 giây và lượt B là 20 phút 39 giây trên máy chạy.

| Bước | A | B | Kết quả đối chiếu |
|---|---:|---:|---|
| DSP | PASS · 5,624 s | PASS · 38,629 s | 6/6 checkpoint, 24/24 pytest. Cùng profile AFE mặc định, CSV và hai WAV cùng SHA256. |
| Bench V1 | PASS · 13,898 s | PASS · 40,770 s | 25 metric khớp. Ca SNR bằng công suất giữ BLOCKED theo kỳ vọng. |
| Bench V2 PCM1808 | PASS · 203,088 s | PASS · 201,830 s | 21 ca khớp, gồm 6 PASS, 5 FAIL, 4 BLOCKED và 6 CONDITIONAL theo kỳ vọng của bộ kiểm. |
| ESP-IDF | PASS · 54,595 s | PASS · 38,020 s | Kích hoạt được v6.1.1 trên PowerShell 5.1. |
| Build INMP441 | PASS · 384,481 s | PASS · 322,389 s | Ảnh ESP32-S3 223.280 byte. |
| Pin INMP441 | PASS · 1,131 s | PASS · 1,073 s | 54/54 bước trong 10 ca mỗi lượt. |
| Build PCM1808 | PASS · 442,786 s | PASS · 442,035 s | Ảnh ESP32-S3 223.296 byte. |
| Pin PCM1808 | PASS · 0,881 s | PASS · 1,033 s | 54/54 bước trong 10 ca mỗi lượt. |
| Schematic V1 `rc_reset` | PASS · 22,216 s | PASS · 67,508 s | ERC 0 lỗi/0 cảnh báo, 25 net, 29 NC, 8 trang. |
| Schematic analog V2 | PASS · 28,498 s | PASS · 54,005 s | ERC 0 lỗi/0 cảnh báo, 17 net, 38 linh kiện, 8 chân ICD, 4 ca cài lỗi, 4 trang và footprint trên baseline A/B. |
| Adapter V2 | PASS · 51,035 s | PASS · 28,407 s | Mỗi đường âm có một solid đầu dò và giao thể tích 0 mm³. Bốn ảnh và số liệu CAD cùng SHA256. |

`sdkconfig` và header trùng SHA256 theo preset, bốn CSV test pin trùng SHA256. Hai ảnh INMP441 khác 67 byte và hai ảnh PCM1808 khác 69 byte trong vùng metadata ảnh và checksum/digest. Netlist V1 khớp sau khi bỏ metadata thiết kế thay đổi theo run. Netlist analog khớp ở danh sách net và chân. [Hậu kiểm A/B và SHA256](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183315Z_REGRESS_V2/review/comparison.json>)

## Scope of evidence

`SYNTHETIC_TEST` cho DSP, bench host và bộ vector pin. `FIRMWARE_BUILD` cho ảnh ESP32-S3. PASS CAD áp dụng cho ERC, netlist, render và hình học danh nghĩa; cấu hình cơ khí vẫn ở mức `DESIGN_ASSUMPTION`. Gate đo điện, clock/packing thật, độ kín, fit và phantom vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

Runner dùng bộ công cụ và thư mục nguồn local của dự án. Hai trình kiểm bench duy trì các ca lỗi và thiếu dữ liệu có chủ đích. DSP kiểm profile mô hình mặc định và checkpoint tổng hợp. CAD kiểm đường âm trên hình học danh nghĩa. Ngưỡng thử analog D-V2-10, rail 5 V từ pin và procurement ICS-40730 vẫn mở.

## Impact on V1 and shared interface

Kiểm lại firmware digital, fixture host và schematic `rc_reset` theo baseline V1. Hai preset tiếp tục dùng GPIO4/5/6 cho BCLK/WS/DIN. PCM1808 thêm MCLK GPIO8 theo D-V2-09. Test pin dùng header sinh riêng cho từng preset và kiểm cùng cấu hình hiện tại. Cầu chia 160 kΩ/51 kΩ, chờ 30 ms, ngưỡng dừng digital <4,0 V và brownout 2,98 V theo D31/D32/D35/D36. Supervisor rời thuộc lịch sử quyết định. [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [ICD](../../hardware/handoff/08_pin_map_icd.md)

## Open decisions / next step

**Đề xuất D-V2-16, ID do coordinator xác nhận.** Dùng `scripts/regress.ps1` làm kiểm tra trước khi push V2. Lưu manifest cùng commit tích hợp. Giữ mã `1` cho FAIL và `2` cho BLOCKED. Lượt chủ động bỏ FreeCAD có thể qua các bước còn lại với kết quả tổng `CONDITIONAL` và ghi rõ lý do. Nghiệm thu điện và phantom tiếp tục theo checklist phần cứng.

## Tự kiểm

| Yêu cầu | Đối chiếu |
|---|---|
| §1–3, D-V2-01/03 và gói (a)–(b) | Chạy profile AFE mặc định, bench V1 và bench V2 `--case pcm1808`. Kiểm INMP441 DS-INMP441-00 Rev. 1.1 tr. 11–12, Hình 8–10, 24 bit trong khung 64 SCK và hai slot 32 bit. |
| §8.2 và gói (c) | Build `set-target esp32s3`, build, image-info và GCC bằng header của từng preset. So PCM1808 SLES177B tr. 14–17, Bảng 1–3 và Hình 24, với 16 kHz, BCLK 64 Fs, MCLK 256 Fs và I²S 24 bit slave. |
| Gói (d) và D31/D32/D35/D36 | ERC/netlist `rc_reset`, trang reset và cầu chia của V1. So module ESP32-S3-WROOM-1 §4.5, Bảng 4-6 về reset. Giá trị RC và ngưỡng nguồn áp dụng theo quyết định repo và ngân sách ADC. |
| Gói (e) và D-V2-08/09 | ERC, netlist, BOM, pin audit và các ca cài lỗi của analog. So ICS-40730 DS-000139 Rev. 1.1 tr. 8 về single-ended OUT+ với OUT− để hở, tr. 11 Hình 8 về footprint và acoustic port. Đối chiếu clock/pin với PCM1808 tr. 14–17. |
| Gói (f), §15–16 | Đã xem từng trang và ảnh của mỗi lượt, gồm 8 trang V1, 4 trang analog, 1 ảnh footprint và 4 hình FreeCAD. Kiểm bố cục, lề, nhãn pin, đường cắt và chú giải. 17/17 ảnh A/B trùng SHA256. [Tập ảnh hậu kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183315Z_REGRESS_V2/review/>) |

| Cách kết quả có thể sai | Đối chứng |
|---|---|
| Thiếu Python/ESP-IDF mà lệnh báo PASS | Chạy entry point với PATH cô lập. Các bước thiếu công cụ ghi `BLOCKED_TOOLCHAIN`, bước phụ thuộc ghi BLOCKED, tổng thoát 2. |
| Dùng exit 0 làm PASS dù DSP thiếu tham số | Trình kiểm DSP giả lập trả 0 và manifest `CONDITIONAL`. Runner ghi bước DSP BLOCKED và giữ outcome gốc. |
| Nhận manifest cũ hoặc đầu ra chưa hoàn tất | Giả lập manifest có SHA commit sai và một lượt exit 0 thiếu manifest. Cả hai bước đều FAIL. Giả lập lỗi native exit 17 và kiểm mã thoát tổng 1. |
| Dùng chung header, đảo preset hoặc chấp nhận CSV pin thiếu | So macro backend độc quyền, clock/pin, các giá trị D31/D32/D35/D36 và hash header theo preset. GCC kiểm đủ 54 bước trong 10 ca và kết quả actual/expected. |
| Nhầm các ca lỗi chủ đích với lỗi của bộ kiểm | So 25 metric bench V1 và outcome từng ca bench V2 giữa hai lượt. KiCad analog kiểm riêng đảo chân, sai gain và nối OUT− xuống GND. |

[Log và kết quả đối chứng phân loại](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182254Z_REGRESS_V2/review/negative_results.json>)
