# Bàn giao M-W2 · Clock, DIN2 và USB raw V3

**Task ID** `m2-fw-sink` · **Profile** codex-D · **Branch** `m3w/m2-fw-sink` · **Commit nguồn build** `7ce99b1f40bbbabe53efdcb74a2e3c3eebfd57d1` · **Baseline** `1acc26e`.

## Mục tiêu

Chốt DIN2 và chứng minh hướng GPIO matrix ở mức source, giữ một BCLK/WS master và MCLK GPIO8. Nối raw hai cảm biến vào USB Serial/JTAG, giữ các preset single V2 và tái lập Gate D. [Spec §0–3, §6 và §13](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [D-V3M-07/08](../../decisions/DECISIONS.md)

## Đầu vào

- M-W0 audit/task graph/D-V3M-01…03, M-W1 dual firmware và đề xuất pin của C. Quyết định repo đang áp dụng D28, D31/32/35/36, D-V2-02/08/09/11/14/17/20/25/26 và D-V3M-01/06/07/08/09. [M-W0](../../mechanical/adapter/audit_baseline.md) · [M-W1](../../docs/design/fw/dual_capture_feasibility.md) · [Pin resource](../../docs/design/electrical/pin_resource.md)
- WROOM-1 v1.8, ESP32-S3 v2.2, TRM v1.8, PCM1808 SLES177B, INMP441 DS-INMP441-00 Rev.1.1 và SDK v6.1.1 `051e4c4`. Nguồn pin, trang và SHA256 ghi trong bảng kỹ thuật. [Nguồn và timing](../../docs/design/fw/dual_gpio_clock.md)

## Lệnh

```powershell
$base = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$env:CCACHE_BASEDIR = 'E:/'
$env:CCACHE_NOHASHDIR = '1'
$env:IDF_PY_BUILD_JOBS = '8'
$run = Join-Path $base ("{0}_M-W2-D_gate" -f [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))
New-Item -ItemType Directory $run | Out-Null
& firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
```

Gate chạy compile, kiểm cấu hình và image, pin-map PCM1808 V2, fixture VBAT/legacy, symbol đã link trong ELF dual và host I2S5. Lệnh cụ thể ở `commands.txt` trong từng run.

## Artifacts

| Đầu ra | Dùng cho |
|---|---|
| [DIN2, matrix, timing, bench marker](../../docs/design/fw/dual_gpio_clock.md) | Net delta W3, trích source SDK, biên setup/hold và kế hoạch đo |
| [Hợp đồng I2S5 và lệnh host](../../docs/design/fw/dual_usb_capture.md) | Schema, drop/CRC, terminal, cách thu và replay |
| [Entry point firmware](../../firmware/capture_i2s/main/capture_dual_app.c) · [Encoder](../../firmware/capture_i2s/main/capture_dual_wire.c) | Chọn mode, kiểm VBAT, vòng đọc và sink USB |
| [Host receiver](../../experiments/tools/dual_capture.py) · [Test tổng hợp](../../experiments/tools/check_dual_capture.py) · [Gate D](../../firmware/capture_i2s/tests/build_gate_d.ps1) | Wire nguyên trạng, raw theo sensor/epoch, JSONL và manifest |

## Kết quả

**CHỐT DIN2 GPIO21, pad 23.** Codex-C đổi `DIN_ANA` từ GPIO9/pad17 PROVISIONAL sang GPIO21/pad23 trong schematic main hiện tại và tài liệu ICD ở W3. J7.6 tách khỏi GPIO6, J2.5 giữ GPIO6, GPIO4/5/8 giữ BCLK/WS/MCLK. Bằng chứng GPIO9/GPIO2 có low-level output glitch 60 µs điển hình khi cấp nguồn, còn GPIO21 vắng trong bảng glitch. N8R8 dùng flash Quad SPI và PSRAM Octal SPI. USB/JTAG, strap, UART, VBAT và LED giữ tài nguyên. [SoC v2.2, Bảng 2-1/2-2](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf) · [WROOM-1 v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)

**TOOL_CHECK / DERIVED.** I²S0 RX master duy nhất phát BCLK/WS/MCLK, I²S1 RX slave lấy BCLK/WS qua input matrix GPIO4/5. PCM1808 BCK falling → DOUT valid tối đa 40 ns ở slave. Ngân sách danh định trước skew và setup/hold nội ESP là 448,28/478,28 ns, đo xác nhận trên fixture. [Chi tiết clock](../../docs/design/fw/dual_gpio_clock.md)

**SYNTHETIC_TEST.** Replay offline một epoch có startup và 1.875 block liên tục sau mốc startup muộn hơn, tương đương 480.000 mẫu/cảm biến. Host nhận đủ hai END và giữ nguyên wire 4.824.832 B. Manifest tại `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T022028Z_M-W2-D_host30s/manifest.json`.

**SYNTHETIC_TEST.** Hồi quy host V2 bổ sung với fixture từ lượt thăm dò `gateB` PASS cho I2S2–I2S4, bypass VBAT, PCM16 và ngân sách UART. Manifest tại `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T022917Z_M-W2-D_regress-legacy/manifest.json`.

**FIRMWARE_BUILD / SYNTHETIC_TEST. Gate D PASS 4/4 ở mỗi lượt**, với ESP-IDF v6.1.1, GCC Xtensa 15.2.0, GCC host 6.3.0 và Python 3.10.11. Bốn app đều đọc được bằng esptool. ELF dual có encoder, start/read/close và writer USB đã link.

| Kiểm | Lượt 1 | Lượt 2 |
|---|---|---|
| Preset `inmp441`, `pcm1808`, `bench_ft2r`, `dual` | 4/4 PASS | 4/4 PASS |
| VBAT từng preset V2 | 54/54 ca chuẩn, FT-2R thêm 14/14 ca bypass | Khớp lượt 1 |
| Hồi quy pin PCM1808 V2 | PASS | PASS |
| Encoder C và host I2S5 | 13/13 ca đúng kỳ vọng, 6/6 kích thước đoạn đọc | Khớp lượt 1 |

- Lượt 1 `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T024654Z_M-W2-D_ready1/manifest.json`
- Lượt 2 `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T024713Z_M-W2-D_ready2/manifest.json`
- So khớp **22/22** tại `E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T024817Z_M-W2-D_compare-final/comparison.json`. Hai lượt khớp commit, hash input, toolchain, cấu hình, thông số image đã chọn, CSV VBAT, fixture và JSON kết quả host. SHA256 của cả bốn cặp app binary khác nhau. Esptool ghi compile time và ELF SHA riêng trong mỗi image.

## Phạm vi bằng chứng và giới hạn

GPIO21 và tuyến clock là quyết định cho firmware và đầu vào W3. Hardware đang **CONDITIONAL_ELECTRICAL**. **PENDING_HARDWARE** cho main V3, thử reset/rail/backfeed, cận skew qua matrix, bit packing, offset DMA, độ trễ, drift, phục hồi khi USB nghẽn và throughput. Số timing và tốc độ dự toán là DATASHEET/DERIVED. G0, fixture nguồn và duyệt sơ đồ bởi kỹ sư vẫn là điều kiện bench. Chưa có dữ liệu raw đo thực. [Checklist bench](../../docs/design/fw/dual_gpio_clock.md#bench-marker-và-tiêu-chí)

## Ảnh hưởng V2 và mâu thuẫn

D-V3M-01 của repo mở hai DIN cho main V3 và giữ quy tắc một cartridge trên wiring V2 theo D-V2-02/14. Giữ UART0 log, UART1 audio và I2S1–I2S4 V2. Flash V2 analog giữ GPIO6 kể cả khi V3 dùng cùng A1. Bản M-W1 GPIO9 chỉ là dự kiến và được cập nhật bởi D được giao chốt ở D-V3M-07. Preset dual V3 dùng D31/D32/D35/D36 và kiểm VBAT. Bypass FT-2R I2S4 thuộc D-V2-17.

## Câu hỏi cho owner

Không phát sinh câu hỏi cần chốt chi phí, linh kiện chính hoặc phạm vi. Nếu bench loại clock chung, phương án tách clock sẽ cần review điện và quyết định owner trước đổi main.

## Đề xuất quyết định D-V3M-xx

- Bổ sung kết quả thực thi vào D-V3M-07 khi tích hợp W3. `DIN_ANA` GPIO21/pad23, clock GPIO4/5 chung, GPIO8 SCKI, GPIO6 DIN_DIG. Ghi điều kiện bench trước ký schematic.
- Bổ sung hợp đồng thực thi D-V3M-08. Native USB Serial/JTAG CDC-ACM với I2S5, raw 144.000 B/s đã có header, sequenced riêng mỗi cảm biến và END chốt counter. UART single V2 tiếp tục theo hợp đồng legacy.

## Tự kiểm

| Mục spec | Đối chiếu |
|---|---|
| §0–3 và §6.1–2, §6.7 | Một main, đúng hai mic, DIN độc lập và connector giữ theo ICD đang có. DIN2 trên pad 23 theo WROOM Bảng 3-1 và SoC Bảng 2-1/2-2. W3 nhận delta schematic. |
| §6.3–4 | PCM1808 tr. 7 và tr. 16–18, IDF v6.1.1 selector/role/enable, clock chung và tiêu chí bench trước đánh giá fallback. |
| §6.5–6 | Chọn stream phần mềm. Rail analog theo ICD và D-V2-25/26, nguồn đo thực và sequencing còn PENDING_HARDWARE. |
| §6.8–9 | I2S5 raw DMA hai sensor, metadata, CRC, sequence, backpressure và định mức 144.000 B/s. Đối chiếu startup INMP441 tr. 10, PCM1808 tr. 15–18 và I2S1–I2S4 V2. |
| §13 | Giữ G0, hardware và alignment PENDING_HARDWARE. Phạm vi PASS ở firmware/host dùng run mới, hash và negative controls. |

| Điểm có thể sai | Cách kiểm và mức bằng chứng |
|---|---|
| Nhầm GPIO với pad module hoặc mặc định input ở GPIO9 | Đối chiếu SoC Bảng 2-1/2-2 và WROOM Bảng 3-1, tách cột At Reset/After Reset khỏi glitch, kiểm N8R8 và pad NC trong netlist. **DATASHEET / TOOL_CHECK** |
| Slave ghi lại output BCLK/WS hoặc lệch cạnh lấy mẫu | So IDF `i2s_std.c`, `i2s_common.c`, selector ESP32-S3 và mẫu loopback. So PCM1808 bảng slave tr. 7 với Hình 5 và thứ tự enable/stop. Cạnh nội/đối chiếu scope **PENDING_HARDWARE**. |
| Nhầm 20 ns master với 40 ns slave hoặc coi APB là skew | Kiểm riêng danh định, bảng §6.6 tr. 7 và các giả thiết. Giữ `Δ` và biên nội trống đến khi đo. Kiểm mốc đồng bộ 4480/Fs, startup và fade-in PCM1808 tr. 15–18, INMP441 tr. 10. **DATASHEET / DERIVED** |
| Mất byte khi CDC nghẽn, CRC sai vẫn nhận hoặc trộn hai stream | Build fixture bằng encoder C, so payload âm/dương và byte đệm, phân mảnh đọc, CRC/header sai, gap USB, DMA lỗi, epoch/sequence lệch, thiếu hoặc cắt END. **SYNTHETIC_TEST** |
| Preset dual dùng nhầm pin V2 hoặc console chiếm USB | Kiểm macro sdkconfig, symbol link trong ELF, pin-map V2 và các preset trong Gate D. **FIRMWARE_BUILD / TOOL_CHECK** |

Lượt kiểm bảng nguồn tại `runs/20261129T022617Z_M-W2-D_pincheck` ghi **FAIL** vì PowerShell truyền dấu en dash trong phép so sánh Python qua stdin sai mã. Kiểm trực tiếp bảng PCM1808 tr. 7 và chạy lại với codepoint Unicode. `runs/20261129T022813Z_M-W2-D_pincheck-repeat` trả **PASS**, đúng 40 ns slave và 20 ns master, với SHA256 đầu vào khớp.

Giữ build lỗi `runs/20261129T021118Z_M-W2-D_gateA` và `runs/20261129T023919Z_M-W2-D_final1`. Lượt đầu thiếu header driver USB vì IDF thu dependency trước Kconfig. Chuyển khai báo USB sang điều kiện target ESP32-S3. Lượt sau dừng do API v6.1.1 nhận con trỏ cấu hình non-const. Khớp chữ ký header và sửa Gate D để lưu manifest kể cả khi fixture chưa được tạo. Hai lượt thăm dò `gateB` và `gateC` dừng sau khi đã thu kết quả ba preset V2. [ESP-IDF 6.1.1 Build System](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32s3/api-guides/build-system.html)

Ca tổng hợp `runs/20261129T024726Z_M-W2-D_gate-failcheck` ép GCC trả 19 trước khi có build. Gate ghi manifest **FAIL** kèm đúng nguyên nhân. Đối chứng ghi **PASS** trong `failure-control.json`.

Đã render Markdown kỹ thuật và handoff, xem từng trang và kiểm link nội bộ, xuống dòng, bảng và ký tự tiếng Việt. Bản xem và hash lưu tại `runs/20261129T025030Z_M-W2-D_visual-final/`.
