# Điểm mở khi review phần cứng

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
| Q09 | Firmware build/flash, proof B1 và đường xuất PCM16 đã hoàn tất trên revision nào? | Handoff bench-fw, hash binary/config, proof trace gắn đúng raw từng run, log T02/T03. | Firmware + coordinator |

T01–T06 cần mẫu, fixture và bằng chứng gốc cho từng phép đo. [Bằng chứng Wave 1](../../reports/handoff/wave1_ltspice.md) · [Handoff BOM và D35](../../reports/handoff/wave3_bom-fix.md)
