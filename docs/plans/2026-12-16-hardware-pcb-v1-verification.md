# Kế hoạch kiểm chứng phần cứng PCB v1 (Main_board + Cartridge_board)

Ngày: 2026-12-16. Nguồn: thư mục mẹ `E:/PROJECTS/ongnghe/Hardware/` (KiCad 10, kỹ sư phần cứng vẽ theo D21), snapshot vào `hardware/pcb_v1/` (bỏ `*-backups`, `fp-info-cache`, `*.kicad_prl`, `*-bak`, `*.zip`).

## Nguyên tắc

- Snapshot `hardware/pcb_v1/` là **chỉ đọc**. Không sửa file KiCad. Đề xuất sửa nằm trong báo cáo.
- **Đổi IC so với định hướng ban đầu không tính là bug** (owner 2026-12-16): ICS-43434 / INMP441 trên main; ICS-40730 + MCP6022 + PCM1808 trên cartridge. Chỉ đánh giá IC đã chọn có được đấu đúng datasheet của nó và có chạy được hay không.
- Bằng chứng theo `Instruction/Evidence_Integrity.md`: mỗi kết quả ghi mức (`CIRCUIT_SIM`, `DERIVED`, `TOOL_CHECK`, `SOURCE_REPORTED`, `NOT_RUN`) cùng điều kiện và đường dẫn run. Deck SPICE và script nằm trong `hardware/pcb_v1/review/sim/`. Đầu ra chạy nằm ngoài git trong `E:/PROJECTS/ongnghe/temp/runs/<UTC>_HWV1_<khu>/` cùng `manifest.json` (sha256 input, phiên bản công cụ). File cũ bị thay nằm trong `temp/superseded/`, file nháp trong `temp/scratch/` (cây thư mục: `temp/README.md`).
- Công cụ: KiCad 10.0.8 `kicad-cli` (ERC/DRC/netlist), ngspice qua `ngspice.dll` của KiCad (runner ctypes), Python 3.10 numpy/scipy. Model là behavioral/macro: kết quả mô phỏng không thay cho đo bench.

## Phân chia (fan-out)

| ID | Khu | Agent | Việc |
|---|---|---|---|
| HV-A | Main: nguồn, reset/EN, pin | Sonnet | USB-C CC 5.1k, F1, power-path Q1/Q2 AO3401A (đảo cực, chuyển USB↔pin), AP2112K dropout/tải ESP32 (đỉnh ~500 mA), C5/C6 ổn định, EN RC (R/C, SW) thời gian khởi động so với ESP32-S3, chia áp pin R14/R15 → ADC. Mô phỏng DC/tran ngspice |
| HV-B | Main: ESP32-S3, mic số, USB, đầu nối | Sonnet | Pin strap (GPIO0/3/45/46), GPIO cấm (flash/PSRAM octal N8R8 GPIO26–37), I²S BCLK/WS/SD/MCLK, ICS-43434 L/R, SELECT, USB D+/D− (GPIO19/20) + USBLC6, đối chiếu pin map firmware (`ong_nghe_wt/firmware`) |
| HV-C | Cartridge: chuỗi analog | Sonnet | ICS-40730 bias/độ nhạy → ghép AC → MCP6022 (VMID, hệ số khuếch đại, băng thông, nhiễu) → PCM1808 (VINL, VREF, full-scale, mode/FMT). Mô phỏng AC/tran/noise ngspice, headroom ở 94/110 dB SPL, LDO/lọc nguồn 5V_ANA và 3V3_CART |
| HV-D | PCB + sản xuất | Sonnet | `kicad-cli` ERC + DRC (`--schematic-parity`) cả 2 board, phân loại vi phạm thật/giả (thiếu thư viện PCM/EasyEDA trên máy này), độ rộng track nguồn, clearance, Gerber/drill đủ lớp, outline, vị trí decoupling |
| HV-E | Liên board + BOM | Haiku | Ghép CN3 B8B-XH-A pin-by-pin Main ↔ Cartridge (tên net, nguồn, GND), BOM CSV ↔ netlist (giá trị, footprint, điện áp định mức tụ 0603 22 µF/10 µF), test point khớp bring-up |

## Tiêu chí

- PASS: điện áp/timing/headroom nằm trong giới hạn datasheet với điều kiện xấu nhất đã khai báo.
- FAIL/BUG: đấu sai so với datasheet IC đã chọn, net hở/chập, lệch pin giữa hai board hoặc firmware, vi phạm DRC thật.
- RISK: phụ thuộc model, cần đo bench (ghi vào bước T).

## Đầu ra

- `hardware/pcb_v1/review/HV-{A..E}_*.md`: phát hiện (mức BUG/RISK/NOTE, bằng chứng, đề xuất sửa).
- `hardware/pcb_v1/review/SUMMARY.md`: tổng hợp, ưu tiên sửa trước khi đặt mạch.
- Commit `hardware on work update` (snapshot + plan + review + deck mô phỏng).
