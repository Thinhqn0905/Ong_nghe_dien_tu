# Lắp adapter V2 FT-801 · PROVISIONAL

Mỗi cụm gồm một [thân chung](adapter_v2.FCStd), một vòng silicone, một PCB và kẹp tương ứng, hai bộ vít xuyên M3/vòng đệm/ê-cu, ống PVC, dây rút và bó dây J_CART. Dùng hình tách lớp [INMP441](adapter_v2_inmp441_exploded.png) hoặc [ICS-40730](adapter_v2_ics40730_exploded.png). Xem đường âm và tuyến dây trong mặt cắt [INMP441](adapter_v2_inmp441_section.png) hoặc [ICS-40730](adapter_v2_ics40730_section.png).

1. Theo [G0](measurement_checklist.md), xác minh kích thước và dựng coupon trước. Giữ nguyên màng, vành, shaft xoay và mối nối PVC phía đầu nghe. Đỡ thân trên giá riêng để lực dây và thân ít ảnh hưởng tiếp xúc FT-801 với phantom.
2. Chọn PVC từ đoạn thẳng trước nhánh Y. Mục tiêu là 15, 30 hoặc 60 mm **tự do giữa hai vai sau lắp**. Chiều dài cắt bằng chiều dài tự do cộng hai độ ngập thực. Cắt vuông, loại ba via khi còn rời PCB, đánh dấu cả hai độ ngập và thử độ giữ trên coupon. Ca 15 mm bị gập hoặc căng thì ghi BLOCKED và lý do.
3. Ngắt mọi nguồn và rút cartridge cũ. Soi lòng barb và hốc. Đặt gioăng nằm phẳng và đồng tâm. Đặt mặt dưới PCB về gioăng, linh kiện mic hướng +Z, để hai mép trống tỳ cả hai gối. Với HS1271V, dùng dấu ảnh để chống xoay trong túi tròn. Với ICS-40730, kiểm PCB carrier có lỗ thông và pin 1 đúng hướng trước khi lắp.
4. Chụp hình qua lòng barb và đối chiếu miệng lỗ PCB với tâm gioăng. Đặt kẹp đúng nhánh, để lỗ vít lệch hướng +X/+Y. Siết đều tới khi kẹp tựa, PCB không cong và mặt kín ép đều. Mở lại kiểm vết ép 360° và xác minh vòng không nở tràn lỗ. Đỡ PCB khi nhấc kẹp vì kẹp tháo rời có thể nhả PCB.
5. Đặt bó dây qua khe mở **7 mm** phía +Y, hạ từ phía trên khi gá kẹp hoặc luồn đầu dây rời nếu cần. Giữ phích XHP-8 ngoài gá, ghép vào header B8B-XH-A(LF)(SN) trên main. Nếu cần luồn, bấm cos và lắp housing sau khi đưa dây qua, theo số hốc JST. Nhánh digital dùng sáu cos, bỏ hốc 7–8. Nhánh analog dùng tám cos theo [ICD pin map](../hardware/handoff/08_pin_map_icd.md).
6. Chừa dây chùng ở hai phía tai. Đặt bó lên tai +Y và luồn dây rút qua hai lỗ để tải kéo đi vào gá. Giữ mặt cắt bó dây, các đoạn uốn và vùng cổ phích trong giới hạn đo ở G0. Đỡ riêng main và dây ngoài gá. Rút phích bằng cách nắm thân theo trục ghép khi đã ngắt mọi nguồn. Kiểm khoảng thao tác tay và gờ giữ trên fixture. Nếu không giữ được dây tại tai hoặc bị cấn khi thay cartridge, ghi **BLOCKED** và cập nhật theo số đo. [ICD cơ khí](../hardware/handoff/11_connector_mechanical.md)
7. Kiểm rò thân/ống bằng nắp giả kín có đối chứng tee bịt và tee có lỗ chuẩn theo bước 6 V1 bên dưới. Bỏ PCB khỏi phép thử áp. Với PCB đã lắp dùng kiểm rò bằng âm, lặp tháo lắp và giữ cả kết quả bất thường. Chỉ cấp nguồn sau khi khớp đúng pin map và kiểm short/continuity trên harness.

Bao danh nghĩa JST và vị trí tham chiếu đều **PROVISIONAL** trong CAD. Kích thước theo thứ tự rộng hàng chân × ngang mặt ghép × dọc trục ghép là 22,3 × 5,7 × 7,75 mm cho bao XHP-8 (gồm phần nhô 0,25 mm), và 22,4 × 5,75 × 7 mm cho thân header. Cặp ghép cao danh nghĩa 9,8 mm trên main. Hình mặt cắt đặt mặt main dựng đứng để thử tuyến dây +Y. Vị trí thật, gờ, tay nắm, vòng chùng và bán kính uốn chờ đo. [Datasheet JST XH, tr. 1–2, 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)

## Reference chuyển kỹ sư carrier ICS-40730

- TDK DS-000139 Rev 1.1, tr. 6 Hình 2/Bảng 4 (nhìn từ trên, terminal xuống): 1 VDD, 2 OUTPUT+, 3 OUTPUT−, 4 GND. Xác nhận dấu pin 1 tr. 13 Hình 11 và chiều phản chiếu trước khi chuyển giữa hình mặt trên và mặt đáy.
- Tr. 11 Hình 8: reference pad tỉ lệ 1:1, ba pad tròn Ø0,9 mm trên cột cách tâm vòng 2,34 mm, bước tâm 1,20 mm. Vòng GND Ø2,9 ngoài/Ø2,3 trong. Lỗ PCB đồng tâm port Ø1,5 mm, hãng khuyến nghị lỗ xuyên Ø2 mm. Tr. 11 Hình 9 hướng dẫn stencil, giữ solder paste khỏi lỗ. Dùng quy trình lắp tr. 12 và profile tr. 5. Dùng ảnh soi để xác nhận lỗ sạch. Giữ chất lỏng/khí thổi mạnh và thao tác siêu âm khỏi mic.
- Giữ mặt dưới carrier phẳng ở vòng gioăng. Vùng tỳ mép PCB và hướng dây theo phiếu G0. VDD có 100 nF sát chân theo tr. 9 Hình 7. Điểm nối dây tại carrier và vùng AFE chờ kỹ sư và mẫu thật. Hình bao carrier là 14 × 16 × 1,6 mm PROVISIONAL.

---

﻿# Lắp adapter FT‑801 ↔ INMP441 V1

Dùng [hình tách lớp](exploded_view.png), [mặt cắt](cross_section.png) và [checklist đo](measurement_checklist.md). Bộ gá gồm thân có barb liền khối, vòng gioăng phẳng, hai kẹp mép, PCB HS1271V, hai bộ vít xuyên M3 + vòng đệm + ê-cu, dây rút, và kẹp ống trơn nếu coupon cho thấy cần. Vít, ê-cu, kẹp ống và dây rút là phần cứng rời. Hình màu tím là không gian dành cho connector và dây.

1. Giữ nguyên cụm No.801C, vành, màng và cơ chế xoay. Adapter nhận đầu cắt vuông của nhánh thẳng PVC Y‑05 ở phía sau đầu nghe. Giữ đoạn PVC và mối lắp nguyên bản tại shaft. Đặt chiều dài tự do theo ca T07 và đánh dấu độ ngập ở hai đầu. Đỡ riêng cả thân adapter và dây trên gá.
2. Soi lỗ thân thông và lấy sạch bụi, sợi và ba via ở miệng barb, hốc và mặt đỡ. Thử lắp ống trên coupon, đánh dấu độ sâu rồi đẩy thẳng đến vai thân. Lắp kẹp ống trơn trên vùng barb đã ngập nếu cần; siết vừa giữ, quan sát thành PVC và kiểm tiết diện cùng coupon. Vạch độ ngập phải giữ nguyên sau khi kéo nhẹ và lặp gá.
3. Đặt vòng gioăng vào hốc, tâm vòng đồng trục với lỗ thân. Đưa PCB vào từ +Z, mặt lỗ quay về gioăng, hai khuyết ôm chốt định vị và hai mép trống trên hai gối. Đánh dấu hướng board sau khi kiểm lỗ vì hai khuyết có thể lắp xoay 180°. Lắp hai kẹp mép và bộ vít xuyên, vòng đệm tỳ phẳng trên vai kẹp/thân. Siết luân phiên đến khi PCB chạm cả hai gối, quan sát PCB nằm phẳng, vòng ép đều quanh miệng, vít và kẹp tránh linh kiện/pad. Chọn chiều dài vít theo tổng chiều dày thật của cụm và độ ăn ê-cu.
4. Đưa dây hàng +Y thẳng ra tai. Cho dây hàng −Y đi vòng ngoài gối và kẹp, sau đó gom hai bó về tai +Y. Chừa vòng chùng để tháo đầu cắm, dùng dây rút qua hai lỗ trên tai. Kiểm bán kính uốn, khoảng hở quanh vít/kẹp và tải kéo trên header. Cố định dây trên khung phantom để giảm truyền rung.
5. Kiểm tra lắp khô. Chụp ảnh nhìn qua barb trước/sau lắp, soi thấy miệng PCB nằm trong lỗ thân/gioăng, xác nhận lỗ package bằng ảnh PCB. Đo độ nén và vòng tiếp xúc 360° bằng gá thử, tháo ra xem vết ép. Tháo/lắp 3 lần, ghi lực giữ, độ ngập, vòng ép và tình trạng PCB.
6. Dùng nắp kiểm kín phẳng thay PCB và một đầu nối kín có tee đo áp để tìm rò thô ở thân/mối PVC. Đo tụt áp nhỏ với cùng thể tích và thời gian, đối chiếu tee bịt làm nền và tee có lỗ kiểm chứng. Ghi áp đầu/cuối, thời gian, độ phân giải và nền; giữ PCB ngoài phép thử áp. Trên cụm đã lắp PCB, dùng phép đo rò bằng âm tại T07, theo [protocol](acoustic_test_protocol.md). Tình trạng rò và khả năng giữ ống trên mẫu thật hiện **BLOCKED**.

Tháo kẹp/vít để thay PCB. Làm sạch và kiểm lại vòng gioăng sau mỗi lần thay. Kế hoạch này dùng trên phantom.
