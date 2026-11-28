# Bàn giao V2-W4-F1-SWEEP

## Task ID / Branch / Commit

`V2-W4-F1-SWEEP` · Codex-D · `v2w/w4-f1-sweep` · baseline `ba0ec0841ae97950cade86f51185963654fef103`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-f1-sweep.md`.

## Goal

Áp dụng D-V2-16 cho F1 main V2, đồng bộ BOM, ICD, tài liệu bàn giao và fixture, rồi kiểm source, PDF và tàn dư cấu hình cũ.

## Inputs and source revisions

- Master §1–3, §10, §12–13, §15–16, D15–D36, D-V2-10/12/15/16, quy cách đầu ra, quy tắc bằng chứng tại repo chính và handoff V1. Mốc kiểm run là `ba0ec08` cộng các file sửa trong worktree. Manifest ghi SHA-256 của các đầu vào tương ứng. [Master](../../docs/v2/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [V1](../../hardware/HANDOFF_V1.md)
- Bourns MF-NSMF Rev. AF 09/26, Littelfuse RXEF 10/22/18 và TI PCM1808 SLES177B từ `references/datasheets/` ở repo chính. Đã kiểm chữ ký `%PDF-`, hash, URL và trang trong manifest quét. [Hồ sơ F1](../../docs/v2/power/f1_selection.md)
- LCSC xác nhận C210358 là đúng MPN. IC Đây Rồi có niêm yết RXEF050 THT. Ngoại lệ, giá giao và hãng/lô mẫu còn mở. [LCSC](https://www.lcsc.com/product-detail/Resettable-Fuses_BOURNS-MF-NSMF020X-2_C210358.html) · [IC Đây Rồi](https://icdayroi.com/cau-chi-tu-phuc-hoi-rxef050-72v-0-5a)

## Commands executed / tool versions

Python 3.10.11, KiCad 10.0.8, Poppler 24.04.0 và Windows PowerShell. Hai verifier lưu lệnh KiCad, netlist, log ERC và hash trong run mới.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of "$runs/20261128T193015Z_HW_SCH_v2_main"
py -3.10 hardware/schematic/stethoscope_v1/verify.py --case v2_main --repeat-of "$runs/20261128T193204Z_HW_SCH_v2_main"
py -3.10 hardware/breadboard/check_fixture_netlist.py
git grep -nE '100 ?mA.*(F1|PTC)|F1.*100 ?mA' -- ':!reports/**'
git grep -nE '100 ?mA.*(F1|PTC)|F1.*100 ?mA' -- ':!reports/**' ':!decisions/DECISIONS.md' ':!simulation/python/xcheck_5v/run.py'
powershell.exe -NoProfile -File scripts/regress_v2.ps1
```

## Artifacts and evidence paths

- [Sheet 08](../../hardware/schematic/stethoscope_v1/08_Cartridge_V2.kicad_sch), [PDF main 9 trang](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf), [netlist main](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net), [ERC](../../hardware/schematic/stethoscope_v1/erc.rpt) và [chỉ mục kiểm](../../hardware/schematic/stethoscope_v1/verification.json).
- [BOM](../../hardware/handoff/07_bom.csv), [ICD draft 6](../../hardware/handoff/08_pin_map_icd.md), [nguồn](../../docs/v2/power/power_tree.md), [FT-2R r2](../../hardware/breadboard/fixture_two_rail.md), [owner](../../docs/v2/OWNER_DECISIONS.md) và [shopping](../../docs/v2/sourcing/g0_shopping_list.md).
- [Run xuất CAD](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193015Z_HW_SCH_v2_main/manifest.json>) · [Trang 9 ở 150 dpi](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193015Z_HW_SCH_v2_main/page-9.png>) · [Run lặp cuối](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193602Z_HW_SCH_v2_main/manifest.json>) · [Run fixture](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193438Z_V2_W5_FIXTURE_netlist/manifest.json>) · [Run lặp fixture](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194040Z_V2_W5_FIXTURE_netlist/manifest.json>).
- [Run quét và đối chứng F1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193742Z_V2_W4_F1_SWEEP_audit/manifest.json>) · [Grep ngoài reports](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193742Z_V2_W4_F1_SWEEP_audit/grep-outside-reports.log>) · [Grep hiện hành](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193742Z_V2_W4_F1_SWEEP_audit/grep-current.log>).
- [Manifest hồi quy V2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193131Z_REGRESS_V2/manifest.json>) · [Tổng hợp 11 bước](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T193131Z_REGRESS_V2/summary.csv>).

## Results

| Hạng mục | Kết quả |
|---|---|
| Schematic V2 | **PASS**. ERC 0 lỗi, 0 cảnh báo. `check_netlist.py` kiểm 30 net, 136 đầu chân, 28 NC, 49 footprint hiện diện trong thư viện. Đã xuất lại PDF A3 9 trang. Hai lần lặp cho cùng source, net, linh kiện và PNG 9/9. |
| Hồi quy V2 | **PASS 11/11**, exit 0, gồm DSP, bench tổng hợp, ESP-IDF v6.1.1, hai firmware và 54/54 bước kiểm pin mỗi preset, schematic V1/A1 và adapter FreeCAD. |
| ICD và fixture | **PASS** ở mức CAD/tài liệu, 8/8 chân J_CART ↔ J1. Sửa checker lấy reference J7 của KiCad cho Value J_CART. Lần chạy trước sửa báo FAIL và được giữ trong run `20261128T193348Z_V2_W5_FIXTURE_netlist`. |
| BOM và grep | **PASS**. Một dòng `MAIN_F1`, đúng MPN Bourns và package. Grep ngoài `reports/` trả đúng ba dòng lịch sử, gồm nội dung F1 cũ ở D-V2-12, ghi chú thay F1 ở D-V2-16 và đầu vào cố định của `simulation/python/xcheck_5v/run.py`. Phần ghi lịch sử của D-V2-12 đã được thay bởi D-V2-16. Script quét đời cũ nằm ngoài phạm vi ghi, được đánh dấu superseded cho cấu hình F1 trong [tài liệu quét](../../docs/v2/xcheck/5v_ana.md). Grep sau hai ngoại lệ này trả 0 dòng, exit 1 theo Git. |
| Mua và bench | **PENDING_PROCUREMENT** cho LCSC C210358. **PENDING_HARDWARE** cho R F1, inrush, CC và áp tại PCM1808. RXEF050 THT chỉ dành cho fixture rời sau xác minh hãng/lô. |

## Scope of evidence

ERC, netlist, PDF, BOM và kiểm fixture thuộc `DESIGN_ASSUMPTION` ở mức kiểm bằng công cụ. Các đáy nguồn ở hồ sơ F1 thuộc `MODEL_SIM`. Hồi quy firmware thuộc `FIRMWARE_BUILD`, test pin, DSP và bench thuộc `SYNTHETIC_TEST`. Ngoại lệ mua và các số đo thật vẫn chờ.

## Limitations / assumptions

- Footprint CAD tham chiếu `Fuse:Fuse_1206_3216Metric` có pad 1,25 × 1,75 mm và khe 1,55 mm. Bourns Style 2 khuyến nghị 1,0 × 1,6 mm và khe 2,0 mm danh định. Kỹ sư duyệt land pattern trước layout. [Bourns tr. 8](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)
- Giới hạn R ≤3,5 Ω ở 25 °C và ≤5 Ω ở 60 °C là tiêu chí kiểm mẫu của D-V2-16. Nguồn CH2 đặt 5,00 V / 30 mA và làm nhiệm vụ giới hạn dòng chập. Đo CH2 ≥4,75 V dưới tải trước dây, R vòng ngoài F1/Q2 ≤1 Ω và ghi trace CH2/J6/TP9/VCC, CV/CC trước A-B01. [Tiêu chí áp dụng](../../docs/v2/power/f1_selection.md#áp-dụng-d-v2-16)

## Impact on V1 and shared interface

Source KiCad chỉ đổi sheet 08. So trực tiếp netlist với `ba0ec08`, 30 net, 136 đầu chân và 28 NC đều trùng, gồm toàn bộ đầu chân của 25 net V1 trong main V2. ICD giữ dây 1:1, MCLK ở GPIO8/chân 7 và 5V_ANA ở chân 8. Firmware và cartridge A1 kế thừa baseline. [Đối chiếu kết nối trước/sau](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194111Z_V2_W4_F1_SWEEP_topology/manifest.json>)

## Open decisions / next step

**Đề xuất D-V2-17, ID chờ coordinator xác nhận.** Duyệt ngoại lệ LCSC C210358 cho đúng Bourns MF-NSMF020X-2 khi owner có báo giá giao VN và xác nhận lô. Nếu cần FT-2R rời, dùng RXEF050 THT sau xác minh hãng/lô và chạy cùng phép kiểm R, CC, rail. Owner/kỹ sư ghi trace trước A-B01. Coordinator đánh dấu phần định mức F1 cũ ở D-V2-12 là đã được thay bởi D-V2-16 khi cập nhật nhật ký quyết định.

## Tự kiểm

| Lỗi có thể xảy ra | Đối chiếu và kết quả |
|---|---|
| Nhầm MF-NSMF020-2 với MF-NSMF020X-2 hoặc BOM lệch cột | Bourns tr. 1, 3, 7 cho biến thể X, giữ 0,20 A ở 23 °C và hậu tố đóng gói `-2`. Đọc CSV theo trường, xác nhận đúng một dòng F1 và match nhà bán. Đột biến riêng Value và MPN khiến checker trả lỗi đúng mục. |
| Nhầm package hoặc coi footprint chung là land pattern hãng | Đối chiếu bảng kích thước và Style 2 ở Bourns tr. 8, đo theo pad trong thư viện KiCad, ghi chênh kích thước và việc duyệt trước layout. Đột biến footprint sang 1812 bị checker từ chối. |
| Nối sai chân Q2, đưa 5 V vào clock hoặc sai GPIO MCLK | Netlist kiểm J6.1–F1.1, F1.2–Q2.3, Q2.2–TP9.1–J7.8 và tám circuit. Ba lỗi cố ý của entry point đều bị từ chối. TI SLES177B tr. 4 §6.3 xác nhận VCC 4,50–5,50 V tại ADC. |
| Lẫn dòng giữ linh kiện với ngưỡng giới hạn CH2 hoặc lắp dự phòng THT nối tiếp | Bourns tr. 1/3 và Littelfuse tr. 2/3 cho dòng giữ/trip. FT-2R quy định CH2 30 mA để giới hạn chập, một PTC trên đường cấp, RXEF050 riêng cho fixture rời. Kiểm trên mẫu còn PENDING_HARDWARE. |
| PDF che chữ F1 hoặc ghi chú nguồn tràn khung | Render 9 trang ở 150 dpi, xem từng trang và xem chi tiết trang 9. Nhãn F1, dây J6–Q2 và ghi chú D-V2-16 đọc được, nằm trong khung. Hai run lặp đối chiếu hash cả 9 PNG. |
| Đầu ra trực quan của hồi quy bị lỗi trình bày | Đã xem 8 trang schematic V1, 4 trang A1, ảnh footprint ICS-40730 và 4 ảnh mặt cắt/phối cảnh adapter của hai nhánh. |
| Còn tài liệu hoạt động dùng F1 cũ | Kiểm grep tại gốc worktree và so từng chỗ trong schematic, netlist, BOM, ICD, power tree, FT-2R, wiring, owner và shopping. Kết quả 0 dòng sau ngoại lệ lịch sử được ghi ở mục Results. Giữ hai run lỗi ở bước chuẩn bị netlist đột biến `20261128T193517Z_V2_W4_F1_SWEEP_audit` và `20261128T193645Z_V2_W4_F1_SWEEP_audit`. Run sau dùng Python nhận script qua stdin UTF-8 và kiểm đủ ba ca. |
