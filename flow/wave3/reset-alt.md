# Gói `reset-alt` — profile default — Tìm supervisor thay MAX809T (KHÔNG sửa schematic)

Người dùng (2026-11-28): MAX809T rủi ro (ngưỡng max 3.15 V > đáy rail 3.135 V; dễ gặp hàng nhái; chỉ JLC VN có đúng mã, giao 2–3 tuần). D29: chỉ thêm IC khi **có bán thật ở Hshop.vn / icdayroi.com / thegioiic.com** (ưu tiên còn hàng, giao ngay). Codex-B đang vẽ lại schematic song song → bạn **không sửa** `hardware/schematic/`.

1. Tìm trên 3 shop (Shopee chỉ khi cần, ghi MANUAL_CHECK khi bị chặn) IC reset/supervisor/voltage detector: họ x809/x803/x810 ngưỡng thấp (S ≈ 2.93 V), APX809/APX803, CAT809, IMP809, TPS3823/TPS3839/TLV803, MCP100/MCP130/MCP112, BD48xx/BD52xx, HT70xx, XC61C… Ghi URL, mã đầy đủ, hãng, giá, tồn, ngày tra. Không bịa.
2. Tiêu chí: ngưỡng max < 3.135 V với biên rõ; ngưỡng min > VDD tối thiểu của ESP32-S3-WROOM (tra trang datasheet `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/ESP32-S3-WROOM-1.pdf`); reset timeout ≥ vài ms; active-low (ưu tiên open-drain); SOT-23/SOT-89/TO-92; datasheet chính hãng tải được (lưu vào `references/datasheets/` repo chính, kiểm `%PDF`, SHA256).
3. Nếu không có IC phù hợp còn hàng: phương án rời (TL431 + transistor có hysteresis, hoặc voltage detector rời) với tính ngưỡng/hysteresis/dòng tĩnh/dung sai, linh kiện cũng phải có ở 3 shop.
4. Chọn 1 chính + 1 dự phòng. Đầu ra: `hardware/handoff/reset_alt_selection.md` (bảng so sánh, lý do, link mua), `hardware/handoff/reset_alt_model_params.md` (ngưỡng min/typ/max, hysteresis, delay, kiểu ngõ ra, dòng, VCC tối thiểu cho RESET hợp lệ — kèm trang datasheet) cho Codex-C mô phỏng, và đề xuất kết nối (cần R nối tiếp không, R13 có cần không, pull-up EN 10 kΩ).

Phạm vi ghi: `hardware/handoff/reset_alt_*.md`, `references/datasheets/` (repo chính), `reports/handoff/`. Handoff: `reports/handoff/wave3_reset-alt.md` (đề xuất D30).
