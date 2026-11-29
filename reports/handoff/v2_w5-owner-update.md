# Handoff V2 · Trang quyết định cho chủ dự án

## Task ID / Branch / Commit

- Gói `w5-owner-update`, profile default, branch `v2w/w5-owner-update`.
- Đầu vào `d4d21f19239bd8114e146358da748dd889483b8d`, trùng `v2/dual-path` khi bắt đầu. Commit giao tra bằng `git log -1 --format=%H -- docs/design/OWNER_DECISIONS.md`.

## Goal

Cập nhật một trang tiếng Việt để chủ dự án chọn nguồn linh kiện, cách tránh cắm nhầm nguồn khi thử và người tiếp nhận hồ sơ. Giữ trạng thái phát hành theo checklist.

## Inputs and source revisions

- Master §1–3, §13, §15–16. Sổ D15–D36, D-V2-08–22 và BOM hiện hành. D-V2-13/14 gộp vào D-V2-12/15/16, D-V2-19 chốt điểm vào kỹ sư, D-V2-20 đã áp R27/R28, D-V2-22 xác nhận năm tụ D-V2-21 đã vào CAD/BOM. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Sổ quyết định](../../decisions/DECISIONS.md) · [BOM](../../hardware/handoff/07_bom.csv)
- Checklist draft 5 và review độc lập của D trên `467696a3eb59c21bfb4053209f0894ac0d3878cd`. PR01 vẫn còn câu hướng dẫn cũ trong hai trang lắp/thu FT-2R tại baseline. Gate 10 còn thiếu xác nhận của kỹ sư trên SHA tích hợp cuối. [Checklist phát hành](../../hardware/handoff/15_release_checklist.md) · [Review D](../review/v2_prerelease_by_D.md) · [Gá thử FT-2R](../../hardware/breadboard/fixture_two_rail.md)
- Nguồn công khai truy cập 29/11/2026 ICT. Đọc đúng `productCode`, `productModel`, `minBuyNumber`, `split`, `productPriceList` và kho xuất ngay từ dữ liệu catalog của từng trang. Hàng sẵn thường xử lý vài ngày trước khi gửi, đơn thiếu hàng chờ đủ mã. Phí xử lý đơn riêng dưới 15 USD là 3 USD. Cước và thời gian vận chuyển tới Việt Nam phụ thuộc đơn/địa chỉ. [F1](https://www.lcsc.com/product-detail/C210358.html) · [TDK](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c2012x7r1e225k125ab_C2170308.html) · [Nichicon](https://www.lcsc.com/product-detail/C445074.html) · [Phí xử lý](https://www.lcsc.com/help-center/ordering-quotation/handling-fee) · [Cước](https://www.lcsc.com/help-center/shipping-delivering/shipping-cost-calculation) · [Xuất kho](https://www.lcsc.com/help-center/shipping-delivering/order-shipping-and-tracking)

## Commands executed / tool versions

- `git status --short --branch`, `git show`, `rg -n`, `git diff --check`. Đọc PDF hãng đã có bằng `pdftotext -layout` và PyMuPDF 1.28.2.
- Từ root worktree, đặt `PYTHONIOENCODING=utf-8`, chạy `py -3.10 <run_final>/audit_owner.py <run_mới>`. Python 3.10.11, Markdown 3.8.2, Edge 159.0.4402.13 in A4 và PyMuPDF xuất PNG. Script chụp HTML công khai, tính tiền bằng Decimal, đối chiếu BOM/checklist/link và ghi SHA256.
- Bản đầu dài hai trang. Đã rút gọn câu và điều chỉnh dàn trang A4. Một số lần thử ghi PDF nhưng Edge timeout lúc thoát. Entry point cuối đợi file PDF hoàn chỉnh rồi kiểm trang và trích văn bản.

## Artifacts and evidence paths

- [Trang quyết định của chủ dự án](../../docs/design/OWNER_DECISIONS.md).
- [Run kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223239Z_V2_W5_OWNER_final/manifest.json>) · [Run lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223314Z_V2_W5_OWNER_repeat/manifest.json>) · [Bản A4](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223314Z_V2_W5_OWNER_repeat/OWNER_DECISIONS.pdf>).
- [Run bản đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222628Z_V2_W5_OWNER_initial/manifest.json>) · [Run timeout 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222740Z_V2_W5_OWNER_compact/manifest.json>) · [Run timeout 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222922Z_V2_W5_OWNER_accept/manifest.json>).

## Results

- **PASS** cho trang quyết định ở mức kiểm tài liệu. 11/11 mục checklist khớp, 13 đường dẫn repo trong trang mở được và bản in A4 có 1 trang. Hai run cho cùng giá, tồn, trạng thái và SHA256 ảnh A4. Hồ sơ phần cứng giữ `HANDOFF_DRAFT`.
- **PENDING_PROCUREMENT.** LCSC có 9.410 F1 (MOQ 10, 0,0424 USD/cái), 4.945 Nichicon (MOQ 5, 0,1540 USD/cái), TDK tồn 0 (MOQ 1, giá tham khảo 0,0441 USD/cái). Lượng dự trù 10/2/5 cho một bộ, cộng phí đơn nhỏ ra **111.337 đ** ở tỷ giá dự toán 26.000 đ/USD, cộng cước/thuế nếu đủ hàng. Phương án nội địa **12.000 đ** trước cước/công kiểm là mốc giá mẫu theo gói 5/2/10. [RXEF050](https://icdayroi.com/cau-chi-tu-phuc-hoi-rxef050-72v-0-5a) · [Samsung 0805](https://jlc.com.vn/linh-kien/multilayer-ceramic-capacitors-mlcc-smd-smt/cl21b225kafnnne-samsung-electro-mechanics/) · [Tụ nhôm nội địa](https://linhkienchatluong.vn/tu-nhom---tu-hoa-dan/tu-nhom-16v-10uf-4x54mm-chan-dan-smd_sp1612_ct960.aspx)

## Scope of evidence

`DESIGN_ASSUMPTION` cho dự toán và đề xuất dùng nhãn/màu trong lab có người phụ trách. URL, ảnh in và manifest ghi bằng chứng tra cứu, tính toán và kiểm tài liệu. Các mức `MODEL_SIM`, `FIRMWARE_BUILD` và `SYNTHETIC_TEST` dẫn về checklist nguồn. G0–G4 còn `PENDING_HARDWARE`.

## Limitations / assumptions

Cước, ngày nhận tại Việt Nam và lịch về hàng TDK chưa xác nhận. Nguồn công khai yêu cầu thông số đơn và điểm đến để tính giao hàng. Computer Use dừng do không xác định được URL trình duyệt Windows, nên kết quả giá/cước dùng dữ liệu catalog và trang trợ giúp công khai. Giá VN là giá niêm yết, lô, tồn và điều kiện bán/giao thực tế chờ xác nhận. Chi phí nhân công, thuê review và đổi giắc chờ báo giá.

## Impact on V1 and shared interface

Diff chỉ có trang owner và handoff này. D31 dừng dưới 4,0 V, D32 160 kΩ / 51 kΩ, D36 chờ 30 ms, D35 RC + brownout 2,98 V. Supervisor rời ở hồ sơ lịch sử. Hai nhánh thử từng lần. Xem regression và giới hạn V1 ở mục 02 của checklist. [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Checklist V2](../../hardware/handoff/15_release_checklist.md)

## Open decisions / next step

Các ID sau là đề xuất, coordinator gán mã khi ghi sổ.

- **D-V2-23 · Nguồn mua.** Duyệt ngoại lệ LCSC giới hạn ba mã khi xác nhận tồn, tổng giao và lịch. Nếu thử sớm, xác minh hãng/lô RXEF050 và để kỹ sư duyệt tụ nội địa theo Ceff/cỡ chân/cực tính trước khi dùng. F1 trên main theo D-V2-16. CH2 của bộ gá giới hạn 30 mA.
- **D-V2-24 · J1/J6.** Duyệt nhãn/màu chỉ cho bench có người phụ trách, kiểm đúng cổng và cực trước khi cấp nguồn. Nếu dùng chung/ngoài lab, kỹ sư chọn cách ngăn cắm chéo về cơ khí và kiểm vừa gá trước khi chốt.
- **D-V2-25 · Tiếp nhận.** Owner chọn kỹ sư. Coordinator đồng bộ hướng dẫn FT-2R, so diff sau `467696a` và ghi người nhận, ngày, SHA cuối, phạm vi và đầu việc còn mở. Sau khi kỹ sư xác nhận thì xét `HANDOFF_READY` ở phạm vi hồ sơ. Analog có thể nhận `CONDITIONAL`.

## Tự kiểm

| Có thể sai ở đâu | Đối chiếu đã thực hiện |
|---|---|
| Lấy giá mã gần giống, trộn giá cuộn với bậc lẻ hoặc nhầm kho hết với có hàng | Khớp mã và số lượng với BOM, dữ liệu sản phẩm ba trang và bậc giá theo lượng dự trù. Tính lại 1,2822 USD tiền hàng và 4,2822 USD với phí xử lý. Ngày và cước tách khỏi giá catalog. |
| Dùng RXEF050 như linh kiện main hoặc coi PTC là giới hạn 30 mA | Bourns MF-NSMF Rev. AF tr. 1–3 cho đặc tính dòng/điện trở. Littelfuse RXEF 10/22/18 tr. 2–3 cho RXEF050 THT. D-V2-16 và FT-2R đặt giới hạn dòng ở CH2. [F1](../../docs/design/power/f1_selection.md) |
| Dùng tụ gốm cùng giá trị ghi trên vỏ rồi bỏ qua sụt điện dung, hoặc lắp tụ nhôm sai cực/cỡ | TDK tr. 1–2 và đồ thị DC Bias tr. 2, Nichicon UWT tr. 1–2 mục 16 V, PCM1808 SLES177B tr. 19 Hình 26 và tr. 21 §10.1.1/4. Giữ Ceff ≥1,1 µF cho C2/C7 và yêu cầu kỹ sư duyệt tụ thay thế. [Cơ sở chọn tụ](../../docs/design/afe/cap_selection.md) |
| Hiểu nhầm giắc có gờ định hướng là không cắm chéo được | JST XH tr. 4–5, XHP-2 và header B2B-XH. BOM J1/J6 cùng MPN; ICD ghi J1 là AA, J6 là 5 V lab. Giữ kiểm trước bật nguồn theo D-V2-18/CR15. [Giắc](../../hardware/handoff/11_connector_mechanical.md) |
| Hiểu khuyến nghị hoãn mic là đã được owner duyệt, hoặc đánh đồng hồ sơ với phép đo | PCN-000772 tr. 1–2 xác nhận ICS-40730 và flex thuộc EOL. Checklist 01–11 khớp đủ, 09 chờ phần cứng, 10 bị chặn. Đối chiếu master §2.8 và §16. |
| Bảng vỡ trang hoặc sai dấu tiếng Việt | Xem toàn trang A4 và so lại chữ, bảng, liên kết sau khi lặp entry point vào run mới. |
