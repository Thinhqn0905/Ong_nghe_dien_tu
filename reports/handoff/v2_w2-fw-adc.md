# Bàn giao W2-FW-ADC — PCM1808 Gate C1

## Task ID / Branch / Commit

**W2-FW-ADC** · `v2w/w2-fw-adc` · Base `55df2678a95773a21969c57b5a590a7acf7b46c6`. Thay đổi firmware, kiểm thử và báo cáo nằm trong commit chứa tệp bàn giao này. Manifest lưu SHA-256 nguồn đã build và đầu ra.

## Goal

Đưa `ICS40730_ADC_I2S` về cấu hình D-V2-08/09, báo số mẫu bỏ khi khởi động và review chéo clock/data theo §10.3.

## Inputs and source revisions

- Master §1–3, §8, §10.3, §15–16, hợp đồng đầu ra, D28/D31/D32/D35/D36 và D-V2-08/09. Gate C1 xác định OUT+ → MCP6022 gain 10× → PCM1808 VINL. [Gate C1](v2_w1-afe.md) · [ICD 08](../../hardware/handoff/08_pin_map_icd.md)
- TI SLES177B Rev. B, tháng 08/2015. Bản địa phương có magic `%PDF`, SHA-256 `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547`. Đối chiếu nguồn hãng ngày 2026-11-29 (UTC+7), tr. 3–5 cho pin/rail/logic, tr. 7–9 cho timing, tr. 14–18 cho clock, serial và startup. WROOM v1.8 tr. 11–12 cho pad. [PCM1808](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [WROOM](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
- Schematic đọc từ worktree `w2-sch-analog/hardware/schematic/cartridge_a1/`. Snapshot cuối có `04_PCM1808.kicad_sch` SHA-256 `9083517576a5be31f62584d64b3b0da7e586730d5974c531633ab438800b51be`. Manifest clock lưu hash bốn trang và revision nguồn. Smoke AFE dùng mục `parameters` của manifest `20261128T175145Z_ANA_DSP03_afe` dẫn xuất từ model C. PSD phẳng tương đương phục vụ hook regression.

## Commands executed / tool versions

Dùng ESP-IDF v6.1.1 (`051e4c4eb20346e043cdd47bc388fde75ff8af63`), Xtensa GCC 15.2.0, MinGW GCC 6.3.0, Python 3.10.11 và KiCad 10.0.8. Chạy từ worktree, đặt `PYTHONIOENCODING=utf-8`. Mỗi lượt dùng thư mục run mới.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
py -3.10 experiments/tools/check_bench.py
py -3.10 experiments/tools/check_bench_v2.py --case fwadc1
py -3.10 simulation/python/regress_all.py --afe-json "$run/afe-hook-from-model.json"
```

Build script ghi lệnh `set-target esp32s3`, `build`, `image-info`, GCC và fixture vào `commands.txt`. Wave 3 lượt sau dùng `--case fwadc2`. Tại worktree C, xuất XML bằng `kicad-cli sch export netlist --format kicadxml`, chạy `py -3.10 check_netlist.py <xml>`, xuất PDF bằng `kicad-cli sch export pdf` rồi render với `pdftoppm -r 95 -png`.

## Artifacts and evidence paths

- [Hợp đồng capture](../../docs/design/fw/capture_contract.md), [review clock/data](../../docs/design/fw/review_clock_data.md), [hướng dẫn build](../../firmware/README.md).
- Run gốc ở `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Hai run chính `20261128T175512Z_W2_FW_ADC_release1` và `20261128T175908Z_W2_FW_ADC_release2` có manifest, log, cấu hình, firmware BIN, CSV trạng thái pin, fixture wire, WAV và JSON kiểm capture.
- Bench V1 `20261128T175732Z_TOOL_CHECK_bench_fw` / `20261128T180052Z_TOOL_CHECK_bench_fw`. Bench Wave 3 `20261128T180201Z_W3_SYNTH_fwadc1` / `20261128T180213Z_W3_SYNTH_fwadc2`. DSP `20261128T180054Z_DSP_REGRESSION_smoke` / `20261128T180207Z_DSP_REGRESSION_smoke`. Review lặp `20261128T180503Z_W2_FW_ADC_clock_repeat`.

## Results

| Hạng mục | Kết quả | Mức bằng chứng |
|---|---|---|
| Clock và slot | ESP32 master, ADC slave FMT/MD0/MD1 = 000. GPIO8 MCLK 4,096 MHz, GPIO4 BCK 1,024 MHz, GPIO5 LRCK 16 kHz, GPIO6 DIN. Hai slot 32 bit, lấy VINL. | FIRMWARE_BUILD / DESIGN_ASSUMPTION |
| Khởi động và gain | Init bật MCLK, đợi hai tick mặc định rồi bật RX. Discard 3500–60000 ms, mặc định 219 block đủ hay 56.064 mẫu. Gain 20000 milli-dB, có thể ghi đè. | FIRMWARE_BUILD / SYNTHETIC_TEST |
| Metadata | I2S3 mang `settling_discarded_samples` ở byte 56 trong mỗi header. Capture và inspect lưu trường này vào JSON. | SYNTHETIC_TEST |
| Build và host | Hai preset ESP32-S3 build được. Mỗi preset đạt 54/54 test VBAT. Fixture host đạt PCM24 signed, PCM16, lỗi framing và replay 480.000 mẫu/preset. | FIRMWARE_BUILD / SYNTHETIC_TEST |
| Bench | `check_bench.py` đạt cùng 25 dòng kiểm và `check_bench_v2.py` đạt cùng kết quả 21 kịch bản ở hai lượt. Wave 3 replay analog I2S3 và giữ ca kiểm sai kênh I2S2 lịch sử. | SYNTHETIC_TEST |
| Clock/data Codex-C | Kiểm XML 17 net, 87 chân nối, strap 000, 38/38 BOM/footprint. Bảng Gate C1 cũ khác số circuit của schematic hiện tại. Dùng ICD 08. | CONDITIONAL |
| DSP smoke | Hai lượt 6/6 checkpoint, 24/24 pytest, gồm hook nhận tham số AFE mô hình. | SYNTHETIC_TEST |

## Scope of evidence

Build kiểm cấu hình SDK và image ESP32-S3. Fixture host kiểm packing dự kiến [31:8], MSB-first và trễ Philips theo hình hãng, từ DMA giả lập và replay UART. Review điện áp và timing dựa datasheet, cấu hình firmware và kết nối KiCad. Các lượt bench dùng dữ liệu tổng hợp.

## Limitations / assumptions

Startup 3,5 s là giả định Gate C1. Reset 1024 SCKI = 0,25 ms, ADC chờ 8960/Fs = 560 ms, fade-in có thể là 48/fin (2,4 s tại 20 Hz) hoặc theo zero-cross timeout. Cần đo hai rail, thứ tự clock, đồng bộ trong 4480/Fs (280 ms), DOUT, mức logic, edge/setup/hold, slot và transient trên mẫu thật. Firmware chưa có power-good hoặc báo mất đồng bộ từ ADC. Cáp, rail 5 V, throughput UART liên tục và nguồn linh kiện vẫn `PENDING_HARDWARE` hoặc `PENDING_PROCUREMENT`. [SLES177B tr. 8–9, 16–18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Impact on V1 and shared interface

INMP441 tiếp tục phát I2S2 với slot trái, bỏ 32 block. Host đọc I2S1/I2S2 lịch sử và I2S3 analog. PWR1 và UART1 dùng framing cũ. VBAT GPIO1 với 160/51 kΩ, đợi 30 ms, dừng dưới 4,0 V. EN RC và brownout 2,98 V theo D35. Giắc dùng chung yêu cầu một cartridge và một nguồn DOUT vào GPIO6. [Hợp đồng capture](../../docs/design/fw/capture_contract.md)

## Open decisions / next step

Đề xuất **D-V2-11** cho coordinator rà soát ID và ghi quyết định. Dùng `I2S3` cho PCM1808 Gate C1 và đưa `settling_discarded_samples` vào mỗi header. Mặc định 3500 ms, gain 20000 milli-dB và kênh VINL. Trước khi chốt quy trình bench, dùng ICD 08 kiểm continuity, đo clock/rail/DOUT theo A-B01 và đo settling AFE theo A-B02/A-B03. Khi merge schematic, đồng bộ pinout cũ và mô tả bỏ 1,12 s trong tài liệu phần cứng ngoài phạm vi gói này. D-V2-10 ở nhánh tích hợp vẫn để ngưỡng dừng riêng cho analog ở trạng thái CONDITIONAL, chờ đo nguồn.

## Tự kiểm

| Rủi ro hoặc dòng spec | Kiểm cụ thể | Kết luận |
|---|---|---|
| SCKI lẫn BCK, MCU/ADC cùng master, sai đếm clock (§8.1, §10.3) | Đối chiếu ICD, XML, GPIO SDK và SLES177B tr. 3, 7, 14 Bảng 1, tr. 16 Bảng 2 | Tỷ lệ 256:64:1, strap 000, chiều clock và data khớp trên source |
| Lấy VINR, sai MSB, đảo byte hoặc nhầm Philips với left-justified | Slot trái từ schematic. Đối chiếu tr. 9 Hình 4, tr. 16 Bảng 3, tr. 17 Hình 24. Fixture kiểm trễ 0 bit, đảo thứ tự, dấu và biên mã | SYNTHETIC_TEST. LA/packing mẫu thật còn pending |
| Nhầm thời gian VBAT với reset ADC, đếm sai startup/gain | D31/D32/D35/D36, SLES177B tr. 8, 16–18 và sdkconfig. Fixture với 20000 mặc định và override 26021 milli-dB, ID 17, 5017 ms → 80.384 mẫu | Counter đếm mẫu đọc đủ đã bỏ. Gain chỉ dùng metadata |
| CRC/header làm hỏng I2S2, đếm sai 30 s hoặc mất drop (§8.2) | Replay I2S2/I2S3, frame hỏng, sequence wrap/gap và metadata sai. Bench V1 và Wave 3 qua entry point chuẩn | So wire/raw/WAV giữa hai lượt trong manifest |
| Lẫn chân 5 V với logic 3,3 V hoặc hai DOUT cùng DIN | Đối chiếu SLES177B tr. 4–5, ICD 08 và từng net J1. Kiểm 5 V vào U3.3 và 3,3 V vào U3.4 | Fixture cũ cần continuity từng circuit. Đo thật và lắp cartridge khi tắt nguồn |

**Trình bày và tái lập.** Đã mở từng trang schematic PDF 1–4. Giữa hai snapshot của Codex-C, trang 4 đổi ký hiệu/footprint tụ C10/C12/C14. Kết nối clock/data khớp qua hai snapshot. Render lại bản sau trong run mới cho bốn PNG trùng SHA-256 và XML trùng sau khi bỏ timestamp export. Hai run build/host có 12 tệp cấu hình, CSV VBAT, fixture, wire và WAV trùng SHA-256. CSV DSP trùng byte. Các kết quả bench khớp sau khi bỏ đường dẫn artifact theo từng run. Phạm vi commit thuộc firmware, công cụ bench, tài liệu FW và handoff.
