# Gói `bom-vn` — profile default — Nguồn mua tại Việt Nam + đổi supervisor sang MAX809T

Người dùng chốt (2026-11-28): AP2112K-3.3TRG1 mua được trên Shopee; đổi supervisor sang **MAX809T** (người dùng đề xuất). Danh sách chính: INMP441, ESP32-S3-WROOM-1, AP2112K-3.3TRG1, MAX809T.

## 1. Tra nguồn mua
Với mọi dòng trong `hardware/handoff/bom_candidates.csv` (ưu tiên 4 linh kiện trên, rồi tụ/điện trở/USB/ESD/nút/đầu nối), tìm trên: **hshop.vn**, **thegioiic.com**, **icdayroi.com**, **Shopee** (shopee.vn). Ghi: shop, URL sản phẩm, đúng MPN/suffix trên trang (hay chỉ ghi tên chung), package, giá, tình trạng còn hàng, ngày tra. Nếu trang chặn bot (Shopee hay chặn), ghi `MANUAL_CHECK` + URL tìm kiếm/từ khóa để người dùng tự mở. Không bịa link hay giá. Breakout INMP441 trên shop thường không ghi lô/mã: ghi rõ.
Đầu ra: thêm cột vào `bom_candidates.csv` (hoặc `hardware/handoff/bom_sourcing_vn.csv`), kèm tóm tắt `hardware/handoff/sourcing_vn.md`.

## 2. Đổi supervisor sang MAX809T
- Tải datasheet chính hãng MAX803/MAX809/MAX810 (Analog Devices/Maxim) vào `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/` (kiểm `%PDF`, SHA256). Xác minh suffix T: ngưỡng min/typ/max, reset timeout, ngõ ra, VCC tối thiểu còn đảm bảo RESET, package/pinout SOT-23 (GND/RESET/VCC).
- **Quan trọng:** MAX809 là ngõ ra **push-pull active-low** (khác MAX803 open-drain). Phân tích xung đột khi nút reset hoặc mạch auto-program kéo EN thấp trong lúc MAX809 lái HIGH. Đề xuất cách nối an toàn (ví dụ điện trở nối tiếp RESET→EN, giá trị tính theo dòng chịu của ngõ ra, VIL của EN và hằng số thời gian với tụ EN; hoặc diode). ESP32-S3 có USB-Serial-JTAG tự reset khi nạp qua USB gốc: kiểm xem có cần mạch auto-program DTR/RTS không.
- Lưu ý: MAX809T cũng có thể bị hàng giả/nhái trên chợ; ghi khuyến nghị kiểm khi nhận.
- Cập nhật: `hardware/handoff/` (requirements, reference_circuits, bom, open_questions) và schematic `hardware/schematic/stethoscope_v1/` (sửa qua `generate.py` rồi tạo lại; symbol MAX809T trong lib project theo datasheet). Chạy lại ERC + export PDF bằng `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe`, lưu run `<ts>_HW_SCH_erc_max809` có manifest.
- Mô phỏng LTspice cho MAX809T (push-pull) do Codex-C làm sau; ghi tham số MAX809T cần cho model vào `hardware/handoff/max809t_model_params.md` (giá trị + trang datasheet).

Ghi D22 đề xuất trong handoff (coordinator ghi DECISIONS). Phạm vi ghi: `hardware/handoff/`, `hardware/schematic/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_bom-vn.md`.
