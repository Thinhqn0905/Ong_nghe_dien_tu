# Bàn giao M-W2 · main schematic dual

## Task ID / Branch / Commit

`M2-SCH-DUAL` · profile codex-C · branch `m3w/m2-sch-dual`, worktree `E:/PROJECTS/ong_nghe_wt/m2-sch-dual`. Baseline `1acc26e027d1b8d51e36283f84b4a2702f506c3a` (M-W1 đã tích hợp). Revision bàn giao là commit chứa báo cáo này: `git log -1 -- reports/handoff/v3_m2-sch-dual.md`. Các run ghi baseline HEAD và hash nguồn đang sửa; không nhận nhầm baseline commit là source V3 đã commit.

## Goal — mục tiêu

Sửa **duy nhất** main project `hardware/schematic/stethoscope_v1/` cho A-D/A-A/B: J2 digital GPIO6, J7 analog GPIO9 qua MAIN.R28/TP10, clock BCLK/WS chung, MCLK GPIO8 chỉ analog. **CONDITIONAL_ELECTRICAL**, GPIO9/pad17 **PROVISIONAL đến M-W3 codex-D**. Giữ G0 và **PENDING_HARDWARE**.

## Inputs — đầu vào và phạm vi cần cập nhật

- [Spec §0–3, §6.7, §13](../../docs/v3m/MASTER_PROMPT_MECH_V3.md), [audit/task graph/quyết định](../../mechanical/v3/), D15–D36, D-V2-01…26, D-V3M-01…09 trong [sổ quyết định](../../decisions/DECISIONS.md).
- [M-W1 điện](../../docs/v3m/electrical/dual_icd.md), [pin/resource](../../docs/v3m/electrical/pin_resource.md), [power](../../docs/v3m/electrical/power_dual.md), [delta kỹ sư](../../docs/v3m/electrical/main_delta_for_engineer.md), [khả thi firmware codex-D](../../docs/v3m/fw/dual_capture_feasibility.md): cùng đề xuất DIN_ANA GPIO9/pad17.
- Main generator, callers trong verify/checker/regress; A1 import generator main để dùng hàm vẽ nên phải kiểm A1; BOM07, ICD08, constraints10, connector11 và tài liệu M-W1 phải theo source mới. Không có fixture/firmware/export PCB mới.
- PDF local đã kiểm `%PDF` và SHA256 theo [sources.json](../../docs/v3m/electrical/sources.json): WROOM v1.8 tr.11–12 Bảng3-1 (GPIO9 = pad17, GPIO8 = pad12); JST eXH tr.1/3–5 (XH6P/8P, No.1 circuit); INMP441 Rev1.1 tr.5/8/10–12 (SD/SCK/WS, R 100k, slot/64 clock); PCM1808 SLES177B tr.3/7/16–18/21 (pinout, slave 000, timing, source damping). Không tải PDF hoặc dẫn giá/tồn kho mới.
- Meta đọc ở repo chính bằng đường dẫn tuyệt đối; không sửa/commit meta. Mâu thuẫn baseline một mic/electret trong meta và đề bài cũ được supersede bởi D-V2-01/D-V3M-02/05 đúng 02 mic. D-V3M-06 sửa source hiện tại, nên D-V3M-03 “V3 riêng” chỉ giữ cho CAD; không dựng project main mới. Thuật ngữ gate in trong spec không dùng để nâng nhãn.

## Commands — lệnh và công cụ

Python3.10.11, KiCad10.0.8, Poppler24.04.0; các lệnh con/version/hash ở manifest. Chạy từ gốc worktree, PowerShell UTF-8:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
py -3.10 hardware/schematic/stethoscope_v1/generate.py
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v3_dual
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v3_dual --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021512Z_HW_SCH_v3_dual
py -3.10 docs/v3m/electrical/check_dual.py
py -3.10 docs/v3m/electrical/check_dual.py --case repeat
py -3.10 E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021852Z_M2_SCH_DUAL_netdiff/audit.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/regress_v2.ps1
git diff --check
```

Run sạch dùng snapshot inputs của verifier; artifact đã kiểm được copy vào cùng thư mục main (9 sheet/lib/net/PDF). Không lấy run lỗi làm bản bàn giao. `generate.py` mặc định v3_dual; `v1/v2_main` chỉ tái tạo legacy trong run riêng. Chọn GPIO bằng một hằng `DIN_ANA_GPIO=9`; checker cố ý giữ kỳ vọng pad17 độc lập, đổi chân sau review phải cập nhật ICD/checker.

## Artifacts — hiện vật và bằng chứng

| Hiện vật | Đường dẫn |
|---|---|
| Main duy nhất, source/PDF/netlist | [KiCad project](../../hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_pro), [PDF9 trang](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf), [netlist](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net), [README](../../hardware/schematic/stethoscope_v1/README.md) |
| Run V3 đã xem | [20261129T021512Z_HW_SCH_v3_dual](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021512Z_HW_SCH_v3_dual/manifest.json>) |
| Run V3 lặp, khớp9 PNG/source/net | [20261129T021620Z_HW_SCH_v3_dual](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021620Z_HW_SCH_v3_dual/manifest.json>) |
| Legacy V2, so9 sheet baseline | [20261129T020721Z_HW_SCH_v2_main](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T020721Z_HW_SCH_v2_main/manifest.json>) |
| Audit delta độc lập | [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021852Z_M2_SCH_DUAL_netdiff/manifest.json>), [netdiff.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021852Z_M2_SCH_DUAL_netdiff/netdiff.json>) |
| ICD/BOM/reference | [55checks](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T021618Z_M1_DUAL_ICD_baseline/manifest.json>), [BOM07](../../hardware/handoff/07_bom.csv), [ICD08](../../hardware/handoff/08_pin_map_icd.md), [constraints10](../../hardware/handoff/10_pcb_constraints.md), [connector11](../../hardware/handoff/11_connector_mechanical.md) |
| Regression đầy đủ | Lượt codex-C `20261129T021455Z_REGRESS_V2` chạy trên source chưa commit. Coordinator chạy lại trên commit `b12ece1`: [20261129T024239Z_REGRESS_V2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T024239Z_REGRESS_V2/manifest.json>) **PASS 13/13** (gồm schematic_v1/v2/v3_dual/analog, fw hai preset, CAD V2) |

## Results — kết quả và diff trước/sau

**TOOL_CHECK PASS** main V3: ERC 0 lỗi/0 cảnh báo; **33 net/142 đầu chân/27 NC/52 linh kiện**; footprint tồn tại 52/52; 44 chân phân cấp/14 net nối bằng dây thật; PDF 9 trang/150 dpi. Hai lượt khớp source/netlist/linh kiện/9 PNG. Legacy V2: 31 net/28 NC, sinh lại 9 sheet khớp baseline (chuẩn hóa CRLF); 25 net V1 giữ đủ đầu chân.

Audit đọc baseline net từ git HEAD và net mới thật, kiểm cả kết nối lẫn thuộc tính linh kiện:

| Net / thuộc tính | Trước V2 | Sau V3 / delta |
|---|---|---|
| I2S_SD | U1.6,J2.5,J7.6,R4.1,TP7.1 | **Chỉ bỏ J7.6**; U1.6,J2.5,R4.1,TP7.1 giữ nguyên |
| DIN_ANA | Chưa có | **J7.6,MAIN.R28.2** |
| DIN_ANA_MCU | Chưa có, U1.17 NC | **MAIN.R28.1,U1.17,TP10.1**; chỉ U1.17 bỏ NC |
| Mọi net còn lại | 30 net | Giữ nguyên toàn bộ đầu chân, gồm BCLK/WS/MCLK/nguồn/USB/UART |
| Linh kiện mới | — | **MAIN.R28 0 Ω/0603/0603WAF0000T5E**, **MAIN.TP10 TP_DIN_ANA/PadD1.5mm**; không trùng ref trong main; khác A1.R28 |
| J2 | Header trần 2,54 mm, MPN trống | **B6B-XH-A(LF)(SN)**, `Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical`; pin/net/value giữ nguyên |
| Linh kiện cũ khác J2 | 49 linh kiện | Value/MPN/footprint giữ nguyên; A1 và firmware không có diff |

R2/R3 giữ 0 Ω trước điểm fan-out hai cổng, không thêm R nhánh khi chưa có trace chứng minh cần. MAIN.R28 là jumper cách ly sát MCU; **A1.R28 vẫn là damping nguồn DOUT**. MCLK GPIO8/R27 chỉ J7.7/TP8. Không thêm buffer, mux hoặc power gating.

Checker M-W1 đã cập nhật từ kỳ vọng “V2 chung DIN/pad17 NC” sang netlist V3 thật, J7–A1 đủ 8 đường 1:1, BOM J2/R28/TP10 và đúng 01 INMP441 + 01 ICS-40730. Giữ 5 negative controls của reference. Main verifier giữ 3 ca V2 và thêm 3 ca dual; mọi net lỗi/log được giữ.

Run `20261129T020738Z_HW_SCH_v3_dual` **FAIL** do bảng kỳ vọng chân 1/2 R28 bị đảo so symbol xoay; ERC vẫn0/0. Đã sửa kỳ vọng theo netlist và kiểm lại. Run `020824Z` TOOL_CHECK PASS nhưng **FAIL kiểm hình** (đường analog xuyên thân MCU, nhãn TP10 chồng R28, title gốc dài); không chọn làm bản giao. Bố cục được sửa và xem lại tại 021512Z, không xóa các run trước.

## Scope of evidence — phạm vi bằng chứng

ERC/netlist/footprint/negative controls/hash/ảnh là **TOOL_CHECK**, không xác nhận clock routing của firmware, damping, rail, fit, tiếng nghe hoặc hai stream đồng bộ mẫu. Một nguồn clock theo schematic không chứng minh GPIO matrix/controller đúng lúc runtime; bằng chứng build/SDK ở gói codex-D, review M-W3 và trace thật còn cần. Budget M-W1 là DERIVED, không điền measured.

## Limitations — giới hạn

GPIO9 PROVISIONAL; kỹ sư chưa ký main/A1; G0, hai harness, connector/pinout HS1271V, carrier/outline A1, nguồn/inrush/nhiệt/backfeed, timing/ringing/alignment/transport còn **PENDING_HARDWARE**. ICS-40730 và connector exact còn **PENDING_PROCUREMENT**. FAIL reverse-current J6 D-V2-25/26, EN ramp 50 ms và nhiệt V2 vẫn giữ; không tuyên bố CC 30 mA bảo vệ ngược tụ đã nạp. Không dùng firmware analog V2/GPIO6 trên main V3/GPIO9.

## Ảnh hưởng V2

D-V3M-01/06 supersede cấm J2+J7 **chỉ trên source main V3 đã tách DIN**. Bảng legacy trong ICD08/constraints10/connector11 giữ rõ; legacy V2 vẫn một cartridge, cấm SD/DOUT chung/harness Y/hot-swap. Preset UART single V2 và A1 không sửa. BOM main V3 có R4 cố định chỉ trên digital; J2 là XH6P, housing/cos digital không cộng với XHP-8 analog. Cùng bộ 02 mic dùng cho A/B, không thêm mic/A1 hoặc main thứ hai. Các nguồn JLC/TME/LCSC kế thừa không được duyệt thêm: R28 mới để trống nguồn chính/giá, ghi PENDING_PROCUREMENT.

`regress_v2.ps1` giữ V1 rc_reset/A1/DSP/bench/build hai preset/battery/CAD V2, thêm main V2 legacy và main V3 dual; không bỏ tiêu chí một DIN của V2, áp đúng case legacy.

Kiểm hình legacy phát hiện title trang gốc V2 dài tới mép khung. Generator đã rút riêng cụm title “Hệ thống và đấu nối giữa các khối” thành “Hệ thống và đấu nối” cho legacy; không đổi tên sheet, UUID hoặc net. Run020721Z trước sửa title khớp 9/9 source baseline; lần hồi quy cuối cần đối chiếu 8 sheet con nguyên byte và trang gốc chỉ khác title. Source/PDF V3 không đổi bởi sửa title legacy này.

## Câu hỏi cho owner

Không có quyết định mới chặn sửa schematic. Chi phí mua XH6P/housing/cos và thêm 1 jumper chưa có báo giá. Dùng exact JST theo M-W1 giúp chống cắm nhầm; nhược điểm là đổi footprint J2 và giá mua chưa rõ. Khuyến nghị giữ MPN **PROVISIONAL/PENDING_PROCUREMENT**, lấy báo giá qua quy trình sourcing trước khi owner duyệt chi phí; chưa chọn generic thay thế. GPIO9 do codex-D/kỹ sư chốt M-W3.

| Lựa chọn khi có báo giá | Ưu / nhược | Khuyến nghị |
|---|---|---|
| Exact JST 6P/8P theo M-W1 | Có bản vẽ/MPN để đối chiếu; giá, giao và mẫu thật chưa xác nhận | Giữ làm phương án PROVISIONAL; owner duyệt chi phí trước mua |
| Generic XH tại VN sau xác minh mẫu | Có thể dùng nguồn VN nếu đúng mẫu; listing “2.54” chưa chứng minh pitch2,50 mm/MPN/độ giữ | Chưa chốt tương đương; chỉ xét sau đo continuity/fit và review sourcing |

## Đề xuất quyết định D-V3M-xx

Coordinator cấp số nếu cần: ghi nhận thực hiện D-V3M-06/07 trên cùng main project; J2 digital GPIO6/J7 analog GPIO9 PROVISIONAL qua MAIN.R28/TP10, BCLK/WS fan-out qua R2/R3 chung, MCLK GPIO8 chỉ analog. Không nâng trạng thái hoặc freeze GPIO trước M-W3/bench; legacy V2 dùng case `v2_main`. Sổ quyết định không sửa trong gói này.

## Tự kiểm

| Dòng brief / spec | Kiểm / nguồn độc lập | Kết quả |
|---|---|---|
| Một main, đúng 02 mic, A1/firmware/layout giữ nguyên | Git diff, BOM MIC_HS1271V/ANA_MIC = 1+1; D-V3M-05/06 | PASS TOOL_CHECK |
| J2 SD → GPIO6, R4/TP7 giữ | Đầu chân chính xác từ netlist; INMP441 tr.8/11 | PASS |
| J7.6 → R28 → GPIO9, TP mới, một hằng | U1.17/R28.1/TP10 và J7.6/R28.2; WROOM v1.8 tr.11 Bảng3-1 | PASS; GPIO9 PROVISIONAL |
| MPN/footprint R mới giống R2/R3 | BOM07 + trường R28 trong net; 0603WAF0000T5E / 0603 / 0 Ω | PASS |
| Clock chung, MCLK riêng, xét R nhánh | Net R2/R3/R27 và ICD/constraints; TI tr.7/16–18/21 | PASS TOOL_CHECK; signal integrity PENDING_HARDWARE |
| J7/A1 giữ 8P 1:1, 5 V pin8/pin3 BCLK | Checker 8 đường, A1 pinout TI tr.3/JST tr.3–5 | PASS |
| Hai harness/strain relief, bỏ cấm J2+J7 V3 | ICD08/connector11, sơ đồ gốc/trang9; JST tr.1/3–5 | PASS tài liệu; G0 PENDING_HARDWARE |
| BOM/ICD legacy/constraints/checker đủ phạm vi | 55 checks + git diff; bảng V3 và legacy tách rõ | PASS |
| ERC/main+A1 và regression V2 | Manifest run tương ứng | PASS 13/13 (`20261129T024239Z_REGRESS_V2`); verify v3_dual/v2_main/rc_reset PASS; check_dual 55/55 |
| PDF/render/xem từng trang | 9 ảnh 150 dpi run021512Z, trang1/4/5/9 thay đổi; xem đủ1–9, nhãn không chồng/nội dung trong khung | PASS kiểm mắt; 9 PNG lặp khớp |
| Chạy lại entry point | Run021620Z so021512Z; ICD022218Z so021618Z | PASS source/net/9 PNG; 55 checks + 5 negative controls khớp |
| Giữ gate | CONDITIONAL_ELECTRICAL, G0/PENDING_HARDWARE | PASS |

Các cách kết quả có thể sai và phép kiểm:

1. Nhầm GPIO9 với pad9/GPIO16 hoặc UART GPIO17: ca `wrong_din_pad` đổi U1.17→18 bị checker từ chối; đối chiếu WROOM Bảng3-1 độc lập với generator.
2. J7.6 vẫn dính digital: ca `shared_din` chuyển node J7.6 sang I2S_SD bị từ chối; audit chỉ cho bỏ J7.6 khỏi I2S_SD và thêm hai net analog.
3. Đổi 5 V J7.8 sang clock pin3 hoặc mất bảo vệ: `cart_5v_clock_swap`/`missing_protection` bị từ chối; kiểm riêng ánh xạ 8 chân A1 không đổi.
4. TP analog gắn nhầm TP7: `missing_din_tp` bị từ chối; TP10 nằm phía MCU sau R28, đã xem trực tiếp PDF trang4.
5. Giao source/PDF cũ hoặc generator làm hỏng V2/A1: so 9 sheet/net/hash PDF với run đã kiểm; 9 PNG lặp khớp byte; so 9 sheet legacy với git baseline, kiểm A1 riêng trong regression.
6. Netlist đúng nhưng runtime có hai nguồn phát clock hoặc timing fail: ERC không bắt được. Giữ CONDITIONAL_ELECTRICAL và checklist trace BCLK/WS/SCKI/DIN tại hai đầu ở M-W3/bench, không tuyên bố đồng bộ mẫu.


> Ghi chú coordinator: codex-C hết hạn mức trước khi commit; coordinator kiểm lại và commit. MAIN.R28 (main) khác A1.R28 (cartridge), luôn ghi kèm tiền tố board.
