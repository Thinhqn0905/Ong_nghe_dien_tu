# Gói `sch-redraw` — profile codex-B — Vẽ lại schematic KiCad cho đọc được + áp quyết định D23–D29

Người dùng mở PDF schematic và thấy **lỗi trình bày nghiêm trọng**: trang 05_USB_Programming đặt nhãn net chồng thẳng lên đầu chân connector, chữ đè chữ không đọc được; điện trở/nút đứng lơ lửng chỉ nối bằng nhãn; trang gốc là 7 khung rỗng; thiếu pull-up EN 10 kΩ ở trang reset. ERC 0 lỗi nhưng đó là vì nhãn trùng tên được coi là nối. Project hiện tại: `hardware/schematic/stethoscope_v1/` (sinh bởi `generate.py`).

## Yêu cầu trình bày (bắt buộc, như kỹ sư phần cứng vẽ tay)
- Mỗi chân dùng đến có **dây (wire) ngắn** đi ra khỏi thân symbol rồi mới đặt label; label không bao giờ chồng lên số chân/tên chân/label khác. Khoảng cách lưới 50/100 mil, symbol không chồng nhau, text cỡ mặc định đọc được khi in A4/A3.
- Linh kiện phụ trợ (R pull-up, tụ decoupling, nút) đặt **cạnh chân nó phục vụ và nối bằng dây**; tụ decoupling sát chân VDD tương ứng. Power symbol (3V3_SYS, GND, VBAT) dùng power port chuẩn thay cho label rời khi hợp lý.
- Chân không dùng đặt no-connect flag. Mỗi sheet có khối ghi chú ngắn (chức năng, giá trị PROVISIONAL, nguồn datasheet).
- Trang gốc: hierarchical sheet có **hierarchical pins** cho các net đi giữa sheet (3V3_SYS, VBAT, EN, I2S_SCK/WS/SD, USB_DP/DM, VBAT_ADC, GND…) và được nối dây giữa các khung; thêm khối sơ đồ khối/ghi chú hệ thống. Không dùng global label để thay toàn bộ kết nối.
- Có thể viết lại `generate.py` hoặc chuyển sang thư viện sinh schematic khác, miễn kết quả là file `.kicad_sch` KiCad 10 hợp lệ.

## Nội dung điện cần áp
- D23: cầu chia VBAT 120 kΩ/47 kΩ 1% + 100 nF → GPIO1 (ADC1_CH0), lấy sau công tắc tại VIN AP2112.
- D28 pin map: SCK GPIO4, WS GPIO5, SD GPIO6, INMP441 L/R → GND, USB D−/D+ GPIO19/20, UART0 43/44 (header debug), UART1 TX GPIO17, BOOT GPIO0 + nút, EN + nút reset. Khớp `firmware/capture_i2s/main/Kconfig.projbuild`.
- Reset: **thêm pull-up EN 10 kΩ lên 3V3_SYS**. Supervisor: để symbol generic `U_SUP` (SOT-23, 3 chân GND/RESET#/VCC) giá trị `TBD (xem hardware/handoff/reset_alt_selection.md)` — Codex default đang chọn IC thay MAX809T; khi có kết quả (`E:/PROJECTS/ong_nghe_wt/reset-alt/hardware/handoff/reset_alt_selection.md`) thì điền MPN đúng và sơ đồ chân thật. Nếu chưa có khi bạn xong, để TBD và ghi rõ.
- USB-C: CC1/CC2 5.1 kΩ xuống GND, xem xét ESD (ví dụ USBLC6-2SC6 nếu mua được) và chống backfeed USB ↔ pin (ghi PROVISIONAL nếu chưa chọn được linh kiện mua được — D29).
- INMP441 breakout tham chiếu Hshop HS1271V (D27): dùng connector header 6 chân tới breakout (không đặt IC trần) trừ khi brief khác chỉ định; thứ tự chân PROVISIONAL tới khi có mẫu.
- Test points: TP_VBAT, TP_3V3, TP_EN, TP_GND, TP_BCLK, TP_WS, TP_SD.

## Tự kiểm (bắt buộc, xem COMMON.md)
Render **mọi trang** PDF ra PNG ở ≥ 150 dpi (`pdftoppm`, có trong MiKTeX) và tự mở xem từng trang; liệt kê trong handoff mỗi trang đã xem và lỗi đã sửa. Không được còn chữ chồng chữ, label đè chân, linh kiện lơ lửng. ERC 0 + export PDF + netlist bằng `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe`; đối chiếu netlist với bảng net mong đợi (viết bảng này trước). Run `<ts>_HW_SCH_redraw` có manifest; copy PDF cuối vào `hardware/schematic/stethoscope_v1/stethoscope_v1.pdf` để track trên git.

Phạm vi ghi: `hardware/schematic/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_sch-redraw.md`.
