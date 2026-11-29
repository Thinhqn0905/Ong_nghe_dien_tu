# Bàn giao review độc lập trước release V2

## Task ID / Branch / Commit

`w5-prerelease` · profile Codex-D · `v2w/w5-prerelease` · 29/11/2026 (ICT). Baseline review `467696a3eb59c21bfb4053209f0894ac0d3878cd`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-prerelease.md`.

## Goal

Đối chiếu main/A1, BOM, ICD, nguồn, fixture, firmware và tài liệu release. Xác định trạng thái hồ sơ theo §16, sửa tài liệu nhỏ trong phạm vi được giao. [Review và bảng phát hiện](../review/v2_prerelease_by_D.md)

## Inputs and source revisions

- Master V2 §1–3, §13, §15–16; hợp đồng đầu ra; Evidence Integrity của repo chính. D15–D36 và D-V2-01–21 theo sổ chính. Baseline V1 `42378ba969256e5a70ddf48c8a8b28420fd80c0c`. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Main V2/A1 tại `467696a` gồm root wiring, F1 D-V2-16, bypass D-V2-17, MPN J1/J6 D-V2-18 và R27/R28 D-V2-20. Tài liệu hãng dùng bản PDF cục bộ. Manifest KiCad, FT-2R và F1 ghi nguồn và hash. [Review D trước sửa](../review/v2_hw_review_by_D.md) · [Bảng đối chiếu §16 và trang datasheet](../review/v2_prerelease_by_D.md#đối-chiếu-từng-tiêu-chí-16)

## Commands executed / tool versions

Chạy từ gốc worktree với `PYTHONIOENCODING=utf-8`. Python 3.10.11, KiCad 10.0.8, Poppler 24.04.0, PyMuPDF 1.28.2, ESP-IDF 6.1.1, FreeCAD 1.1.4, Windows PowerShell 5.1.

```powershell
$r = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/main/verify.py --case v2_main
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/main/verify.py --case v2_main --repeat-of "$r/20261128T220247Z_HW_SCH_v2_main"
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of "$r/20261128T220247Z_V2-W2C_schematic"
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 reports/review/check_v2_prerelease.py a "$r/20261128T220247Z_HW_SCH_v2_main" "$r/20261128T220247Z_V2-W2C_schematic"
py -3.10 reports/review/check_v2_prerelease.py b "$r/20261128T220329Z_HW_SCH_v2_main" "$r/20261128T220329Z_V2-W2C_schematic"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/regress.ps1
py -3.10 experiments/tools/check_bench_v2.py --case ft2r --ft2r
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes
py -3.10 reports/handoff/check_w5_handoff.py doc_fixes_replay
git diff --check
```

## Artifacts and evidence paths

| Nhóm | Kết quả lưu |
|---|---|
| Báo cáo và script | [Review chuẩn bị phát hành](../review/v2_prerelease_by_D.md) · [Script BOM/decision](../review/check_v2_prerelease.py) |
| KiCad chạy lặp | [Main A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_HW_SCH_v2_main/manifest.json>) · [Main B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220329Z_HW_SCH_v2_main/manifest.json>) · [A1 A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_V2-W2C_schematic/manifest.json>) · [A1 B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220329Z_V2-W2C_schematic/manifest.json>) |
| Fixture và BOM | [Fixture A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_V2_W5_FIXTURE_netlist/manifest.json>) · [Fixture B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220329Z_V2_W5_FIXTURE_netlist/manifest.json>) · [BOM/decisions A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220923Z_V2_W5_PRERELEASE_a/manifest.json>) · [BOM/decisions B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220925Z_V2_W5_PRERELEASE_b/manifest.json>) |
| Regression và preset | [Regression 11 bước](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220304Z_REGRESS_V2/manifest.json>) · [FT-2R tổng hợp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220845Z_W3_SYNTH_ft2r/manifest.json>) · [Đối chứng BOM, pin cắm và header](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221244Z_V2_W5_PRERELEASE_controls/manifest.json>) |
| Tài liệu và render | [Kiểm tài liệu A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221139Z_W5_HANDOFF_doc_fixes/manifest.json>) · [Kiểm tài liệu B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221139Z_W5_HANDOFF_doc_fixes_replay/manifest.json>) · [Ảnh đọc schematic và CAD](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220516Z_V2_W5_PRERELEASE_a/visual/>) |

## Results

- **PASS** kiểm cấu trúc và hồi quy. Main/A1 ERC 0/0, fixture 8/8 circuit, BOM 50 main và 14 vị trí lắp A1 ngoài tụ khớp footprint/qty. CSV chỉ ra MPN trống/chưa chốt và 14 pad A1 có ở BOM KiCad. Regression PASS 11/11, hai preset chuẩn mỗi bản 54/54 bước VBAT, replay FT-2R PASS. Hai lượt checker tài liệu PASS.
- **CONDITIONAL** review quyết định. Tìm thấy 18 dòng chính thức và 11 manifest được kiểm. Các ID 13/14/19 chỉ xuất hiện như đề xuất; D-V2-05 cần đánh dấu phần đã được thay bởi 08/09. Ghi rõ biến thể F1 cũ, preset chuẩn/bypass và đích tín hiệu sau R27/R28.
- **BLOCKED** mục 10 của checklist. Giữ `HANDOFF_DRAFT` vì hướng dẫn FT-2R/Breadboard còn mâu thuẫn với preset D-V2-17. Review D đã ghi nhận tại baseline. Coordinator/kỹ sư cần xác nhận SHA tích hợp sau khi đồng bộ hướng dẫn. [Checklist cập nhật](../../hardware/handoff/15_release_checklist.md)

## Scope of evidence

`DESIGN_ASSUMPTION` cho kiểm cấu trúc schematic/BOM, kết nối fixture và cơ khí tham chiếu. `FIRMWARE_BUILD` và `SYNTHETIC_TEST` cho build và test host. Kết quả F1/AFE/boost giữ mức `MODEL_SIM` của run nguồn. Gate đo còn `PENDING_HARDWARE`; ICS-40730 và carrier còn `PENDING_PROCUREMENT`.

## Limitations / assumptions

Đối chiếu package và footprint theo bảng ánh xạ trong script. Header thanh tính theo chân và test pad theo đơn vị BOM. Tụ A1 thuộc gói D-V2-21 đang làm song song. D-V2-17 build FT-2R dùng bằng chứng Gate D đã lưu. Cây firmware tại `467696a` giống cây ở merge `0058493` qua `git diff`. Lượt mới build lại hai preset chuẩn và replay FT-2R. Các tệp hướng dẫn fixture ngoài phạm vi sửa ghi trong PR01/02/07 để coordinator giao owner.

## Impact on V1 and shared interface

V1 giữ D28/D31/D32/D35/D36, GPIO4/5/6, GPIO1 sense 160 kΩ/51 kΩ, đợi 30 ms, dừng dưới 4,0 V và RC/brownout 2,98 V. V2 giữ chung raw/mono 16 kHz/DSP. Analog thêm GPIO8, rail lab và preset FT-2R riêng. Main dùng J7↔J1 một nhánh mỗi lần, J2 dành cho fixture V1.

## Open decisions / next step

Đề xuất **D-V2-xx**, coordinator cấp ID. Ghi nhận review độc lập trên `467696a`. Giữ `HANDOFF_DRAFT` đến khi đồng bộ PR01/02, xác nhận diff của D-V2-21 và các gói song song, rồi ghi người review, ngày, SHA và phạm vi tiếp nhận của kỹ sư. Khi đạt, xét `HANDOFF_READY` cho digital và analog `CONDITIONAL`. Giữ 5 V standalone, procurement, G0, T01–T07 và G2/G3 theo bằng chứng hiện có.

## Tự kiểm

| Tiêu chí hoặc cách kết quả có thể sai | Đối chiếu và kết quả |
|---|---|
| §1–3, §16 mục 01/02/06/11 | Đúng hai mic, V1 có SHA và regression, DSP mô hình giữ nhãn, diff giới hạn trong phạm vi. |
| §16 mục 03/04/07/08/09/10 | Bảng review dẫn trang datasheet/PCN và từng gate. EOL, analog standalone, G0 và capture thật còn mở. |
| Đảo chân 3/8 hoặc dùng PDF sai revision | KiCad negative control bắt swap 3/8. Netlist fixture mới chốt 5 V ở chân 8 và BCLK ở chân 3. JST eXH tr. 3–5 xác nhận thứ tự circuit và footprint B2B/B8B. |
| Sai MPN, footprint hoặc qty nhưng script vẫn báo khớp | Đổi cả ba trường F1 trên bản CSV thử trong run. Đối chiếu ghi ba FAIL như mong đợi. Bourns tr. 1–3/7 và netlist xác nhận thiết kế F1 200 mA/1206. |
| Sai GPIO8, strap, điểm TP hoặc áp nhầm bypass | Ca cài GPIO7, hard strap/sai trở đều bị checker KiCad từ chối. Header sinh của ba preset khớp pin và D31/D32/D35/D36; bypass chỉ có ở FT-2R. WROOM tr. 11–12 và SLES177B tr. 3, 16 xác nhận pin và strap. |
| Tồn tại file nhưng nhầm ID quyết định hoặc nhãn release | Kiểm từng dòng sổ theo ID; 13/14/19 là đề xuất trong handoff. Đối chiếu thêm 05→08/09, 12/16 và 11/17. Quét nhãn, giữ trạng thái gói tổng theo §16. |
| PDF lệch revision, cắt nhãn hoặc hình CAD nhầm cartridge | Xem từng trang main 1–9, A1 1–4, footprint ICS-40730 và bốn hình CAD V2. Label ADC_L nằm trong khung. Raster schematic trong Git khớp lượt xuất, 13/13 ảnh PDF trùng giữa hai lượt. |
| §15–16, chạy lại entry point | BOM/decisions và fixture JSON cùng hash ở hai lượt. Hai checker tài liệu khớp. Regression mới exit 0, file log và manifest nằm ở run chỉ định. |
