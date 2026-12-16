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

## Mô phỏng sát thực tế, vòng 2 (2026-12-16/17)

Các model và công cụ đã dùng:
- LTspice 24.0.12 và ngspice-46 chạy cùng một deck. Model hãng chỉ có MCP6021; AP2112, AO3401A và USBLC6 là behavioral hiệu chỉnh theo datasheet, vì không tải được model hãng (BLOCKED).
- Ký sinh PCB trích từ `.kicad_pcb`, tụ MLCC có suy giảm DC-bias.
- MATLAB R2025a với Simscape Electrical, Simulink và Stateflow.

Mức bằng chứng là CIRCUIT_SIM / MODEL_SIM. Chưa có số đo bench.

| Chủ đề | Kết quả | Nguồn |
|---|---|---|
| Settling AFE, R1 = 10k | Analog \|VINL−VREF\| < 5 mV worst-case: 2.75 s (ngspice + model Microchip) và 2.80 s (Simscape). Tính thêm bộ lọc thông cao của PCM1808 thì 4.1 s. Firmware chọn **5000 ms**. Với R1 = 100k cần 17.5–18 s | [SIM2-A](SIM2-A_afe_realistic.md), [SIM2-M](SIM2-M_simscape_crosscheck.md) |
| Cắm nóng USB (#3) | **Nâng mức.** Đỉnh VIN của U1 vượt 6.5 V trong 98 % mẫu Monte Carlo (trung vị 7.5 V), nhất là với cáp Type-A→C. TVS SMF5.0A không có tác dụng. Hai cách hiệu quả: thêm R nối tiếp 0.5–1 Ω sau D1 và tăng C1 lên ≥ 4.7 µF, hoặc thêm tụ bulk 47 µF có ESR ~0.5 Ω. Tụ 22 µF C5 nằm cách U1 tới 33.8 mm | [SIM2-P](SIM2-P_power_realistic.md) |
| J1 nối cả 3 chân (#2) | **Nặng hơn đánh giá cũ.** Dòng nạp ngược vào alkaline đã dùng 0.6–0.96 A. Nếu thêm pin cắm ngược thì 7.4–10 A qua Q1, vượt mức tối đa 4 A. Nên thay J1 bằng công tắc SPDT | SIM2-P, [SIM3-PWR](SIM3-PWR_system_power.md) |
| Nhiệt U1 (#5) | **Hạ xuống NOTE** khi firmware chỉ chạy BLE: Tj ≤ 54–82 °C. Chỉ còn rủi ro nếu bật Wi-Fi TX liên tục | SIM2-P, SIM3-PWR |
| 3V3 tối thiểu, EN | NOTE. P(3V3 < 3.0 V) = 0 %. Không có ca brownout nào trước STOP (0/400). EN lên sau 47–68 ms | SIM2-P, SIM3-PWR |
| **Thời gian chạy pin (mới)** | Stream BLE với 3×AA chỉ chạy được trung vị 2.3 h, vì ngưỡng STOP 4.0 V (D31) bị kích bởi sụt áp ~0.09 V lúc phát BLE. Lúc đó pin còn ~90 % dung lượng. Hạ STOP xuống 3.8 V vẫn còn biên 13.4 h trước khi LDO mất ổn áp. **Owner cần quyết định** | SIM3-PWR |
| FSM pin | `battery_state.c` khớp MATLAB và Stateflow: 0 bước lệch trên 58.932 + 4.800 bước. Nhánh BYPASS chưa kiểm | SIM3-PWR |
| DSP firmware | `dsp_sos.c` so với Simulink: 0 LSB lệch trên 2.3 triệu mẫu. DSP dùng `double`, mà ESP32-S3 không có FPU double, nên tải CPU cần đo | [SIM3-SIG](SIM3-SIG_signal_chain.md) |
| BLE | 16 kHz không mất mẫu chỉ khi CI = 7.5 ms, hoặc CI = 15 ms với ≥ 3 gói mỗi event. CI = 50 ms mất 36–70 % mẫu. 8 kHz không mất khi CI ≤ 15 ms. Nên mặc định 8 kHz, gain +12 dB, và app xin CI ngắn | SIM3-SIG |
| SNR toàn hệ | Tim (S1 ~90 dB SPL): trung vị ~31–32 dB, P(SNR > 20 dB) ≈ 0.92 ở cả đường số lẫn analog. Phổi bị giới hạn bởi nhiễu tiếp xúc và nhiễu phòng. Python, MATLAB và Simulink khớp nhau trong ±0.3 dB | [SIM2-S](SIM2-S_end_to_end.md), SIM3-SIG |
| Crosstalk clock → analog | Làm SNR giảm < 0.1 dB, không đáng kể | SIM2-A |

Hạn chế khi chạy mô phỏng: LTspice bị kẹt (`Time step too small` tại t ≈ 4.67 s) đúng lúc model op-amp hãng thoát bão hòa. Các ca đó chuyển sang ngspice. Những ca vượt timeout 120 s được ghi FAIL trong manifest.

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
