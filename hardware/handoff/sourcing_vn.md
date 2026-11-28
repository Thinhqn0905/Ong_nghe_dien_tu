# Lựa chọn linh kiện và nguồn mua V2

**Phiên bản** V2 draft 1 · **Owner** A / C / E · **Đầu vào** D25/D27/D29/D33–D35, BOM V1, master §5/6 · **Điểm mở** nguồn analog `PENDING_SOURCING`, AFE/ADC `PENDING_C1` · **Ngày** 2026-11-29

INMP441 qua HS1271V theo D27 giữ mốc digital I²S đã mô phỏng/build. Package breakout, lô và pinout kiểm trên mẫu. ICS-40730 là mic mục tiêu analog, đang PENDING_PROCUREMENT cho lifecycle, nguồn mua và carrier đủ điều kiện lắp. PCM1808 là ứng viên để đối chiếu clock I²S và bench ADC. Chọn AFE/ADC dựa trên gain/noise/headroom, rail, assembly và sourcing sau C1; ứng viên thay ADC/AFE cần review cùng các tiêu chí này. [Lựa chọn ứng viên](bom_candidates.csv) · [Điểm mở](14_OPEN_ISSUES.md)

Snapshot handoff Codex-A tại `E:/PROJECTS/ong_nghe_wt/w1-sourcing/reports/handoff/v2_w1-sourcing.md`, revision `85e9ec9b296ed1c32faf5d61cb4be2ba95a2e97f` ngày 29/11/2026. PCN-000772 liệt kê EOL cho ICS-40730 và EV_ICS-40730-FX. Snapshot Codex-A chưa xác minh listing đúng MPN ở kênh ưu tiên. RFQ bare tại JLC VN là tham chiếu ngoài kênh ưu tiên. Chủ dự án cần duyệt ngoại lệ và xác nhận lô, stock, giá giao, ETA và lắp bottom-port. PCM1808PWR/MCP6022-I/SN là ứng viên sourcing và PCM1861DBT là ứng viên dự phòng nếu cần 3,3 V/vi sai. `PENDING_SOURCING` giữ cho xác nhận mua/lắp. `PENDING_C1` giữ cho lựa chọn kỹ thuật. Nguồn PCN lưu local, manifest kiểm kê ở `runs/20261128T171532Z_V2-W1A_source_audit`. [RFQ tham chiếu](https://jlc.com.vn/linh-kien/mems-microphones/ics-40730-tdk-invensense/)

## BOM digital và phần chung dự kiến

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
