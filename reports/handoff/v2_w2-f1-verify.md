# Bàn giao kiểm độc lập F1 theo D-V2-16

## Task ID / Branch / Commit

`w2-f1-verify` · Codex-A · `v2w/w2-f1-verify` · baseline `e61abc693011a7612ef2fe3aa4ea9e42cb19c47b`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-f1-verify.md`. Manifest ghi SHA256 entry point.

## Goal

Đối chiếu đúng Bourns MF-NSMF020X-2 với tiêu chí D-V2-16, đánh giá biên dòng giữ và nguy cơ trip giả, tính độc lập đáy 5V_ANA và so với default. [Master §1–3, §10, §15–16](../../docs/design/MASTER_PROMPT_V2.md) · [D-V2-16](../../decisions/DECISIONS.md)

## Inputs and source revisions

- Bourns MF-NSMF Rev. AF 09/26 (tr. 1–3, 6–7, 12), bản lưu tại repo chính, chữ ký `%PDF-` và SHA256 `1e98bb9b863b43db0264681e6fd7683c0ecd033b63683fd8e3d7cab3e9c69bcb`. Đối chiếu nguồn và bản lưu ngày 2026-11-29 ICT. [Datasheet Bourns](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf)
- AOS AO3401A Rev. 3.1 tr. 2–3, TI PCM1808 SLES177B tr. 4 §6.3, netlist main và A1, D-V2-16 và FT-2R r2. Manifest ghi hash của từng đầu vào. [AOS](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) · [TI](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md)
- `dc.csv` và `pulse.csv` từ run chọn F1 của default, `inrush.csv` từ run lịch sử. Dùng làm kỳ vọng để so sau khi tính. [Default F1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192309Z_V2_W2_F1_SELECT_a/manifest.json>) · [Ca 5V lịch sử](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/manifest.json>)
- Meta và quy tắc bằng chứng từ repo chính, hợp đồng đầu ra, handoff V1. [Quy cách đầu ra](../../docs/02_output_contract.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)

## Commands executed / tool versions

Python 3.10.11, Windows PowerShell và Poppler 24.04.0. Chạy tại gốc worktree.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 simulation/python/xcheck_5v/f1_verify.py --case a
py -3.10 simulation/python/xcheck_5v/f1_verify.py --case b
```

Dùng `pdftotext -layout` kiểm hàng và chú thích, `pdftoppm -f <trang> -l <trang> -r 125 -singlefile -png` để đọc ảnh từng trang đã dẫn. Dùng Python qua stdin để kiểm hash manifest và đối chiếu CSV. Lọc ca default tại 4,75 V, R vòng 1 Ω, hai tải 14,2/20 mA, xung 100 µs tại C 11,2 µF. Lọc inrush lịch sử tại 5 V, R_F1 5 Ω, R vòng 0,5 Ω, C 11,2 µF, kênh dẫn ngay, giới hạn 100 mA hoặc nguồn áp lý tưởng. [Entry point](../../simulation/python/xcheck_5v/f1_verify.py)

## Artifacts and evidence paths

- [Báo cáo đối chiếu](../../docs/design/xcheck/f1_verify.md).
- Run A `20261128T225124Z_V2_W2_F1_VERIFY_a` với [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225124Z_V2_W2_F1_VERIFY_a/manifest.json>) và [results.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225124Z_V2_W2_F1_VERIFY_a/results.json>).
- Run B `20261128T225125Z_V2_W2_F1_VERIFY_b` với [manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225125Z_V2_W2_F1_VERIFY_b/manifest.json>) và [results.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225125Z_V2_W2_F1_VERIFY_b/results.json>).

## Results

| Hạng mục | Kết quả |
|---|---|
| F1 | **CONDITIONAL**. Rmin 0,60 Ω và R1max 3,3 Ω ở 23 °C, mốc sau reflow 1 giờ. Giá trị 3,3 Ω thấp hơn 3,5 Ω. Đo tại đúng 25 °C và 60 °C còn `PENDING_HARDWARE`. Giới hạn R sau trip và I_trip tại 60 °C `BLOCKED` do thiếu thông số hãng. |
| Dòng giữ | **PASS theo bảng hãng**. 140 mA ở 60 °C, gấp 7× tải 20 mA, gấp 4,67× mức 30 mA có biên. I_trip 400 mA tại 23 °C, Vmax/Imax 30 V/60 A, thời gian trip tối đa 0,6 s tại 1 A, Vmax, 23 °C. |
| Inrush | **CONDITIONAL · MODEL_SIM**. CC 100 mA dưới I_hold ở 60 °C. Đỉnh 0,899 A ở ca nguồn áp lý tưởng duy trì trên 400 mA khoảng 50,45 µs, nên một lần nạp có nguy cơ trip thấp theo đường điển hình 23 °C. Ca R thấp có đỉnh lớn hơn. FT-2R dùng CC 30 mA, xung thật chờ đo. |
| Điện áp | **PASS · MODEL_SIM** trong góc kiểm. 4,66280 V tại 20 mA với R1max 3,3 Ω. Góc 5 Ω nóng cho 4,63585 V ở 100 µs và 4,62760 V xác lập. Sau dự trù còn 4,60260 V, vượt mục tiêu 2,6 mV. |
| Đối chiếu và tái lập | **PASS**. Hai lượt exit 0, `results.json` cùng SHA256 `ead59cdc1e88d7fd128a27feca13bbe18ac4c8e2a575e650b890669383f0fa5b`. So 9 điểm điện áp sai lệch tối đa 8,89×10⁻¹⁶ V. Tám giá trị inrush lịch sử có sai lệch 0 theo độ chính xác số lưu. |

## Scope of evidence

Thông số theo bảng hãng và `MODEL_SIM` cho điện áp, xung tải, inrush. Điện trở góc nóng 5 Ω, Q2 nóng 0,12 Ω, sàn thiết kế 4,60 V và dự trù 25 mV là `DESIGN_ASSUMPTION`. Đúng lô và kế hoạch mua còn `PENDING_PROCUREMENT`. Mọi kết quả nghiệm thu trên mẫu còn `PENDING_HARDWARE`.

## Limitations / assumptions

Mô hình dùng R/C cố định, Q2 dẫn ngay, tải IC ngắt khi nạp, CC đáp ứng tức thời. Đường trip hãng ở 23 °C là điển hình, thiếu thời gian trip tối thiểu ở góc nóng và giới hạn I²t xung lặp. Giới hạn 5 Ω phải xác nhận ở nhiệt độ cục bộ sau ổn nhiệt.

## Impact on V1 and shared interface

Phạm vi kiểm là 5V_ANA sau J6/F1/Q2 tới PCM1808, T01–T07 V1 ngoài phạm vi. Diff gồm báo cáo kiểm, Python đối chứng và handoff. [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [ICD V2](../../hardware/handoff/08_pin_map_icd.md)

## Open decisions / next step

**Đề xuất D-V2-23**, ID chờ coordinator. Giữ D-V2-16 `CONDITIONAL` và FT-2R 5,00 V / 30 mA. Ghi rõ 3,3 Ω là sau reflow 1 giờ ở 23 °C theo Rev. AF. Nghiệm thu R bốn dây ≤3,5 Ω ở 25 °C và ≤5 Ω ở 60 °C, đo lại sau trip/hồi phục nếu ca sử dụng dự kiến có trip. Trước A-B01 ghi CH2 trước dây ≥4,75 V dưới tải, R vòng ≤1 Ω, VCC tại PCM1808, dòng bật nguồn và CV/CC. Kiểm cả bật lại nhanh và điều kiện 60 °C cục bộ. Kỹ sư/owner cung cấp trace và mã lô để đóng các điểm chờ.

## Tự kiểm

| Lỗi có thể xảy ra hoặc tiêu chí | Cách kiểm và kết quả |
|---|---|
| Nhầm biến thể `MF-NSMF020` và `MF-NSMF020X-2` hoặc lệch cột Vmax/Imax | Đọc ngang hàng X ở tr. 1, đối chiếu tr. 7 mã X/`-2` và dòng `MAIN_F1` của BOM. X nhận 30 V/60 A. Hàng liền trên có 24 V/10 A. |
| Gán 3,3 Ω cho 25/60 °C hoặc cho sau trip | Kiểm tiêu đề 23 °C và chú thích `***` tr. 1. R1max thấp hơn ngưỡng 25 °C về trị số, đo mẫu mới đóng được hai điểm nhiệt. |
| Áp tỷ lệ derating sang I_trip hoặc nhầm 400 mA với điểm thử 0,6 s | Kiểm tr. 1–3. Derating là I_hold, tại 60 °C là 140 mA. 0,6 s thuộc điểm thử 1 A. Đường A tr. 6 cho cỡ 0,1 s ở 0,9 A tại 23 °C. |
| Nhầm vị trí đo, C hoặc quên dự trù | So J6/F1/Q2 và VCC/AGND, kiểm netlist C4/C5/C9/C10 mắc /5V_ANA–/GND tổng 11,2 µF. Kiểm tay `(4,75 − 4,60 − 0,025)/0,020 − 1 − 0,12 = 5,13 Ω`, dư 2,6 mV tại 5 Ω. Mốc linh kiện 4,50–5,50 V lấy ở TI tr. 4 §6.3. |
| Nhầm đỉnh nguồn lý tưởng với cả khoảng nạp hoặc gán 100 mA cho FT-2R | So tám giá trị CSV lịch sử, kiểm điện tích tích phân bằng `CV = 56 µC` ở năm ca nạp, kiểm FT-2R đặt 30 mA. Kiểm thời gian trên I_trip từ hàm mũ và ghi phạm vi so đường điển hình. |
| Khó đọc bảng, đồ thị hoặc chạy lại khác số | Render và xem từng trang được dùng của Bourns (1–3, 6–7, 12), AOS (2–3) và TI (4). Bảng, đường A, trục và chú thích đọc được. Gói xuất báo cáo Markdown và dữ liệu số. Chạy lại entry point ở run B, so hash đầu vào/đầu ra trong hai manifest và nội dung `results.json`. |
