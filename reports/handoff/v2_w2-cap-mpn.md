# Bàn giao V2-W2-CAP-MPN

## Task ID / Branch / Commit

`w2-cap-mpn` · profile default · `v2w/w2-cap-mpn` · baseline `2481a92d34f2794f8c2c66b1ca712d76df6ec078`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-cap-mpn.md`.

## Goal

Đề xuất đúng mã hãng cho C2/C7 và C10/C12/C14 của A1, tính điện áp giữa hai pad, đối chiếu Ceff, cực tính, land và nguồn mua. Phần CR12 về pad test thuộc hồ sơ bàn giao sơ đồ. [Cold-read CR12](../review/v2_cold_read_by_E.md) · [Bảng chọn tụ](../../docs/design/afe/cap_selection.md)

## Inputs and source revisions

- Master V2 §1–3, §5.1, §6, §15–16. D-V2-01 quy định hai nhánh cảm biến, D-V2-04 quy định thứ tự nguồn mua, D-V2-08 quy định A1 gain 10× và tụ ghép 2,2 µF với Ceff ≥1,1 µF. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md)
- A1 hiện hành, BOM KiCad, netlist LTspice và baseline ANA_SIM01–07. [Thiết kế A1](../../docs/design/afe/design.md) · [BOM KiCad](../../hardware/schematic/cartridge_a1/bom_analog.csv) · [Netlist](../../simulation/ltspice/analog/a1.cir) · [Baseline phát hành](../../simulation/ltspice/analog/evidence/manifest.json)
- ICS-40730 DS-000139 Rev. 1.1 tr. 3, bảng Electrical Characteristics (`Output DC Offset`). PCM1808 SLES177B tr. 5–6, H. 26 tr. 19, §10.1.1/10.1.4 tr. 21. TDK đúng MPN, bản 2013-10-30 tr. 1–2, và trang sản phẩm mục Size. Nichicon UWT CAT.8100N tr. 1–2 và Recommended Land Size tr. 1 cho Ø4 mm. URL, ngày và SHA256 nằm trong danh mục tài liệu. [Nguồn IC A1](../../docs/design/afe/sources.json) · [Nguồn tụ](../../docs/design/afe/cap_selection.md#tài-liệu-tải-về)

## Commands executed / tool versions

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8, LTspice 24.0.12, KiCad 10.0.8, requests 2.31.0, PyMuPDF 1.28.2. Lệnh chạy từ gốc worktree. `$run` và `$repeat` là các thư mục kết quả ghi bên dưới. Khi tái hiện, tạo thư mục run mới và giữ bản script cùng input tại run gốc.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 simulation/python/afe/run.py --label w2_cap_mpn_baseline
py -3.10 "$run/verify_cap_dc.py" "$run/operating_point"
py -3.10 "$run/verify_cap_dc.py" $repeat
py -3.10 "$run/check_ceff.py" $run
```

Script `.op` gọi `kicad-cli sch export netlist --format kicadxml`, dùng phiên bản hành vi của deck A1 và chạy `LTspice.exe -b -ascii <case>.cir`. `fetch_sources.py` và `fetch_tdk.py` cùng nhật ký lưu các URL đã thử, loại dữ liệu, chữ ký và mã HTTP. Render bằng PyMuPDF, kiểm tài liệu Markdown qua bản in PDF của Edge.

## Artifacts and evidence paths

- [Đề xuất tụ A1](../../docs/design/afe/cap_selection.md). Ba PDF hãng ở `references/datasheets/` repo chính. Bản TDK tải qua Octopart sau khi máy tải trực tiếp nhận HTTP 403.
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200020Z_V2-W2-CAP-MPN_selection/` chứa `manifest.json`, nhật ký tải và tìm nguồn, các PDF render thành PNG, bản render tài liệu, `tdk_bias_digitized.csv`, `ceff_screen.json` và `operating_point/` với netlist KiCad, năm deck, log, raw và `dc_bias.csv`.
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T200546Z_V2-W2-CAP-MPN_recheck/` chứa kết quả chạy lại `.op`; SHA256 `dc_bias.csv` của cả hai lần là `654fb901a1b50fa697d4648d8a0a534f5374b8580ac5d35553b08f224445c8c0`.
- `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T195918Z_ANA_SIM_w2_cap_mpn_baseline/` chứa manifest, 78 ca tái chạy, dữ liệu raw và 11 đồ thị. Hai lần kiểm thử script được lưu ở `op/` và `op_verification/` trong run chính để giữ dấu vết lỗi so sánh BOM toàn tệp và lỗi dấu offset trong phép tính đối chứng.

## Results

- `CONDITIONAL` — C2 −1,780 V và C7 ≈0 V giữa hai pad khi ổn định. TDK `C2012X7R1E225K125AB` cho Ceff sàng lọc 1,60 µF trên cửa sổ bias 0–3 V, dư 0,50 µF. Cỡ thân 0805 khớp BOM. Kích thước pad KiCad vượt khuyến nghị reflow của TDK theo hai chiều.
- `CONDITIONAL` — C10/C12/C14 lần lượt +5,00/+3,30/+2,50 V theo pad 1 so với GND. Nichicon `UWT1C100MCL1GB` khớp land Ø4 mm theo hãng, cực và điện áp định mức. C tại bias dùng ước tính danh định 10 µF.
- `PENDING_PROCUREMENT` cho cả năm vị trí. Các trang ưu tiên thiếu listing đúng mã có điều kiện mua xác minh được. LCSC có listing đúng mã và đang ở diện ngoại lệ chờ owner duyệt.
- `MODEL_SIM` — ANA_SIM01–07 chạy lại 78/78 ca, kết quả tổng `CONDITIONAL`. `cases.json`, `checks.csv`, `coupling_corners.csv`, `headroom.csv`, `metrics.csv`, `transfer.csv` khớp byte với baseline phát hành. Góc Ceff 1,1 µF của mỗi tụ có 12/12 tổ hợp đạt tiêu chí điện AFE, suy hao tương đối 20 Hz/100 Hz thấp nhất −0,257 dB. Các ca clip gain 20×/40× giữ nguyên trong metrics.

## Scope of evidence

`MODEL_SIM` cho điểm DC và tái chạy A1. `DESIGN_ASSUMPTION` cho biên Ceff suy từ dữ liệu điển hình, ước tính tụ UWT và chọn MPN kỹ thuật. Kiểm footprint dùng netlist KiCad xuất từ source và bảng land hãng. Xác nhận linh kiện và phép đo ở mức `PENDING_HARDWARE`.

## Limitations / assumptions

- Offset OUT+ 0,72 V và tâm PCM1808 = VCC/2 là giá trị điển hình. A1 dùng nguồn và phần tử ADC lý tưởng cho DC. Kết quả ổn định bỏ qua leakage, ESR/ESL của tụ cụ thể và diễn biến cấp/tắt nguồn.
- Đường bias TDK là dữ liệu điển hình, biên nhiệt và dung sai được nhân để sàng lọc. Cần đo tín hiệu nhỏ và kiểm sai khác lô. Với UWT, 8–12 µF là khoảng dung sai tại 120 Hz và 20 °C. Giữ yêu cầu đo VREF/rail và kiểm ripple trên mẫu A1 theo Gate C1.
- Hao hụt điện áp khi cấp nguồn thực và nguồn gốc lô mua vẫn là điều kiện bàn giao phần cứng. Cần đối chiếu nhãn túi hoặc cuộn đúng MPN và kiểm dấu cực trên linh kiện UWT.

## Tự kiểm

| Điều có thể sai | Cách kiểm và kết quả |
|---|---|
| Lấy nhầm điện áp nút làm bias C7, đảo dấu C2 hoặc offset | So 5 ref × 5 ca với phương trình DC độc lập và netlist KiCad. C2 có dấu âm, C7 đổi dấu khi đảo VOS, ba pad 1 bypass có điện áp dương. Hai run khớp hash, sai số phép đối chứng lớn nhất ≈2,51 µV. |
| Đọc sai trục đồ thị hoặc dùng đặc tuyến của MPN khác | Kiểm tên chính xác ở hai trang TDK, đọc điểm từ đường đỏ ở tr. 2 và ghi cả tọa độ pixel. Giá trị nhỏ nhất đã đọc trong cửa sổ là 2,176 µF tại 3 V. Phép thử giảm hệ số bias xuống 0,60 cho 1,010 µF và bị loại. |
| Điện áp định mức đủ nhưng vỏ, cực hoặc land sai | So từng ref với cả hai BOM, symbol và XML KiCad. Đo đúng pad trong thư viện KiCad 10, đối chiếu TDK Product Center và Nichicon bảng Ø4. Ghi chênh lệch hai chiều ở C2/C7 và chiều dấu âm UWT ở C10/C12/C14. |
| SKU chung bị nhầm với đúng mã hãng hoặc HTML bị coi là PDF | Đối chiếu từng listing với exact MPN, seller, biến thể và MOQ. Ba PDF được nhận diện bằng `%PDF-` và parser. Giữ kết quả HTTP lỗi và URL từng mẫu. |
| Tái chạy làm mất các kết quả xấu của baseline | So SHA256 sáu bảng JSON/CSV với bộ phát hành. Kết quả tổng vẫn `CONDITIONAL` và metrics giữ các ca clip gain 20×/40×. |
| Bảng Markdown hoặc đồ thị bị cắt | Render và xem từng trang của hai tài liệu, đủ 9 trang của ba PDF mới và từng hình trong 11 đồ thị A1. Kiểm hàng bảng, chú giải, nhãn trục, đơn vị, dấu cực và hash hiển thị. |

## Impact on V1 and shared interface

Đề xuất chỉ áp dụng cho tụ A1 trên cartridge analog. Diff bàn giao là hai tệp Markdown. Baseline INMP441, ICD J_CART, BOM/schematic và D31–D36 nằm ngoài thay đổi này.

## Open decisions / next step

**Đề xuất D-V2-20 (ID tạm)** — Chấp nhận hai MPN ứng viên theo bảng CR12. Trước khi áp vào BOM/schematic, coordinator cần xác nhận nguồn đúng MPN hoặc duyệt ngoại lệ LCSC sau khi kiểm giá, MOQ, tồn và giao về VN. Kỹ sư duyệt land C2/C7 so với hình reflow TDK. Khi có mẫu, đo Ceff C2/C7 với tín hiệu nhỏ tại bias tương ứng, kiểm giới hạn ≥1,1 µF, rồi đối chiếu DC thực, dấu cực và VREF/rail trên A1. [Bảng chọn tụ và nguồn mua](../../docs/design/afe/cap_selection.md)
