# Bàn giao w4-series-r · CR07

## Task ID / Branch / Commit

`V2-W4-SERIES-R` · `v2w/w4-series-r` · baseline `ca024fc`. Revision bàn giao là commit chứa báo cáo này. Tra bằng `git log -1 -- reports/handoff/v2_w4-series-r.md`.

## Mục tiêu

Áp dụng D-V2-20 cho MCLK ở main V2 và DIN ở cartridge A1. Đưa điện trở nối tiếp tới sát chân phát, trước nhánh test point và đầu nối.

## Đầu vào và revision nguồn

- [Master §1–3, §6.3, §13, §15–16](../../docs/v2/MASTER_PROMPT_V2.md) · [D28, D31–D36, D-V2-09 và D-V2-20](../../decisions/DECISIONS.md) · [ICD 08](../../hardware/handoff/08_pin_map_icd.md).
- ESP32-S3-WROOM-1/WROOM-1U v1.8, tr. 11–12, Bảng 3-1. PCM1808 SLES177B, tr. 3 bảng Pin Functions, tr. 7 mục timing, tr. 16 Bảng 2–3 và tr. 21 §10.1.5–6. JST eXH tr. 3–5 cho thứ tự circuit. PDF cục bộ và SHA-256 có trong manifest KiCad tương ứng. [Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [TI](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [JST](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf).
- R2/R3 dùng footprint KiCad `Resistor_SMD:R_0603_1608Metric`. Trường MPN của hai symbol cũ để trống. BOM hiện hành ghi UNI-ROYAL `0603WAF0000T5E` cho cả hai. Dùng mã BOM cho R27 và R28. [BOM ứng viên](../../hardware/handoff/bom_candidates.csv) · [BOM 07](../../hardware/handoff/07_bom.csv).

## Lệnh và phiên bản công cụ

Chạy từ gốc worktree với `PYTHONIOENCODING=utf-8`. Python 3.10.11, KiCad 10.0.8, Poppler 24.04.0, PyMuPDF 1.28.2. Manifest ghi lệnh KiCad và SHA-256 của đầu vào, PDF và PNG. Mỗi lượt `verify.py` sinh run riêng, chạy `sch erc --exit-code-violations`, export netlist/PDF và render 150 dpi.

```powershell
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of "$runs/20261128T201820Z_HW_SCH_v2_main"
py -3.10 hardware/schematic/analog_v2/verify.py
py -3.10 hardware/schematic/analog_v2/verify.py --repeat-of "$runs/20261128T202002Z_V2-W2C_schematic"
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes_replay
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/regress_v2.ps1
```

Audit độc lập dùng `audit.py` trong run diff, đọc bản baseline từ `ca024fc`, so đầu chân/net liên trang, toàn bộ linh kiện cũ và source sinh lại với `--case v1`. `git diff --check` kiểm whitespace.

## Hiện vật và đường dẫn bằng chứng

- Main V2 [PDF 9 trang](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf) · [netlist](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net) · [kết quả kiểm](../../hardware/schematic/stethoscope_v1/verification.json) · [run lặp và ảnh 150 dpi](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202002Z_HW_SCH_v2_main/manifest.json>).
- A1 [PDF 4 trang](../../hardware/schematic/analog_v2/analog_v2.pdf) · [netlist XML](../../hardware/schematic/analog_v2/analog_v2.net) · [BOM sinh từ source](../../hardware/schematic/analog_v2/bom_analog.csv) · [kết quả kiểm](../../hardware/schematic/analog_v2/verification.json) · [run lặp và ảnh 150 dpi](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202132Z_V2-W2C_schematic/manifest.json>).
- [BOM tổng](../../hardware/handoff/07_bom.csv) · [ICD](../../hardware/handoff/08_pin_map_icd.md) · [ràng buộc PCB](../../hardware/handoff/10_pcb_constraints.md).
- [Manifest audit](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202357Z_V2-W4-SERIES-R_netdiff_final/manifest.json>) · [diff main](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202357Z_V2-W4-SERIES-R_netdiff_final/MAIN.diff>) · [diff A1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202357Z_V2-W4-SERIES-R_netdiff_final/A1.diff>).
- [Checker doc_fixes](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202359Z_W5_HANDOFF_doc_fixes/manifest.json>) · [lượt lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202358Z_W5_HANDOFF_doc_fixes_replay/manifest.json>) · [regression V2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202003Z_REGRESS_V2/manifest.json>).

## Kết quả

| Kiểm tra | Main V2 | A1 |
|---|---|---|
| ERC và checker | PASS, ERC 0 lỗi/0 cảnh báo, 31 net, 138 đầu chân, 28 NC, 50 footprint | PASS, ERC 0 lỗi/0 cảnh báo, 21 net, 95 đầu chân, 1 NC, 42/42 BOM và footprint |
| Diff net cũ → mới | `MCLK` từ `U1.12/J7.7/TP8` thành `R27.2/J7.7/TP8`. Thêm `MCLK_MCU` nối `U1.12/R27.1`. | `ADC_DOUT` từ `U3.9/J1.6/TP7` thành `R28.2/J1.6/TP7`. Thêm `ADC_DOUT_SRC` nối `U3.9/R28.1`. |
| Phần còn lại của netlist | 29 net khác và mọi NC giữ nguyên. 49 linh kiện cũ giống hệt. | 19 net khác và mọi NC giữ nguyên. 41 linh kiện cũ giống hệt. |
| Chạy lặp | Source, kết nối, linh kiện và 9 PNG khớp. | Source, kết nối, 4 PNG và ảnh footprint mic khớp. |

`doc_fixes` và `doc_fixes_replay` đều PASS với 410 liên kết và 85 dòng BOM tổng. Checker đối chiếu đầy đủ bảng net/chân/NC của A1 và số liệu ERC thay tiêu chí cố định 17 net. Hai `checks.json` trùng SHA-256. Ca FAIL cũ của W5 vẫn được dẫn trong [bàn giao CR fix 2](v2_w4-cr-fix2.md).

`scripts/regress_v2.ps1` PASS 11/11 bước, exit 0, có chạy adapter. DSP và cả hai bench tổng hợp PASS. ESP-IDF v6.1.1 build được cả hai preset, mỗi preset đạt 54/54 bước kiểm pin. KiCad V1/A1 và kiểm hình học adapter đều PASS. [Tổng hợp regression](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T202003Z_REGRESS_V2/summary.csv>).

## Tự kiểm

| Tiêu chí và cách kết quả có thể sai | Đối chiếu và kết quả |
|---|---|
| CR07.1 · Sai GPIO hoặc TP8 nằm phía nguồn | WROOM v1.8 tr. 11, Bảng 3-1 xác nhận GPIO8 là pad 12. PDF main tr. 4 có R27 trên đường MCLK. Exact netlist giữ TP8/J7.7 sau R27. Checker từ chối ca đổi pad sang GPIO7 và ca nối tắt R27. |
| CR07.2 · Đảo DOUT/SCKI hoặc đặt TP7 trước R28 | SLES177B tr. 3 xác nhận DOUT chân 9 là output, SCKI chân 6 là input. Tr. 16 Bảng 2–3 xác nhận chế độ slave Philips I²S 24 bit. PDF A1 tr. 4 tách net phía phát. Checker từ chối ca đưa TP7 lên `ADC_DOUT_SRC`. |
| CR07.3 · Trùng ref, sai MPN hoặc để DNP mặc định | So R27/R28 với toàn bộ ref trên cả hai netlist gốc và BOM tổng. Hai ref mới khác nhau, 0 Ω, 0603, cùng MPN với BOM R2/R3. Cả hai symbol xuất BOM và được lắp mặc định. |
| §3, CR07.3 · Đổi tên net giao diện, đảo J1/J7 hoặc đổi nguồn | Diff toàn bộ net theo tên phân cấp và đầu chân, bỏ qua số thứ tự net do KiCad xuất. Bảng JST eXH tr. 3–5 và ICD xác nhận thứ tự circuit. TP8/J7.7 giữ `MCLK`, TP7/J1.6 giữ `ADC_DOUT`. Ca XML A1 cũ bị checker mới từ chối. |
| CR07.4 · Checker tài liệu khớp số lượng nhưng sai đầu chân | Checker W5 so net/đầu chân và NC trực tiếp, cùng ERC 0/0. Audit so cả BOM và linh kiện xuất netlist. |
| CR07.5 · Vẽ chồng nhãn, sai nhánh hoặc trang bị cắt | Render 150 dpi và xem lần lượt main tr. 1–9, A1 tr. 1–4 và ảnh footprint mic. Kiểm phóng to R27/R28, nhãn nguồn/đích, số pad, khoảng cách và các giao dây. So pixel với PDF baseline cho thấy cả hai bộ chỉ đổi trang 4. |

Audit đầu tiên báo FAIL do hai file cấu hình V1 lấy bằng `git show` có LF còn checkout dùng CRLF. Audit lặp chuẩn hóa xuống dòng riêng cho `fp-lib-table` và `stethoscope_v1.kicad_pro`, so byte trực tiếp cho các file sinh còn lại. Cả 12 file V1 khớp theo tiêu chí này. Giữ [manifest FAIL ban đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T201755Z_V2-W4-SERIES-R_netdiff/manifest.json>).

## Phạm vi bằng chứng

`DESIGN_ASSUMPTION` cho thiết kế và kiểm CAD. ERC, netlist, BOM và PDF xác nhận cấu trúc schematic. `FIRMWARE_BUILD` và `SYNTHETIC_TEST` áp dụng cho các bước hồi quy tương ứng.

## Giới hạn và giả định

R27/R28 lắp 0 Ω cho capture mặc định. DNP dùng để cách ly tín hiệu, khi đó đường tương ứng hở. Dải 22–33 Ω là giá trị thử. TI SLES177B tr. 7 ghi điều kiện tải DOUT 20 pF và §10.1.5–6 yêu cầu xem xét tải và timing. Ringing, EMI, mức logic và timing ở đầu nhận với bó dây thật vẫn `PENDING_HARDWARE`. Đặt footprint sát nguồn phát là ràng buộc giao layout. Mua linh kiện `PENDING_PROCUREMENT`.

## Ảnh hưởng V1 và giao diện chung

`generate.py --case v1` giữ cấu trúc V1. Main V2 chèn R27 vào nhánh MCLK của J7, A1 chèn R28 trên DOUT cục bộ. ICD giữ thứ tự dây J7↔J1 1:1, điện áp và hướng tín hiệu. D31/D32/D35/D36 tiếp tục áp dụng cho V1, với 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V và RC EN + brownout 2,98 V. Supervisor rời là HISTORY.

## Quyết định mở và bước kế tiếp

**Đề xuất coordinator cập nhật D-V2-20.** Ghi nhận MAIN.R27 và A1.R28, KiCad 0603, MPN `0603WAF0000T5E`, mặc định 0 Ω, cho phép DNP để cách ly. Giao kỹ sư đo cạnh tại A1.U3.6 và GPIO6 với bó dây 50 mm và 100 mm trước khi chọn trị số thử 22–33 Ω. Quyết định trị số sau đo thuộc `PENDING_HARDWARE`.
