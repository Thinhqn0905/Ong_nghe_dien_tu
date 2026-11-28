# Điểm mở khi review phần cứng V2

**Phiên bản** V2 draft 2 · **Owner** Coordinator và người nhận từng việc · **Đầu vào** master §13, HANDOFF_V1, Q01–Q09 V1 · **Điểm mở** xem bảng · **Ngày** 2026-11-29

## Điểm mở V2 và ảnh hưởng tới bàn giao

| ID | Trạng thái / vấn đề | Owner | Việc tiếp theo và điều kiện đóng |
|---|---|---|---|
| V2-01 | ICS-40730 và flex EOL theo PCN-000772. PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH cho mic và carrier | Codex-A / owner | Duyệt ngoại lệ nguồn, xác nhận lô/marking, giao/DOA và carrier bottom-port; làm G0 khi có mẫu. [Sourcing](sourcing_vn.md) |
| V2-02 | Cartridge A1 CONDITIONAL. KiCad đã merge, ERC 0, 17 net đối chiếu và đã có review D. Schematic main V2 đang làm (F04). Fit, noise, PSRR, gain và headroom `PENDING_HARDWARE` | Codex-C / reviewer | Hoàn tất review main V2. Kiểm dây theo ICD, đo A-B01/02 rồi A-B03. [Schematic](reference_circuits.md) · [Mô hình và FAIL](06_simulation_summary.md) |
| V2-03 | BLOCKING_MANUFACTURING cho 5 V standalone. D-V2-10 dùng lab; MT3608 CONDITIONAL, ripple mô hình FAIL; ngưỡng pin analog chưa chốt | Codex-C / kỹ sư / D | Đo ripple/PCM PSD, load step, startup, backfeed, thermal và sweep ngưỡng 4,05/4,25 V theo ca thử (MODEL_SIM). [Nguồn](09_power_budget.md) |
| V2-04 | AP2112 CONDITIONAL; SIM02 RC ramp 50 ms FAIL; C07 reset loop PENDING_HARDWARE | Kỹ sư / Codex-D | T01 ghi VIN/3V3/EN, dòng/nhiệt, rebound, BOR và log; quyết định UVLO/latch nếu cần. |
| V2-05 | PROVISIONAL / PENDING_HARDWARE: G0, seal, port alignment, chiều dài ống thực | Owner / Codex-E | Đo mẫu, chụp lắp, kiểm rò, lực giữ và độ lặp, cập nhật CAD/ICD theo mismatch. |
| V2-06 | Hai preset có FIRMWARE_BUILD, S01–S04 SYNTHETIC_TEST. Raw/LA digital và analog, gain/ID/calibration và G2/G3 PENDING_HARDWARE | D / owner / B | Flash, lưu hash và trace cùng raw, kiểm mẫu trái dấu và ADC scale. Thu A/B cùng nguồn kích/lực/lắp và budget uncertainty. [Firmware](12_firmware_handoff.md) · [Bench](13_bench_phantom_test.md) |
| V2-07 | `PENDING_INSTRUCTOR_CONFIRMATION`: số cảm biến, yêu cầu đồng thời, module và DevKit | Owner / giảng viên | Xin xác nhận điều kiện học phần; giữ WROOM fixture hàn sẵn cho bench nếu DevKit bị hạn chế. |
| V2-08 | HANDOFF_DRAFT: review chéo và tiếp nhận của kỹ sư | Coordinator / kỹ sư | Review nguồn, chân/rail, CAD, phép đo, issue và checklist phát hành, rồi ghi người review, ngày và revision. |

## Điểm mở V1 tiếp tục theo dõi

| ID | Câu hỏi / rủi ro | Bằng chứng để đóng | Phụ trách |
|---|---|---|---|
| Q01 | D35 dùng RC 10 kΩ/1 µF + SW2. SIM02 RC-only FAIL ở ramp 50 ms. Ramp VIN và 3V3 thực có giữ đủ timing EN theo nhiệt, tải và sai số tụ? | Trace VIN/3V3/EN ở T01, chạy ramp nhanh/chậm và power-cycle theo RST-02. | Điện + power-reset |
| Q02 | Brownout nội danh định 2,98 V hoạt động ra sao khi nguồn sụt ngắn hoặc hồi áp? Nạp USB, BOOT/RESET tay và UART0 có phục hồi? | Trace 3V3/EN, log boot/reset và nạp, thử hai chiều cắm USB ở T01. | Điện + firmware |
| Q03 | SIM05 Rev.B có 117 PASS / 7 FAIL nhiệt / 168 OUT. Pack thật có giữ VIN ≥3,8 V ở mức dòng và thời lượng xung đã chọn? | So áp đầu pack, VIN, 3V3 và dòng lúc khởi động, thu, chuyển AA/OFF/USB và dừng/lưu dữ liệu. [SIM05 Rev.B](../../reports/handoff/wave3_power-reset.md) | Điện + power-reset |
| Q04 | AP2112 CONDITIONAL. Bảy case nhiệt cao tới 168,081 °C ước lượng. Dòng liên tục có thể công bố bao nhiêu theo VIN/TA và copper/vỏ thực? | Đo dòng, nhiệt, quá độ tải và ổn định vòng tại T01. Dùng behavioral cho DC/dropout/nhiệt theo D31. [Giới hạn nhiệt AP2112](../../reports/handoff/wave3_power-budget.md) | Điện |
| Q05 | Với D32, sai số quy về VIN quanh 4,0/4,1 V là bao nhiêu? ADC có giữ ≤1,4 V trong cửa sổ startup, chịu unpowered state và phản ánh sụt xung? Firmware nhận biết AA, flush và giữ dừng qua rebound/reboot bằng cách nào? | Ngân sách C07 mới, DMM + scope VIN/ADC/EN, hiệu chuẩn, log và dữ liệu thu pin yếu. Kiểm config 160/51 kΩ và biên D31, kiểm resume/re-arm. | Điện + firmware |
| Q06 | Q1/R25, J1 XH 2P, SW1 MTS-103 và U5 tại J3 đã có trong schematic. Mẫu thực có đúng cực tính, break-before-make, rating DC và giới hạn backfeed khi OFF? | Kiểm mating và mapping chân, đo hai chiều USB ↔ pack, thử D±/UART gây cấp ngược. Kiểm shield J3 về GND và J4 có ba chân GND/TX/RX. | Điện |
| Q07 | Breakout INMP441 có pinout, decoupling, L/R, CHIPEN và pulldown nào? Rail 3V3 chung có đủ margin ở phía trên 3,3 V theo điều kiện đặc tính và dưới tuyệt đối 3,63 V? Chiều dài dây và R damping cuối? | Ảnh/mẫu/in 1:1, đo VDD/mức logic tại mic, scope min/max I²S ở T02 và trace T03. Dùng G2 phantom cho mọi quyết định đổi cảm biến. | Điện + cơ khí + firmware |
| Q08 | Pin map N8R8, bản PCB, stackup USB, ground return, vùng anten và cơ khí FT-801 có vừa vỏ/bộ gá? | Review pad/pitch, sample fit, danh tính module, cáp, hướng lỗ mic và keep-out theo vỏ/pin. | Điện + cơ khí |
| Q09 | Firmware BUILD_PASS. Flash, proof B1 và đường xuất PCM16 trên fixture vẫn PENDING_HARDWARE. | Handoff bench-fw, hash binary/config, proof trace gắn đúng raw từng run, log T02/T03. | Firmware + coordinator |
| Q10 | U5 USBLC6-2SC6: sơ đồ chức năng ST tr.1 khớp I/O1 1/6, I/O2 3/4, GND 2 và VBUS 5 trong netlist. Fit/orientation trên mẫu còn PENDING_HARDWARE. | Đối chiếu marking, package, pin 1 và flow-through trên mẫu, rồi kỹ sư review ESD/return. | Kỹ sư + sourcing |
| Q11 | **Đã đóng 2026-11-29:** chú thích sheet 06 và mặc định `c07_budget_d32.py` đã đổi sang chờ 30 ms (D36); ERC 0, netlist PASS. | — | Coordinator |

Q03/Q04 bao quát dropout, PSRR, ổn định vòng và điều kiện nhiệt, Q05 bao quát sai số D36 và vòng reset C07. T01–T07 và G0–G4 cần mẫu, fixture và bằng chứng gốc. [Bàn giao V1](../HANDOFF_V1.md) · [Bằng chứng Wave 1](../../reports/handoff/wave1_ltspice.md) · [Handoff BOM và D35](../../reports/handoff/wave3_bom-fix.md)
