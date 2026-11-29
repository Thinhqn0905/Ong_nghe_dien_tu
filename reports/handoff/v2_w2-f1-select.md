# Bàn giao · Chọn F1 cho 5V_ANA

## Task ID / Branch / Commit

`w2-f1-select` · profile default · `v2w/w2-f1-select`. Baseline `3448329b7678c0aab5bbdf99dc1f0c2e5c20faad`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-f1-select.md`. Manifest ghi SHA256 của hai tệp Python dùng trong phép tính.

## Goal

Xác lập ngân sách điện trở và dòng F1 có biên cho FT-2R, kiểm MPN/datasheet và nguồn mua, tính lại VCC PCM1808 theo tải DC/xung và đề xuất D-V2-16 để coordinator xét. [Master prompt §1–3, §10, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- D15–D36, D-V2-10/12/15, netlist main và cartridge, BOM `MAIN_F1` 100 mA có MPN chờ xác nhận, FT-2R r1, ngân sách tải và đối chứng xung F1 cũ tại `fab47cc55d2432fd7a60feff0c9974de44c625c3`. [Quyết định](../../decisions/DECISIONS.md) · [Fixture](../../hardware/breadboard/fixture_two_rail.md) · [Đối chứng cũ](v2_w2-xcheck-5v.md)
- Bourns MF-NSMF Rev. AF 09/26, Littelfuse RXEF 10/22/18, TI PCM1808 SLES177B, AOS AO3401A Rev. 3.1 và Microchip MCP6022 DS20001685F. Hai PDF bổ sung vào `references/datasheets/` của repo chính và được đối chiếu chữ ký PDF, URL, SHA256, ngày truy cập. Bản Littelfuse do DigiKey lưu, sau khi URL tải trực tiếp trả HTTP 403. [Nguồn và hash](../../docs/design/power/f1_selection.md#nguồn-mua-và-tài-liệu)

## Commands executed / tool versions

Python 3.10.11, Matplotlib 3.10.8, Poppler 24.04.0. Dùng `curl.exe` lấy PDF hãng, truy vấn trang công khai của nhà bán và `pdftotext -layout` đối chiếu bảng. Chạy tại gốc worktree.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 simulation/python/xcheck_5v/f1_selection.py --case a
py -3.10 simulation/python/xcheck_5v/f1_selection.py --case b
py -3.10 simulation/python/xcheck_5v/run.py --case a
pdfinfo "$run/f1_selection.pdf"
pdftoppm -r 115 -png "$run/f1_selection.pdf" "$run/pdf_render"
```

`$run` lần lượt trỏ vào run A và B. Render tương tự với `xcheck_5v.pdf` từ lượt hồi quy. So SHA256 của toàn bộ đầu ra theo manifest, và dùng `Get-FileHash` kiểm ảnh render. [Entry point](../../simulation/python/xcheck_5v/f1_selection.py)

## Artifacts and evidence paths

| Mục | Đường dẫn |
|---|---|
| Báo cáo kỹ thuật và sourcing | [f1_selection.md](../../docs/design/power/f1_selection.md) |
| Run A | [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json>) · [PDF](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/f1_selection.pdf>) · [Ảnh render](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/pdf_render-1.png>) · [Tự kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/checks.json>) |
| Run B | [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192331Z_V2_W2_F1_SELECT_b/manifest.json>) · [PNG](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192331Z_V2_W2_F1_SELECT_b/f1_selection.png>) |
| Lượt hồi quy | [Manifest mới](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191725Z_V2_W2_XCHECK_5V_a/manifest.json>) · [Manifest lưu của đối chứng](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/manifest.json>) |

Các tệp `dc.csv`, `pulse.csv`, `inrush.csv`, `fault_cc.csv`, `metrics.csv`, `budget.json` và `netlist_inputs.json` có hash trong mỗi manifest mới.

## Results

| Mục | Trạng thái | Kết quả |
|---|---|---|
| Biên điện áp | CONDITIONAL · MODEL_SIM | Bourns, ở 4,75 V trước dây và bao F1 nóng 5 Ω, cho **4,66310 V DC**, **4,63585 V ở xung 100 µs với 11,2 µF**, **4,62760 V ở 20 mA kéo dài**. Sau dự trù 25 mV còn 4,60260 V. |
| Ca F1 cũ 15 Ω | FAIL · MODEL_SIM | Tái hiện **4,48370 V** ở xung 100 µs, tải nền 14 mA và 4,75 V trước dây. |
| Chập trên FT-2R | CONDITIONAL · DESIGN_ASSUMPTION | CC 30 mA thấp hơn cả I_hold ở 85 °C của hai MPN. Bourns I_trip 400 mA ở 23 °C. Chờ xác nhận đáp ứng CC và đỉnh trước khi CC có tác dụng. |
| Mua hàng | PENDING_PROCUREMENT | LCSC niêm yết Bourns đúng MPN, 9.410 cái và 0,0424 USD/cái từ 10 cái. Nguồn này chờ ngoại lệ. IC Đây Rồi niêm yết RXEF050 THT 4.000 ₫/gói 5, widget báo còn hàng, hãng/lô chờ xác minh. Shopee MANUAL_CHECK. |
| Tái lập | PASS · MODEL_SIM | A và B exit 0, mỗi lượt 112 ca DC, 672 ca xung, 336 ca nạp, 2 ca CC, 6/6 tự kiểm. 10/10 tệp đầu ra trùng SHA256. Entry point đối chứng cũ chạy lại 5/5 tự kiểm và trùng 10/10 hash đầu ra lưu. |

## Scope of evidence

`MODEL_SIM` cho DC, RC tải bước và giới hạn nạp tụ với CH2 lý tưởng. `DESIGN_ASSUMPTION` cho sàn 4,60 V, dự trù 25 mV, tiêu chí R F1 theo nhiệt và giới hạn CC 30 mA. `PENDING_HARDWARE` cho nhiệt, quá độ nguồn thật, chập, ripple, lặp chu kỳ và thời điểm VCC hợp lệ. Phạm vi chỉ đường analog J6 tới chân nguồn IC.

## Limitations / assumptions

R1max Bourns ở 23 °C sau reflow và RXEF050 ở 20 °C sau trip. R lớn nhất trên mẫu nóng có tải còn thiếu. Bao nóng giả định F1 5 Ω, R vòng 1 Ω, Q2 120 mΩ. Dạng xung RC bỏ ký sinh và giữ điện trở cố định. Mô hình nạp tụ bỏ tải IC và động học nguồn/Q2 khi bật. Thời gian trip hãng ứng với dòng và điều kiện thử riêng. Tồn kho phản ánh trạng thái trang. Lô thực chờ xác minh. Điện áp tại ADC có biên hẹp 2,6 mV trên mục tiêu sau khi trừ dự trù ở góc 4,75 V, do đó cần đối chiếu trace trước A-B01.

## Impact on V1 and shared interface

Đề xuất giới hạn ở đường J6/5V_ANA chân 8 của analog ICS-40730. Pinout J_CART ↔ J1 nối 1:1 theo D-V2-15, cấp/ngắt và tháo cartridge theo FT-2R. Nhánh digital INMP441 theo D31/D32/D35/D36, dừng dưới 4,0 V, chia VBAT 160 kΩ/51 kΩ, chờ 30 ms, EN RC 10 kΩ/1 µF và brownout nội 2,98 V. Supervisor rời thuộc lịch sử. Diff gồm tài liệu, entry point mới và đối số tùy chọn cho hàm RC dùng chung.

## Open decisions / next step

**Đề xuất D-V2-16** theo brief, coordinator đối chiếu ID với các handoff đang chờ. Dùng **Bourns MF-NSMF020X-2 (1206)** cho main khi nguồn mua và đo mẫu đạt. Giữ CH2 đặt **5,00 V / 30 mA**, yêu cầu **≥4,75 V thực dưới tải tại cọc nguồn trước dây**, R vòng ≤1 Ω, F1 ≤3,5 Ω ở 25 °C và ≤5 Ω ở 60 °C. Dùng CH2 CC để giới hạn dòng chập. Mốc ≥4,90 V chưa cần theo ngân sách đã quét. Coordinator xét nguồn mua LCSC hoặc RXEF050 THT trên fixture sau xác minh hãng. Đo Kelvin F1, đo CC trên tải giả, ghi CH2/J6/TP9/VCC khi bật nguồn/tải bước với C/E trước khi áp dụng sơ đồ/BOM và chạy A-B01. [Điều kiện kiểm bench](../../docs/design/power/f1_selection.md#đề-xuất-d-v2-16)

## Tự kiểm

| Dòng yêu cầu | Đối chiếu và kết quả |
|---|---|
| Brief 1, §3/10, D-V2-10/12/15 | Đúng CH2 và đường qua J6, F1, Q2, J_CART.8. Chốt ngân sách 11,44 Ω biên 0 và 5,13 Ω có dự trù, quy định hai nhiệt độ. Đối chiếu TI tr. 4 §6.3, AOS tr. 2–3 và Microchip tr. 3 §1. |
| Brief 1, I_hold, I_trip, phương án bỏ PTC | Bourns tr. 1–3/6 và Littelfuse tr. 2–3 khớp bảng dòng, thời gian và nhiệt độ. Đã tính CC 30 mA và so jumper/ferrite tại DCR 0,10 Ω. |
| Brief 2, package và nguồn mua | Bourns tr. 7–8/10 khớp 1206 và hậu tố -2. Littelfuse tr. 5/7 khớp radial và mặt in X50. Kiểm Hshop → Linh Kiện Đây Rồi/IC Đây Rồi → Shopee, rồi đối chiếu LCSC. Lưu PDF hãng có chữ ký/hash, ghi truy cập ICT. |
| Brief 3 và 4 | Lấy số tại chân PCM1808 cho DC, 100 µs và 20 mA kéo dài. Đã đối chiếu số bảng với CSV và ghi D-V2-16 cùng yêu cầu CH2, nhiệt và dây. Phạm vi diff đúng các tệp được giao. |
| §2.8, §15–16, tự xem và chạy lại | PDF A/B và PDF hồi quy mỗi bản 1 trang. Đã xem từng bản render và từng PNG, kiểm tên trục, chú giải, biên 4,50/4,60 V và đường FAIL. A/B trùng 10/10 hash và hash ảnh render. Một lượt hồi quy đối chứng so với run lưu trùng 10/10 tệp. |

| Kết quả có thể sai nếu | Đã kiểm |
|---|---|
| Lấy Rmin của hãng làm Rmax hoặc lấy derating dòng để suy R nóng | Đối chiếu các cột Bourns tr. 1, 3 và ghi R1max đúng 3,3 Ω ở 23 °C. Ca 25/60 °C lấy tiêu chí R riêng, chờ đo. |
| Cộng 20 mA vào tải nền, hoặc đọc TP9 thay VCC | Kiểm đầu và cuối hàm bước, C nhỏ nhất và ca xác lập. Tính tay ca nóng 4,75 − 0,020 × (5 + 1 + 0,120) = 4,62760 V và đối chiếu CSV. |
| Dùng 0,6 s làm thời gian trip ở 30 mA | Đối chiếu bảng dòng thử 1 A, bảng I_hold 85 °C và tỷ lệ CC/I_trip 7,5%. Ghi phép đo CC thật và dòng đỉnh riêng. |
| Tính tụ qua R4 là tụ trực tiếp và đánh giá nhầm inrush | Đọc hai đầu từng tụ từ netlist và tái lập tổng 11,2 µF. Kiểm ca 13,44 µF, nạp CC lý tưởng đến 4,50 V mất 2,016 ms khi kênh dẫn ngay. |
| Đồng nhất niêm yết bán lẻ theo cỡ/dòng với MPN chính hãng | Kiểm URL từng nhà bán, dữ liệu giá/tồn hiển thị, hậu tố -2 và phân loại Shopee. Ghi điều kiện xác minh RXEF050 trước lấy datasheet làm cơ sở cho mẫu. |
