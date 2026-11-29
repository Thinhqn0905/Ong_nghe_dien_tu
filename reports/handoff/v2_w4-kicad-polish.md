# Bàn giao W4-KICAD-POLISH

## Task ID / Branch / Commit

**W4-KICAD-POLISH** · Codex-D · `v2w/w4-kicad-polish`. Baseline `e643e6e211aa33c31d6a8b46869d602ee59506c9`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-kicad-polish.md`.

## Goal

Đưa cổng `ADC_L` vào trong khung trang 3 analog A1 và xử lý annotation đầu nối cartridge ở sheet `08_Cartridge_V2`, trang 9 PDF main.

## Inputs and source revisions

- Master §1–3, §12, §15–16, D15–D36, D-V2-08/09/10/12/15, quy cách đầu ra, handoff V1 và hai finding của Codex-D. Dùng file meta và Evidence Integrity ở repo chính. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Review trước sửa](v2_w4-review-fix-d.md) · [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Datasheet cục bộ gồm JST eXH PDF tr. 3–5 cho số circuit, hướng chân 1 và mã 8 chân, Microchip DS20001685F tr. 15 Bảng 3-1 cho OUTA, TI SLES177B tr. 3 bảng chân cho VINL/VINR, tr. 14–17 Bảng 1–3 cho clock/mode, ESP32-S3-WROOM-1/1U v1.8 tr. 11–12 Bảng 3-1 cho GPIO/pad. Manifest lưu SHA-256 các bản PDF sử dụng.

## Commands executed / tool versions

KiCad 10.0.8, Python 3.10.11, Poppler 24.04.0, PyMuPDF 1.28.2 và Windows PowerShell 5.1. Hai verifier gọi generator, ERC, export netlist/PDF, kiểm pin và render PNG 150 dpi.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/main/verify.py --case v2_main
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/main/verify.py --case v2_main --repeat-of "$runs/20261128T185944Z_HW_SCH_v2_main"
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of "$runs/20261128T185944Z_V2-W2C_schematic"
py -3.10 hardware/schematic/main/check_netlist.py hardware/schematic/main/main.net --case v2_main
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net --bom hardware/schematic/cartridge_a1/bom_analog.csv
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File scripts/regress.ps1
```

`audit.py` so source, netlist và PDF với baseline. `source_check.py` kiểm lại từ bản sao của hai project trong worktree bằng `kicad-cli sch erc --severity-all --exit-code-violations`, rồi xuất netlist và gọi hai checker.

## Artifacts and evidence paths

- Bản vẽ đã xuất lại, report ERC và netlist main nằm trong thư mục source. BOM 07 dùng `MAIN.J7`. ICD 08 thêm một dòng ánh xạ. [PDF analog](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf) · [PDF main](../../hardware/schematic/main/main.pdf) · [BOM](../../hardware/handoff/07_bom.csv) · [ICD](../../hardware/handoff/08_pin_map_icd.md#j_cart--đầu-nối-đề-xuất)
- Hai lượt main có manifest, log netlist và 9 ảnh trang mỗi lượt. [Lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185944Z_HW_SCH_v2_main/manifest.json>) · [Lượt lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190052Z_HW_SCH_v2_main/manifest.json>)
- Hai lượt analog có manifest, log netlist và 4 ảnh trang cùng preview footprint mỗi lượt. [Lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185944Z_V2-W2C_schematic/manifest.json>) · [Lượt lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190054Z_V2-W2C_schematic/manifest.json>)
- Run đối chiếu lưu ảnh trước/sau, vùng pixel thay đổi và SHA-256 đầu vào/ra. Run kiểm source lưu lệnh, mã thoát và báo cáo strict ERC. [Đối chiếu baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190844Z_W4_KICAD_POLISH_review/manifest.json>) · [Kiểm source](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190935Z_W4_KICAD_POLISH_source/manifest.json>)
- Hồi quy V2 chạy đủ cấu hình mặc định trên worktree trước commit. Đã xem 8 trang V1 `rc_reset` và 4 ảnh adapter FreeCAD. Bốn ảnh trang analog và ảnh footprint của hồi quy trùng SHA-256 với ảnh đã xem. [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185944Z_REGRESS_V2/manifest.json>) · [Tổng hợp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185944Z_REGRESS_V2/summary.csv>) · [Đối chiếu render hồi quy](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191358Z_W4_KICAD_POLISH_regression-visual/manifest.json>)

## Results

| Hạng mục | Kết quả |
|---|---|
| Analog A1 | **PASS**. Nhãn `ADC_L` dịch 15,24 mm về trái, còn khoảng 9,8 mm tới khung trong. ERC 0 lỗi và 0 cảnh báo. Netlist 20 net, 93 đầu chân nối, 1 NC và 41/41 dòng BOM/footprint khớp. Sáu ca cài lỗi bị checker từ chối. |
| Main V2 | **PASS**. `J7` xuất hiện đúng một lần trong danh sách linh kiện, Value `J_CART`, MPN `B8B-XH-A(LF)(SN)`. ERC 0 lỗi và 0 cảnh báo. Export netlist và PDF sạch cảnh báo annotation. Checker đạt 30 net, 136 đầu chân nối, 28 NC. Ba ca cài lỗi bị checker từ chối, gồm chân 8 bị thay bằng chân 3 trên net 5V_ANA. |
| Lặp KiCad | **PASS**. Source, kết nối netlist và SHA-256 của 13 PNG trang khớp theo project giữa hai lượt. Ảnh footprint analog cũng trùng SHA-256. Kiểm nguồn đã copy bằng strict ERC và checker đều đạt. |
| Hồi quy V2 | **PASS 11/11**, mã thoát 0. Đạt DSP, bench host V1/V2, kích hoạt ESP-IDF v6.1.1, build hai preset, 54/54 bước kiểm pin cho mỗi preset, KiCad V1 `rc_reset` và analog A1, kiểm hình học FreeCAD. Gate E vẫn `CONDITIONAL`, G0 `PENDING_HARDWARE`. |

## Scope of evidence

Kết quả KiCad xác nhận bản vẽ và kết nối tĩnh trong phạm vi `DESIGN_ASSUMPTION`. Hồi quy dùng `SYNTHETIC_TEST` cho DSP, bench host và test ngưỡng pin, `FIRMWARE_BUILD` cho hai preset. Đo điện, acoustic, độ khớp và phantom ở mẫu thật vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

`J7` là reference tiếp theo sau `J1` đến `J6`. Generator đặt UUID thực thể theo reference nên UUID của connector đổi cùng `J7`. Báo cáo render áp dụng cho PDF A3 ở KiCad 10.0.8. Điều kiện nguồn lab và ngưỡng pin analog tiếp tục theo D-V2-10.

## Impact on V1 and shared interface

Đối chiếu netlist đầy đủ cho thấy kết nối, số thứ tự 8 circuit và MPN của đầu nối khớp baseline. Main V2 giữ đủ 25 net V1 và đầu J2 fixture V1. Theo D31/D32/D35/D36, digital dùng cầu chia 160 kΩ/51 kΩ, chờ VBAT 30 ms, dừng dưới 4,0 V và RC EN với brownout 2,98 V. Cả hai preset dùng GPIO4/5/6 cho BCLK/WS/DIN, PCM1808 dùng thêm GPIO8 cho MCLK theo D-V2-09.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp ID.** Ghi `J7` là reference KiCad/BOM của cổng main V2 và `J_CART` là Value/tên giao diện. Dùng ICD 08 và giới hạn fixture D-V2-15 khi nhận bản vẽ.

## Tự kiểm

| Yêu cầu và nguồn | Cách có thể sai và phép kiểm đã làm |
|---|---|
| Trang 3 analog. Master §6.3, DS20001685F tr. 15 Bảng 3-1, SLES177B tr. 3 bảng chân. | Nhãn chạm khung, bị che hoặc tuột dây khỏi C7. Xem toàn trang và vùng C7 ở render 150 dpi, đo khoảng trống đến khung, so net `ADC_L` đủ C7.2, U3.13 (VINL) và TP14.1. |
| Ref/Value/BOM/ICD và 8 circuit. Master §3, D-V2-09/12/15, JST eXH tr. 3–5, TI SLES177B tr. 3 và Espressif WROOM-1 tr. 11–12 Bảng 3-1. | Ref trùng hoặc MPN/footprint mất, pin 3 và 8 đảo, GPIO8 lạc sang pad khác. Đếm `J1`–`J7`, so Value/MPN/BOM và đối chiếu netlist với ICD từng circuit. Kiểm nút chính BCLK.3, 5V_ANA.8, MCLK.7/U1.12. Xác nhận ca cài lỗi pin 3/8 bị từ chối. |
| ERC và xuất PDF/netlist. Master §12, §15–16. | PDF cũ bị copy nhầm, annotation chỉ xuất hiện khi export, hoặc generator làm đổi trang khác. So SHA-256 bản copy, kiểm log export và ERC cả hai source, xem đủ 9 trang main, 4 trang analog và ảnh footprint. So pixel với baseline ở 150 dpi, thay đổi chỉ trong vùng nhãn trang 3 analog và vùng ref/Value trang 9 main. |
| Chạy lặp và bảo toàn V1. Master §2.7, §16, D31–D36. | Kiểm sai chế độ hoặc vô tình đổi chân V1. Chạy lại hai verifier bằng `--repeat-of` trong run mới, đối chiếu netlist toàn phần với baseline và xem kết quả hồi quy `rc_reset`. |

Giữ run audit đầu `20261128T190757Z_W4_KICAD_POLISH_review` ở trạng thái `FAIL` vì phép kiểm phụ giả định netlist sắp ref theo số. Run audit kế tiếp sắp danh sách ref trước khi so và xác nhận mỗi ref xuất hiện đúng một lần.
