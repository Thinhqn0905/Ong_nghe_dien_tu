# Tổng hợp kiểm chứng PCB v1 (2026-12-16)

Đối tượng: `hardware/pcb_v1/Main_board` và `hardware/pcb_v1/Cartridge_board`. Đây là snapshot từ `E:/PROJECTS/ongnghe/Hardware`, KiCad 10.0.8. Plan nằm ở [docs/plans/2026-12-16-hardware-pcb-v1-verification.md](../../../docs/plans/2026-12-16-hardware-pcb-v1-verification.md).

Owner đã đổi IC so với định hướng ban đầu (ICS-43434 trên main; ICS-40730 + MCP6022 + PCM1808 trên cartridge). Việc này không tính là bug. Các báo cáo chỉ kiểm IC đã chọn có đấu đúng datasheet và chạy được hay không.

Mức bằng chứng:
- TOOL_CHECK: phân tích netlist, ERC/DRC.
- CIRCUIT_SIM: macro-model ngspice-46 qua `ngspice.dll` của KiCad. Không thay cho đo bench.
- DERIVED: công thức.

Đầu ra chạy nằm ngoài git, trong `E:/PROJECTS/ongnghe/temp/runs/` (xem `temp/README.md`).

## Kết luận

Netlist không có lỗi đấu sai làm mạch chết: không net hở hay chập, pin strap đúng, USB đúng, I²S và CN3 khớp hai board, BOM khớp netlist 47/47 và 43/43. DRC `--schematic-parity` cho 0 unconnected và 0 clearance.

Có **1 BUG chức năng** ở cartridge (thời gian ổn định AFE) và **2 lệch firmware**; cả hai lệch firmware đã sửa ở nhánh `fw/pcb-v1-match`. Ngoài ra có một nhóm RISK cần sửa trước khi đặt mạch.

## Ưu tiên sửa trước khi đặt mạch

| # | Mức | Board / ref | Vấn đề | Đề xuất | Nguồn |
|---|---|---|---|---|---|
| 1 | BUG | Cart R1 100k / C2 22µF (AFE_IN) | τ = R1·C2 = 2.2 s. AMP_OUT bão hòa tới 4.7 s và còn lệch > 50 mV tới 13.3 s. Firmware chỉ bỏ 3.5 s đầu | **Đã chốt (owner 2026-12-16): R1 → 10k.** Firmware bỏ 5 s đầu (`CAPTURE_PCM1808_SETTLING_MS=5000` ở preset `pcm1808`/`dual`, nhánh `firmware`), theo SIM2-A: \|VINL−VREF\| < 5 mV sau tối đa 4.1 s (Monte Carlo + HPF PCM1808). Schematic/PCB/BOM ở `E:/PROJECTS/ongnghe/Hardware` vẫn ghi 100k, cần cập nhật. Nếu board lắp R1 100k thì firmware phải dùng 18000 | HV-C F1, SIM2-A |
| 2 | RISK | Main J1 / Q1 | Jumper 3 chân bị nối cả hai phía (pin + USB) làm 5V đổ ngược vào pin: sim cho 1.15 A với Li-ion, 0.10 A với 3×AA | Công tắc SPDT hoặc ideal diode (LM66100), ghi rõ trên silk | HV-A A1 |
| 3 | RISK | Main VBUS → U1, C1 1µF | Hot-plug USB đẩy đỉnh lên 6.7–9.7 V (sim, L cáp 0.5–2 µH), vượt mức tối đa 6.5 V của AP2112 | TVS 5V trên VBUS và/hoặc tụ vào ≥ 10 µF; đo bằng scope | HV-A A2 |
| 4 | RISK | Main Q2 / F1 → 5V_ANA | Q2 chỉ chặn ngược cực, nguồn lab quá áp đi thẳng sang cartridge. Gate Q2 nối GND cố định, firmware không cắt được | Zener/TVS ~6 V; ghi giới hạn nguồn lab | HV-A A3, HV-E R-05 |
| 5 | RISK | Main U1 AP2112K (SOT-23-5) | Ở 5 V USB với TX Wi-Fi liên tục, Tj ước tính 136–151 °C | Giữ tải trung bình < ~190 mA (BLE ổn) hoặc đổi LDO/gói tản nhiệt tốt hơn | HV-A A5 |
| 6 | RISK | Cart 5V_ANA, VMID (U2B, R6) | PSRR tại ADC −18 dB ở 50 Hz vì VMID chỉ lọc bậc 1 và VBIAS bị nhân ×9 | Lọc LC/RC hoặc LDO 5 V tại cartridge | HV-C F2 |
| 7 | RISK | Main R10 0R (3V3_SYS → 3V3_MIC/3V3_CART) | Gợn rail ESP32 vào mic (100 mVpp tương đương ~49 dB SPL buzz) | Ferrite/RC 22–100 Ω + 10 µF tại VDD mic | HV-B, HV-C F3 |
| 8 | RISK | Cart U1 NPTH 1.5 mm | Lỗ âm bằng mức tối thiểu. Datasheet khuyến nghị 2.0 mm. TP7/TP14 gần gioăng | Khoan 2.0 mm, dời TP | HV-C F4, HV-D |
| 9 | RISK | Gerber | Thiếu F/B.Paste. Gerber Main cũ hơn PCB, silk khác | Xuất lại toàn bộ Gerber + paste từ PCB cuối | HV-D |
| 10 | RISK | `REF**` standoff (2 cái/board) | Không có trong sch/BOM, pad chạm mép lỗ | Đặt ref + BOM hoặc dùng NPTH | HV-D |
| 11 | RISK | Cart BCLK/MCLK sát ADC_L / ADC_VREF | Khe hẹp nhất 0.48 mm, chạy song song 10 mm cùng lớp | Đi lại track, thêm via GND khâu (Cart 4 via, Main 8) | HV-D |
| 12 | NOTE | Main R2 45k (EN) | EN lên sau 62 ms (yêu cầu ≥ 50 µs). 45k không có trong E24 | 10k theo khuyến nghị Espressif, hoặc 45.3k E96 | HV-A A9 |
| 13 | NOTE | Main VBUS 0.2–0.3 mm | Đoạn fanout USB-C hẹp | ≥ 0.4 mm | HV-D |
| 14 | NOTE | Tụ 0603 22µF/10µF | BOM thiếu định mức. Mất điện dung do DC bias | X5R ≥ 10 V, ghi vào BOM | HV-D, HV-E |
| 15 | NOTE | `04_INMP441.kicad_sch` | Sheet mồ côi, không thuộc hierarchy | Xóa hoặc chuyển vào `temp/superseded` khi designer chốt | HV-B, HV-D |

## Firmware khớp phần cứng (nhánh `fw/pcb-v1-match`, worktree `E:/PROJECTS/ongnghe/ong_nghe_wt/fw-pcbv1`)

| Lệch | Sửa |
|---|---|
| Backend đơn stream qua UART1 GPIO17, nhưng GPIO17 không ra chân trên PCB v1 | Thêm Kconfig `CAPTURE_STREAM` với `USB_SERIAL_JTAG` là mặc định (GPIO19/20 ra USB-C), giữ `UART1` cho breadboard. Console ở UART0, có `#error` chặn log lẫn vào USB |
| `pcm1808`/`bench_ft2r` đọc DOUT PCM1808 ở GPIO6, nhưng trên PCB GPIO6 là SD của ICS-43434 còn PCM1808 về GPIO21 (DIN_ANA, R7) | Thêm `CAPTURE_PCM1808_DIN_GPIO` (mặc định 21) |
| PWR1 gửi hỏng làm abort chip | Đổi thành cảnh báo. Gói USB bị bỏ sau 250 ms khi không có host |

Phía firmware đã khớp sẵn:
- I²S BCLK 4, WS 5, SD 6, MCLK 8.
- VBAT GPIO1 160k/51k, ADC `ATTEN_DB_6` (đủ cho 1.27 V ở 5 V USB).
- Preset `dual` và `ble`.

## Chưa kiểm, cần bench

- Gợn thực của 3V3_SYS và 5V.
- Hot-plug VBUS bằng scope.
- Nhiệt độ U1.
- Pin 1 của U1 ICS-40730.
- Rref nội của PCM1808.
- Jitter MCLK (TP9).
- Logic analyzer I2S0/I2S1 dùng chung BCLK/WS.
- Datasheet F1 0ZCJ0020FF2E và USBLC6 không có trong repo.

Chi tiết: [HV-A](HV-A_power_reset_battery.md), [HV-B](HV-B_esp32s3_mic_usb.md), [HV-C](HV-C_cartridge_analog.md), [HV-D](HV-D_pcb_dfm.md), [HV-E](HV-E_interboard_bom.md).
