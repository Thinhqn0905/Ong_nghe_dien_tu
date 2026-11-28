# Ứng viên BOM và dự toán V2

[CSV nguồn mua](sourcing_v2.csv) lưu bằng chứng ngày 29/11/2026. Thứ tự Hshop, Linh Kiện Đây Rồi, rồi Shopee VN. Kết quả ngoài nhóm ưu tiên nằm cuối CSV. Dòng tìm kiếm, chỉ mục, giá hiển thị và giá yêu cầu báo lại là các dấu hiệu riêng. Giá VND để trống khi chưa đọc được đúng giá biến thể hay gói.

| Vai trò | Ứng viên và điều kiện |
|---|---|
| Digital | HS1271V (INMP441), Hshop niêm yết 45.000 đ. Đối chiếu mẫu 6 chân, pinout và kích thước, xác nhận lượng/giao khi đặt. |
| Analog | ICS‑40730 đúng MPN. Chưa tìm thấy listing đúng mã trên ba kênh ưu tiên đối với cả IC lẻ và carrier. JLC niêm yết đúng bare IC theo báo giá, 462.000 đ/cái cho bậc 1–9, giao dự kiến 2–3 tuần theo trang. Snapshot cũ hiển thị 458.800 đ, ưu tiên bản trang đọc lại. DigiKey UK có listing đúng flex EVB, Obsolete theo PCN. Điều kiện giao VN chưa xác minh. Trạng thái `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH`. |
| AFE | MCP6022-I/SN SOIC‑8 là ứng viên chính cho gain/noise. MCP6002T-E/SN SOIC‑8 làm đối chứng, ở trạng thái `PENDING_PROCUREMENT`. Trang Shopee gộp nhiều biến thể, cần xác nhận đúng SKU và giá trước khi tính vào dự toán. [CSV nguồn mua](sourcing_v2.csv) |
| ADC chính | Module PCM1808, Shopee AI GoodShop (shop công bố ở TP.HCM), 59.000 đ giá chỉ mục. Một lựa chọn lắp cho reference schematic là TI PCM1808PWR TSSOP‑14, ncclabs niêm yết gói 2 giá 36.000 đ. Bench ưu tiên module khi xác nhận chip, 5 V/3,3 V, strap, SCKI và nguồn giao. |
| ADC dự phòng | **TI PCM1861DBT**, TSSOP‑30, Mouser mã 595-PCM1861DBT là đầu mối phân phối quốc tế đúng mã. Xác nhận giá lẻ, giao VN và xin duyệt ngoại lệ nếu cần mua. Kiểm PGA/rail/HPF/clock theo [bảng kỹ thuật](sensor_specs.md). PCM1860 chỉ dùng so sánh dữ liệu. |
| Nguồn và linh kiện dùng chung | BOM V1 theo D31, D32, D35, D36. Dùng đúng AP2112K‑3.3TRG1 của Diodes nếu còn đi theo D25. Seed Shopee là truy vấn. Dự trù rail 5 V phù hợp nếu PCM1808. |

## Chi phí một bộ A/B

Dùng một MCU, một FT‑801 và hai cartridge. Kịch bản tính đủ hai nhánh với một ADC. Chi phí chưa có báo giá dùng khoảng dự trù `DESIGN_ASSUMPTION`, ghi theo VND. Các dòng giá công khai vẫn `CONDITIONAL`.

| Hạng mục | Thấp | Cao | Cách tính |
|---|---:|---:|---|
| BOM dùng chung V1 dùng giá theo gói/MOQ | 679.102 | 679.102 | 669.102 đ + 0,36 USD theo V1, chừa 10.000 đ cho phần USD. Đã gồm FT‑801, HS1271V, pin AA/khay và linh kiện nguồn/reset/bảo vệ theo bảng V1. [BOM V1](../../../hardware/handoff/bom_v1_summary.csv) |
| ICS‑40730 bare, 1 chiếc | 462.000 | 462.000 | Giá tham khảo JLC, trước VAT. Dòng này chỉ lượng hóa kịch bản cần ngoại lệ. [JLC](https://jlc.com.vn/linh-kien/mems-microphones/ics-40730-tdk-invensense/) |
| Module PCM1808, 1 chiếc | 59.000 | 59.000 | Giá công khai chỉ mục. [Shopee](https://shopee.vn/product/191332819/43386460888) |
| MCP6022-I/SN, 1 đơn vị theo giá hiển thị | 48.510 | 48.510 | Giả định 1 op-amp/gói, cần kiểm biến thể và quy cách. [Shopee](https://shopee.vn/product/318023435/13098589248) |
| Carrier và công lắp bottom-port | 100.000 | 220.000 | Dự trù cho đúng LGA_CAV, gồm fixture hàn. |
| R/C AFE, giắc/dây, decoupling và rail bench 5 V | 50.000 | 120.000 | Dự trù linh kiện phụ, gồm cáp ghép chưa có giá trong V1. |
| PCB chính và công lắp | 150.000 | 400.000 | Dự trù theo ngân sách, chờ kỹ sư báo giá. |
| Hai gá, adapter, gioăng/ống và vỏ | 100.000 | 250.000 | Dự trù cơ khí, chờ G0 và báo giá. |
| Vận chuyển | 100.000 | 250.000 | Gộp đa shop, gồm dự trù 50.000 đ/đơn JLC theo trang. |
| Dự phòng VAT, lô lỗi hoặc biến động giá | 100.000 | 250.000 | Dự trù, chỉ tính một đơn vị ICS ở dòng giá. |
| **Tổng PCM1808** | **1.848.612** | **2.738.612** | Trong hạn 1–3 triệu theo kịch bản. Còn 261.388 đ tới trần ở đầu cao. |

Nếu chỉ lắp **PCM1861DBT**, thay dòng 59.000 đ bằng quỹ 100.000–160.000 đ cho ADC và phần chuyển tiếp/backbone tương ứng. Tổng nhạy chi phí **1.889.612–2.839.612 đ** giữ nguyên trần dự trù cước. Quỹ ADC là giả định lập ngân sách. Báo giá/cước VN có thể đổi kết luận. Nếu thêm một ICS‑40730 dự phòng theo giá tham khảo, đầu cao của kịch bản PCM1808 thành **3.200.612 đ**, chưa kể cước/VAT phát sinh. Ưu tiên xác minh giá trọn gói cho một mẫu.

## Điều kiện mở bench analog

Tra cứu hiện tại cho phép mô hình và schematic tham chiếu tiếp tục. Owner xác nhận **một quyết định ngoại lệ** nếu cần chuyển sang JLC/nhà phân phối quốc tế. Điều kiện mở gate mua là bằng chứng về số lượng lẻ 1–3, lô/marking và nguồn gốc, thời hạn giao VN, giá cuối đã gồm phí/VAT và phương thức lắp bottom-port. Nếu chưa đủ, giữ `BLOCKING_ANALOG_BENCH`, tiếp tục mô hình và bench digital theo baseline.
