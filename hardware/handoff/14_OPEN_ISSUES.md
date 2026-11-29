# Điểm mở khi review phần cứng

**HANDOFF_DRAFT · CONDITIONAL_ELECTRICAL.** Theo dõi điều kiện chốt main V3, lắp B2, thu USB và ký phiếu 16. [Gate phát hành](15_release_checklist.md) · [Spec §13](../../docs/design/MASTER_PROMPT_MECH_V3.md#13-gate-và-tiêu-chí-dừng)

## Điểm mở và điều kiện đóng

| ID | Trạng thái / vấn đề | Owner | Việc tiếp theo và điều kiện đóng |
|---|---|---|---|
| HW-01 | ICS-40730 và flex EOL theo PCN-000772. PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH cho mic và carrier | Codex-A / owner | Duyệt ngoại lệ nguồn, xác nhận lô/marking, giao/DOA và carrier bottom-port; làm G0 khi có mẫu. [Sourcing](sourcing_vn.md) |
| HW-02 | AFE/ADC A1 `CONDITIONAL`: ICS-40730 OUT+ → MCP6022-I/SN gain 10× trên 5 V → PCM1808PWR VCC 5 V/VDD 3,3 V. Strap A1 và kết nối độc lập GPIO21 đã đối chiếu bằng netlist. Noise, PSRR, gain, headroom và fit `PENDING_HARDWARE`. | Codex-C / Codex-D / owner | Kiểm harness/rail theo ICD, chạy A-B01/02 rồi A-B03 khi có mẫu. [Kiểm schematic dual](../../reports/handoff/v3_m2-sch-dual.md) · [Schematic](reference_circuits.md) · [Mô hình và FAIL](06_simulation_summary.md) |
| HW-03 / CR04 | `BLOCKED` cho chốt layout nguồn 5 V standalone. Main tham chiếu nhận 5 V lab qua MAIN.J6 theo D-V2-10. MT3608 `CONDITIONAL`, có ca ripple mô hình `FAIL`. Ngưỡng pin analog còn mở. | Codex-C / kỹ sư / Codex-D | Kỹ sư xác nhận phạm vi biến thể lab qua MAIN.J6. Với standalone, C giao schematic, footprint, envelope, đường hồi và tiêu chí ripple/sụt tải. Đo startup, backfeed, nhiệt, PSD và kiểm VCC PCM1808 4,5–5,5 V tại chân IC dưới tải. D kiểm ngưỡng pin analog 4,05/4,25 V theo ca thử trước khi đề xuất chốt. [Nguồn](09_power_budget.md) · [TI SLES177B mục 6.3 và 9](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| HW-04 | AP2112 `CONDITIONAL` về nhiệt/dropout; SIM02 RC ramp 50 ms `FAIL`; C07 reset loop `PENDING_HARDWARE` | Kỹ sư / Codex-D | T01 ghi VIN/3V3/EN, dòng/nhiệt, load step, rebound, BOR và log. Kỹ sư chọn giải pháp nguồn/reset cuối và cân nhắc UVLO/latch. [Nguồn](09_power_budget.md) · [SIM02/SIM05](06_simulation_summary.md) |
| HW-05 | `PENDING_HARDWARE`: G0, độ kín, tâm lỗ âm, chiều dài ống thực | Owner / Codex-E | Đo mẫu, chụp lắp, kiểm rò, lực giữ và độ lặp, cập nhật CAD/ICD theo sai khác. [Phiếu G0](../../mechanical/adapter/measurement_guide.md) |
| HW-06 | Preset fixture và main có FIRMWARE_BUILD; S01–S04 và kiểm USB host thuộc SYNTHETIC_TEST. Raw/LA digital và analog, gain/ID/calibration và G2/G3 PENDING_HARDWARE | D / owner / B | Flash, lưu hash và trace cùng raw, kiểm mẫu trái dấu và ADC scale. Thu A/B cùng nguồn kích/lực/lắp và budget uncertainty. [Firmware](12_firmware_handoff.md) · [Bench](13_bench_phantom_test.md) |
| HW-07 | `PENDING_INSTRUCTOR_CONFIRMATION`: số cảm biến, yêu cầu đồng thời, module và DevKit | Owner / giảng viên | Xin xác nhận điều kiện học phần; giữ WROOM fixture hàn sẵn cho bench nếu DevKit bị hạn chế. BOM và cấu hình V3 theo quyết định owner. |
| HW-08 | `BLOCKED`: chờ kỹ sư review và xác nhận tiếp nhận main V3/A1, ICD, firmware và phạm vi fixture. | Codex-C / coordinator / kỹ sư | Ghi người, ngày và phạm vi tiếp nhận trên SHA tích hợp cuối. Kiểm fixture hai rail trên mẫu trước A-B01. [Kiểm schematic dual](../../reports/handoff/v3_m2-sch-dual.md) · [Điều kiện tiếp nhận](15_release_checklist.md) |
| HW-09 | PENDING_HARDWARE: GPIO21 tại U1.23/TP10, skew/ringing trên BCLK/WS và độ trễ hai đường capture. | C / D / kỹ sư | Đo hai phía MAIN.R28 qua bật/reset, BCLK/WS tại cả hai tải, MCLK tại PCM1808 và hai DIN. So setup/hold, marker offset/drift và giữ trace. [Clock](10_pcb_constraints.md) · [Kiểm firmware](../../docs/design/fw/dual_gpio_clock.md) |
| HW-10 | PENDING_HARDWARE / PENDING_COUPON: hai bó dây và độ kín từng port B2. | E / owner / kỹ sư | Đo hai bó đồng thời, khoảng rút phích và strain relief, đo rò riêng mỗi port và thử coupon. [Đầu nối](11_connector_mechanical.md) · [Gate adapter](../../mechanical/adapter/release_checklist.md) |
| HW-11 | PENDING_HARDWARE: USB I2S5 trên board, VBAT và epoch dual. | D / kỹ sư | Thu hai raw theo cùng epoch, kiểm sensor ID, END, CRC, gap/drop, DMA/USB overflow và alignment. Giữ ca backpressure FAIL từ kiểm host. [USB raw](../../docs/design/fw/dual_usb_capture.md) · [Run USB](../../reports/handoff/v3_m2-fw-sink.md) |

## Phát hiện đọc nguội cần kỹ sư xử lý

| ID | Trạng thái / vấn đề | Owner | Việc tiếp theo và điều kiện đóng |
|---|---|---|---|
| CR11 | `PENDING_HARDWARE`. G0 còn thiếu mẫu HS1271V, ICS-40730/carrier, kích thước lỗ âm/gioăng, bao linh kiện và hướng cắm. | Codex-E / Codex-A / kỹ sư | Sau G0, phát bản giao diện ghi tâm lỗ âm, mặt ép gioăng, bao hai mặt PCB, vùng cấm linh kiện, stencil và hướng pin 1. Chốt header A1.J1 hay hàn dây trực tiếp trước khi khóa bao kích thước. [Phiếu G0](../../mechanical/adapter/measurement_guide.md) · [TDK DS-000139 Rev. 1.1 tr. 11–13, Hình 8–11](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) |
| CR12 | D-V2-21 đã áp vào schematic/BOM A1. C2/C7 dùng TDK C2012X7R1E225K125AB, C10/C12/C14 dùng Nichicon UWT1C100MCL1GB. `PENDING_PROCUREMENT`, LCSC ngoại lệ chờ duyệt. Pad 0805 và stencil chờ kỹ sư duyệt. | Owner / Codex-A / Codex-C / kỹ sư | Xác minh giá, MOQ, tồn và giao trước khi duyệt nguồn. So pad reflow 0805 với khuyến nghị TDK. Đo Ceff C2/C7 ≥1,1 µF tại bias làm việc và kiểm cực UWT trên mẫu. Đối chiếu 14 pad đo với BOM CAD và ICD, ghi mặt tiếp cận và đường hồi probe. [Chọn tụ](../../docs/design/afe/cap_selection.md) · [BOM](07_bom.csv) · [Điểm đo ICD](08_pin_map_icd.md#dây-trình-tự-lắp-và-điểm-đo) |
| CR15 | `CONDITIONAL`. MAIN.J1 (AA) và MAIN.J6 (5 V lab) dùng cùng JST XH 2P, có thể cắm chéo. Netlist và BOM cùng ghi `B2B-XH-A(LF)(SN)` theo D-V2-18 (`2c08dc0`). | Codex-C / Codex-E / kỹ sư | Ghi silkscreen và nhãn hai đầu dây `AA` / `5 V LAB`, phân biệt màu dây. Nếu cần chặn cắm chéo bằng cơ khí, đánh giá họ giắc khác hoặc khác số chân theo envelope rồi duyệt cập nhật CAD/BOM/ICD. Xác minh lắp thử, cực tính và khả năng cắm chéo trước khi chốt. [Đầu nối](11_connector_mechanical.md#phân-biệt-đầu-nguồn-main) · [JST XH tr. 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) |

## D-V2-25 · Cắm ngược J6 khi rail còn điện

**CONDITIONAL · MODEL_SIM; owner: kỹ sư + coordinator.** PWR_SIM05V_05 nối −5,00 V khi rail còn 4,90 V, F1 5 Ω, Q2 120 mΩ, dây vòng 1 Ω, R nguồn 0,2 Ω. CC tức thời 30/100 mA chỉ giới hạn nhánh điều khiển; tụ đầu ra nguồn giả định 100 µF/ESR 0,1 Ω vẫn gây đỉnh ngược kênh Q2 **1,592/1,593 A**. Với CC 30 mA, năng lượng tiêu tán proxy Q2 **17,03 µJ**, F1 **294,7 µJ** trong cửa sổ đến 20 ms; không suy SOA/trip từ số này. Không có tụ nguồn, đỉnh kênh gần **30/100 mA**. Rail thấp nhất ca 100 µF khoảng **+0,0351 V**, thời gian rail âm **0 ms** trong proxy; clamp IC/3V3/I²S chưa có model, không kết luận IC thật an toàn. PCM1808 tr.4 quy định VCC ≥−0,3 V; MCP6022 tr.3 không công bố minimum nguồn tương tự.

| Đề xuất, chưa sửa schematic | Số mô hình / điều kiện đóng |
|---|---|
| Q2 + Schottky nối tiếp | 5V_ANA đáy **4,373 V** tại nguồn 4,75 V, VF giả định 0,25 V: **FAIL** mức hoạt động PCM1808 4,50 V. Có thể đánh giá fixture 5,00 V (đáy 4,623 V) sau đo VF/nhiệt/leakage; SS14 generic có listing, exact hãng/lô còn `PENDING_PROCUREMENT`. |
| LM66100 thay Q2, CE=VOUT | Đáy đúng cực **4,624 V** tại 4,75 V; đỉnh ngược vẫn **1,592 A** với tụ nguồn 100 µF trước khi proxy trễ 2 µs ngắt. Năng lượng phần tử proxy **0,716 µJ**; **CONDITIONAL**, cần model/trace RPP dưới dải hoạt động, max tOFF, leakage ở chênh gần 10 V và CIN cục bộ. LCSC là ngoại lệ nguồn mua chờ owner; chưa chốt BOM. |
| Q2 + Zener 5,6 V + bleeder 1 kΩ | Đỉnh vẫn **1,592 A**: **FAIL** sửa cơ chế chặn ngược. Đáy đúng cực **4,595 V** tại nguồn 4,75 V; bleeder khoảng 25 mW tại 5 V. Không dùng riêng phương án này để đóng lỗi. |

Giữ FT-2R CC 30 mA, khóa/nhãn/màu dây D-V2-18, tắt cả nguồn và đo xác nhận rail đã xả trước khi thay dây. Kỹ sư xác định COUT/ESR/vòng CC của nguồn thật bằng tải giả khi cartridge rời; chọn giải pháp cuối sau kiểm xung/nhiệt và backfeed. [Handoff, bảng đầy đủ, giá/nguồn và tự kiểm](../../reports/handoff/v2_w2-hot-reverse.md). Mọi thử phần cứng `PENDING_HARDWARE`; schematic/BOM hiện hành giữ nguyên.

## Đối chiếu nguồn và hồ sơ kiểm

Với FT-801, No.Y-05 có ID danh nghĩa 4 mm, dài 60 cm theo PDF tr. 1. Kích thước mẫu và fit còn PENDING_HARDWARE. Kiểm marking/pin 1 U5 theo ST DS4260 Rev. 7 tr. 1. Flex ICS-40730 đối chiếu AN-000012 Rev. 1.4, tr. 1 Hình 1/5, Bảng 1–2 và tr. 2 Hình 9. Audit trích dẫn run `20261128T182349Z_V2-W5A_citations` giữ CONDITIONAL trong phạm vi snapshot. [Thông số FT-801](../../mechanical/references/ft801_verified_specs.md) · [Run audit](../../reports/handoff/v2_w5-audit-open.md) · [Hồ sơ nguồn](../../docs/design/sourcing/source_audit.md)

F1 giữ tiêu chí R ≤3,5 Ω tại 25 °C và ≤5 Ω tại 60 °C. RXEF050 là dự phòng fixture rời sau xác minh hãng/lô. LCSC C210358 là ngoại lệ chờ duyệt. Đo R F1 và inrush trước A-B01. [Tiêu chí F1](../../docs/design/power/f1_selection.md) · [Run LTspice](../../reports/handoff/v2_w2-pwr-5v-sim.md)

## Điểm mở nguồn, reset và bring-up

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
| Q11 | **Đã đóng 2026-11-29:** `17fb512` sửa chú thích sheet 06, `c2e9701` đặt mặc định `c07_budget_d32.py` chờ 30 ms (D36). | Run `20261128T181439Z_HW_SCH_rc_reset` kiểm ERC và netlist. | Coordinator |

Q03/Q04 bao quát dropout, PSRR, ổn định vòng và điều kiện nhiệt, Q05 bao quát sai số D36 và vòng reset C07. T01–T07 và G0–G4 cần mẫu, fixture và bằng chứng gốc. [Mạch tham chiếu](reference_circuits.md) · [Bằng chứng Wave 1](../../reports/handoff/wave1_ltspice.md) · [Handoff BOM và D35](../../reports/handoff/wave3_bom-fix.md)
