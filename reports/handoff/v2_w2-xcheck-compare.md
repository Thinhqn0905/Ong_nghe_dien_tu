# Bàn giao Wave 2 · Đối chiếu C1 và regression độc lập

## Task ID / Branch / Commit

`w2-xcheck-compare` · profile default · `v2w/w2-xcheck-compare`. Baseline regression `88b0776f1da9865cef81d4f44b937d464ef88ea0`. Commit bàn giao lấy bằng `git log -1 --format=%H -- reports/handoff/v2_w2-xcheck-compare.md`. Manifest đối chiếu lưu hash từng tệp nguồn đã chạy.

## Goal

Đóng phần đối chiếu Wave 1 với cấu hình A1 của C và chạy lại các kiểm tra DSP, bench host, hai bản firmware, máy trạng thái pin và schematic `rc_reset` từ baseline tích hợp. [Spec §1–3, §6.2–6.3, §8.2, §14–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- D15–D36 và D-V2-01–10, hợp đồng đầu ra, handoff V1, tài liệu meta và quy cách bằng chứng tại repo chính. Branch build ở baseline tích hợp C1, D và các cập nhật bench, nguồn. [Quyết định](../../decisions/DECISIONS.md) · [Hợp đồng đầu ra](../../docs/02_output_contract.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Gate C1 `20261128T173812Z_ANA_SIM_release2`. Bảng headroom, corner, noise và timing khớp SHA256 với manifest C. Tái dùng PDF ICS-40730 DS-000139 Rev. 1.1, PCM1808 SLES177B và MCP6022 DS20001685F. Đã kiểm chữ ký `%PDF` và SHA256. [Handoff C](v2_w1-afe.md) · [Gói bằng chứng C](../../simulation/ltspice/analog/evidence/package_manifest.json) · [Nguồn PDF, URL và ngày truy cập](../../docs/design/afe/sources.json)
- Schematic V1 sinh sạch từ `generate.py`. Preset firmware dùng `sdkconfig.defaults` chung và file backend riêng. [Verify KiCad](../../hardware/schematic/main/verify.py) · [Preset và lệnh build Gate D](../../firmware/capture_i2s/tests/build_gate_d.ps1)

## Commands executed / tool versions

Từ gốc worktree, chạy hai lượt. Giá trị `$reg` là thư mục run tổng dưới đây. Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, KiCad 10.0.8, Poppler 24.04.0, ESP-IDF v6.1.1, Xtensa GCC 15.2.0, esptool 5.7.0 và MinGW GCC 6.3.0.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 simulation/python/xcheck_afe/compare_c1.py --case a
py -3.10 simulation/python/xcheck_afe/compare_c1.py --case b
py -3.10 simulation/python/regress_all.py
py -3.10 "$reg/derive_afe_smoke.py" "$reg/afe_smoke.json"
py -3.10 simulation/python/regress_all.py --afe-json "$reg/afe_smoke.json"
py -3.10 experiments/tools/check_bench.py
py -3.10 hardware/schematic/main/verify.py --case rc_reset
& "$reg/build_gate_d_winps.ps1" -Run "$reg/fw_retry_a"
& "$reg/build_gate_d_winps.ps1" -Run "$reg/fw_retry_b"
py -3.10 experiments/tools/check_capture_v2.py "$reg/fw_retry_a"
py -3.10 experiments/tools/check_capture_v2.py "$reg/fw_retry_b"
py -3.10 "$reg/audit.py" (Split-Path $reg)
```

Mỗi lượt firmware có thư mục build và SDKCONFIG mới, trên ESP32-S3. Bản sao runner trong run chỉ cho phép stderr thông tin khi kích hoạt ESP-IDF trên Windows PowerShell 5 và cố định đường dẫn firmware. Giữ nguyên lệnh set-target/build/image-info, biên dịch GCC C11 với header vừa sinh và chạy `check_battery_state.c` cùng fixture I2S2. Hai lần gọi runner gốc dừng ở bước kích hoạt, exit 1. Log được lưu tại `fw_a/launcher.log` và `fw_b/launcher.log`. [Runner retry](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/build_gate_d_winps.ps1>) · [Lệnh build A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/fw_retry_a/commands.txt>) · [Lệnh build B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/fw_retry_b/commands.txt>)

## Artifacts and evidence paths

| Hạng mục | Run và sản phẩm |
|---|---|
| A1 C1 | [Bảng đối chiếu](../../docs/design/xcheck/compare_c1.md) · [Run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180136Z_V2_W2_C1_a/manifest.json>) · [Run B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180253Z_V2_W2_C1_b/manifest.json>) |
| DSP mặc định | [A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175735Z_DSP_REGRESSION_smoke/manifest.json>) · [B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175920Z_DSP_REGRESSION_smoke/manifest.json>) |
| DSP với tham số mô hình C1 | [A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180300Z_DSP_REGRESSION_smoke/manifest.json>) · [B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180356Z_DSP_REGRESSION_smoke/manifest.json>) · [JSON smoke](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/afe_smoke.json>) |
| Bench I2S1/PWR1 | [A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175810Z_TOOL_CHECK_bench_fw/manifest.json>) · [B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175925Z_TOOL_CHECK_bench_fw/manifest.json>) |
| KiCad `rc_reset` | [A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175826Z_HW_SCH_rc_reset/manifest.json>) · [B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175933Z_HW_SCH_rc_reset/manifest.json>) |
| Tổng hợp và firmware | [Manifest tổng](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/manifest.json>) · [Script hậu kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/audit.py>) · `fw_retry_a/`, `fw_retry_b/` chứa log build, sdkconfig, ảnh ESP32-S3, CSV ngưỡng và fixture |

## Results

| Kiểm tra | Trạng thái | Kết quả hai lượt |
|---|---|---|
| Đối chiếu A1 | PASS · MODEL_SIM | 8.492/8.492 dòng. CSV trùng SHA256. Sai lệch cực đại 0,227% ở nhiễu Riso. Giữ các ca clip 20×/40× và điều kiện noise thực của C1. |
| `regress_all.py` mặc định | CONDITIONAL · SYNTHETIC_TEST | 24/24 pytest mỗi lượt. Năm mục PASS. Hook `ANA_DSP03_AFE` BLOCKED do thiếu `--afe-json`. |
| `regress_all.py --afe-json` | PASS · SYNTHETIC_TEST | Sáu mục PASS và 24/24 pytest mỗi lượt. JSON tự dẫn xuất từ dữ liệu C1 đã phát hành để thử hook, dùng ba cực và ADC proxy trắng 3,1473×10⁻¹⁵ FS²/Hz với 1 FS = 1,5 Vpk. |
| `check_bench.py` | PASS · SYNTHETIC_TEST | 25 metric lặp lại, 24 PASS và một BLOCKED đúng kỳ vọng tại `P_on = P_noise`. 21 run con mỗi lượt. |
| KiCad `rc_reset` | PASS trong phạm vi ERC/netlist | 0 lỗi, 0 cảnh báo, 25 net, 29 NC. 8/8 source và 8/8 ảnh PDF render trùng SHA256. Netlist trùng sau chuẩn hóa ngày và đường dẫn của run. |
| Firmware INMP441 và PCM1808 | PASS · FIRMWARE_BUILD | Hai lượt sạch mỗi backend. Ảnh ESP32-S3 hợp lệ, mỗi ảnh 223.280 byte. SDKCONFIG và header trùng SHA256 theo backend. |
| Host battery state | PASS · SYNTHETIC_TEST | 54/54 bước trong 10 ca mỗi backend mỗi lượt. Bốn CSV cùng SHA256. |
| Replay I2S2 | PASS · SYNTHETIC_TEST | 480.000 mẫu 16 kHz mỗi backend mỗi lượt. Wire và WAV tương ứng trùng SHA256. Cả hai backend qua `capture` và `inspect`. |

Ảnh build A/B khác 74 byte ở INMP441 và 68 byte ở PCM1808. Các byte khác nằm trong metadata phiên bản ứng dụng, thời gian build, SHA256 ELF và checksum/digest ảnh. Hậu kiểm xác nhận phần ảnh ngoài các trường này trùng theo backend. ESP-IDF thêm hậu tố `-dirty` sau khi tài liệu đối chiếu được sửa trong lúc chạy. Diff thư mục firmware so với baseline trống. [Hậu kiểm ảnh và kết quả](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/manifest.json>)

## Scope of evidence

`MODEL_SIM` cho A1 và proxy DSP. `SYNTHETIC_TEST` cho regression DSP, bench, replay I2S2 và máy trạng thái pin. `FIRMWARE_BUILD` áp dụng các ảnh firmware ESP32-S3. KiCad PASS ở phạm vi ERC, netlist và xuất sơ đồ V1. Các phép đo nguồn, reset, clock/packing trên phần cứng và phantom ở `PENDING_HARDWARE`.

## Limitations / assumptions

Mic và ADC dùng HPF bậc một, op-amp dùng một cực và trở ra của model C. SPL trong khoang FT-801, noise/PSRR thật, sourcing và 5 V từ pin còn mở. JSON smoke chỉ kiểm đường nạp tham số và đáp tuyến hữu hạn của hook. Dữ liệu PSD ADC 16 kHz và replay mô hình tích hợp vẫn cần C/B review. Ước lượng analog bench dùng 3,30 V và 5,00 V từ lab. D-V2-10 giữ ngưỡng dừng analog ở trạng thái mở.

## Impact on V1 and shared interface

Regression kiểm D31/D32/D35/D36 ở cấu hình mặc định. Schematic dùng R14/C6 10 kΩ/1 µF và chú thích chờ VBAT 30 ms. Firmware chọn brownout nội mức 2,98 V, chia 160 kΩ/51 kΩ, dừng <4,0 V cho digital. Supervisor rời là thiết kế lịch sử. D-V2-09 giữ WS/BCLK/DIN GPIO5/4/6 và khai báo MCLK GPIO8 cho PCM1808. Bus I²S dùng hai slot 32 bit. File raw giữ từ DMA 32 bit của kênh đã chọn, với 24 bit mẫu hữu ích, trước đường DSP mono 16 kHz.

## Open decisions / next step

**Đề xuất D-V2-11** · Coordinator xác nhận ID. Ghi đối chiếu C1 là PASS ở mức `MODEL_SIM` cho cấu hình D-V2-08/09. Gate C1 tiếp tục `CONDITIONAL` cho A-B01/A-B02, headroom/noise thực, 5 V và sourcing. Ghi kết quả DSP mặc định `CONDITIONAL` khi chưa cấp JSON. Chỉ dùng JSON smoke ở phạm vi thử hook. [Thiết kế C1](../../docs/design/afe/design.md) · [Hợp đồng DSP](../../docs/design/dsp/regression_contract.md)

## Tự kiểm

| Mục | Đã đối chiếu |
|---|---|
| §1–3, §14 · phạm vi và dữ liệu | Hai backend đúng D-V2-01. Dữ liệu raw/PCM theo hợp đồng mono 16 kHz. So D28, D-V2-03 và D-V2-09 với preset sinh từ build. |
| §6.2 · áp suất, độ nhạy, gain, clip | ICS-40730 DS-000139 Rev. 1.1 tr. 3 Bảng 1, tr. 8–9, PCM1808 SLES177B tr. 4 §6.3. So lưới 1.632 tổ hợp và bốn trạng thái LTspice handling, giữ FAIL 20×/40×. |
| §6.2 · cascade và noise | PCM1808 tr. 6 §6.5, tr. 19 Hình 26, tr. 21 §10.1.3. MCP6022 tr. 4 §1 và tr. 8 Hình 2-8. So 36 góc và ba dải noise, có kịch bản ADC/flicker. |
| §6.3/§8.2 · clock và firmware | PCM1808 tr. 14–17 Bảng 1–3/Hình 24. INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12. Đối chiếu 16 kHz, 64 Fs BCLK và 256 Fs MCLK ở PCM1808. |
| §15–16 · tái lập và trình bày | Đối chiếu CSV/manifest của hai lượt. Đã xem 8/8 trang PDF mỗi lượt qua render 150 dpi và kiểm SHA256 8/8 ảnh. Kiểm trang 3 RC/brownout, trang 5 I²S và trang 7 cầu chia/30 ms. |

Những cách kết quả có thể sai đã được kiểm riêng. [Kết quả thử ba giả định sai](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T175702Z_V2_W2_XCHECK_regression/check_fail_modes.json>)

| Cách sai | Kiểm tra |
|---|---|
| Dùng nhầm Vpp làm Vrms | Thử thay 1,060660 Vrms bằng 3 V trong phép tính. Headroom sai tăng 9,0309 dB. |
| Tính cả HPF mic vào mục tiêu điện tử | Thử thêm HPF mic, tỷ số 20/100 sai thành −2,86143 dB so với đúng −0,02147 dB. Kiểm đủ 36 corner có C ×0,5. |
| Dùng 24 bit mẫu làm độ rộng slot | Thử slot 24 bit cho BCLK sai 768.000 Hz. Cấu hình hai slot 32 bit cho đúng 1.024.000 Hz. |
| Cộng biên độ noise hoặc tính hai lần nguồn VBIAS | Kích VBIAS từ một nguồn vào cả hai nút, tích phân PSD và cộng công suất. So từng thành phần với C. Xác định chênh lệch Riso do tải R/C. |
| Build nhầm backend hay đọc nhầm cấu hình cũ | Build và SDKCONFIG riêng theo backend/lượt. Hậu kiểm macro backend độc quyền, GPIO8 chỉ bật ở PCM1808, macro VBAT/brownout và header ảnh ESP32-S3. |
| Báo PASS từ exit 0 khi một gate thiếu dữ liệu | Đọc outcome từng manifest. DSP mặc định giữ CONDITIONAL. Bench giữ ca SNR bằng công suất BLOCKED. KiCad đối chiếu ERC, netlist và số trang. |
