# Bàn giao Wave 1 · bench-fw

## Đã triển khai

- `firmware/capture_i2s/` có project cho ESP32-S3. Phiên bản toolchain của lần build nằm ở mục lượt 2. RX chạy Philips master, 16 kHz và hai slot 32 bit trên bus. Firmware gửi từ DMA slot trái qua UART1 ở 921600 baud. Header `I2S1` mang sequence, số mẫu, bộ đếm tràn DMA và CRC. GPIO4/5/6 và TX GPIO17 là mặc định tạm trong Kconfig, chờ G0.
- `experiments/tools/bench.py` thu wire và raw có manifest/metadata, giải mã signed 24 bit theo cặp LA/DMA, xuất PCM24 WAV, kiểm cửa sổ tone và lỗi transport. T04 tính tỷ số RMS mic/tham chiếu rồi quy chiếu về 100 Hz theo từng lần gá. T05/T06 tích phân PSD trong dải rồi tính `10 log10((P_on-P_noise)/P_noise)` khi `P_on > P_noise > 0`.
- [Quy trình bench](../../experiments/README.md) ghi cách đo T01/T02, cấu hình UART, metadata, tên file §13 và lệnh T02–T06. Capture thật lưu thêm bản raw/JSON ở `experiments/raw/<run_id>/` của repo chính.

## Tái lập và bằng chứng

Từ gốc worktree, dùng Python 3.10 với NumPy 2.0.2, SciPy 1.15.3 và pySerial 3.5. Script tạo thư mục run mới trong repo chính.

```powershell
python experiments/tools/check_bench.py
```

- Run chính `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122441Z_TOOL_CHECK_bench_fw/`. Xem [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122441Z_TOOL_CHECK_bench_fw/manifest.json>), [metrics](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122441Z_TOOL_CHECK_bench_fw/metrics.csv>), [các run con](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122441Z_TOOL_CHECK_bench_fw/child_runs.json>) và [kiểm tra môi trường](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122441Z_TOOL_CHECK_bench_fw/environment.json>).
- Kiểm tra Python đạt. Run được tạo trước commit, nên đối chiếu phiên bản triển khai bằng SHA256 của từng file trong manifest. Các giá trị dưới đây làm tròn từ metrics của run.
- Ở lượt 1, build bị chặn do thiếu môi trường Python của ESP-IDF. Gọi `idf.py` trực tiếp báo thiếu `rich_click` và `export.ps1` báo thiếu môi trường Python. Xem mục lượt 2 để tái lập với ESP-IDF v6.1.1.

| ID | Giá trị | Đơn vị | Evidence level | Kết quả |
|---|---:|---|---|---|
| FW build | — | — | BLOCKED | BLOCKED, thiếu môi trường ESP-IDF hoạt động |
| T01–T06 bench | — | — | NOT_RUN | BLOCKED, chưa có fixture đã xác nhận G0, cổng serial capture và trace |
| T02/T03 · thu tone | 480.000 | mẫu | TOOL_CHECK | PASS |
| T02/T03 · đỉnh tone | 1.000 | Hz | TOOL_CHECK | PASS |
| T02/T03 · shift tổng hợp | 8 | bit | TOOL_CHECK | PASS, bác bỏ shift 7 |
| T03 · mất giữa cửa sổ / thiếu cuối | 2 / 1 | frame | TOOL_CHECK | PASS, phát hiện đúng lỗi cài trước |
| T03 · CRC sai / tràn DMA mô phỏng | 1 / 2 | lỗi / sự kiện | TOOL_CHECK | PASS, phát hiện đúng lỗi cài trước |
| T03 · clipping | 6 | mẫu | TOOL_CHECK | PASS, phát hiện đúng lỗi cài trước |
| T04 · lần gá 1, 20 / 100 / 1000 Hz | −18,062 / 0 / +6,021 | dB | TOOL_CHECK | PASS, 3 lần gá tổng hợp đủ lưới |
| T05 · SNR tim | 12,041 | dB | TOOL_CHECK | PASS |
| T06 · SNR phổi | 12,041 | dB | TOOL_CHECK | PASS |
| T06 · hai công suất bằng nhau | — | dB | TOOL_CHECK | BLOCKED, SNR không ước lượng được như kỳ vọng |

## Đối chiếu và giới hạn

- INMP441, DS-INMP441-00 Rev. 1.1, mục I²S Data Interface và Fig. 8–10, quy định 24-bit two’s complement và 64 SCK/WS. Bản cục bộ `references/datasheets/INMP441.pdf` trong repo chính có SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`.
- Đối chiếu thiết kế với OMES của Vrije Universiteit Brussel ở commit `3818b5be59b533b6e0da007fec261e6146b47676`, `Code/Device/Main.c` dòng 120–126 và 290–340. OMES đọc hai từ 32 bit theo MSB mode rồi căn lại bằng shift phần mềm. Project này viết RX Philips từ API ESP-IDF và lưu nguyên từ DMA. Mã OMES chỉ dùng đối chiếu cấu hình, giấy phép CC BY-SA 4.0 theo README tại commit trên, SHA256 của `Main.c` là `52c04c77d98d14fce3f12a36e29dfcfe26ee1752bf8d9d4670d3e3d76d969b35`. [Mã đối chiếu OMES](https://gitlab.com/etrovub/embedded-systems/publications/omes/-/blob/3818b5be59b533b6e0da007fec261e6146b47676/Code/Device/Main.c), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Cửa sổ thu bắt đầu từ frame hợp lệ đầu tiên. Gap transport định vị bằng sequence. Tràn DMA có bộ đếm từ boot nhưng thiếu vị trí mẫu bị mất. Đo WS bằng LA để xác nhận thời lượng thực. Dữ liệu tổng hợp xác nhận giải mã 24 bit với shift 8 đã biết trước. Shift của board thật cần chứng minh bằng cặp từ LA/DMA.

## Đề xuất cho Wave 2

1. Cập nhật `STATUS.md`, checklist và trạng thái phiên với run trên, ghi công cụ host đạt `TOOL_CHECK`, build `BLOCKED`, T01–T06 bench `NOT_RUN`.
2. Xác nhận G0 và pin map thực tế. Sau khi build và flash được, ghi version IDF, revision firmware, cấu hình build và adapter UART thực tế. Đo rail/EN ở T01 rồi đo BCLK/WS/SD và chốt packing ở T02. Lặp cửa sổ T03 để kiểm timing, thông lượng, clipping và tràn DMA thực tế.
3. Thu T04 trên ba lần gá độc lập có tham chiếu trong vùng 20–60 Hz. Thu cặp ON/OFF và đánh giá waveform lặp lại cho T05/T06. Đề xuất chỉ cập nhật quyết định D06 sau khi có trace/packing, và trình G2 sau khi đủ dữ liệu phantom T04–T06.

## Lượt 2 · Sửa B1/B2 trong Wave 3

- B1 đã sửa. Proof gắn với SHA256 raw, ID lượt thu, offset byte và sequence. Test xác nhận proof đúng và từ chối proof của capture khác cùng firmware. WAV xuất PCM16 mono 16 kHz, với raw DMA 32 bit lưu riêng.
- B2 đạt BUILD_PASS trên target `esp32s3` với ESP-IDF v6.1.1. `capture_i2s.bin` có 225.648 byte và SHA256 `ac550a790586f591128ebf6b0ee5141a9044f7a6d49253605ad1bee187f5bfe3`. [Manifest build](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T131700Z_TOOL_CHECK_fw_build/manifest.json>).
- `python experiments/tools/check_bench.py` đạt TOOL_CHECK. T01–T06 phần cứng vẫn NOT_RUN, chờ fixture G0 và trace LA. Lệnh clean build, thông tin phiên bản và bảng kết quả nằm trong [handoff Wave 3](wave3_bench-fw.md). [Manifest test host](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132106Z_TOOL_CHECK_bench_fw/manifest.json>).
