# Baseline V1 và phạm vi Wave 0

## Regression một lệnh

Từ gốc checkout V2, chạy bằng Windows PowerShell 5.1 trước khi push hoặc để kỹ sư tái lập:

```powershell
powershell.exe -NoProfile -File .\scripts\regress_v2.ps1
```

Lệnh chạy tuần tự DSP với `afe_profile.json` mặc định, hai kiểm tra bench tổng hợp, build ESP32-S3 và test pin GCC cho từng preset, kiểm ERC/netlist schematic V1 `rc_reset` và analog V2, rồi dựng và render adapter FreeCAD. Có thể thêm `-SkipAdapter` để bỏ bước FreeCAD theo yêu cầu. Build và `sdkconfig` của hai preset nằm riêng trong run.

Run mới nằm ở `E:/PROJECTS/ong_nghe_dien_tu/runs/<UTC>_REGRESS_V2/`. Xem `summary.csv` để tra PASS/FAIL/BLOCKED và thời gian từng bước. `manifest.json` ghi commit, lệnh, log, SHA256 và đường dẫn manifest con do các trình kiểm hiện hữu ghi trong `runs/`. Mã thoát `0` khi các bước được yêu cầu đều PASS, `1` khi có FAIL và `2` khi có bước BLOCKED ngoài yêu cầu bỏ adapter. Khi dùng `-SkipAdapter` và các bước còn lại đều PASS, kết quả tổng là `CONDITIONAL`, mã thoát `0`.

Lệnh kiểm dữ liệu tổng hợp, build và CAD. Bring-up, sourcing và kiểm phantom theo gate riêng. [Handoff regression](../../reports/handoff/v2_w5-regress-all.md)

## Baseline Wave 0

| Mục | Giá trị |
|---|---|
| Baseline `git rev-parse v2/dual-path` | `4d4ab228670fd5f9d9f0939013f9f76e0811011b`, trùng `HEAD` của `v2w/w0-audit` tại lúc bắt đầu chạy. |
| Phạm vi w0-audit · default | Hồi quy tối thiểu V1, bảng reuse, kiến trúc, đề xuất quyết định, đồ thị công việc và blocker. [Master §1–4, §15–16](MASTER_PROMPT_V2.md). |
| Procurement | **PENDING_PROCUREMENT.** Chưa mua linh kiện cho V2, chưa có xác nhận đã nhận mẫu tại Wave 0. HS1271V là breakout tham chiếu theo D27. ICS-40730 được TDK đánh dấu EOL, còn thiếu nguồn đặt được và carrier, nên analog bench bị chặn. [TDK InvenSense](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730) · [Sổ quyết định](02_decision_register.md). |
| Trạng thái vật lý | G0–G4 mở theo STATUS và SESSION_STATE local. T01–T10 chưa có kết quả phần cứng được ghi nhận. V1 tiếp tục có giới hạn AP2112, EN slow ramp và C07. [Handoff V1](../../hardware/HANDOFF_V1.md). |

Run và nguồn ngoài lưu ở repo chính. [Manifest Wave 0](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/manifest.json>) · [Hậu kiểm hai lượt, SHA256 và dữ liệu đầu vào](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170413Z_V2W0_audit/replay_comparison.json>). Timestamp tên run dùng UTC.

## Phiên bản công cụ đo tại máy

| Công cụ | Lệnh kiểm phiên bản hoặc log | Kết quả |
|---|---|---|
| Python | `py -3.10 --version` tương đương `sys.version` từ `py -3.10 -c` | 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8. |
| MATLAB | `E:/Programer/bin/matlab.exe -batch "disp(version); disp(version('-release')); ver('signal')"` | R2025a Update 1, 25.1.0.2973910, Signal Processing Toolbox 25.1. |
| LTspice | `Get-Item 'D:/Subject_ProjectClass/AnalogDesign/LTspice.exe'` → `VersionInfo`; log ứng dụng từ `py -3.10 simulation/ltspice/tools/run.py SMOKE` | File và product `24.0.12.0`, log `LTspice 24.0.12 for Windows`. |
| ESP-IDF | Kích hoạt `export.ps1`, `python $idf --version`, `git -C $env:IDF_PATH rev-parse HEAD` | v6.1.1, SHA `051e4c4eb20346e043cdd47bc388fde75ff8af63`, Xtensa GCC 15.2.0, esptool 5.7.0. GCC host MinGW 6.3.0. |
| KiCad | `kicad-cli.exe version` tại thư mục cài KiCad 10.0 | 10.0.8. |
| FreeCAD | `freecadcmd.exe --version` tại thư mục cài FreeCAD 1.1 | 1.1.4, revision `20260928 (Git shallow)`. |

## Hồi quy hai lượt sạch

Dùng cấu hình build và thư mục kết quả mới mỗi lượt. Mã thoát build/test là 0 ở cả hai lượt. Cách chạy ở [handoff Wave 0](../../reports/handoff/v2_w0-audit.md).

| Kiểm | Kết quả và mức bằng chứng | Lượt A / B |
|---|---|---|
| Clean build V1 `esp32s3` và `esptool image-info` | **PASS · FIRMWARE_BUILD.** Ảnh app 224.016 byte mỗi lượt, header ESP32-S3, flash 8 MB. `sdkconfig` và header sinh trùng SHA256. Ảnh app khác 67 byte trong vùng giờ build, SHA256 ELF, checksum và digest ảnh. | [A manifest và đường dẫn build.log](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170435Z_V2W0_FW_a/manifest.json>) · [B manifest và đường dẫn build.log](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170805Z_V2W0_FW_b/manifest.json>) |
| GCC test `check_battery_state.c` | **PASS · SYNTHETIC_TEST.** 54/54 bước, 10 ca mỗi lượt, CSV trùng hash. Header D32/D36 ghi 160/51 kΩ, 30 ms; D31 ghi STOP `<4000 mV`, WARN đến 4100 mV và hồi từ WARN `≥4150 mV` sau ba lần đọc theo state machine. Brownout level selector 3 theo D35. | [CSV A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170435Z_V2W0_FW_a/battery_state.csv>) · [CSV B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170805Z_V2W0_FW_b/battery_state.csv>) |
| `experiments/tools/check_bench.py` | **PASS · SYNTHETIC_TEST.** 25 dòng giống nhau sau khi bỏ đường dẫn run. 24 PASS và một SNR `BLOCKED` theo kỳ vọng khi `P_on = P_noise`. Có 21 run con/lượt với ca lỗi có chủ đích. Tone UART sạch 1 kHz, 480.000 mẫu PCM16 / 30 s ở 16 kHz. | [A manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170504Z_TOOL_CHECK_bench_fw/manifest.json>) · [B manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170651Z_TOOL_CHECK_bench_fw/manifest.json>) |
| DSP01 `dsp01.py` | **PASS · MODEL_SIM.** 611 tần số × 3 cutoff × 4 hiện thực = 7.332 dòng gain. Sai lệch Python–MATLAB tối đa 3,55×10⁻¹⁵ dB, tiêu chí ≤0,01 dB. Response/metrics/checkpoints và PNG trùng hash. | [A manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170517Z_DSP01_w0_regression_a/manifest.json>) · [B manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170726Z_DSP01_w0_regression_b/manifest.json>) |
| KiCad `verify.py --case rc_reset` | **PASS trong phạm vi ERC/netlist.** 0 lỗi, 0 cảnh báo, 25 net, 29 no-connect; 8/8 trang PNG A/B và 8/8 source schematic theo SHA256. Chú thích trang 7 ghi chờ ≥20 ms là điểm lệch D36. | [A manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170547Z_HW_SCH_rc_reset/manifest.json>) · [B manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170755Z_HW_SCH_rc_reset/manifest.json>) |
| LTspice RC smoke | **PASS kiểm công cụ.** `t63 = 10,0005 ms`, sai số 0 theo tiêu chí smoke ≤2 µs. CSV và PNG khớp hash. | [A manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170924Z_SMOKE_wave1/manifest.json>) · [B manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T170944Z_SMOKE_wave1/manifest.json>) |

## Dữ liệu và giới hạn mô hình V1

- **INMP441.** Mô hình HPF bậc một `H(s) = s/(s + 2πfc)`, `fc = 60 Hz` điển hình, sweep 40/60/80 Hz để khảo sát. Datasheet DS-INMP441-00 Rev. 1.1 tr. 9 Fig. 5 và tr. 13 nêu đáp tuyến điển hình, điểm −3 dB và bộ lọc số theo Fs. Lượt A/B chạy cấu hình chuẩn. Overlay lịch sử có 206 điểm số hóa trong dải 20,08–5.000 Hz, quy chiếu 100 Hz và giữ giới hạn đọc hình. Độ nhạy, đệm ống, kín/rò và nguồn kích còn chờ G2. [Handoff DSP01](../../reports/handoff/wave1_dsp01.md) · [Datasheet TDK](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf).
- **PhysioNet Challenge 2016 v1.0.0 training-a.** Năm file `a0001`–`a0005` khớp SHA256 đã ghi từ danh mục nguồn. WAV gốc mono PCM16 ở 2 kHz, Nyquist 1 kHz. Nội suy 16 kHz cho replay. [Handoff kiểm SHA256](../../reports/handoff/wave3_dsp-verify.md) · [PhysioNet](https://physionet.org/content/challenge-2016/1.0.0/).
- **KAUH v3.** Tám WAV Diaphragm trong handoff, ZIP và bảng nhãn khớp SHA256. WAV gốc mono PCM16 ở 4 kHz, Nyquist 2 kHz. Handoff ghi dải đối chứng tới 1.800 Hz để tránh vùng chuyển tiếp của FIR nội suy. Đây là dữ liệu ghi bằng ống nghe khác và dùng cho replay V1. [Handoff và hash](../../reports/handoff/wave3_lung-replay.md) · [Mendeley Data v3](https://data.mendeley.com/datasets/jwyy9np4gv/3).
- **ICBHI 2017 · BLOCKED.** Kho `references/samples/` không có WAV ICBHI và provenance tương ứng, lần tải lịch sử gặp lỗi chứng chỉ. Bốn WAV phổi tổng hợp của DSP02 khớp SHA256 manifest với nhãn `SYNTHETIC` và dùng làm đối chứng phương pháp. [Handoff DSP02–03](../../reports/handoff/wave2_dsp02-03.md).
- **Gate V1.** Mốc T04 suy hao >12 dB so với 100 Hz là checkpoint provisional, T05/T06 cần phantom ON/OFF cùng gain với mục tiêu nội bộ SNR ≥10 dB. Wave 0 chỉ có mô hình và thử host; G2 chờ dữ liệu và phép đo lặp. [Quy trình V1](../01_phase1_sensor_simulation.md) · [Master §11](MASTER_PROMPT_V2.md).

## Bảng tái sử dụng V1

| Artifact hiện hữu | Disposition V2 | Điều kiện và bằng chứng giữ lại |
|---|---|---|
| DSP01 · Python/MATLAB, Fig. 5 | **Dùng nguyên** cho đối chứng digital | Giữ cutoff danh định và envelope khảo sát, source Fig. 5 và SHA. Dựng model ICS-40730 riêng ở B. [DSP01](../../reports/handoff/wave1_dsp01.md). |
| DSP02 · replay và nguồn WAV | **Sửa có điều kiện** tại giao diện input | Giữ chuẩn provenance và resampler, thêm transfer analog có gain và dải nguồn hợp lệ. [DSP02–03](../../reports/handoff/wave2_dsp02-03.md) · [KAUH](../../reports/handoff/wave3_lung-replay.md). |
| DSP03 · RMS/gain dải thấp | **Sửa có điều kiện** cho A/B | Giữ chuẩn 100 Hz và công thức năng lượng, dùng cùng input và ghi gain/calibration, giới hạn Nyquist. [DSP02–03](../../reports/handoff/wave2_dsp02-03.md). |
| DSP04 · Butterworth SOS; DSP05 · FFT/STFT | **Dùng nguyên** sau canonical PCM | Giữ dải tim/phổi và unit/scale. Xác minh state qua block và độ trễ khi đổi backend. [DSP04–05](../../reports/handoff/wave1_dsp04-05.md). |
| DSP06 · noise/SNR; DSP07 · A/B DSP, PCM16 | **Sửa có điều kiện** | Giữ kiểm thử tổng hợp và exporter. Làm mới so sánh hai sensor có transfer/noise từ C và raw A/B, giữ A/B lọc V1 làm đối chứng. [DSP06–07](../../reports/handoff/wave2_dsp06-07.md). |
| SIM01 · AP2112 DC/dropout; SIM05 · nguồn và nhiệt | **Sửa có điều kiện** nếu thay rail hay tải | Behavioral model cho DC/dropout. Giữ SIM05 Rev.B 7 ca thermal FAIL và giới hạn đề xuất 191 mA liên tục tại VIN 4,95 V / TA 45 °C ở điều kiện C06. Rà lại tải động, nhiệt và noise analog. [LTspice](../../reports/handoff/wave1_ltspice.md) · [C06](../../hardware/schematic/reset_power_notes/C06_ap2112_thermal_limits.md). |
| SIM02 · EN/reset | **Dùng nguyên** làm bằng chứng baseline; thêm case khi rail đổi | Giữ RC-only FAIL ở ramp 50 ms và Rev.D TL431+LM393 FAIL trong lịch sử. D35 dùng RC + brownout. Đo ramp/dip T01. [Rev.D](../../reports/handoff/wave3_sup-discrete-sim.md) · [D35](../../decisions/DECISIONS.md). |
| SIM03 · PDN; SIM04 · clock | **Sửa có điều kiện** theo board/cáp | PDN dùng ESR/ESL và đường nguồn giả định, clock dùng tải/đường dây giả định. Làm mới sweep rail/noise analog và MCLK/timing khi có ADC và connector. [LTspice](../../reports/handoff/wave1_ltspice.md). |
| Schematic KiCad V1 và pin map | **Sửa có điều kiện** phần dùng chung | Giữ source digital/nguồn làm reference có điều kiện, làm mới schematic AFE/ADC, nguồn analog nếu cần và ICD theo exact carrier. Đồng bộ chú thích trang 7 sang D36 khi giao gói schematic. [KiCad source](../../hardware/schematic/stethoscope_v1/README.md) · [Pin map](../../hardware/handoff/pinmap.md). |
| Firmware V1 `capture_i2s` và host tools | **Dùng nguyên** làm regression digital; **làm mới** backend analog và raw native | Hợp đồng UART PCM16 hiện có dùng cho đối chứng. Profile D dựng abstraction/metadata và kiểm các vector packing/ngắt thu. [Firmware](../../firmware/README.md). |
| `adapter_v1` FreeCAD, STEP, STL, protocol | **Dùng nguyên** làm tham chiếu hình học, **làm mới** đế và hai cartridge | Barb Ø5 mm, fit/port/seal còn provisional. Giữ FCStd và tài liệu đo G0, rà license nếu lấy CAD ngoài. [Adapter V1](../../reports/handoff/wave3_adapter-v1.md). |
| Handoff phần cứng V1 | **Dùng nguyên** làm nguồn kiểm; **làm mới** index và bàn giao V2 | Tái dùng test points, power/reset rationale và issue list. Bổ sung ICD, BOM analog, bench/phantom A/B. [Handoff V1](../../hardware/HANDOFF_V1.md) · [Master §13](MASTER_PROMPT_V2.md). |
