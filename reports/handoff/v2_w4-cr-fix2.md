# Bàn giao V2-W4-CR-FIX2

## Task ID / Branch / Commit

`V2-W4-CR-FIX2` · Codex-D · `v2w/w4-cr-fix2` · đầu vào `b7f7353`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-cr-fix2.md`.

## Mục tiêu

Xử lý CR01, CR06, CR13–CR15 của đọc nguội. Ghi người phụ trách, bước tiếp theo và điều kiện đóng CR04, CR11, CR12. Đồng bộ trạng thái trong bảng đọc nguội theo bằng chứng hiện có.

## Đầu vào và revision

- Master mục 1–3, 10, 12–13, 15–16, D15–D36 và D-V2-08/09/10/11/12/15/16. Báo cáo đọc nguội dùng snapshot `9ea169b`. Phần trạng thái theo dõi thêm các commit đã tích hợp trên `v2/dual-path`, gồm `995b0e5` cho F1, `0058493` và D-V2-17 cho preset FT-2R, `0064379` cho CR05/07–10/16. [Master](../../docs/v2/MASTER_PROMPT_V2.md) · [Quyết định trong checkout](../../decisions/DECISIONS.md) · [Đọc nguội](../review/v2_cold_read_by_E.md)
- Schematic main V2 và A1 tại checkout, CAD strap `6f008fa`, wiring/reference netlist `ef866c7`. Nguồn hãng dùng các PDF cục bộ đã kiểm chữ ký %PDF- với SHA-256, URL và ngày truy cập trong manifest. [Netlist main](../../hardware/schematic/stethoscope_v1/stethoscope_v1.net) · [Netlist A1](../../hardware/schematic/analog_v2/analog_v2.net) · [Reference netlist](../../docs/v2/afe/reference_netlist.md) · [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200419Z_V2_W4_CR_FIX2_audit/manifest.json>)

## Lệnh đã chạy và phiên bản công cụ

Windows PowerShell 5.1, Python 3.10.11, KiCad 10.0.8, Poppler 24.04.0, ESP-IDF v6.1.1 và FreeCAD 1.1.4. Manifest lồng ghi lệnh KiCad, build, test và SHA-256 đầu vào/đầu ra.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 -B "$runs/20261128T200230Z_V2_W4_CR_FIX2_driver/audit.py"
py -3.10 -B "$runs/20261128T200237Z_V2_W4_CR_FIX2_audit/audit.py"
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 -B reports/handoff/check_w5_handoff.py fill_replay
git apply --check "$runs/20261128T200419Z_V2_W4_CR_FIX2_audit/cr15_mpn.patch"
powershell.exe -NoProfile -File scripts/regress_v2.ps1
powershell.exe -NoProfile -File scripts/regress_v2.ps1
git diff --cached --check
```

## Artifact và đường dẫn bằng chứng

- [BOM hai nhánh](../../hardware/handoff/07_bom.csv) · [Bảng lắp và ICD](../../hardware/handoff/08_pin_map_icd.md) · [BOM bench](../../hardware/breadboard/bom_thu.md) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md) · [Wiring](../../hardware/breadboard/wiring.md) · [Phiếu đo](../../hardware/breadboard/phieu_do.md)
- [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) · [Đầu nối](../../hardware/handoff/11_connector_mechanical.md) · [Handoff V2](../../hardware/HANDOFF_V2.md) · [Chỉ mục](../../hardware/handoff/README.md) · [Checklist](../../hardware/handoff/15_release_checklist.md) · [Power tree](../../docs/v2/power/power_tree.md)
- [Audit lần 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200237Z_V2_W4_CR_FIX2_audit/manifest.json>) · [Audit lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200419Z_V2_W4_CR_FIX2_audit/manifest.json>) · [Patch CR15](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200419Z_V2_W4_CR_FIX2_audit/cr15_mpn.patch>) · [PDF ứng viên](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200419Z_V2_W4_CR_FIX2_audit/candidate/fresh.pdf>)
- [Fixture lần 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200112Z_V2_W5_FIXTURE_netlist/manifest.json>) · [Fixture lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200132Z_V2_W5_FIXTURE_netlist/manifest.json>) · [Kiểm hồ sơ](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200937Z_W5_HANDOFF_fill_replay/manifest.json>)
- [Hồi quy lần 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T195654Z_REGRESS_V2/manifest.json>) · [Hồi quy lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200419Z_REGRESS_V2/manifest.json>) · [Đối chiếu hai lượt](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T201333Z_V2_W4_CR_FIX2_repeat/manifest.json>) · [Ảnh review V1/A1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200711Z_V2_W4_CR_FIX2_visual/manifest.json>) · [Trang 4–5 danh mục JST](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200537Z_V2_W4_CR_FIX2_JST/manifest.json>)

## Kết quả

| Mục | Kết quả |
|---|---|
| CR01 | **PASS** kiểm BOM và CAD. Hai bộ lọc đều chứa một MAIN.R5 0 Ω. Giữ MAIN.C9 100 nF và MAIN.C11 4,7 µF cùng rail trong `COMMON` theo schematic lắp tham chiếu. Bảng lắp lấy R4 từ BOM digital và để J2 rỗng ở cấu hình analog. MAIN.J7.1 chờ đo trên mẫu. |
| CR06 | Đóng phần sửa CAD/tài liệu. `6f008fa` đưa R7/R8/R9 10 kΩ vào A1 và `ef866c7` đồng bộ wiring/reference netlist. Đo strap 000 và review độc lập revision release còn chờ. |
| CR13 | **PASS** 4/4 tài liệu cùng quy tắc lấy commit merge cuối trên `v2/dual-path` tại release. Giữ SHA lịch sử tại các mục dẫn bằng chứng. Gate C1 chọn A1 `CONDITIONAL` theo D-V2-08. |
| CR14 | **PASS** 9/9 cặp pad MAIN/A1, 8/8 circuit J7 ↔ A1.J1. Thêm alias 3V3_MIC/3V3_CART, DIN/ADC_DOUT và MAIN.TP1 là VBAT/VIN sau SW1. |
| CR15 | **CONDITIONAL**. Tài liệu ghi nhãn AA/5 V LAB, phân biệt màu dây và phương án chống cắm chéo bằng cơ khí. Patch thử đổi MPN J1/J6 thành `B2B-XH-A(LF)(SN)`. ERC trước/sau 0/0, checker cùng 30 net/136 đầu chân/28 NC, footprint giữ nguyên và PNG trùng 9/9 trang. Patch chờ owner schematic tích hợp. |
| CR04, CR11, CR12 | Có owner, bước tiếp theo và điều kiện đóng. Nguồn 5 V standalone `BLOCKED`. G0 và tiếp cận pad chờ kiểm. Exact MPN tụ A1 `PENDING_PROCUREMENT`. |
| Hồi quy | `regress_v2.ps1` **PASS 11/11 ở cả hai lượt**, exit 0. Hai preset có cùng macro sinh ra, ảnh ESP32-S3 có checksum hợp lệ và 54/54 bước pin mỗi preset trùng. Kết quả DSP/WAV chọn đối chiếu và 17 ảnh hồi quy trùng. Fixture và audit lặp đều PASS, hash bảng connector, patch và chín ảnh main giống lần đầu. |
| Checker tài liệu | `fill_replay` PASS. Chế độ lịch sử `doc_fixes` báo FAIL tại `a1_erc_va_netlist` vì cố định tiêu chí 17 net theo mốc trước khi thêm strap. KiCad A1 hiện có 20 net. Giữ kết quả [FAIL](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200237Z_W5_HANDOFF_doc_fixes/manifest.json>). |

## Phạm vi bằng chứng

BOM, ICD, patch, ERC, netlist và CAD là kiểm tham chiếu ở mức `DESIGN_ASSUMPTION`. Build ở mức `FIRMWARE_BUILD`. DSP, bench công cụ và kiểm pin ở mức `SYNTHETIC_TEST`. Các ngưỡng ripple và pin analog đã có thuộc `MODEL_SIM`.

## Giới hạn và giả định

Bản CAD ứng viên nằm trong run vì `hardware/schematic/` nằm ngoài phạm vi ghi của gói. Patch cập nhật generator, sheet 01/08 và trường MPN trong netlist lưu version. JST dùng cùng kiểu ghép XH 2P cho hai cổng. Nhãn và màu hỗ trợ nhận biết, phương án chống cắm chéo bằng cơ khí cần kỹ sư duyệt và thử với mẫu. G0, việc mua mẫu/tụ và thu A-B01–03 giữ các mức chờ tương ứng. Hồi quy chạy trên checkout worker. Các commit của default/E được dẫn theo lịch sử nhánh release.

## Ảnh hưởng đến V1 và giao diện chung

Hồi quy dựng lại schematic V1, build digital và kiểm cấu hình pin D31/D32/D36. ICD chỉ rõ VIN sau SW1, giữ cầu chia 160 kΩ/51 kΩ, chờ 30 ms, dừng digital dưới 4,0 V và dẫn D35 cho RC 10 kΩ/1 µF + brownout nội 2,98 V. Đầu nối J7, thứ tự 1:1 và vị trí 5 V tại circuit 8 đối chiếu theo D-V2-15.

## Quyết định mở và bước tiếp theo

**Đề xuất D-V2-18, chờ coordinator cấp ID.** Duyệt đồng bộ MPN `B2B-XH-A(LF)(SN)` ở MAIN.J1/J6 qua patch đã kiểm. Mời kỹ sư duyệt nhãn AA/5 V LAB và màu ở hai đầu dây. Nếu cần chặn cắm chéo bằng cơ khí, chọn kiểu giắc hoặc số chân sau kiểm bao lắp và cập nhật cả CAD/BOM/ICD. Owner xác nhận cặp dây–cổng và cực tính trên mẫu trước cấp điện.

## Tự kiểm

| Spec và lỗi có thể xảy ra | Đối chiếu và kết quả |
|---|---|
| CR01, master mục 3/13. Lọc riêng analog làm mất nguồn VDD hoặc nhầm A1.R5 10 kΩ với MAIN.R5 0 Ω. | Đọc CSV theo cột, lọc `COMMON` + từng nhánh. KiCad main tr. 5 và 9 cho đường 3V3_SYS → MAIN.R5 → 3V3_MIC → MAIN.J7.1 và MAIN.J2.1. KiCad A1 tr. 1–2 và 4 cho đường J1.1 → 3V3_CART → U1.1 và U3.4. TI SLES177B tr. 4, bảng điều kiện vận hành, quy định VDD 2,7–3,6 V. |
| CR06, nhầm nối cứng hoặc hoán đổi strap. | KiCad A1 tr. 4, wiring, reference netlist và BOM khớp MD0/MD1/FMT chân 10/11/12 lần lượt qua R7/R8/R9 10 kΩ xuống GND. TI SLES177B tr. 16, Bảng 2–3 chọn slave và I²S 24 bit cho 000. |
| CR13, nhầm mốc xuất cũ thành baseline hoặc Gate C1 còn chờ chọn topology. | Kiểm cùng câu baseline trong 4/4 tài liệu, đối chiếu D-V2-08 và `git log --first-parent --merges v2/dual-path`. |
| CR14, cấp CH1 nhầm vào AMP_OUT hoặc lấy áp pack trước SW1. | So cả chín hàng TP với hai netlist. MAIN.TP2 thuộc 3V3_SYS và A1.TP2 thuộc AMP_OUT. MAIN.TP1 cùng SW1.2 và AP2112 VIN. J7.1/J7.6 khớp hai alias, A1.U3.9 là DOUT theo SLES177B tr. 3, bảng chân. |
| CR15, chọn bản có boss hoặc đổi footprint/cực khi bổ sung suffix. | JST XH tr. 4, hàng XHP-2 và bản vẽ No. 1 circuit. Tr. 5, bảng top entry mục 2 circuit cột Without boss ghi B2B-XH-A, chú thích 1 ghi hậu tố (LF)(SN) trên nhãn. So generator, KiCad và BOM để xác nhận patch chỉ thay trường MPN. ERC/netlist và render trước/sau trùng theo các tiêu chí trên. |
| CR04/11/12, hiểu nhầm lab là nguồn standalone, suy fit từ CAD hoặc coi trị danh định là Ceff. | Đối chiếu D-V2-10 và TI SLES177B tr. 4, 19 về VCC 4,5–5,5 V và nguồn. TDK DS-000139 Rev. 1.1 tr. 11–13 Hình 8–11 cho land pattern, stencil, package và marking. D-V2-08 nêu Ceff ≥1,1 µF, TI tr. 21 về bypass. Đếm 14 pad A1 từ BOM CAD và đối chiếu ICD. Các mục chờ và điều kiện đóng ghi ở 14_OPEN_ISSUES. |
| Master mục 15–16, lỗi trang hoặc nhầm kết quả công cụ với đo thật. | Render và xem từng trang main V2 9/9 trang, V1 8/8 trang, A1 4/4 trang, hình footprint và bốn phối cảnh/mặt cắt FreeCAD. Các nhãn và khung nội dung đọc được. Xem JST tr. 4–5, kiểm hash ảnh lặp. Manifest và các mức bằng chứng đi kèm kết quả. |
