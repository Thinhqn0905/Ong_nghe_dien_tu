# Gói `schematic-src` — profile codex-B — Source schematic KiCad (dừng trước PCB)

Người dùng chốt: dựng **source schematic KiCad** rồi dừng. KHÔNG layout PCB, KHÔNG gán footprint chi tiết ngoài field Footprint đề xuất, KHÔNG xuất Gerber. Kỹ sư phần cứng sẽ tiếp nhận từ đây.

Nội dung theo mục 5 cũ của brief (7 sheet, hierarchical): (1) Power input & AP2112K-3.3, (2) Reset & supervisor, (3) ESP32-S3-WROOM-1-N8R8, (4) INMP441 interface, (5) USB/programming, (6) Battery monitoring (cầu chia ADC), (7) Test points & connectors (TP_VBAT, TP_3V3, TP_EN, TP_GND, TP_BCLK, TP_WS, TP_SD).
- Project `hardware/schematic/stethoscope_v1/` (`.kicad_pro`, `.kicad_sch` gốc + sheet con). Dùng symbol thư viện chuẩn KiCad khi có; symbol thiếu (INMP441, supervisor) tạo trong thư viện project `hardware/schematic/stethoscope_v1/lib/` với pin theo datasheet (ghi trang).
- Mỗi linh kiện có field Value, MPN, Datasheet; giá trị chưa xác minh ghi `PROVISIONAL` trong field ghi chú.
- Pin map phải khớp firmware: đọc Kconfig ở `E:/PROJECTS/ong_nghe_wt/bench-fw/firmware/capture_i2s/`; kiểm strapping pins, EN, BOOT, USB D+/D− theo datasheet WROOM (`E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/ESP32-S3-WROOM-1.pdf`) và checklist Espressif.
- Reset/supervisor và đo pin: lấy từ Codex-C (`E:/PROJECTS/ong_nghe_wt/power-reset/hardware/schematic/reset_power_notes/` và `reports/handoff/wave3_power-reset.md` nếu đã có); chưa có thì dùng TLV803EA30DBZR + EN 10 kΩ PROVISIONAL, ghi rõ.
- Gói bàn giao `hardware/handoff/` do profile default soạn song song (`E:/PROJECTS/ong_nghe_wt/hw-handoff/`); không ghi vào đó, chỉ đọc để thống nhất.
- KiCad 10 đang được cài: `C:/Program Files/KiCad/10.0/bin/kicad-cli.exe` (kiểm đường dẫn thật). Khi có: chạy `kicad-cli sch erc` (lưu report) và `kicad-cli sch export pdf` vào run `<ts>_HW_SCH_erc`, có manifest. Lỗi ERC còn lại phải liệt kê và giải thích. Nếu chưa cài xong, chờ vài phút rồi thử lại; vẫn chưa có thì viết file text đúng định dạng KiCad và ghi ERC `BLOCKED`.
- Mức bằng chứng: TOOL_CHECK cho ERC; không phải HARDWARE_TEST.

Phạm vi ghi: `hardware/schematic/` (trừ `reset_power_notes/`), `reports/handoff/`. Handoff: `reports/handoff/wave3_schematic-src.md`.
