# Lựa chọn linh kiện và nguồn mua V2

**Phiên bản** V2 draft 2 · **Owner** A / C / E · **Đầu vào** D27, D-V2-08–10, PCN-000772, giỏ G0 · **Điểm mở** nguồn analog, carrier, exact MPN thụ động · **Ngày** 2026-11-29

**Digital · D27.** INMP441 qua HS1271V giữ đường I²S baseline. Pinout, lô và kích thước breakout chờ G0. [Giỏ G0](../../docs/design/sourcing/g0_shopping_list.md)

**Analog · D-V2-08, CONDITIONAL.** ICS-40730 OUT+ đơn đầu → MCP6022-I/SN (SOIC-8) gain 10× → PCM1808PWR (TSSOP-14). A1 thuận tiện đo tách khối và có mô hình gain/coupling/headroom. A2 vi sai→đơn đầu cần xác minh linh kiện ghép cặp và CMRR. PCM1861DBT (TSSOP-30, 3,3 V, vào vi sai) là phương án ADC dự phòng có điều kiện nếu A1 vướng nguồn hoặc noise. Đổi ADC cần review coupling, PGA/strap, clock, firmware và regression. [Thiết kế](../../docs/design/afe/design.md) · [BOM hai nhánh](07_bom.csv)

**PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH.** PCN-000772 tr.1 liệt kê ICS-40730 và flex EV_ICS-40730-FX EOL (SOURCE_REPORTED). Tại snapshot sourcing, JLC Việt Nam có RFQ bare mic 462.000 đ/cái bậc 1–9, trước VAT, và ghi giao 2–3 tuần (SOURCE_REPORTED). Kênh ngoài danh sách ưu tiên cần owner duyệt ngoại lệ và xác nhận khả năng giao, lô/marking, xử lý DOA và chi phí carrier. Ước tính carrier và hàn 100.000–220.000 đ là DESIGN_ASSUMPTION. Carrier phải kiểm port, pin 1, độ kín và quy trình hàn. [Quyết định và các đường sourcing](../../docs/design/sourcing/procurement_decision.md) · [Kiểm hàng vào](../../docs/design/sourcing/incoming_inspection.md) · [Kiểm kê nguồn](../../docs/design/sourcing/source_audit.md)

## BOM digital và phần chung dự kiến

[BOM mục 07](07_bom.csv) dùng cột `branch`. Lấy phần `COMMON` theo cấu hình nguồn/fixture, rồi thêm nhánh đang lắp. Giá gói lặp theo ref cùng đầu mối để tra cứu. Cộng giá theo số gói thực tế, chọn một đường ADC, và lấy giỏ G0 hoặc dự toán analog cho tổng theo kịch bản. Dòng thiếu MPN/giá hoặc giá chưa xác nhận vẫn chờ procurement. [Giỏ G0](../../docs/design/sourcing/g0_shopping_list.md) · [Dự toán analog](../../docs/design/sourcing/procurement_decision.md)

Đọc `bom_candidates.csv` theo cùng version/owner/ngày ở đầu trang. Các dòng V1 là baseline digital, phần có thể dùng chung còn CONDITIONAL theo C1. Các dòng `ANA_*` là nhánh analog, ghi thiếu hụt số lượng/chi phí trong notes. Bảng tổng và bảng nguồn dưới đây giữ nguyên snapshot V1 đã đối chiếu với KiCad.

Dùng [bảng nguồn](bom_sourcing_vn.csv) để tra mã và quy cách. [BOM tổng](bom_v1_summary.csv) đối chiếu thiết kế và chi phí cho 1 hoặc 3 bộ. Giá là snapshot ngày 28/11/2026, cần xác nhận khi đặt. Giá bán, tồn kho, footprint và fit trên mẫu là PROVISIONAL.

| Vị trí | Quy cách và nguồn ưu tiên |
|---|---|
| R11/R12 | Cầu chia D32 160/51 kΩ, cùng 0603 ±1%. R11 có gói 50 tại Linh kiện Độc. R12 lấy giá của mã RALEC RTT035102FTP tại Điện tử Minh Anh, 60 đ/cái, tối thiểu và bội 100. Danh mục Thế Giới IC cũng từng hiển thị đúng trị số. [R11](https://banlinhkiendientu.com/dien-tro-dan-0603-160k-1-day-50c/) · [R12 danh mục](https://www.thegioiic.com/san-pham/dien-tro-dan-smd?page=7&prid=) · [R12 theo MPN](https://dientuminhanh.vn/san-pham/rtt035102ftp-dien-tro-0603-51k/) |
| R14, C6, SW2 | D35 lắp R14 10 kΩ ±1%, C6 1 µF và nút RESET 6×6 mm trên EN. R14 dùng chung gói với R10/R25. Trang IC Đây Rồi ghi 100 con dù slug ghi 50. C6 gói 10. Nút dùng chung mã mua với SW3, tối thiểu 20, bội 10. Firmware bật brownout nội 2,98 V. [R14](https://icdayroi.com/dien-tro-10k-0603-1-goi-50-con) · [C6](https://icdayroi.com/tu-dien-1uf-50v-0603) · [SW2/SW3](https://www.thegioiic.com/nut-nhan-6x6mm-cao-5mm-4-chan-xuyen-lo) |
| Q1/R25 và U5 | D33 dùng Q1 AO3401A SOT-23, R25 10 kΩ và U5 USBLC6-2SC6 SOT-23-6. Xác nhận suffix, hãng trên nhãn lô và orientation theo datasheet. [Q1](https://www.thegioiic.com/ao3401a-mosfet-kenh-p-30v-4a-sot23) · [U5](https://icdayroi.com/usblc6-2sc6-tvs-diode-5-25v-17v-sot23-6) |
| J1 / cáp / khay | J1 JST B2B-XH-A(LF)(SN), XH 2P THT thẳng pitch 2,50 mm. TME báo giá lẻ theo cái. CXT có mã đúng nhưng cần xác nhận đơn vị đặt hàng. Đầu cáp 2P và khay 3×AA tính riêng. Kiểm cáp mating, cực tính và dòng dây trên mẫu. [J1 TME](https://www.tme.com/vn/vi/details/b2b-xh-a/bo-noi-tin-hieu-raster-2-50mm/jst/b2b-xh-a-lf-sn/) · [J1 CXT](https://linhkien.cxtvn.com/5340-b2b-xh-alfsn-connector-header-2p-25mm.html) · [Cáp 2P](https://icdayroi.com/cable-xh2-54mm-2p-20cm) |
| SW1 | MTS-103 SPDT ON-OFF-ON 3 chân, nối dây vào ba pad. Listing 6 A ở 125 VAC. Cần đo break-before-make, xác nhận chân COM và khả năng đóng cắt ở tải DC. [Thế Giới IC](https://www.thegioiic.com/mts-103-cong-tac-toggle-on-off-on-gat-giu-3-chan-6a-125vac) |
| J2/J4/J5 | Một thanh đực 1×40 bước 2,54 mm cho 11 chân/bộ hoặc 33 chân/3 bộ nếu cắt đủ. J2 header 6 chân đi kèm breakout HS1271V, J4 3 chân GND/TX/RX, J5 2 chân TX/GND. [Header](https://icdayroi.com/header-1x40-2-54mm-male) · [HS1271V](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) |

## Dự toán theo giá đã đọc

| Hạng mục | 1 bộ | 3 bộ |
|---|---:|---:|
| Phân bổ theo số dùng, 25 nhóm có giá | 631.019 VND + 0,36 USD | 1.893.057 VND + 1,08 USD |
| Chi mua theo gói nguyên và MOQ | 669.102 VND + 0,36 USD | 1.923.586 VND + 1,08 USD |

Tổng giữ nguyên đơn vị tiền tệ và giá VAT theo từng trang, chưa cộng vận chuyển, VAT bổ sung hay công lắp. Cụm nối mic, PCB, adapter/gioăng và vỏ/bộ lắp chưa có giá. Pad TP1–TP7 nằm trên PCB, số lượng mua bằng 0. Tính số gói bằng cách làm tròn lên [max(số dùng, số lượng mua tối thiểu) / số lượng mỗi gói]. Luôn kiểm checkout vì mức giá, số lượng tối thiểu và tồn kho có thể thay đổi. [Chi tiết từng nhóm](bom_v1_summary.csv)

## HISTORY — không dùng

Hồ sơ tra nguồn các revision reset trước D35 có tại [chọn phương án reset](reset_alt_selection.md) và [review BOM revision cũ](../../reports/review/wave3_bom_review_by_default.md).
