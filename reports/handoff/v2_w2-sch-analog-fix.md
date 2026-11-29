# Bàn giao w2-sch-analog-fix — nối dây analog và cảnh báo header

## Task ID / Branch / Commit

- Task ID: **V2-W2CFIX / w2-sch-analog-fix**, profile codex-C.
- Branch: `v2w/w2-sch-analog-fix`; baseline `a153f2b7b3a1428012634d347d50a2d9771b869b`.
- Commit bàn giao: commit chứa tệp này; lấy SHA bằng `git log -1 --format=%H -- reports/handoff/v2_w2-sch-analog-fix.md`.
- Ngày: 2026-11-29 Asia/Bangkok; run dùng UTC ngày 2026-11-28.

## Goal

Vẽ lại trang 02–04 để linh kiện nối bằng dây với IC, vòng hồi tiếp gain đi quanh U2, tụ nguồn/VREF đặt cạnh chân phục vụ; không đổi điện học. Đưa bảng header J1/J_CART đủ tám chân và cảnh báo 5 V/BCLK vào tài liệu; tìm tàn dư header cũ. Bàn giao PDF đã tự xem và bằng chứng chạy lặp. **HANDOFF_READY cho gói sửa CAD/tài liệu; analog vẫn CONDITIONAL.**

## Inputs and source revisions

Đã đọc master §1–3, §6.3, §15–16, D15–D36/D-V2-08–10, output contract, HANDOFF_V1, ICD08/11, review clock/data của D và handoff schematic trước. Meta/evidence/checklist đọc ở repo chính bằng đường dẫn tuyệt đối, không sửa. Skill ponytail dùng để sửa bộ sinh đang có, không thêm thư viện hay kiến trúc mới.

| Đầu vào | Revision và mục đối chiếu |
|---|---|
| Schematic/netlist trước sửa | Baseline `a153f2b`; chụp lại trong run `181442Z`, kiểm 17 net/87 đầu chân/1 NC và 38 linh kiện |
| Mic | DS-000139 Rev1.1 tr.6 Bảng 4, tr.8 OUT− NC, tr.9 Fig7 coupling/100 nF |
| Op-amp | DS20001685F tr.15 Bảng 3-1 và §3.5: tám chân MCP6022, nguồn và bypass |
| ADC | SLES177B tr.3 pin functions; tr.19 Fig26; tr.21 §10.1.1–4: hai rail, GND, RC và VREF |
| Header | `hardware/handoff/08_pin_map_icd.md` bảng J_CART tại baseline; JST eXH tr.1/4/5 theo pin audit có sẵn |
| Hàm vẽ tái dùng | `hardware/schematic/main/generate.py` tại baseline; snapshot/hash trong run; source V1 không sửa |

PDF đã có tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, kiểm `%PDF` và SHA256 theo [sources.json](../../docs/design/afe/sources.json). Không tải PDF mới. Các trang datasheet liên quan đã đọc lại; text đối chiếu lưu trong run review `datasheet_checks.txt`. URL/revision/ngày truy cập/hash đầy đủ nằm trong sources và manifest từng run, không nâng bằng chứng thành phép đo.

## Commands executed / tool versions

Python **3.10.11**, KiCad **10.0.8**, PyMuPDF **1.28.2**, PowerShell; không thêm dependency.

```powershell
$env:PYTHONIOENCODING='utf-8'
# Baseline trước sửa, rồi chạy lại sau khi sửa:
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182113Z_V2-W2C_schematic
py -3.10 hardware/schematic/cartridge_a1/generate.py
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net
rg -n -i 'J_CART|5VA|header A1|thứ tự.*header|pinout.*cũ' --glob '*.md' --glob '*.csv' .
git diff --check
```

`verify.py` snapshot bộ sinh và đầu vào, chạy ERC với `--exit-code-violations`, xuất netlist XML, kiểm kỳ vọng độc lập, so netlist versioned trước sửa, đối chiếu bảng Markdown ↔ ICD ↔ J1, bốn phép thử lỗi cố ý, xuất PDF/PNG 150 dpi và footprint. Lần lặp so toàn bộ source/net/4 PNG/footprint. Exact argv, exit code qua log và SHA256 nằm trong manifest. Đã chạy `generate.py` về workspace và kiểm hash source với run cuối trước chép PDF/net/ERC đã kiểm vào repo.

## Artifacts and evidence paths

- [Project KiCad](../../hardware/schematic/cartridge_a1/cartridge_a1.kicad_pro), [PDF bốn trang](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf), [netlist](../../hardware/schematic/cartridge_a1/cartridge_a1.net), [ERC](../../hardware/schematic/cartridge_a1/erc.rpt).
- [Bộ sinh](../../hardware/schematic/cartridge_a1/generate.py), [entry point](../../hardware/schematic/cartridge_a1/verify.py), [checker độc lập không sửa](../../hardware/schematic/cartridge_a1/check_netlist.py), [verification/hash](../../hardware/schematic/cartridge_a1/verification.json).
- [Bảng header và cảnh báo](../../docs/design/afe/reference_netlist.md#giao-diện-j1-theo-icd-08-và-d-v2-09), [checklist từng dòng](../../docs/design/afe/schematic_review.md#sửa-trình-bày-và-header--w2-sch-analog-fix), [README](../../hardware/schematic/cartridge_a1/README.md).
- Baseline: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181442Z_V2-W2C_schematic/`.
- Lượt cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182113Z_V2-W2C_schematic/`.
- Lượt chạy lại: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182219Z_V2-W2C_schematic/`.
- Review/grep/đối chiếu datasheet: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182430Z_V2-W2CFIX_review/`, gồm manifest, `header_grep.txt`, `datasheet_checks.txt`, `verification.json`.

Mỗi lượt schematic có manifest, metrics, inputs, source, check/ERC logs, PDF, `page-1.png` đến `page-4.png`, footprint và các netlist lỗi cố ý. Các run trung gian `181758Z`, `181932Z`, `182034Z` giữ nguyên; `181758Z` còn port nằm trên dây, đã sửa trước bản cuối. Không xóa kết quả lỗi/hình cũ.

## Results

| Kiểm tra | Actual / expected | Kết quả |
|---|---|---|
| ERC | 0 lỗi, 0 cảnh báo / 0, 0 | PASS cả hai lượt cuối; giữ nguyên bốn ignored checks mặc định KiCad trong erc.rpt, không thêm suppress |
| Điện học | Toàn bộ tập đầu chân của 17 net, 87 đầu chân và 1 NC trùng baseline | PASS; không có thay đổi điện học |
| Linh kiện | 38/38 value, footprint, libsource trùng baseline; BOM CSV không đổi | PASS |
| Custom pin audit | 34/34 tên/số chân so pin_audit.json | PASS; chỉ đổi vị trí chân trong hình U2/U3 để đi dây rõ |
| Header | 8/8 Markdown = ICD = netlist J1 | PASS; 3=BCLK, 4=WS, 5=GND_IO, 8=5V_ANA |
| Lỗi cố ý | Đảo J1.1/.8, đảo J1.3/.8, R2=19k, nối OUT− xuống GND | PASS kiểm đối chứng: cả bốn bị từ chối bằng exit khác 0 |
| Chạy lại | Source, tập net, bốn PNG và footprint trùng lượt trước | PASS; có `repeat_of` trong manifest |
| Trình bày | Bốn trang A3 render 150 dpi, tự xem từng trang của cả hai lượt cuối | PASS, không thấy chữ chồng; nhật ký bên dưới |

PDF bàn giao SHA256: `434987fc9d6a1a6a6b71833407263d1ab05a94ca9f7766daced2483359d03bec`.

## Scope of evidence

**DESIGN_ASSUMPTION** cho thiết kế tham chiếu và pinout; PASS chỉ là kiểm CAD, đối chiếu tài liệu và tái tạo. Không có BENCH_MEASURED/PHANTOM_MEASURED mới. Rail 5 V, noise/stability, clock/data thật và fit tiếp tục **PENDING_HARDWARE**; sourcing **PENDING_PROCUREMENT**. Không coi việc nối dây trên schematic là bằng chứng placement/routing PCB.

## Limitations / assumptions

Đầu phiên, đoạn pinout hiện hành của `reference_netlist.md` đã đúng ICD sau merge schematic trước; không còn bảng connector cũ trong tệp đó. Gói này bổ sung bảng 8 hàng kiểm được tự động và cảnh báo cụ thể nguy cơ **5 V ở circuit 3 của fixture cũ đi vào BCLK/GPIO4**. Root PDF cũng có cảnh báo. Không thay thứ tự chân đang đúng.

Kết quả grep toàn repo Markdown/CSV: không tìm thấy bảng connector hiện hành còn đặt 5 V ở circuit 3. Hàng **PCM1808 chân IC 3=VCC** là đúng datasheet, khác circuit 3 của J_CART. Các câu sau vẫn cần đồng bộ, vì ngoài phạm vi ghi của worker hoặc là hồ sơ lịch sử cố định revision:

| Vị trí tại baseline | Tàn dư và việc coordinator cần làm |
|---|---|
| `docs/design/fw/review_clock_data.md:26` | Câu “reference netlist hiện … 5VA chân 3/WS chân 5” mô tả snapshot cũ; đổi thành cảnh báo HISTORY và dẫn bảng hiện hành |
| `docs/design/power/power_tree.md:15` | Còn nói thứ tự header A1 khác J_CART; giới hạn câu đó cho fixture C1 cũ, J1 mới nối 1:1 |
| `hardware/handoff/08_pin_map_icd.md:31` | Tương tự: J1 schematic hiện hành khớp J_CART; dây chuyển chỉ cho fixture cũ. Bảng chân ICD đang đúng |
| `hardware/handoff/02_architecture.md:13` | Phân biệt J2 V1, fixture A1 cũ và J1 tám chân hiện hành khi nói dây chuyển |
| `reports/handoff/v2_w2-icd.md:58`, `v2_w2-power.md:14` | Nhận xét thứ tự header/GPIO7 là lịch sử input Wave 1; giữ revision cũ, dùng handoff này khi lắp schematic mới |
| ICD08 dòng 29/50, `hardware/handoff/reference_circuits.md:9` | Điểm mở kế thừa ngoài lỗi bảng chân: câu qua 10k, discard 1,12 s, PENDING_SCH/worktree cũ cần coordinator đồng bộ với schematic/firmware đã merge |

Không tự sửa các file ngoài ba vùng được giao. Danh sách này là việc đồng bộ tài liệu, không phải thay đổi pinout hoặc yêu cầu thêm linh kiện.

## Impact on V1 and shared interface

Không sửa V1, firmware, DSP, nguồn/reset/VBAT hoặc quyết định. D31/D32/D35/D36 giữ nguyên. Điện học analog cũng giữ nguyên: 17 net, gain 10×, OUT− NC, strap 000 nối cứng, MCLK GPIO8, BCLK/WS/DIN GPIO4/5/6, J1 theo ICD. Không đổi BOM/footprint/pin audit. Chỉ sửa vị trí vẽ chân custom U2/U3, vị trí linh kiện, dây và nội dung cảnh báo.

## Tự kiểm

Checklist từng dòng so brief/spec/datasheet đã cập nhật trong [schematic_review.md](../../docs/design/afe/schematic_review.md). Đã mở lần lượt **trang 1, 2, 3, 4** và `mic-footprint.png` của **cả run 182113Z và 182219Z**. Mỗi trang PNG có kích thước 2481×1754 px, tương ứng A3 ở 150 dpi. Hash hai lượt trùng nhau; full hash lưu tại verification.json.

| Trang/ảnh đã xem | Nội dung tự xem | Kết quả / SHA256 rút gọn |
|---|---|---|
| 01 · giao diện/TP | J1 đủ 8 chân, 3=BCLK/8=5V; 14 TP; cảnh báo dưới trang không đè title block | PASS · `a868f9a2b6ff7e9b` |
| 02 · mic/coupling | C1 nối dây U1.1/.4; C2 trên OUT+; R1 nối AFE_IN–VBIAS; OUT− NC; MIC_P tách lên nhánh riêng | PASS · `107450cd8ec5bf55` |
| 03 · bias/gain | R2 vòng quanh U2; R3 nối về VBIAS bằng dây; R4/R5/C3 chung VMID; C4/C5 và R6/C6/C7 nối dây; AMP_OUT tách nhánh; chữ không chồng | PASS · `ec03f23391496395` |
| 04 · ADC | C8 ngay VINR; C9/C10, C11/C12 và C13/C14 cạnh chân VCC/VDD/VREF bằng dây; GND/strap có dây/junction rõ; cực tụ đúng | PASS · `e59eacee61ec6d4f` |
| Footprint mic | Ba pad 1/2/3 bên trái, ring/NPTH và paste; ảnh không đổi so baseline, không có thay đổi footprint | PASS · `e220e95febac4726` |

Ít nhất ba cách kết quả có thể sai, đã kiểm riêng:

1. **ERC 0 nhưng vô tình nối tắt ở giao điểm dây hoặc mất feedback.** So đầy đủ tập đầu chân từng net với cả checker độc lập không sửa và baseline run trước sửa. FB, VMID, VBIAS, VREF vẫn tách đúng; các giao điểm không junction trên trang 03 không nối điện. PASS.
2. **Bảng header nhìn đúng nhưng đảo số hoặc 5 V vào BCLK.** So 8 hàng Markdown với ICD và tập chân J1 thực xuất từ KiCad; cố ý đảo J1.3/.8, checker từ chối. PASS kiểm CAD; continuity fixture thật còn PENDING_HARDWARE.
3. **Di chuyển symbol làm đổi pin/value/footprint hoặc cực tụ.** Audit 34 tên/số chân, so 38 bộ value/footprint/libsource với baseline, BOM byte-identical; tự xem dấu (+) C3/C10/C12/C14. PASS.
4. **PDF cũ hoặc nhãn chồng dây dù source đã sửa.** Render mới từng trang hai lần, tự xem cả hai bộ, so hash PNG/source và hash source workspace với run cuối; bản PDF bàn giao chép đúng từ run kiểm. PASS.

Không chạy lại mô phỏng LTspice/MATLAB hay build firmware/DSP vì không đổi điện học, cấu hình hoặc code các khối đó. Không đo phần cứng; nguồn/noise/timing/fit vẫn là giới hạn thật của kết quả.

## Open decisions / next step

**Đề xuất D-V2-12, coordinator cấp số chính thức:** dùng duy nhất bảng J1/J_CART hiện hành theo ICD08 cho schematic analog mới; header Gate C1 cũ là HISTORY, phải chuyển dây theo tên net và kiểm continuity trước cấp điện. Circuit 3 chỉ BCLK logic 3,3 V, 5 V chỉ circuit 8. Đây là chuẩn hóa tài liệu quanh pinout đã có, không đổi giao diện điện học.

Coordinator review PDF/diff rồi merge; đồng bộ các câu ngoài phạm vi trong bảng trên. Kỹ sư/owner tiếp tục review placement/return, procurement, continuity và bench A-B01–03 khi có mẫu. Không chốt nguồn/noise/fit/sản xuất từ gói sửa trình bày này.
