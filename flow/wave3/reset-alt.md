# Gói `reset-alt` — profile default — Thay supervisor MAX809T bằng linh kiện mua được + sửa schematic

Người dùng (2026-11-28): MAX809T rủi ro (ngưỡng max 3.15 V > đáy rail 3.135 V; hàng nhái; chỉ JLC VN có đúng mã, giao 2–3 tuần). Chọn con khác **có bán thật ở Hshop.vn / icdayroi.com / thegioiic.com** (ưu tiên còn hàng, giao ngay), hoặc mạch ghép từ linh kiện rời mua được ở các shop đó.

## 1. Tìm và chọn
- Tìm trên 3 shop (và Shopee nếu cần, ghi MANUAL_CHECK khi bị chặn) các IC reset/supervisor/voltage detector: họ x809/x803/x810 bản ngưỡng thấp (S ≈ 2.93 V, R ≈ 2.63 V), APX809/APX803, CAT809, IMP809, TPS3823/TPS3839/TLV803, MCP100/MCP130/MCP112, BD48xx/BD52xx, HT70xx/XC61C (voltage detector), v.v. Ghi URL, mã đầy đủ, hãng, giá, tồn, ngày tra. Không bịa.
- Tiêu chí: ngưỡng **max < 3.135 V** với biên rõ ràng so với đáy rail, và **min > ngưỡng an toàn của ESP32-S3** (VDD tối thiểu 3.0 V theo datasheet WROOM — kiểm trang); reset timeout ≥ vài ms; ngõ ra active-low (open-drain ưu tiên; push-pull thì giữ R nối tiếp); SOT-23/SOT-89/TO-92 dễ hàn; datasheet chính hãng tải được.
- Phương án rời (nếu không có IC phù hợp còn hàng): ví dụ TL431 + transistor có hysteresis, hoặc voltage detector rời; tính ngưỡng, hysteresis, dòng tĩnh, dung sai; so với IC.
- Xếp hạng 2–3 phương án, chọn 1 chính + 1 dự phòng, lý do rõ. Tham số model (ngưỡng min/typ/max, hysteresis, delay, ngõ ra, dòng) ghi vào `hardware/handoff/reset_alt_model_params.md` cho Codex-C mô phỏng.

## 2. Sửa schematic (`hardware/schematic/stethoscope_v1/`, sửa qua `generate.py`)
- Thay MAX809T bằng phương án chính (symbol theo datasheet, field MPN/Datasheet/shop URL).
- **Thêm pull-up EN 10 kΩ lên 3V3** (đang thiếu ở trang 02_Reset_Supervisor). Xem lại R13 100 kΩ (RESET_N→GND) có cần với ngõ ra mới không; R nối tiếp chỉ giữ nếu ngõ ra push-pull.
- Trang gốc: thêm hierarchical pins/nhãn mô tả từng khung (nguồn, net chính đi qua) và một khối ghi chú tóm tắt hệ thống để trang 1 không bị trống; giữ ERC 0.
- Chạy ERC + export PDF bằng `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe`; tự render từng trang ra PNG (pdftoppm có tại MiKTeX) và tự xem lại từng trang trước khi báo xong. Run `<ts>_HW_SCH_erc_resetalt` có manifest.
- Cập nhật `hardware/handoff/` (requirements, reference_circuits, bom_candidates, sourcing_vn, open_questions) cho thống nhất.

Phạm vi ghi: `hardware/handoff/`, `hardware/schematic/`, `references/datasheets/` (repo chính, datasheet mới), `reports/handoff/`. Handoff: `reports/handoff/wave3_reset-alt.md` (ghi đề xuất D23).
