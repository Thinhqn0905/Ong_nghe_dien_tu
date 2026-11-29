# V2 · Chủ dự án cần chốt gì?

**29/11/2026 (giờ Việt Nam) · HANDOFF_DRAFT.** Chuẩn bị G0 digital và hẹn kỹ sư nhận hồ sơ. Analog còn chờ linh kiện và phép đo.

## Việc cần chủ dự án quyết

| Việc | Lựa chọn và khuyến nghị | Chi phí ước tính và nếu chờ |
|---|---|---|
| **Ngoại lệ LCSC cho F1 và tụ A1** | **Ưu tiên nội địa nếu cần thử sớm.** RXEF050 chỉ dùng trên gá rời sau khi kiểm hãng/lô. Kỹ sư duyệt tụ thay thế. Duyệt LCSC khi rõ giá giao và lịch có TDK. | Nội địa **~12.000 đ** + cước/công kiểm. LCSC **~111.000 đ** nếu đủ mã, gồm phí xử lý, cộng cước/thuế. Chờ thì lùi A-B01/02. [F1](power/f1_selection.md) · [Tụ A1](afe/cap_selection.md) |
| **Chống cắm nhầm J1/J6** | **Nhãn `AA` / `5 V LAB` ở giắc và hai đầu dây, màu dây khác nhau** khi thử có người phụ trách. Kiểm đúng cổng và cực khi tắt nguồn. Nếu dùng chung hoặc ngoài lab, nhờ kỹ sư chọn giắc không cắm chéo được. | **0 đ thêm** nếu dùng nhãn/dây sẵn. Đổi giắc/dây chờ báo giá. Chưa thống nhất cách kiểm thì hoãn cấp nguồn. [Hai giắc cùng loại](../../hardware/handoff/11_connector_mechanical.md#phân-biệt-đầu-nguồn-main) |
| **D-V2-25 · Cắm ngược J6 khi tụ còn điện** | FT-2R dùng CH2 giới hạn 30 mA, dây XH có khóa, nhãn và màu riêng. Tắt nguồn, chờ xả và đo TP9 < 0,5 V so với GND trước khi rút/cắm J6. | Kỹ sư chốt bảo vệ cuối cho rủi ro Q2 dẫn ngược. [Quy trình FT-2R](../../hardware/breadboard/fixture_two_rail.md#bật-thu-và-tắt) |
| **Ai nhận hồ sơ phần cứng?** | **Chỉ định kỹ sư ngay.** Kỹ sư xác nhận nhận file gốc và ghi tên, ngày, mã commit tích hợp cuối và phạm vi review vào phiếu 16. | Chỉ định **0 đ**. Thuê review chờ báo giá. Thiếu xác nhận thì giữ `HANDOFF_DRAFT`. [Phiếu 16](../../hardware/handoff/16_engineer_acceptance.md) |
| **Bắt đầu bộ thử digital G0?** | **Hỏi giảng viên rồi làm G0 khi đủ đồ.** Hỏi về số mic, thử lần lượt, DevKit và module/carrier. Mượn DevKit N8R8 nếu được phép, dùng gá WROOM N8R8 nếu bị cấm. | Hỏi và mượn **0 đ**. Bộ thử **670.000–1.320.000 đ**. Chờ thì lùi lịch đo/thu digital. [Giỏ G0](sourcing/g0_shopping_list.md) |
| **Mua mic ICS-40730 đợt này?** | **Có lead mới rẻ: Shopee robotbit.vn ~81.000 đ/mic (29/11/2026).** Đề xuất mua 2–3 con (dự phòng hàn LGA), kiểm marking/lô khi nhận. Các nguồn cũ JLC VN, WIN SOURCE, flex DigiKey giữ làm dự phòng. | Mic + carrier/hàn ≈ **181.000–301.000 đ** cho 1 mic (ước tính). Nguồn cũ: **612–732 nghìn đ**, **1,606–1,726 triệu đ**, **899–969 nghìn đ**. Hoãn thì A-B03 và so hai nhánh còn chờ. [Tờ trình mic](sourcing/procurement_decision.md) |

## Giá tham khảo cho F1 và tụ

| Mã LCSC | Giá USD/cái · mua tối thiểu | Tồn hiển thị · tiền hàng quy đổi |
|---|---|---|
| F1 Bourns [MF-NSMF020X-2 · C210358](https://www.lcsc.com/product-detail/C210358.html) | 0,0424 · 10 cái | 9.410 · ~11.000 đ/10 |
| C2/C7 TDK [C2012X7R1E225K125AB · C2170308](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c2012x7r1e225k125ab_C2170308.html) | 0,0441 · 1 cái | **0** · ~2.300 đ/2 nếu có hàng |
| C10/C12/C14 Nichicon [UWT1C100MCL1GB · C445074](https://www.lcsc.com/product-detail/C445074.html) | 0,1540 · 5 cái | 4.945 · ~20.000 đ/5 |

Tra **29/11/2026**, quy đổi dự trù **26.000 đ/USD**. Tiền hàng **~33.000 đ** nếu đủ mã. Đơn lẻ dưới 15 USD thêm **3 USD (~78.000 đ)** phí xử lý. Hàng sẵn thường mất vài ngày để gửi. **Cước và ngày nhận tại VN chờ báo giá. TDK chưa có lịch về hàng.** [Phí đơn nhỏ](https://www.lcsc.com/help-center/ordering-quotation/handling-fee) · [Cước](https://www.lcsc.com/help-center/shipping-delivering/shipping-cost-calculation) · [Thời gian](https://www.lcsc.com/help-center/shipping-delivering/order-shipping-and-tracking)

Giá tham khảo Việt Nam cho RXEF050 **4.000 đ/5**, tụ nhôm 10 µF/16 V **5.400 đ/10**. Với C2/C7, đề xuất Samsung `CL21B225KAFNNNE` (Ceff sàng lọc **1,515 µF**, JLC Việt Nam **1.300 đ/cái**, niêm yết **2–3 tuần**) hoặc Yageo `CC0805KKX7R8BB225` (**1,599 µF**, LCSC C277470 **0,0556 USD/cái** từ 10). Cả hai vượt mốc **1,1 µF** trên cửa sổ 0–3 V, chờ kỹ sư duyệt land và chủ dự án duyệt nguồn mua. [RXEF050](https://icdayroi.com/cau-chi-tu-phuc-hoi-rxef050-72v-0-5a) · [Samsung](https://jlc.com.vn/linh-kien/multilayer-ceramic-capacitors-mlcc-smd-smt/cl21b225kafnnne-samsung-electro-mechanics/) · [Yageo](https://www.lcsc.com/product-detail/C277470.html) · [Tụ nhôm](https://linhkienchatluong.vn/tu-nhom---tu-hoa-dan/tu-nhom-16v-10uf-4x54mm-chan-dan-smd_sp1612_ct960.aspx) · [Cách kiểm](afe/cap_selection.md#mã-thay-thế-c2c7)

## Việc đã chốt và mục kiểm hiện hành

**Đã chốt cho bộ thử.** A1 dùng MCP6022 + PCM1808, nguồn lab 3,30 V + 5,00 V, dây nối 1:1. Hồ sơ có preset FT-2R, mã giắc, F1 và năm tụ A1. [Sổ quyết định](../../decisions/DECISIONS.md) · [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md)

**Chốt sau.** Ngưỡng pin, gá và demo chờ đo. Chốt tiêu chí analog trước khi thu. Chỉ xét ADC dự phòng (**217–307 nghìn đ** + cước/thuế) nếu PCM1808 không đạt. MCP6002 để đối chứng, giá chờ báo. [Ngân sách nguồn](../../hardware/handoff/09_power_budget.md) · [Thử analog](../../reports/handoff/v2_w3-bench-analog.md) · [Tờ trình linh kiện](sourcing/procurement_decision.md)

| Mục trong checklist phát hành §16 | Trạng thái |
|---|---|
| 01 Hai cảm biến · 02 Lưu V1 và kiểm hồi quy · 05 Build/test firmware · 06 DSP mô hình · 07 CAD mẫu · 11 Giữ phạm vi | `DONE` theo phạm vi từng mục |
| 03 Datasheet và nguồn mua · 04 Mạch analog và mô phỏng · 08 Tài liệu lắp và đo | `CONDITIONAL` |
| 09 Kết quả đo trên mẫu và phantom (G0–G4) | `PENDING_HARDWARE` |
| 10 Hồ sơ, hướng dẫn và tiếp nhận của kỹ sư | `BLOCKED`. Chờ kỹ sư xác nhận tiếp nhận qua phiếu 16. [Phiếu 16](../../hardware/handoff/16_engineer_acceptance.md) |

`HANDOFF_READY` là mốc nhận **hồ sơ**. Analog có thể bàn giao ở mức `CONDITIONAL`. Đo thực tế và nguồn 5 V chạy pin còn chờ. [Checklist phát hành](../../hardware/handoff/15_release_checklist.md)
