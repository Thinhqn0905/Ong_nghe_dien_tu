# V2-W2-ROOT-WIRES — Khôi phục dây nối trang gốc main V2

## Task ID / Branch / Commit

- Task ID: `V2-W2-ROOT-WIRES`; gói `w2-root-wires`, profile codex-C.
- Branch: `v2w/w2-root-wires`.
- Commit bàn giao: commit chứa báo cáo này, tra bằng `git log -1 --format=%H -- reports/handoff/v2_w2-root-wires.md`.
- Baseline trước sửa: `72f3a93073892e62b4768d66131ba820cac234e7`.
- Trạng thái: `HANDOFF_READY` cho thay đổi cách trình bày schematic; phần cứng vẫn `PENDING_HARDWARE`.

## Goal

Khôi phục dây trực tiếp giữa tám khung sheet main V2 theo cách V1 đã duyệt, thêm ghi chú hệ thống, giữ nguyên toàn bộ kết nối điện và trang 08_Cartridge_V2. Không còn mô tả “Các nhãn cùng tên nối điện giữa các sheet”.

## Inputs and source revisions

- `docs/v2/MASTER_PROMPT_V2.md` §1–3, §10, §15–16; brief của owner là phạm vi cụ thể của gói.
- Meta đọc từ repo chính: `AGENTS.md`, `STATUS.md`, `SESSION_STATE.md`, `Instruction/Session_Checklist.md`, `Instruction/Evidence_Integrity.md`. Không sửa/commit meta.
- `decisions/DECISIONS.md`: D28, D31–D36, D-V2-08–11; `docs/02_output_contract.md`, `hardware/HANDOFF_V1.md`, `hardware/handoff/08_pin_map_icd.md` draft 4.
- Cách V1 đi dây: `5e93dab:hardware/schematic/stethoscope_v1/generate.py`, hàm `root_sheet`; dùng lại helper `track`, sheet pin và junction hiện hành của cùng hàm.
- Nguồn độc lập để so trước/sau: generator và netlist đã commit tại baseline, không dùng chính bảng kết quả mới làm kỳ vọng.
- Datasheet local ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`: WROOM-1 v1.8 Bảng 3-1 tr. 11–12; INMP441 Rev. 1.1 tr. 8; PCM1808 SLES177B tr. 3–4. Hash nằm trong manifest review. Không tải PDF mới, không thay footprint hoặc pinout connector.

## Commands executed / tool versions

Chạy từ gốc worktree, Python 3.10.11, KiCad 10.0.8, Poppler `pdftoppm` 24.04.0:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T184903Z_HW_SCH_v2_main
py -3.10 E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185123Z_V2-W2-ROOT-WIRES_review/audit.py
git diff --check
```

`verify.py` lưu từng argv: sinh source sạch; kiểm dây trang gốc; `kicad-cli sch erc --exit-code-violations`; export netlist/PDF; `pdftoppm -r 150 -png`; ba đối chứng lỗi netlist. `audit.py` giữ generator baseline, tái sinh V1/V2, so toàn bộ source, netlist/linh kiện và hai đối chứng lỗi dây. Script audit chỉ chạy lại trong **thư mục run mới** cùng cấp, vì dữ liệu run cũ phải được giữ nguyên.

## Artifacts and evidence paths

- [Generator](../../hardware/schematic/stethoscope_v1/generate.py), [kiểm dây](../../hardware/schematic/stethoscope_v1/check_root_wires.py), [entry point kiểm tra](../../hardware/schematic/stethoscope_v1/verify.py).
- [Schematic gốc](../../hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch), [PDF A3 9 trang đã copy vào source](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf), [netlist](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net), [ERC](../../hardware/schematic/stethoscope_v1/erc.rpt), [verification.json](../../hardware/schematic/stethoscope_v1/verification.json).
- Run đầu: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T184642Z_HW_SCH_v2_main/`. Tool check PASS; kiểm mắt trang 1 **FAIL trình bày** vì ghi chú sát nhãn GND/khung tên, đã sửa ở run sau. Giữ nguyên run này.
- Run bản đã chỉnh: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T184903Z_HW_SCH_v2_main/`.
- Run lặp: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185042Z_HW_SCH_v2_main/`; `manifest.json`, `metrics.csv`, `root-wires-check.log`, `page-1.png` đến `page-9.png` và source sạch.
- Review độc lập: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T185123Z_V2-W2-ROOT-WIRES_review/`; `audit.py`, `results.json`, manifest, source trước/sau, log lỗi cố ý. Không xóa fixture FAIL.
- SHA256 PDF bàn giao: `e9ae04762d8d2f9f3fa0caf2bccc1c081f12b8264333a48ed4a14e5c50ce7ad8`.

## Results: PASS / FAIL / BLOCKED / CONDITIONAL / PENDING

| Kiểm tra | Actual / Expected | Kết quả |
|---|---|---|
| Dây trang gốc, không dùng nhãn/ký hiệu nguồn để suy ra kết nối | 8 khung, 43 chân, 13 net liên tục; không chập net | PASS |
| ERC toàn bộ hierarchy | 0 lỗi / 0 cảnh báo | PASS |
| Netlist V2 | 30 net, 136 đầu chân, 28 NC, 24 giá trị kiểm tra, 6 footprint kiểm tra, 0 DNP | PASS |
| Footprint tồn tại | 49/49 linh kiện | PASS |
| So netlist trước/sau | Tập đầu chân của mọi net và NC giống hoàn toàn; 49 block linh kiện giống hoàn toàn | PASS |
| V1 / trang con V2 | V1 sinh giống byte từng file; V2 chỉ thay `stethoscope_v1.kicad_sch` trong source sinh | PASS |
| Lặp entry point | Source, netlist và cả 9 PNG giống run 184903Z | PASS |
| Kiểm mắt | 9 trang ở 150 dpi; trang 1 không chữ chồng hoặc dây đè chữ | PASS |
| Đối chứng lỗi | 3 lỗi netlist + 2 lỗi dây đều bị từ chối | PASS của cơ chế phát hiện lỗi |
| Nguồn/cáp/tín hiệu trên mẫu thật | Không có mẫu/trace mới | PENDING_HARDWARE |

Netlist xuất lại có thể khác thứ tự net, code, tên đường dẫn hierarchy và timestamp; “không đổi” ở đây là **kết nối điện và toàn bộ linh kiện không đổi**, đã so bằng parser độc lập. Không yêu cầu PDF/netlist xuất lại giống byte với baseline.

## Scope of evidence

`DESIGN_ASSUMPTION` cho schematic tham chiếu; các PASS ở trên chỉ xác nhận source CAD và khả năng tái lập bằng công cụ. Không tạo bằng chứng MODEL_SIM, FIRMWARE_BUILD, SYNTHETIC_TEST, BENCH_MEASURED hay PHANTOM_MEASURED mới. Không nâng trạng thái Gate nguồn hoặc cartridge.

## Tự kiểm

Checklist từng yêu cầu:

| Dòng yêu cầu | Đối chiếu / bằng chứng |
|---|---|
| Đi dây như V1, đủ tám khung | Dùng chung `root_sheet` cho V1/V2, bỏ hàm gốc V2 chỉ-nhãn. Power/reset/battery/TP ở trái, MCU giữa, J2/J_CART/USB phải. `root-wires-check.log` xác nhận đủ 43 chân. |
| 3V3_MIC của cartridge | Dây riêng cạnh phải nối sheet 04 → sheet 08. R5 và mọi chân nguồn giữ nguyên; không chập 3V3_MIC với 3V3_SYS bằng dây mới. WROOM không cấp rail này qua GPIO. INMP441 tr. 8 xác định VDD/GND; breakpoint tại R5 theo netlist V1. |
| GND và I²S SCK/WS/SD | Đường gom có chấm tại nhánh, nối J2/J_CART/MCU/TP; GND của sheet 08 giữ cả J_CART.2 và .5. ICD08: chân 3/4/6; WROOM Bảng 3-1 tr. 11–12: GPIO4/5/6 = pad 4/5/6. INMP441 tr. 8 và PCM1808 tr. 3: clock/WS/data đúng chức năng. |
| MCLK | Dây MCU → sheet 08, U1.12 → J_CART.7/TP8; WROOM Bảng 3-1: GPIO8 = pad 12, D-V2-09; PCM1808 tr. 3: SCKI input. |
| 5V_ANA | Giữ trong sheet 08 từ J6 → F1 → Q2, không thêm pin nguồn hoặc nối vào GPIO. PCM1808 tr. 3–4 phân biệt VCC analog 5 V / VDD digital 3,3 V. Netlist của cả hai phiên bản giống nhau. |
| Ghi chú hệ thống / nhãn | Có đường nguồn, hai cartridge thay thế, lắp nguội, VBAT sau SW1, 3V3_MIC sau R5, nguồn analog CONDITIONAL và PENDING_HARDWARE. Nhãn chỉ nhận diện đường dài; continuity không phụ thuộc nhãn. |
| Không chữ chồng / dây đè chữ | Đã mở từng PNG trang 1–9. Trang 1 bản chỉnh dời panel khỏi GND, đường I²S phía dưới và khung tên. Trang 2–9 có hash giống các ảnh đã xem ở run đầu, rồi cả chín ảnh giống run lặp. |
| PDF mới trong source / netlist PASS / ERC 0 | Đã copy từ run 185042Z; `verification.json` lưu hash từng artifact. |
| Repo / phạm vi | Không sửa quyết định, meta, firmware, CAD cơ khí, PCB, worktree khác; không đổi branch hoặc push. Giữ V1 qua hash source và git history. |

Ít nhất ba cách kết quả có thể sai, đã kiểm:

1. **Nhãn che một dây bị đứt:** checker mới dựng đồ thị chỉ từ wire, bỏ qua label và ký hiệu nguồn. Xóa cố ý một dây VBAT → trả lỗi thiếu chân; fixture/log `missing_wire.*` được giữ.
2. **Đường gom chập nhầm rail khi đổi vị trí:** thêm cố ý dây 3V3_SYS–GND → checker từ chối. Netlist xuất thật so tất cả tập đầu chân/NC với baseline và bảng kỳ vọng; ERC bằng 0.
3. **MCLK hoặc 5 V nhảy sai chân:** checker netlist từ chối GPIO MCLK sai, J_CART.8 đổi sang chân clock, và sai chân bảo vệ Q2. Cả ba log FAIL đối chứng được giữ.
4. **Source/PDF lưu trong repo bị cũ hoặc khác run:** hai entry point sạch cho cùng source/netlist/9 PNG; artifact bàn giao copy từ run lặp và có SHA256. V1 byte-identical, tám trang con V2 byte-identical.

## Limitations / assumptions

- Dây giao nhau không chấm được giữ là các net rời, như bản V1; đây là schematic, không phải routing PCB hay chỉ dẫn chiều dài dây vật lý.
- Không đo nguồn, cáp hoặc timing mới. Reset RC/brownout D35, ngưỡng D31, cầu chia D32, chờ 30 ms D36 và các FAIL mô phỏng cũ giữ nguyên.
- Các hạn chế hiện hành về nguồn analog, F1, backfeed, breakout HS1271V và nguồn tăng chậm vẫn theo README/ICD/handoff cũ.

## Impact on V1 and shared interface

Không thay linh kiện, giá trị, footprint, port của trang con hoặc pinout ICD. Chế độ `--case v1` cho source giống byte baseline; chế độ V2 giữ tám trang con giống byte. Chỉ thay cách trang gốc biểu diễn các kết nối đã tồn tại, đồng bộ PDF/netlist/ERC/verification và thêm kiểm tra continuity vào entry point.

## Open decisions / next step

- **Đề xuất D-V2-xx (coordinator cấp ID):** trang gốc main V2 phải nối trực tiếp các chân phân cấp bằng dây; nhãn dùng nhận diện net, không thay dây giữa khung. Giữ phép kiểm độc lập bỏ qua nhãn để phát hiện thụt lùi cách trình bày.
- Coordinator review diff, mở PDF trang 1, merge và cập nhật meta/decision register tại repo chính. Không có quyết định điện hoặc linh kiện mới cần owner chốt trong gói này.
- Tiếp tục bench theo ICD; `HANDOFF_READY` của gói này không thay `CONDITIONAL` của nguồn analog hoặc `PENDING_HARDWARE` của toàn hệ thống.
