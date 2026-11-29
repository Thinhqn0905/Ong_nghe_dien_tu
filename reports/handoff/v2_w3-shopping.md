# Bàn giao V2-W3A — mua G0 và kiểm nhận hàng

**Task ID / Branch / Commit** · V2-W3A / `v2w/w3-shopping` / commit chứa handoff này, base `9485d61e8a8a528aa4371c250c365e25f9484d5c`. SHA bản bàn giao ghi trong manifest kiểm tài liệu tại repo chính.

## Goal

Chuẩn bị giỏ mua G0, lựa chọn host, dự toán và phiếu kiểm để owner có thể lên lịch D-B01/D-B02 và P-B01/P-B02 độc lập với mua analog. [Master §1–3, §11.1, §14–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs

- [Quyết định D15–D36](../../decisions/DECISIONS.md), [handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md), [BOM ứng viên](../../hardware/handoff/bom_candidates.csv), [BOM nguồn VN](../../hardware/handoff/bom_sourcing_vn.csv), [sourcing V2](../../docs/design/sourcing/sourcing_v2.csv), [W1 sourcing](v2_w1-sourcing.md).
- [Wiring](../../hardware/breadboard/wiring.md), [phiếu đo bench](../../hardware/breadboard/phieu_do.md), [checklist cơ khí G0](../../mechanical/measurement_checklist.md), [quy cách đầu ra](../../docs/02_output_contract.md) và PDF đã lưu trong `references/datasheets/` ở repo chính.
- File meta và hướng dẫn toàn vẹn bằng chứng đọc ở repo chính. Mốc giờ dùng UTC cho run và ngày 29/11/2026 theo giờ VN cho sourcing.

## Commands executed / tool versions

- `$env:PYTHONIOENCODING='utf-8'`, `py -3.10 <run nguồn>/recheck.py <run mới>`. Python 3.10.11 và Requests 2.31.0. Cùng entry point GET hai lần. Đọc HTML/JSON nhúng và dùng trang bán công khai qua web khi GET bị chặn.
- `py -3.10 <run kiểm tài liệu>/verify.py <run mới>`. Python CSV/Decimal, Markdown và PyMuPDF, Edge headless để render. Xem PDF từng trang và kiểm số/URL. `git diff --cached --check` bằng Git 2.53.0.windows.2.

## Artifacts and evidence paths

| Đầu ra | Tệp |
|---|---|
| Giỏ, host theo điều kiện, dụng cụ và dự toán | [g0_shopping_list.md](../../docs/design/sourcing/g0_shopping_list.md) · [g0_shopping_list.csv](../../docs/design/sourcing/g0_shopping_list.csv) |
| Phiếu nhận hàng từng mẫu/lô | [incoming_inspection.md](../../docs/design/sourcing/incoming_inspection.md) |
| Hai lần kiểm URL, ở `E:/PROJECTS/ong_nghe_dien_tu/runs/` | `20261128T174015Z_V2-W3A_g0_sources/` và `20261128T174537Z_V2-W3A_g0_recheck/`. Mỗi run có `http.json`, raw body và `manifest.json` |
| Kiểm tài liệu và render, cùng thư mục runs | `20261128T175027Z_V2-W3A_g0_final_review/` và `20261128T175028Z_V2-W3A_g0_final_review_repeat/`. Có `verify.json`, PDF/ảnh trang và manifest. |

## Results

- **HANDOFF_READY** cho tài liệu chuẩn bị. Ưu tiên HS1271V **3 cái, 135.000 đ** (1 chạy, 2 dự phòng) và wiring 3,3 V. AP2112 và fixture SOT-25 có thể chuẩn bị cùng đợt. FT-801 **235.000 đ** nếu thiếu.
- **CONDITIONAL** cho dự toán. Đủ giỏ với FT-801, AA/OFF/USB và host WROOM carrier ước **982.232–1.322.232 đ**. Mượn DevKit được phép ước **667.732–917.732 đ**. Giả định mượn dụng cụ, tỷ giá kế hoạch 26.000 đ/USD và các khoản dự trù theo bảng. Analog tách riêng ở trạng thái **PENDING_PROCUREMENT**.
- **PENDING_PROCUREMENT / PENDING_HARDWARE** cho nguồn hàng, nhận mẫu và bốn bài bench. Hai lần GET đều 32 URL, cùng 23 HTTP 200, gồm trang hạn chế và payload thiếu sản phẩm. HS1271V và FT-801 có SKU và giá đọc được trực tiếp. Các dòng bị chặn dùng trang hãng bán qua web hoặc giữ giá tham khảo theo CSV nguồn với điều kiện xác minh.

## Scope of evidence

Tài liệu hãng và trang bán là dữ liệu công bố. HTTP/CSV/tổng và render là kiểm tra công cụ. Quỹ bổ sung và quy đổi là `DESIGN_ASSUMPTION`. Bốn bài vẫn `PENDING_HARDWARE` tại thời điểm bàn giao.

## Limitations / assumptions

- DevKit chờ giảng viên. Các kênh DevKit nằm ngoài hai seed CSV, chỉ là khảo sát nhánh lab. Giá giao và tồn thực chờ xác minh. Trường hợp dùng DevKit cho P-B02 đòi điểm cấp/đo đã cô lập và biết mạch EN, hoặc dùng carrier WROOM.
- AP2112 DigiKey có giá cut tape từ bản web. Shopee trả 200 nhưng thiếu nội dung SKU/giá dùng được. Kiểm hãng Diodes, G3P và giá giao. CXT có hậu tố 10c cạnh bảng giá theo đơn vị, HACOM có mô tả AAA mâu thuẫn với tiêu đề E91 AA. Cần xác nhận quy cách và ảnh lô trước đặt.
- PVC/gioăng, dây và carrier chưa có listing đủ điều kiện trong seed. Phí, MOQ, dụng cụ mượn và báo giá còn mở. Cập nhật dự toán trước khi đặt.

## Impact on V1 and shared interface

Tài liệu áp dụng D28, D31, D32, D35 và D36 cho đường 3,3 V và I²S; VBAT 160 kΩ/51 kΩ + 100 nF, chờ 30 ms, dừng dưới 4,0 V, RC EN 10 kΩ/1 µF và BOR nội 2,98 V. P-B02 đo riêng rủi ro ramp chậm và giữ AP2112 ở `CONDITIONAL` theo D25. Cơ khí G0 chuyển số thực cho worker phụ trách fit.

## Open decisions / next step

**Đề xuất D-V2-08 (coordinator cấp số chính thức).** Tách giỏ G0 digital khỏi analog. Owner đối chiếu tồn/giá giao, kiểm vật tư mượn, xác nhận DevKit lab với giảng viên, sau đó chọn một host để chạy D-B01/D-B02 và chuẩn bị P-B01 độc lập. Khi có mẫu, điền phiếu kiểm, chụp/đo G0, chạy P-B02 với cấu hình EN/BOR và nguồn đã ghi. Duyệt nguồn ngoài CSV nếu cần mua DevKit và giữ ICS-40730 chờ quyết định mua analog.

## Tự kiểm

| Spec / nguồn | Đối chiếu |
|---|---|
| §1, §3, §11.1 D-B01/D-B02 | HS1271V 6 chân, 3V3, GPIO4/5/6, L/R low, C 100 nF và R 100 kΩ có điều kiện. INMP441 Rev. 1.1 tr. 8 Bảng 6, tr. 11 Hình 7 và tr. 15 Hình 13. Tính lại 16.000 × 64 = 1.024.000 Hz và 16.000 × 30 = 480.000 mẫu. |
| §11.1 P-B01/P-B02, D25 và D31–36 | BOM CIN/COUT, C hiệu dụng, tải 10/33/100/150 mA, VIN/3V3/EN và pin map AP2112 Rev. 2-2 tr. 1–2, 8, 12–13. Điểm EN MCU tách EN LDO. So Q1 top view tr. 1, JST XH tr. 1–2, 4 và mã E91. |
| §1 host | Module N8R8 8 MB + 8 MB, kiểm anten PCB và pin strapping theo WROOM-1 Bảng 1-1, 3-1, §4. Kiểm tình trạng từng kênh DevKit và giới hạn giao; fixture có RC, BOOT, nạp, header. |
| §11.1 G0, §14, §16 | Phiếu ảnh, LOT, continuity, pull-down và cơ khí theo M0-01–03, M0-06–08. Kiểm INMP441 tr. 17 Hình 14–15, FT-801 tr. 1, đối chiếu kích thước theo nguồn và số cần đo lại. |
| Tái lập và trình bày | Chạy lại GET trong run mới và đối chiếu mã HTTP/tiêu đề. CSV 31 dòng, 26 dòng có giá và 34 liên kết local. Hai lần verify cho cùng số lượng, tổng và nội dung render. Đã xem mỗi trang của ba tài liệu. |

Các cách kết quả có thể sai đã kiểm

1. Nhầm quy cách gói do slug ghi 50. Đối chiếu R4 và R10 trên nội dung trang ghi 100, R12 theo bội 100, chỉ cộng một gói R10/R14/R25, thêm hạn mức giỏ của R11 vào dự trù.
2. Đọc HTTP 200 thành có hàng hoặc mua nhầm N8R2. Đối chiếu SKU và nội dung, phân biệt dữ liệu SSR/JSON với trang chặn, xem biến thể kèm ordering code hãng và cờ giao vùng.
3. Đảo chân breakout vì dùng hình chân IC làm thứ tự header. So Bảng 6 và wiring, yêu cầu ảnh đúng hướng mẫu và đo continuity riêng từng board, ghi điểm không truy được.
4. Nhầm lỗ âm IC và lỗ PCB. So Hình 14–15, dùng thước cặp cho vành/dày, macro có chuẩn cho port và chốt cho ID ống. Giữ số CAD ở mức tham chiếu tới khi có mẫu.
5. Cộng hai host, bỏ chi phí làm fixture hoặc nhầm 51 kΩ với 5,1 kΩ. Cộng các kịch bản riêng theo CSV, dùng 254.500 đ cộng carrier cho WROOM, đọc R12/CC theo D32 và BOM.
