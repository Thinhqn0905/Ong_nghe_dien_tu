# Bàn giao M-W3 sớm · m3-shops

**Task ID** M-W3 m3-shops · codex-A · **Branch** `m3w/m3-shops` · **Commit đầu vào** `993c9e749ba29e76e8330d82dc083b323d530735`. Commit bàn giao là commit chứa file này. Tra ngày 29/11/2026.

## Mục tiêu và đầu vào

Lập danh sách dịch vụ trong nước để owner hỏi giá coupon FT-801 V3, gioăng và hàn một ICS-40730 LGA trên carrier/A1 do kỹ sư kiểm. Đầu vào gồm master §0–3, §9, §13, M-W0, D15–D36, D-V2-01…26 và D-V3M-01…09, RFQ, đặc tả in, sourcing, BOM, ICD, ME-02…06 và DS-000139 Rev. 1.1 tr. 5, 11–13. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Quyết định](../../decisions/DECISIONS.md) · [Điểm mở](../../mechanical/adapter/OPEN_ISSUES.md)

## Lệnh và artifacts

Kiểm nguồn bằng trang công khai và lặp GET chỉ đọc. Chạy từ gốc worktree với `PYTHONIOENCODING=utf-8` và `python "<run>/verify.py" --public-get`. Manifest từng run có lệnh đầy đủ, phiên bản, SHA nguồn, tham số và kết quả. Bản PDF hãng dùng file đã lưu trong `references/datasheets/`, nhận diện `%PDF-` và SHA-256 theo S04.

- [RFQ](../../mechanical/adapter/print_shop_rfq.md) thêm mục người nhận, sáu xưởng chia đều TP.HCM và Hà Nội.
- [Sourcing](../../mechanical/adapter/sourcing_mech.md) cập nhật P02/P05/P08 qua mục dịch vụ, giữ dự toán gốc làm mốc PROVISIONAL.
- [Dịch vụ địa phương](../../mechanical/adapter/local_services.md) ghi năm lead silicone/O-ring, đối chiếu punch, bốn lead SMT và yêu cầu chuyển kỹ sư khi thiếu dịch vụ.

Run chính `runs/20261129T023308Z_M-W3_m3-shops_review` và run lặp `runs/20261129T023309Z_M-W3_m3-shops_repeat` dưới `E:/PROJECTS/ong_nghe_dien_tu/`. Mỗi run có ảnh render từng trang và log kiểm.

## Kết quả và phạm vi bằng chứng

Sáu nguồn công khai nhận FDM PLA/PETG. Good Gearz công bố dải layer bao trùm 0,12–0,16 mm. Năng lực của đúng nozzle/cấu hình và lịch cho coupon cụ thể vẫn **MANUAL_CHECK** ở cả sáu nơi. Ưu tiên Good Gearz và CT3D để so hai báo giá sau G0. Nhựa Studio chuyển URL sang Shopee trong lần mở lại, nên giữ giá cũ làm mốc M-W1 và dùng sáu nguồn trong RFQ khi hỏi.

Silicone đặc cắt vòng phẳng gần chiều dày seed là phương án khảo sát ưu tiên. Tấm 1,0/1,5 mm cần cữ coupon riêng. Chưa xác minh vòng đúng ID/OD sau ép. Bốn lead SMT công bố dịch vụ mẫu. Khả năng nhận một ICS-40730 bottom-port cùng giá và lịch cần kiểm thủ công. Ưu tiên kỹ sư đối chiếu land/stencil theo DS-000139 và kiểm port thật sau hàn.

**Giới hạn** · Công bố nhà cung cấp, DATASHEET, DERIVED và TOOL_CHECK. Chưa có phản hồi RFQ, vật tư thật, coupon, đo rò hoặc hàn. G0, PENDING_COUPON, PENDING_PROCUREMENT và PENDING_HARDWARE còn mở. Ca ME-03 **FAIL** giữ nguyên. Không liên hệ xưởng, gửi file hay đặt hàng.

## Ảnh hưởng V2 và đối chiếu quyết định

Seed gioăng, bench A1 và hồi quy V2 là mốc đối chiếu. D-V2-02/14 áp dụng wiring legacy một DIN, D-V3M-01 chỉ mở B trên main revision mới. RFQ kỹ thuật còn dùng B1 làm mốc M-W1, trong khi D-V3M-04 ưu tiên B2. Dùng B2 revision hiện hành khi owner gửi hỏi giá sau khi đối chiếu export. BOM dùng đúng 01 INMP441 + 01 ICS-40730 và một main cố định.

## Câu hỏi cho owner

Chỉ cần quyết khi có báo giá hoặc chi phí phát sinh.

| Khi cần quyết | Lựa chọn và đánh đổi | Khuyến nghị |
|---|---|---|
| Giá in coupon có phí tối thiểu hoặc phí hai cấu hình | Một xưởng giảm phí thiết lập/giao. Hai xưởng cho dữ liệu so sánh độc lập với chi phí cao hơn. | Sau G0 duyệt một đợt coupon với đủ hai bore và ảnh slicer, rồi quyết chi phí A/B2. |
| Giá gioăng cắt lẻ hoặc mua punch | Xưởng có thể giữ đồng tâm tốt hơn nếu đủ năng lực, có thể tính phí thiết lập. Punch có sẵn rẻ hơn cho ít vòng, cần đo từng vòng. | Dùng tấm cắt lẻ gần 1,25 mm và punch có sẵn cho coupon. Duyệt chi phí gia công nếu punch hoặc vật liệu không đáp ứng. |
| Phí stencil/rework, MOQ hoặc carrier riêng | Hàn chung A1 giảm công thiết lập nếu kỹ sư xác nhận phù hợp. Hàn một carrier với kỹ sư giảm số lượng nhưng cần thiết bị và kiểm nhiệt. | Duyệt một phương án sau khi kỹ sư kiểm phôi, stencil và port. Chờ xác nhận lô ICS-40730 EOL trước khi chi. |

**Đề xuất D-V3M-xx** · Coordinator cấp số nếu cần ghi quyết định. Chọn dịch vụ cho coupon theo báo giá cùng revision và ảnh slicer, giữ silicone phẳng làm đối chứng và chỉ nhận ca hàn khi kỹ sư chốt tiêu chí port/reflow. Áp dụng sau G0 và khi owner duyệt chi phí.

## Tự kiểm

| Hạng mục | Đối chiếu và điều kiện có thể làm kết quả sai |
|---|---|
| 1 · FDM | So từng dòng theo §9, đặc tả in và RFQ. Giá chuẩn/giá từ, thời gian báo/tiến độ, layer/nozzle là các điều kiện độc lập. Kiểm trang từng xưởng và ghi MANUAL_CHECK cho tổ hợp chưa xác nhận. |
| 2 · Gioăng | Kiểm quy ước OD × tiết diện trên Shopee và kích thước **sau ép** trong ICD. Tính lại ID, tiết diện, khe coupon để phát hiện đảo ID/OD hoặc dùng cữ 1,00 mm cho mọi tấm. |
| 3 · Hàn | DS-000139 tr. 11 Hình 8/9 phân biệt land, aperture và lỗ PCB. Tr. 13 Hình 10/11 kiểm port, góc chuẩn, pin 1 và marking để tránh lật gương. Tr. 12 và tr. 5 Hình 1/Bảng 3 kiểm xử lý nhiệt và làm sạch. So lead SMT theo MOQ, tránh suy ra khả năng hàn LGA từ PCBA chung. |
| 4 · Phạm vi | So kỹ thuật RFQ với baseline, kiểm các link nội bộ và đếm BOM mic riêng theo cấu hình dùng lại. §13 và D-V3M-09 giữ gate thực nghiệm mở. |

Đã xem render từng trang của bốn tệp Markdown và tr. 5, 11–13 của datasheet. Hai run dùng cùng entry point, đối chiếu `checks.json` cho 15 phép kiểm. Log `public_get.json` lưu HTTP, redirect và hash byte mẫu, nên có thể khác theo thời điểm. Run phát hiện lỗi bộ đọc header CSV có dấu BOM được giữ ở `runs/20261129T022805Z_M-W3_m3-shops_sources`. Hai run sau đọc CSV với `utf-8-sig`.
