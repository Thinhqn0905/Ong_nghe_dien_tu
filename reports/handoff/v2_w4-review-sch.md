# Bàn giao W4 · Review độc lập schematic V2

## Task ID / Branch / Commit

`w4-review-sch`, Codex-D, branch `v2w/w4-review-sch`. Baseline của tất cả run là `a153f2b7b3a1428012634d347d50a2d9771b869b`, cùng HEAD tích hợp `v2/dual-path` lúc bắt đầu. SHA của commit hai báo cáo tra bằng `git log -1 --format=%H -- reports/handoff/v2_w4-review-sch.md`.

## Mục tiêu

Rà soát điện độc lập cho cartridge A1, đối chiếu datasheet từng chân với schematic, ICD, reference netlist, Kconfig, BOM và D-V2-08/09/10. Kiểm regression V1 `rc_reset` ở entry point của repo.

## Đầu vào và revision

- Master prompt §1–3, §6.3, §10 và §12, §15–16. `decisions/DECISIONS.md` D15–D36 và D-V2-08/09/10. V1 tham chiếu `42378ba` và review wave 3.
- A1 KiCad `5e93dab` / `b5a956c`, firmware `0c87889`, BOM chung `0b73f3c`, ICD và reference netlist tại baseline. Header A1 lịch sử lấy từ `4913e8d` để kiểm hậu quả của hướng dẫn lắp cũ.
- PDF hãng từ `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Đã kiểm magic `%PDF` và SHA-256 trên các bản dùng trực tiếp. Provenance và URL ICS/MCP/PCM xem [sources.json](../../docs/v2/afe/sources.json).

| PDF | SHA-256 |
|---|---|
| `ICS-40730_DS-000139_Rev1.1.pdf` | `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901` |
| `MCP6022_DS20001685F.pdf` | `628caaef3fbc5d8a00edb0cccbd612ca2a24b15a27b2446b78fc7906cd061738` |
| `PCM1808_SLES177B.pdf` | `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` |
| `ESP32-S3.pdf` v2.2 | `2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f` |
| `ESP32-S3-WROOM-1.pdf` v1.8 | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` |
| `INMP441.pdf` Rev. 1.1 | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` |
| `JST_XH_eXH.pdf` | `9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90` |

## Lệnh và phiên bản công cụ

Python 3.10.11, KiCad 10.0.8, Poppler `pdftoppm` 24.04.0, PyMuPDF 1.28.2.

```powershell
$env:PYTHONIOENCODING='utf-8'
$runRoot = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/analog_v2/verify.py
py -3.10 hardware/schematic/analog_v2/verify.py --repeat-of "$runRoot/20261128T181415Z_V2-W2C_schematic"
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset --repeat-of "$runRoot/20261128T181415Z_HW_SCH_rc_reset"
git diff 42378ba a153f2b -- hardware/schematic/stethoscope_v1/
git show 4913e8d:docs/v2/afe/reference_netlist.md
```

Ngoài checker repo, đọc XML bằng Python `xml.etree.ElementTree`, tra net theo (ref, pin), đối chiếu trực tiếp với bảng datasheet và xác nhận U2.8/U3.3 là hai chân IC duy nhất trên 5V_ANA. So bản netlist đã commit với hai lần export theo tập đầu chân, giá trị và footprint.

## Artifacts và bằng chứng

- [Báo cáo review độc lập](../review/v2_hw_review_by_D.md) chứa bảng finding, đủ 26 chân IC, bảng đối chiếu yêu cầu và tiêu chí đóng.
- Run dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Mỗi run có `manifest.json`, `metrics.csv`, log, netlist, PDF và PNG. Dùng SHA-256 trong manifest để đối chiếu đúng artifact, ưu tiên `erc.rpt` và `check.log` hoặc `netlist-check.log` để đọc kết quả.

| Kiểm | Run đầu | Run đối chiếu tường minh |
|---|---|---|
| A1 | `20261128T181415Z_V2-W2C_schematic` | `20261128T181524Z_V2-W2C_schematic` |
| V1 `rc_reset` | `20261128T181415Z_HW_SCH_rc_reset` | `20261128T181439Z_HW_SCH_rc_reset` |

Run A1 `20261128T181442Z_V2-W2C_schematic` cũng PASS. Lần đó shell không chọn được đường dẫn `--repeat-of` vì lọc sai hậu tố tên run, nên dùng run 18:15:24Z làm bằng chứng đối chiếu.

## Kết quả

- **A1 `PASS` ở phạm vi file CAD.** ERC 0 lỗi/0 cảnh báo. 17 net, 87 đầu chân nối, 1 NC, 38/38 vị trí khớp BOM/footprint A1. Hai lần có cùng source, kết nối, render bốn trang và ảnh footprint. Digital logic và phân rail danh định khớp theo nguồn hãng.
- **V1 `PASS` ở phạm vi regression CAD.** ERC 0/0, 25 net/116 đầu chân, 29 NC, 0 DNP. Run đối chiếu có cùng source, netlist và tám PNG.
- **V2 `CONDITIONAL`.** Có một blocker tài liệu harness (F01), bốn major (F02–F05) và hai minor (F06–F07). F01 chặn cấp điện theo hướng dẫn header cũ vì có thể chập 3V3 và đưa 5 V vào BCLK. Sourcing mic/carrier giữ `PENDING_PROCUREMENT`. Bench analog đang `BLOCKED` do thiếu mẫu/carrier và fixture nguồn đã kiểm. Main tích hợp, nguồn pin và đo điện giữ `PENDING_HARDWARE`.

## Phạm vi bằng chứng

`DESIGN_ASSUMPTION` cho topology, mapping và đối chiếu định mức. PASS trong manifest là kết quả kiểm KiCad, không phải phép đo. Tài liệu firmware tích hợp có bằng chứng `FIRMWARE_BUILD` và `SYNTHETIC_TEST` từ w2-fw-adc. Phiên này đọc lại cấu hình và code capture, không build hoặc đo lại firmware.

## Giới hạn và giả định

Review điện bám đúng A1 đã merge. C đang vẽ lại dây ở worktree khác, cần rà lại netlist khi revision đó vào nhánh tích hợp. So render để đọc chân, cực tụ và net, không chấm cách trình bày analog. Chưa có trace nguồn, LA, mẫu linh kiện, đo cáp, đo phantom hoặc xác nhận DFM. Chưa thể xác nhận Ceff của mã tụ cụ thể, dòng nạp khởi động, độ ổn định, tải DOUT và headroom/noise thực tế. Bằng chứng nguồn pin D-V2-10 và SIM02 slow-ramp V1 giữ kết luận cũ.

## Ảnh hưởng lên V1 và giao diện dùng chung

Regression giữ GPIO4/5/6, pull-down SD, J2 digital, RC 10 kΩ/1 µF, cấu hình brownout 2,98 V và VBAT 160 kΩ/51 kΩ với mốc 30 ms/dừng dưới 4,0 V. J_CART 8 chân là giao diện V2 đề xuất. A1 J1 cùng thứ tự circuit với J_CART. Hợp đồng 3,3 V, GND và I²S giữ nguyên. GPIO8 và 5V_ANA cần xuất tuyến ở main/fixture analog trước nghiệm thu V2.

## Quyết định mở và bước kế tiếp

**Đề xuất D-V2-13, coordinator xác nhận số khi ghi.** Lấy circuit 1:1 của J_CART↔A1 J1 tại baseline KiCad làm hợp đồng harness V2. Đóng F01 khi ICD, tài liệu nguồn/kiến trúc và sơ đồ fixture cùng revision, rồi áp continuity/cách ly/điện áp từng hốc trước cấp nguồn. Chốt cách strap với C/E, đồng bộ BOM và default discard theo firmware. Giữ A1/nguồn lab `CONDITIONAL` cho đến khi có mẫu và trace A-B01–03, giữ ngưỡng pin analog là quyết định riêng theo D-V2-10.

## Tự kiểm

Đã xem từng trang A1 1–4 (giao diện, mic, bias/gain, ADC) và ảnh footprint mic, cùng V1 1–8 (tổng, nguồn, reset, MCU, mic, USB, VBAT, điểm đo). Đọc được các chân/net, ghi chú nguồn và cực tụ cần review. Các render run đối chiếu khớp SHA-256 với run đầu theo checker. PDF đã commit khớp raster từng trang với PDF sinh mới khi render cả hai bằng PyMuPDF. Các sheet KiCad đã commit cũng khớp nội dung với bản sinh mới sau chuẩn hóa xuống dòng. Checklist từng chân và từng yêu cầu nằm trong báo cáo.

| Kết quả có thể sai do | Phép kiểm đã làm |
|---|---|
| Tên net hoặc symbol trùng dự kiến nhưng gán nhầm pin IC | Đọc XML mới xuất, tra datasheet theo số chân/package, kiểm riêng 26 chân IC, tám chân J1 và mọi đầu chân R1–R6/C1–C14. |
| Cáp lắp theo pinout A1 trước merge hoặc bị đảo mặt phích | So bảng trong `4913e8d`, bảng ICD và J1 hiện tại. Phát hiện đường 3V3→GND và 5V→BCLK nếu áp mapping cũ. Checker từ chối netlist thử đổi J1.1/J1.8. |
| Gain thực trên source sai hoặc OUT− bị chập | Tính độc lập theo R2/R3 và kiểm nút FB, VBIAS, NC. Checker từ chối cả biến thể R2 19 kΩ và nối U1.3 xuống GND. |
| Rerun sai revision, sai case reset hoặc PDF trông giống khi net thay đổi | Đọc baseline trong manifest, so case `rc_reset`, kết nối, linh kiện và hash render giữa các lần chạy. Kiểm D31/D32/D35/D36 với source và cấu hình thực. |
| ERC PASS làm bỏ sót xung đột giữa tài liệu và firmware | So ICD/BOM/reference netlist với pin, slot, rail, strap và 3500 ms ở code tích hợp. Các sai khác đi vào bảng F01–F07. |
