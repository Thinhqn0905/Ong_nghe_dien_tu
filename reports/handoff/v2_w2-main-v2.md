# Bàn giao w2-main-v2 — main J_CART và strap PCM1808

## Task ID / Branch / Commit

- Task ID: **V2-W2-MAIN / w2-main-v2**, profile codex-C.
- Branch: `v2w/w2-main-v2`; baseline `a9b17cdf031ba4a66ef2d903fe5ceb1cb18cc5dc`.
- Commit bàn giao: commit chứa tệp này; lấy SHA bằng `git log -1 --format=%H -- reports/handoff/v2_w2-main-v2.md`.
- Ngày 2026-11-29 Asia/Bangkok; tên run theo UTC ngày 2026-11-28.

## Goal

Đóng phần CAD của **F04** bằng main V2 có J_CART/MCLK/nguồn lab 5 V và **F02** bằng ba điện trở strap 10 kΩ. Giữ 25 net, 42 linh kiện và chức năng V1. **HANDOFF_READY cho gói source CAD; mạch điện vẫn CONDITIONAL / PENDING_HARDWARE.**

## Inputs and source revisions

Đã đọc master §1–3, §6.3, §10, §15–16; D15–D36/D-V2-08–11; output contract, HANDOFF_V1, ICD08, review độc lập Codex-D và các handoff schematic. Meta, Evidence_Integrity và Session_Checklist đọc bằng đường dẫn tuyệt đối ở repo chính; không sửa. Dùng skill ponytail để mở rộng bộ sinh/checker hiện có, không thêm dependency.

| Đầu vào | Revision / điều khoản đối chiếu |
|---|---|
| [Review Codex-D](../review/v2_hw_review_by_D.md) | F02 strap; F04 main chưa có MCLK/5 V/J_CART |
| [ICD08](../../hardware/handoff/08_pin_map_icd.md) | Bảng J_CART circuit 1–8, GPIO4/5/6/8, hai dây GND, lắp nguội |
| [Quyết định](../../decisions/DECISIONS.md) | D31/32/35/36 giữ nguyên; D-V2-09 GPIO8; D-V2-10 nguồn analog bench có điều kiện |
| PCM1808 SLES177B | Tr.3 pinout; tr.4 rail; tr.16 Bảng 2/3 slave/I²S; **tr.20 §8.2.2.1: mỗi control pin qua 10 kΩ**; tr.21 mass/tụ |
| ESP32-S3-WROOM-1 v1.8 | Tr.11–12 Bảng 3-1: GPIO4/5/6 ở pad 4/5/6; **GPIO8 ở pad 12**; GPIO35–37 dành PSRAM N8R8 |
| JST eXH | Tr.1 pitch 2,50 mm; tr.3–5 circuit 1, header B8B-XH-A, housing XHP-8, terminal |
| AO3401A Rev.3.1 | Tr.1 P-MOSFET, giới hạn VGS ±12 V; tái dùng symbol/footprint và cấu hình chống đảo cực Q1 cho Q2 |

PDF tái dùng trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, kiểm `%PDF`; không tải tài liệu mới. URL/ngày truy cập có trong `docs/v2/afe/sources.json`, `PCM1808_SLES177B.v2-w1-mech.json`, `JST_XH_eXH.v2-w2-cad-connector.json` và manifest run. Hash PDF đối chiếu:

| PDF | SHA-256 |
|---|---|
| PCM1808_SLES177B.pdf | `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` |
| ESP32-S3-WROOM-1.pdf | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` |
| AO3401A.pdf | `0d8e3261ae280e007b5837fff60c55142f2d92af71edc4d02aee6f7a760a785c` |
| JST_XH_eXH.pdf | `9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90` |

## Commands executed / tool versions

Python 3.10.11, KiCad 10.0.8, PyMuPDF 1.28.2; Poppler/version đầy đủ trong `poppler-version.log` của main. Chạy từ worktree:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case rc_reset
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183652Z_HW_SCH_v2_main
py -3.10 hardware/schematic/analog_v2/verify.py
py -3.10 hardware/schematic/analog_v2/verify.py --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T183653Z_V2-W2C_schematic
git diff --check
```

Mỗi entry point sinh source sạch trong run mới, gọi ERC `--exit-code-violations`, export netlist/PDF, render **150 dpi**. Main dùng `pdftoppm`; analog dùng PyMuPDF. Lệnh KiCad chi tiết, input/output SHA-256 và exit/error nằm trong manifest/log. Kiểm bổ sung bằng Python: so 42 component block V1 với V2; đọc bảng EXPECTED từ `git show HEAD:.../check_netlist.py`; so 17 net analog cũ với baseline XML; đối chiếu SHA-256 ảnh trước/sau.

## Artifacts and evidence paths

| Artifact source | Nội dung |
|---|---|
| [Main V2](../../hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch), [PDF](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf), [netlist](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net) | Tên project/path giữ tương thích; **9 trang A3**, trang 9 mới J_CART/J6/F1/Q2/TP8/TP9 |
| [Main verification](../../hardware/schematic/stethoscope_v1/verification.json), [ERC](../../hardware/schematic/stethoscope_v1/erc.rpt) | Metric, run/hash và log xem ảnh |
| [Analog PDF](../../hardware/schematic/analog_v2/analog_v2.pdf), [netlist](../../hardware/schematic/analog_v2/analog_v2.net), [BOM source](../../hardware/schematic/analog_v2/bom_analog.csv) | 4 trang A3, R7/R8/R9 10 kΩ, 41 vị trí |
| [Analog verification](../../hardware/schematic/analog_v2/verification.json), [ERC](../../hardware/schematic/analog_v2/erc.rpt) | Metric, run/hash và log xem ảnh |

Run ở `E:/PROJECTS/ong_nghe_dien_tu/runs/`:

| Run | Kết quả |
|---|---|
| `20261128T183353Z_HW_SCH_rc_reset` | Regression V1: ERC 0/0, 25 net/116 đầu chân/29 NC, 8 trang |
| `20261128T183652Z_HW_SCH_v2_main` | Main V2 lần chuẩn: PASS |
| `20261128T183750Z_HW_SCH_v2_main` | Lặp main: PASS; source/net/component/9 PNG khớp |
| `20261128T183653Z_V2-W2C_schematic` | Analog lần chuẩn: PASS |
| `20261128T183751Z_V2-W2C_schematic` | Lặp analog: PASS; source/net/4 PNG/ảnh footprint khớp |
| `20261128T184006Z_V2-W2-MAIN_review` | Đối chiếu baseline git, 42 component V1, 17 net analog cũ và hash ảnh/source xuất bản |

Giữ nguyên run FAIL `20261128T183227Z_HW_SCH_v2_main` (thiếu port phân cấp 3V3_MIC bị ERC phát hiện) và `20261128T183333Z_HW_SCH_v2_main` (bộ tạo lỗi thử chưa xử lý xuống dòng của netlist). Đã sửa nguyên nhân và chạy mới. Run analog `183353Z` PASS điện học, sau đó chỉ bổ sung chú thích slave trên trang 4 và chạy lại; không xóa dữ liệu cũ.

## Results: PASS / FAIL / BLOCKED / CONDITIONAL / PENDING

- **F04 — PASS trong phạm vi CAD:** main 30 net/136 đầu chân/28 NC, 49/49 footprint tồn tại, 0 DNP. 25 net V1 chỉ thêm node; cả 42 component cũ giữ nguyên field. U1.12 không còn NC; MCLK nối J_CART.7 và TP8.
- **F02 — PASS trong phạm vi CAD:** U3.10 → R7 10 kΩ → GND/DGND; U3.11 → R8; U3.12 → R9. 20 net/93 đầu chân/1 NC, 41/41 BOM/footprint, 34 chân custom đối chiếu độc lập, ERC **0 lỗi/0 cảnh báo**. Các net analog cũ chỉ đổi GND tại ba strap, thêm ba net MD0/MD1/FMT.
- Main **giữ J2** cho fixture INMP441 V1. Chỉ gắn một cartridge qua J2 hoặc J_CART, không dây Y/DIN song song; J_CART digital bỏ cos 7/8 và tắt nguồn J6.
- J_CART.1 = `3V3_MIC` hiện có qua R5, tương ứng `3V3_CART` ở analog; .2/.5 = GND; .3/.4/.6 = I2S_SCK/WS/SD; .7 = MCLK GPIO8; .8 = 5V_ANA.
- J6 JST XH 2P: lab **5,00 V**, chân 1 (+) qua **F1 100 mA → Q2 AO3401A** chống đảo cực tới 5V_ANA/J_CART.8/TP9; chân 2 GND. R26 10 kΩ kéo gate Q2 xuống GND. Không nối 5 V vào rail 3V3, VBAT, USB_VBUS hoặc GPIO.
- Bộ kiểm chủ động từ chối **3/3 lỗi main + 6/6 lỗi analog**, gồm sai GPIO MCLK, đưa 5 V lên BCLK, đấu sai Q2, đảo connector, sai gain, short OUT−, nối cứng MD0 và strap 0 Ω.

## Scope of evidence

**DESIGN_ASSUMPTION** cho schematic, connector/footprint/bảo vệ; **SYNTHETIC_TEST** cho ERC/netlist, lỗi cố ý và chạy lặp. Không có BENCH_MEASURED/PHANTOM_MEASURED; không build firmware trong gói này. HANDOFF_READY chỉ cho source CAD để review/tiếp tục thử nghiệm.

## Limitations / assumptions

- Nguồn lab phải giới hạn dòng, kiểm cực tính, continuity và điện áp từng circuit trước gắn cartridge. F1 100 mA/footprint 1206 là DESIGN_ASSUMPTION; MPN, I²t và inrush chưa duyệt. Q2 không bảo vệ quá áp hoặc backfeed từ nguồn ở cartridge; không cấp đồng thời qua cartridge.
- Đường 3V3 main vẫn từ AP2112/R5 V1 để bảo toàn net cũ. Chưa thêm đầu inject lab 3,30 V trực tiếp. Bench hai rail lab theo D-V2-10 cần fixture cách ly đầu ra LDO trước khi cấp thẳng 3,30 V; không nối nguồn lab vào đầu ra LDO còn hoạt động. Kiểm tải/rail/sequence trước khi phát clock.
- Nguồn pin/boost analog, ngưỡng dừng analog, ripple, ramp RC, timing/cáp, noise, VINR AC-ground và fit còn CONDITIONAL/PENDING_HARDWARE; sourcing PENDING_PROCUREMENT. Không suy ERC thành bằng chứng bảo vệ phần cứng thực tế.
- BOM/ICD/handoff chung ngoài phạm vi: Codex-E cần đồng bộ main mới, BOM analog 41 vị trí và lượng connector. Không sửa `hardware/handoff/`, decisions hoặc meta; không push, không PCB/Gerber, không APP/BLE, không mua hàng.

## Impact on V1 and shared interface

Regression V1 25 net/29 NC PASS; 42 component cũ giữ nguyên, không chuyển chân hoặc đổi giá trị. Q1, U5, J4 ba chân, shield GND, RC 10 kΩ/1 µF, R11/R12 160 kΩ/51 kΩ giữ nguyên. Chú thích chờ 30 ms/dừng dưới 4,0 V/brownout 2,98 V giữ nguyên. Main mặc định sinh V2; `--case v1` và verifier `--case rc_reset` tái tạo V1 vào thư mục run riêng. Thư mục source mang tên V1 để giữ tương thích đường dẫn; PDF hiện hành có 9 trang. Analog generator vẫn dùng hàm vẽ chung, BOM mới ghi cạnh output thay vì sửa ngoài phạm vi.

## Tự kiểm

| Dòng spec / nguồn | Kiểm thực hiện | Kết quả |
|---|---|---|
| Giữ net V1, D23–D36 | Bảng kỳ vọng V1 không đổi; đối chiếu bảng từ git baseline và node netlist | 25/25 net giữ đủ đầu chân |
| Giữ linh kiện V1 | So nguyên block component trong export V1/V2 | 42/42 giống nhau |
| ICD08/JST tr.3–5 | Từng circuit J_CART/J1, footprint header XH 8P và hai GND | 8/8 khớp; mẫu thật PENDING_HARDWARE |
| D-V2-09/WROOM tr.11 | GPIO8/pad 12 → J_CART.7/TP8, bỏ NC; GPIO4/5/6 giữ cũ | PASS |
| D-V2-10/TI tr.4 | J6 → F1/Q2 → TP9/J_CART.8; rail khác tách biệt | PASS CAD; điện áp/sequence thực PENDING_HARDWARE |
| TI tr.20 §8.2.2.1 | R7/R8/R9 10 kΩ, mỗi chân U3.10/.11/.12 một net riêng trước R | PASS; không hard strap |
| TI tr.16 Bảng 2/3 | Pull-down 000, slave Philips I²S; nguồn/decoupling còn nguyên | PASS CAD; đo mức strap trước bật nguồn |
| ERC hai project | Exit code 0 và report đúng Errors 0 Warnings 0 | PASS |
| Render/main từng trang | Xem 1–9: phân cấp; nguồn; reset; MCU/MCLK; J2; USB; VBAT; TP; J_CART/5 V | PASS 150 dpi; đã sửa khung chạm title block và MCLK xuyên symbol |
| Render/analog từng trang | Xem 1–4: J1/TP; coupling; bias/gain; ba strap; xem thêm footprint mic | PASS 150 dpi; dây thật, không linh kiện hở/chữ chồng |
| Render/regression V1 | Xem đủ 8 trang PNG của run rc_reset | PASS; không đổi bản vẽ baseline |
| Chạy lặp entry point | Hai run mới, so source/net/component/PNG; analog so thêm footprint | PASS |
| File xuất bản | Copy PDF/netlist/ERC/source từ run lặp; lưu SHA-256 trong verification/manifest review | PASS |

Những cách kết quả có thể sai và phép kiểm:

| Rủi ro sai | Kiểm phản chứng | Giới hạn còn lại |
|---|---|---|
| Nhầm GPIO8 với pad 8 hoặc GPIO7 | Datasheet WROOM tr.11, checker exact U1.12; ca `mclk_gpio7` bị từ chối | Clock/edge thực chưa đo |
| 5 V đấu nhầm BCLK hoặc nối sang rail 3V3 | Bảng tám circuit, full-net exact; ca `cart_5v_clock_swap` và `swap_connector_3_8` bị từ chối | Harness thật phải continuity/đo rail |
| Strap vẫn hard GND hoặc điện trở 0 Ω | Net MD0/MD1/FMT tách riêng; ca `hard_strap_md0`/`wrong_strap_value` bị từ chối | Giá trị linh kiện lắp thật chưa đo |
| Làm hỏng V1 khi mở rộng generator | Case rc_reset, bảng 25 net từ git, 42 component block giống nhau | Không thay regression bench V1 |
| PDF đẹp nhưng dây hở hoặc artifact cũ | ERC + checker toàn node; xem từng trang; SHA ảnh lặp và PDF source | Layout/cáp/fit chờ kỹ sư |

## Open decisions / next step

**Đề xuất D-V2-14 (coordinator cấp số chính thức):** dùng main V2 J_CART circuit 1:1 với analog J1, giữ J2 chỉ cho fixture V1 và cấm gắn đồng thời; FMT/MD0/MD1 mỗi chân qua 10 kΩ xuống DGND theo TI. Bench 5V_ANA qua J6/F1/Q2, không lấy từ USB/VBAT thô; F1, nguồn hai rail và bảo vệ thực vẫn CONDITIONAL đến khi chọn MPN/đo. Không thay D-V2-10 hoặc chốt ngưỡng pin analog.

Coordinator/Codex-E đồng bộ F01/F05–F07 và BOM chung: thêm main J_CART/J6/F1/Q2/R26/TP8/TP9, analog R7–R9, đường link PDF và circuit 1:1. Kỹ sư review fixture lab 3,30 V cách ly LDO, kiểm dây/rail/strap trước cấp nguồn; đo ramp, backfeed, dòng, clock và startup theo A-B01–03/T01 rồi mới xem xét đóng gate phần cứng.
