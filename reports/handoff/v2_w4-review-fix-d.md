# Bàn giao W4-REVIEW-FIX-D — Review sau sửa và regression firmware

## Task ID / Branch / Commit

**W4-REVIEW-FIX-D** · `v2w/w4-review-fix-d` · Base `a9b17cdf031ba4a66ef2d903fe5ceb1cb18cc5dc`. Commit chứa tệp này là bản bàn giao. Manifest lưu SHA-256 của các nguồn đã build và artifact.

## Goal

Xác minh F03 trên `v2/dual-path`, gắn kiểm thử GPIO PCM1808 với bảng J_CART của ICD, build lại cả hai preset và review F02/F04 theo commit của Codex-C.

## Inputs and source revisions

- Master §1–3, §8, §12, §15–16, hợp đồng đầu ra, D28/D31/D32/D35/D36, D-V2-08–11 và review độc lập của Codex-D. F03 được sửa ở `e31995a2b2b1b5a68161e621ff211e9435b111e9`. [ICD 08](../../hardware/handoff/08_pin_map_icd.md) · [Bàn giao firmware 12](../../hardware/handoff/12_firmware_handoff.md) · [Review](../review/v2_hw_review_by_D.md)
- Schematic C `6f008fa`, đã vào `v2/dual-path` tại `72f3a93`. `1cdbc6f` ghi D-V2-12 cho main/strap và D-V2-15 cho quy trình fixture 1:1. Đối chiếu ICD 08 trong worktree build, draft 4 tại `1cdbc6f` và draft 5 tại `392632d`. Bàn giao C tại `6f008fa:reports/handoff/v2_w2-main-v2.md`.
- PDF địa phương trong `references/datasheets/`, lưu hash trong manifest. WROOM-1/1U v1.8 tr. 11–12 Bảng 3-1 cho GPIO và pad. PCM1808 SLES177B tr. 3–4 cho chân/rail, tr. 14 Bảng 1 cho tỷ lệ clock, tr. 16–17 Bảng 2/3 và Hình 24 cho mode, slot, tr. 16–19 cho POR và fade-in, tr. 20 §8.2.2.1 cho strap. INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12 cho 64 SCK/frame, 24 bit và chọn slot trái khi L/R thấp.

## Commands executed / tool versions

ESP-IDF v6.1.1 (`051e4c4eb20346e043cdd47bc388fde75ff8af63`), Xtensa GCC 15.2.0, MinGW GCC 6.3.0, Python 3.10.11 và KiCad 10.0.8. Các lệnh `set-target esp32s3`, `build`, `image-info` và GCC ghi trong `commands.txt` từng run.

```powershell
git grep -n -i -E '1[,.]12[[:space:]]*s|1120[[:space:]]*ms' v2/dual-path -- . ':!reports'
git -C E:/PROJECTS/ong_nghe_wt/w2-main-v2 log -3 --oneline
$env:PYTHONIOENCODING = 'utf-8'
$stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
$run = "E:/PROJECTS/ong_nghe_dien_tu/runs/${stamp}_W4_REVIEW_FIX_D_regression"
New-Item -ItemType Directory -Path $run | Out-Null
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File firmware/capture_i2s/tests/build_gate_d.ps1 -Run $run
py -3.10 experiments/tools/check_capture_v2.py $run
```

Gate D gọi `check_pcm1808_pins.py` với ICD 08, `sdkconfig.defaults.pcm1808` và `$run/pcm1808/sdkconfig`. Lượt xác nhận dùng thư mục mới. Gate D lưu JSON đối chiếu pin. Replay chạy kiểm framing và entry point `bench.py capture` / `inspect` trên dữ liệu tổng hợp.

Lấy snapshot C bằng `git -C <worktree-C> archive 6f008fa`. Chạy `kicad-cli sch export netlist --format kicadxml`, `kicad-cli sch export pdf`, rồi `pdftoppm -r 100 -png` cho từng sơ đồ. `verify_schematic.py` trong run kiểm các đầu chân và so hai lượt xuất. Dùng định dạng XML cho netlist A1 và S-expression KiCad cho netlist đã commit của main.

## Artifacts and evidence paths

- [Trạng thái findings](../review/v2_hw_review_by_D.md#trạng-thái-sau-sửa) · [Test GPIO](../../experiments/tools/check_pcm1808_pins.py) · [Preset PCM1808](../../firmware/capture_i2s/sdkconfig.defaults.pcm1808) · [Gate D](../../firmware/capture_i2s/tests/build_gate_d.ps1).
- Build/replay `20261128T183108Z_W4_REVIEW_FIX_D_regression1` và `20261128T184132Z_W4_REVIEW_FIX_D_regression2`. Mỗi run có `manifest.json`, `commands.txt`, log build, image, `sdkconfig` riêng, `pcm1808-pin-map.json`, CSV VBAT và `capture-v2-results.json`. Manifest dẫn tới capture/inspect tổng hợp theo T03. Lượt hai lưu thêm `comparison.json`, `negative-cases.json` và `pcm1808-pin-map-dual-path.json` kiểm ICD tại `1cdbc6f`.
- Run `20261128T185649Z_W4_REVIEW_FIX_D_icd` kiểm ICD draft 5, BOM 07, tài liệu mạch và bàn giao firmware 12 tại `392632d`. JSON mapping trùng kết quả Gate D với `sdkconfig` từ lượt build thứ hai.
- Các run nằm trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Lượt đầu `20261128T182954Z_W4_REVIEW_FIX_D_regression1` giữ trạng thái `FAIL` ở wrapper PowerShell. `ErrorActionPreference=Stop` làm wrapper dừng khi ESP-IDF ghi banner kích hoạt ra stderr. Lượt retry thu riêng log và kiểm mã thoát tiến trình.
- Review KiCad `20261128T184325Z_W4_REVIEW_FIX_D_schematic` và `20261128T184826Z_W4_REVIEW_FIX_D_schematic_repeat`. Net của bản mới xuất khớp netlist commit C. PNG 13/13 trang trùng SHA-256. `electrical-review.json` và `manifest.json` ghi kết quả. Lượt lặp `20261128T184603Z_W4_REVIEW_FIX_D_schematic_repeat` giữ `FAIL` của bộ đọc XML khi gặp netlist main dạng S-expression. Lượt sau dùng định dạng đúng cho từng netlist.

## Results

| Hạng mục | Kết quả | Mức bằng chứng |
|---|---|---|
| F03 | PASS tài liệu. ICD 08 và bàn giao 12 ghi 3500 ms, 219 × 256 = 56.064 mẫu. Quét `v2/dual-path` ngoài `reports/` không còn chuỗi cũ. | `FIRMWARE_BUILD` cho preset, `DESIGN_ASSUMPTION` cho settling AFE |
| J_CART ↔ ICD ↔ preset | BCLK.3/GPIO4, WS.4/GPIO5, DIN.6/GPIO6, MCLK.7/GPIO8. Kconfig khóa bốn giá trị cho PCM1808. Preset ghi rõ cả bốn và test lấy expected từ bảng ICD. | `FIRMWARE_BUILD` / `SYNTHETIC_TEST` |
| Build và replay | Hai lượt đều đạt cho INMP441 và PCM1808. Mỗi preset đạt 54/54 kiểm VBAT, replay 480.000 mẫu mono ở 16 kHz, không rớt frame trong luồng sạch. Luồng lỗi thử CRC, header, gap và source drop. Giữa hai lượt, 15 artifact cấu hình/host trùng SHA-256. | `FIRMWARE_BUILD` / `SYNTHETIC_TEST` |
| F02 | PASS CAD và tài liệu. MD0 U3.10/R7, MD1 U3.11/R8, FMT U3.12/R9, mỗi net riêng xuống DGND qua 10 kΩ 1%. ICD 08 và BOM 07 tại `392632d` khớp `6f008fa`. | `PENDING_HARDWARE` cho mức strap |
| F04 | PASS tám circuit J_CART ↔ J1 ↔ ICD và tài liệu nguồn main. GPIO4/5 đi qua R2/R3 0 Ω, GPIO6 đến DIN, GPIO8 từ WROOM pad 12 đến chân 7 và TP8. Chân 8 là 5 V lab từ J6 qua F1 100 mA + Q2 AO3401A. Chân 1 nhận 3V3 từ AP2112 qua R5. | `CONDITIONAL` cho fixture và nguồn bench |
| Trình bày KiCad | A1 tr. 3 có cổng và nhãn `ADC_L` cắt khung phải. KiCad cảnh báo annotation khi xuất netlist main V2. Trên bản sao độc lập, đổi reference thực thể `J_CART` thành `J7` làm cảnh báo biến mất. Cần sửa source và render lại trước khi chốt bản vẽ. | `CONDITIONAL` |

## Scope of evidence

Nguồn và cấu hình tĩnh, image ESP32-S3, test host từ `sdkconfig` đã sinh và dữ liệu I²S tổng hợp. Đo timing, trình tự rail, AFE settling và throughput UART trên mẫu thật vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

Test đọc bảng Markdown trong mục `J_CART` của ICD 08. Nếu đổi định dạng bảng, cập nhật test cùng ICD. Với PCM1808, 56.064 mẫu chỉ tính các block RX thành công bị bỏ. Main V2 giữ AP2112 cho rail 3V3. Fixture 3,30 V trực tiếp theo D-V2-10 cần cách ly đầu ra LDO. Đường J6/F1/Q2 cần nguồn giới hạn dòng và kiểm backfeed, inrush, ramp, rail/clock tại IC trên mẫu thật.

## Impact on V1 and shared interface

Digital dùng GPIO4/5/6, MCLK unused, INMP441 slot trái và framing I2S2. Các preset giữ brownout danh định 2,98 V, cầu chia 160/51 kΩ, thời gian chờ VBAT 30 ms và dừng dưới 4,0 V. Main dùng một cartridge mỗi lần, lắp khi tắt nguồn. Ngưỡng pin analog đang mở theo D-V2-10.

## Open decisions / next step

Đề xuất **D-V2-16** (ID dự kiến, coordinator rà lại) đưa kiểm preset PCM1808 với bảng J_CART vào Gate D. Khi đổi GPIO, đồng bộ ICD, schematic và preset trong cùng thay đổi, sau đó chạy lại Gate D. C xử lý hai điểm KiCad. Owner dùng A-B01/A-B02/A-B03 xác nhận rail/clock và settling.

## Tự kiểm

| Cách sai hoặc yêu cầu | Kiểm cụ thể |
|---|---|
| Nhầm WROOM pad 12 với GPIO12, hoặc đánh số hốc theo hướng nhìn | Bảng J_CART.3/.4/.6/.7 và WROOM Bảng 3-1 cho chân vật lý 4/5/6/12. Phân biệt hốc và GPIO trong JSON. |
| Kconfig ghi đè pin sai hoặc preset dựa vào mặc định | So cả preset và `sdkconfig` với ICD độc lập. Từ chối 4/4 ca sửa dữ liệu có chủ đích: MCLK sai, thiếu DIN trong preset, DIN sai trong `sdkconfig` đã build và WS sai trong ICD. |
| DOUT nhầm chiều hoặc chọn nhầm format/kênh | PCM1808 tr. 3, 16–17 và INMP441 tr. 10–12. Driver ánh xạ GPIO6 vào DIN, master Philips 2 × 32 bit, slot trái. Replay kiểm framing, dấu, byte đệm, số mẫu và phản hồi lỗi với dữ liệu tổng hợp. |
| Tính discard 56.000 mẫu hoặc tính mốc từ cấp nguồn | `ceil(3500 × 16 / 256) × 256 = 56.064` mẫu sau start RX, metadata I2S3 được kiểm khi replay. SLES177B tr. 16–19 quy định thời gian ADC theo rail và clock. Cần trace riêng cho hai rail và AFE. |
| Hồi quy ngưỡng pin hoặc brownout V1 | Kiểm cấu hình sinh ra theo D31/D32/D35/D36 và fixture VBAT cả hai preset. `sdkconfig`, fixture capture và CSV VBAT digital trùng SHA-256 với `20261128T175908Z_W2_FW_ADC_release2`. |
| Đảo đầu giắc, cấp 5 V lên logic hoặc nối cứng strap | Kiểm tám circuit trong XML, đường J6/F1/Q2 và ba net strap độc lập. Đối chiếu SLES177B tr. 3–4, 16, 20 với các endpoint ở cả hai đầu. |
| Trình bày schematic | Đã render và xem từng trang A1 1–4 và main 1–9. Kiểm riêng cổng ADC_L, ba điện trở strap, GPIO8 và J_CART. Các điểm cần C xử lý ghi ở bảng kết quả. |
