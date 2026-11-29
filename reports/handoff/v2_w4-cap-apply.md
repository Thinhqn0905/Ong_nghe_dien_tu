# Bàn giao áp dụng D-V2-21 cho tụ A1

## Task ID / Branch / Commit

`w4-cap-apply` · profile default · `v2w/w4-cap-apply` · baseline `467696a3eb59c21bfb4053209f0894ac0d3878cd`. Lấy SHA commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-cap-apply.md`.

## Goal

Gán đúng MPN, giá trị, footprint và cực tính cho C2/C7 và C10/C12/C14 của A1. Đồng bộ BOM và CR12, tái chạy kiểm CAD và regression V2.

## Inputs and source revisions

- Master V2 §1–3, §12, §15–16. D-V2-21 tại `7421132`, D-V2-08 quy định Cin/Cout 2,2 µF với Ceff ≥1,1 µF, D-V2-04 quy định thứ tự nguồn mua. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md)
- TDK `C2012X7R1E225K125AB` bản 2013-10-30 tr. 1–2 và bảng Size/Recommended Land Pattern, Nichicon UWT CAT.8100N tr. 1–2 và Recommended Land Size tr. 1 dòng Ø4, TI PCM1808 SLES177B tr. 19 H. 26 và tr. 21 §10.1.1/10.1.4. Dùng bản PDF local đã lưu, kiểm chữ ký và SHA256. [URL, ngày truy cập và SHA256](../../docs/design/afe/cap_selection.md#tài-liệu-tải-về) · [Handoff lựa chọn tụ](v2_w2-cap-mpn.md)
- Schematic A1 baseline sau D-V2-20, ICD 08, KiCad 10 và thư viện `Capacitor_SMD`. [Schematic A1](../../hardware/schematic/cartridge_a1/) · [ICD](../../hardware/handoff/08_pin_map_icd.md)

## Commands executed / tool versions

Python 3.10.11, PyMuPDF 1.28.2, KiCad 10.0.8, ESP-IDF 6.1.1, FreeCAD từ toolchain của regression. Chạy tại gốc worktree. `$runs` là `E:/PROJECTS/ong_nghe_dien_tu/runs`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$a1 = 'hardware/schematic/cartridge_a1'
$kicad = 'C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$first = "$runs/20261128T220608Z_V2-W2C_schematic"
py -3.10 "$a1/generate.py"
& $kicad sch export netlist --format kicadxml "$a1/analog_v2.kicad_sch" -o "$a1/analog_v2.net"
py -3.10 "$a1/check_netlist.py" "$a1/analog_v2.net"
py -3.10 "$a1/verify.py"
py -3.10 "$a1/verify.py" --repeat-of $first
powershell.exe -NoProfile -File scripts/regress.ps1
```

Audit độc lập dùng `py -3.10 "$audit/audit.py" (Get-Location).Path "$audit" "$first"`, với `$audit` là thư mục audit mới bên dưới. Khi chạy lại, chép script vào thư mục run mới. `rg` rà cả `hardware/` lẫn `docs/design/` theo ref, điện áp cũ, loại tụ, MPN, CR12 và trạng thái mua.

## Artifacts and evidence paths

- [KiCad source](../../hardware/schematic/cartridge_a1/cartridge_a1.kicad_sch) · [PDF 4 trang A3](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf) · [XML netlist](../../hardware/schematic/cartridge_a1/cartridge_a1.net) · [ERC](../../hardware/schematic/cartridge_a1/erc.rpt) · [Chỉ mục kiểm schematic](../../hardware/schematic/cartridge_a1/verification.json).
- [BOM KiCad](../../hardware/schematic/cartridge_a1/bom_analog.csv) · [BOM AFE](../../docs/design/afe/bom_analog.csv) · [BOM bàn giao](../../hardware/handoff/07_bom.csv) · [CR12](../../hardware/handoff/14_OPEN_ISSUES.md) · [Reference netlist](../../docs/design/afe/reference_netlist.md).
- Run `20261128T220608Z_V2-W2C_schematic` và run lặp `20261128T220735Z_V2-W2C_schematic`. Mỗi run có manifest, log, source, 4 PNG 150 dpi và footprint mic. SHA256 manifest run lặp `8b103727f337c0c14ef6ebcbdfec648c38eef6534a7d01f47f3ee69091c2598b`. SHA256 PDF trong git `34730d90e880ef9849d2605468dd98170f103497b58b4288b25677d005f38a3b`.
- Audit `20261128T220916Z_V2-W4-CAP-APPLY_audit` lưu `audit.py`, `audit.json`, 5 PNG chi tiết 225 dpi và manifest SHA256 `aceae17dc156c900adf32a857e5c04f741ba9219db8eec4f8b70f8a84b6d6037`. Run audit trước `20261128T220832Z_V2-W4-CAP-APPLY_audit` được giữ lại vì thứ tự trích PDF gán sai tên file crop C10/C12/C14. Run sau sắp vùng theo vị trí từ trên xuống, rồi kiểm lại ref trong từng ảnh.
- Regression `20261128T220607Z_REGRESS_V2` lưu `summary.csv` và manifest SHA256 `548f5ecdcbde1ecb87f847cbbf167424acc88db9f341bdb4d35ab918becafe34`.

## Results

| Ref | MPN, trị số và footprint | Nối pad đã kiểm từ XML |
|---|---|---|
| C2 | TDK C2012X7R1E225K125AB, 2,2 µF / 25 V X7R, `Capacitor_SMD:C_0805_2012Metric` | 1 MIC_P, 2 AFE_IN, không phân cực |
| C7 | TDK C2012X7R1E225K125AB, 2,2 µF / 25 V X7R, `Capacitor_SMD:C_0805_2012Metric` | 1 AA, 2 ADC_L, không phân cực |
| C10 | Nichicon UWT1C100MCL1GB, 10 µF / 16 V, `Capacitor_SMD:CP_Elec_4x5.4` | 1 (+) 5V_ANA, 2 (−) GND |
| C12 | Nichicon UWT1C100MCL1GB, 10 µF / 16 V, `Capacitor_SMD:CP_Elec_4x5.4` | 1 (+) 3V3_CART, 2 (−) GND |
| C14 | Nichicon UWT1C100MCL1GB, 10 µF / 16 V, `Capacitor_SMD:CP_Elec_4x5.4` | 1 (+) ADC_VREF, 2 (−) GND |

- Kiểm CAD **PASS**. ERC 0 lỗi/0 cảnh báo, 21 net với 95 chân nối và một NC, 42/42 linh kiện khớp BOM/footprint, 34 chân custom và 8 chân ICD. Cả chín ca cố ý sai bị checker phát hiện. Build lại hai lần cho cùng source, tập chân net, bốn PNG và PNG footprint.
- Regression V2 **PASS 11/11**, exit 0. Qua DSP, bench tổng hợp V1/V2, ESP-IDF, hai build ESP32-S3, hai bài kiểm pin 54/54 bước mỗi nhánh, KiCad V1/A1 và hình học FreeCAD. Gate E vẫn `CONDITIONAL`, G0 `PENDING_HARDWARE`.
- Cả năm vị trí **PENDING_PROCUREMENT**. BOM ghi LCSC C2170308 và C445074 dưới dạng ngoại lệ chờ owner duyệt, với giá/MOQ/tồn/giao chờ xác nhận.

## Scope of evidence

`DESIGN_ASSUMPTION` cho lựa chọn MPN, land và kiểm KiCad. Ceff 1,60 µF là kết quả sàng lọc theo đặc tuyến điển hình và hệ số kỹ thuật của gói w2-cap-mpn. `FIRMWARE_BUILD` và `SYNTHETIC_TEST` áp dụng cho các bước tương ứng trong regression. Đo linh kiện, bench và phantom vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

- Pad KiCad 0805 dài 1,00 mm và rộng 1,45 mm, vượt giới hạn trên của TDK lần lượt 0,10 mm và 0,25 mm. Pad, stencil và quy trình reflow chờ kỹ sư duyệt. Land Nichicon Ø4 và pad KiCad tham chiếu cùng 2,60 × 1,60 mm với khe 1,00 mm. [Đối chiếu land](../../docs/design/afe/cap_selection.md#sàng-lọc-ceff-và-kiểm-land)
- Quét toàn cây thấy [BOM fixture dòng 15](../../hardware/breadboard/bom_thu.md#L15) còn gộp C7/C8 ≥10 V và cho phép tantalum ở C10/C12/C14, [dòng 22](../../hardware/breadboard/bom_thu.md#L22) còn ghi C2 ≥10 V X7R/C0G. Phần đồng bộ hai dòng này `BLOCKED` theo ranh giới ghi của gói. Khi cập nhật BOM fixture, tách A1.C7 theo D-V2-21 khỏi C8 và yêu cầu kiểm linh kiện đã có trên module. [Review bench lịch sử](../../docs/design/sourcing/review_bench_mech.md) ghi yêu cầu tại revision cũ. BOM KiCad là nguồn đầy đủ của A1, BOM trong docs/AFE đã đồng bộ năm dòng tụ.

## Tự kiểm

| Điều có thể sai | Đối chiếu và kết quả |
|---|---|
| Lấy nhầm biến thể TDK hoặc UWT, nhất là điện áp làm đổi kích thước vỏ | So D-V2-21, TDK tr. 1, UWT tr. 2 dòng 16 V/10 µF và ba BOM. Đổi MPN C2 thành mã UWT khiến checker trả lỗi đúng ref. |
| Đảo cực tụ bypass hoặc nối VREF nhầm rail | SLES177B H. 26, §10.1.1/10.1.4, UWT tr. 1 và pad trên XML netlist. Thử đảo pad C10 bị loại. C12/C14 kiểm riêng pad 1 tới nút dương và pad 2 về GND. |
| Chọn nhầm footprint dù đúng MPN | Đọc thông số pad trong hai file thư viện KiCad chuẩn, so hình land TDK và Nichicon bảng Ø4. Cố ý đổi C14 sang `CP_Elec_5x5.4` bị loại. |
| Mã mới ở BOM này nhưng còn giá trị cũ ở schematic hoặc BOM kia | So XML KiCad, BOM sinh tự động và ba BOM theo năm ref. Audit diff XML xác nhận đúng năm ref thay trường và toàn bộ net khớp baseline. Dư vết C8 là mục riêng. Hai dòng fixture ngoài phạm vi đã nêu ở trên. |
| Dấu cực hoặc trị số bị che trên PDF | Đã xem trang 1 ICD/TP, trang 2 C2, trang 3 C7, trang 4 C10/C12/C14 ở 150 dpi, thêm crop 225 dpi từng ref. Dấu `+` rõ ở đầu rail/VREF trên cả ba tụ UWT. Giá trị và ref đọc được, dây và chữ tách nhau. Đã xem ảnh footprint mic xuất kèm. |
| Chạy lặp dùng nhầm source hoặc xem PDF cũ | `--repeat-of` so hash cả cây source, từng ảnh trang và ảnh footprint, đồng thời đối chiếu netlist. Audit xác nhận bản PDF giao có SHA256 giống PDF đã xem trong run đầu. |
| Hồi quy tạo sơ đồ hoặc CAD lỗi trình bày | Đã xem đủ 8 trang V1 và 4 hình phối cảnh/mặt cắt của adapter. Bốn trang A1 và ảnh footprint trong regression khớp SHA256 với các ảnh A1 đã xem. |

## Impact on V1 and shared interface

Diff XML giới hạn ở thuộc tính của năm tụ A1. 21 net, các chân J1 và ICD 08 khớp baseline. Regression bao gồm schematic V1, các bài DSP, bench tổng hợp, build INMP441/PCM1808 và test ngưỡng pin. D31–D36 tiếp tục là căn cứ của baseline nguồn và firmware.

## Open decisions / next step

**Đề xuất D-V2-22 (ID tạm).** Ghi nhận đã áp D-V2-21 vào schematic/BOM A1 và giữ `CONDITIONAL` cho thiết kế. Owner xét ngoại lệ LCSC sau khi xác minh giá/MOQ/tồn/giao. Kỹ sư duyệt land/stencil C2/C7, rà tiếp cận 14 pad đo và kiểm dấu cực UWT trên mẫu. Cập nhật hai dòng BOM fixture qua worker sở hữu `hardware/breadboard/`. Khi có mẫu, đo Ceff của C2/C7 tại bias làm việc và xác nhận VREF/rail trong bench A1. [CR12](../../hardware/handoff/14_OPEN_ISSUES.md)
