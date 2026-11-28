# Handoff Wave 3 · bench-fw

## Phạm vi và kết quả

Nhánh `wave1/bench-fw` đã chứa `main` tại `68b99a7`. Lệnh `git merge main` trả về `Already up to date`. Gói này thực hiện §4 Wave 3 và các yêu cầu B1/B2 của lượt 2.

- **B1.** Proof xác minh theo firmware, ID lượt thu và SHA256 raw. Với mỗi cặp, công cụ kiểm tra sequence kể cả khi quay vòng hoặc có gap, đọc từ 32 bit tại offset byte trong raw và so với giá trị DMA ghi trong proof. Sau đó, công cụ đối chiếu mẫu signed 24 bit với giá trị đọc từ LA để chọn đúng một shift. `sweep` và `snr` xác minh lại proof khi dùng dữ liệu bench. [Quy cách proof và capture](../../experiments/README.md).
- **WAV.** Host xuất PCM16 mono 16 kHz bằng cách lấy 16 bit cao của mẫu signed 24 bit đã giải mã. Raw giữ nguyên từ DMA 32 bit. Số liệu clipping, FFT, sweep và SNR tiếp tục dùng mẫu 24 bit giải mã từ raw.
- **I²S.** Cấu hình firmware dùng Philips RX master và DMA, Fs danh định 16.000 Hz, hai slot 32 bit, chọn trái. INMP441 phát 24 bit có nghĩa. BCLK danh định là 16.000 × 64 = 1.024.000 Hz. Trace đo thật sẽ xác định vị trí 24 bit trong từ DMA. Tham chiếu DS-INMP441-00 Rev. 1.1, mục I²S Data Interface và Fig. 8–10. Bản PDF cục bộ có SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`. [API I²S ESP-IDF v6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/i2s.html), [API UART ESP-IDF v6.1.1](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-reference/peripherals/uart.html).
- **B2.** Clean build `esp32s3` đạt với ESP-IDF v6.1.1 (commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`), Python 3.10.11 trong `idf6.1_py3.10_env`, Xtensa GCC 15.2.0, CMake 4.0.3 và Ninja 1.12.1. API hiện có biên dịch trực tiếp. `esptool image-info` xác nhận ảnh ESP32-S3. SHA256 của `capture_i2s.bin` là `ac550a790586f591128ebf6b0ee5141a9044f7a6d49253605ad1bee187f5bfe3`. Manifest lưu cả ảnh bootloader và partition table.

## Tái lập

Từ gốc worktree, mở PowerShell. Chạy test host bằng Python 3.10.11 với NumPy 2.0.2, SciPy 1.15.3 và pySerial 3.5, sau đó kích hoạt ESP-IDF trong shell build.

```powershell
python experiments/tools/check_bench.py
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
. E:\Espressif\esp-idf-v6.1.1\export.ps1
idf.py --version
python --version
xtensa-esp-elf-gcc --version
$run = Join-Path 'E:/PROJECTS/ong_nghe_dien_tu/runs' ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '_TOOL_CHECK_fw_build')
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'
$idfArgs = @('-C', 'firmware/capture_i2s', '-B', "$run/build", '-D', "SDKCONFIG=$run/sdkconfig")
python $idf @idfArgs set-target esp32s3
python $idf @idfArgs build
```

## Run và kết quả

- Build `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T131700Z_TOOL_CHECK_fw_build/`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T131700Z_TOOL_CHECK_fw_build/manifest.json>), [log build](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T131700Z_TOOL_CHECK_fw_build/build.log>), [môi trường](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T131700Z_TOOL_CHECK_fw_build/environment.txt>).
- Host `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132106Z_TOOL_CHECK_bench_fw/`. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132106Z_TOOL_CHECK_bench_fw/manifest.json>), [metrics](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132106Z_TOOL_CHECK_bench_fw/metrics.csv>), [run con](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132106Z_TOOL_CHECK_bench_fw/child_runs.json>).

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| B2 · `capture_i2s.bin` | 225.648 | byte | BUILD_PASS | Build và xác minh ảnh `esp32s3` thành công |
| B1 · sign extension và bit alignment | 8 | bit shift | TOOL_CHECK | PASS, chấp nhận mẫu âm/dương trùng raw và bác bỏ shift 7 |
| B1 · tính hợp lệ của proof | 4 | proof bị từ chối | TOOL_CHECK | PASS, gồm capture khác, từ DMA sai, offset lệch biên và sequence sai |
| T03 · thu đủ cửa sổ | 480.000 / 1.875 | mẫu / packet | TOOL_CHECK | PASS, có sequence quay vòng qua 0 |
| T03 · tone | 1.000 | Hz | TOOL_CHECK | PASS trong 1 bin FFT (1/30 Hz) |
| T03 · transport lỗi cài trước | 2 / 1 / 1 / 2 | packet mất giữa / thiếu cuối / lỗi CRC / sự kiện tràn DMA | TOOL_CHECK | PASS phát hiện lỗi, case transport giữ FAIL |
| T03 · sequence lùi | 1 | sự kiện | TOOL_CHECK | PASS phát hiện lỗi, case transport giữ FAIL |
| T03 · clipping cài trước | 6 | mẫu | TOOL_CHECK | PASS phát hiện cả hai biên signed 24 bit, case inspect giữ FAIL |
| T03 · WAV | 16.000 / 16 / 480.000 | Hz / bit / mẫu mono | TOOL_CHECK | PASS header và toàn bộ mẫu PCM16; đối chiếu hai biên PCM16 trên case clipping |
| T04 · đáp tuyến 20 / 100 / 1.000 Hz | −18,062 / 0 / +6,021 | dB tương đối 100 Hz | TOOL_CHECK | PASS trên 3 lần gá tổng hợp |
| T05/T06 · SNR | 12,041 / 12,041 | dB | TOOL_CHECK | PASS theo giá trị kỳ vọng; case công suất ON/OFF bằng nhau trả BLOCKED |
| T01–T06 · phần cứng | — | — | HARDWARE_TEST | NOT_RUN, chờ fixture G0, board và trace |

## Điểm mở và đề xuất cho coordinator

- Cập nhật `STATUS.md` và `SESSION_STATE.md` theo hai run trên. Ghi B1 đã sửa, host đạt TOOL_CHECK và phần build của B2 đạt BUILD_PASS. Giữ phần đo T01–T06 ở NOT_RUN.
- Giữ D15. Với D06, chờ T02 xác minh packing bằng proof của chính capture. Ghi rõ thang PCM16 trong hướng dẫn xuất WAV bench.
- Sau G0, thực hiện T01 đo rail/EN, rồi flash bản build và thực hiện T02 đo BCLK, WS, SD và trễ Philips. Đồng bộ word trên LA với sequence và offset raw. Thực hiện T03 tone 1 kHz 30 s để kiểm mẫu, tính liên tục, thông lượng UART và tràn DMA trước T04–T06 trên phantom.
