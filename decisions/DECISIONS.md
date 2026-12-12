# Nhật ký quyết định

| ID | Quyết định | Nguồn/trạng thái |
|---|---|---|
| D09 | MATLAB, Python và LTspice là bộ công cụ mô phỏng. Python chính, MATLAB đối chiếu và LTspice mô hình điện | Chỉ đạo phiên thiết lập |
| D10 | Phase 1 bắt đầu kiểm tra cảm biến và chuẩn bị mô phỏng. Giữ các gate G0–G4 của đề bài | Chỉ đạo phiên thiết lập |
| D11 | Dùng nhóm ID SIM01–06 cho điện và DSP01–07 cho cảm biến/DSP, có bảng đối chiếu ID cũ | Áp dụng bảng mới người dùng gửi |
| D12 | SIM05 khảo sát chọn nguồn 3×AA alkaline/USB và giới hạn pin của V1 | Bám mục 6.4 của đề bài. Mạch sạc thuộc phạm vi nâng cấp nếu baseline pin đổi |
| D13 | OMES pin theo commit và giữ ở khu tham khảo | Xác minh từ bản clone, chưa dùng code upstream trong source của dự án |
| D14 | Dạng đầu ra mặc định là CSV, PNG, PDF vector và run manifest. Dùng đầu ra số hóa từ Fig.5 kèm provenance khi task DSP01 triển khai | Quy ước Phase 1 để so sánh mô hình và đo đạc |

Các quyết định D01–D08 nằm trong mục 13 của đề bài. Mốc 16 kHz, một kênh trái, INMP441 ưu tiên và ESP32-S3-WROOM-1-N8R8 dự kiến theo đề bài. Xác nhận mẫu và G0 trước khi đóng pin map/footprint.

## Wave 3 (2026-11-28, người dùng chốt)

| ID | Quyết định | Nguồn/trạng thái |
|---|---|---|
| D15 | Giữ kiến trúc INMP441 + ESP32-S3-WROOM, Fs 16 kHz, FT-801, PCB tự thiết kế; BLE/APP ở phase cuối | Người dùng, sau kết quả wave 1–2 |
| D16 | SIM02 FAIL → thêm IC voltage supervisor (ứng viên TLV803EA30DBZR, MAX803T, MCP130-315), RESET open-drain → EN | Chờ C01 xác minh suffix/pinout/nguồn mua |
| D17 | SIM05 FAIL → giữ 3×AA alkaline + AP2112K-3.3 cho V1, giới hạn VIN ≥ 3.8 V khi có tải; cảnh báo ~3.9 V, dừng thu 3.8 V (sơ bộ) | Ngưỡng PROVISIONAL, chờ SIM05 Rev.B và đo |
| D18 | Mất ~77% năng lượng 20–60 Hz (a0001, MODEL_SIM) chưa đủ để đổi cảm biến; electret chỉ là dự phòng theo G2 phantom | Chờ T04–T06 |
| D19 | Không dùng profile `.codex-E`; phần Hardware System Design giao profile default | Chỉ đạo người dùng |
| D20 | Bỏ R03 khỏi danh mục cần tải; R02 và bản IEEE R04 do người dùng cung cấp tại `references/papers/` | Người dùng |
| D21 | Schematic/PCB do kỹ sư phần cứng có kinh nghiệm thực hiện. Nhóm hiện tại dừng ở gói bàn giao `hardware/handoff/` (yêu cầu, pin map, mạch tham khảo, BOM ứng viên, test point, câu hỏi mở) | Người dùng, 2026-11-28 |
| D22 | Supervisor đổi sang MAX809T theo đề xuất người dùng (ngõ ra push-pull, cần kiểm cách nối với nút reset/auto-program). AP2112K-3.3TRG1 có bán trên Shopee. Nguồn mua ưu tiên: hshop.vn, thegioiic.com, icdayroi.com, Shopee | Người dùng, 2026-11-28; chờ xác minh datasheet và LTspice |
| D23 | Cầu chia ADC đo pin: 120 kΩ / 47 kΩ (1%) + 100 nF, lấy sau công tắc tại đầu vào LDO; ADC1, atten 6 dB, calibration curve-fitting, chờ ≥ 20 ms trước khi đọc | Người dùng; cần kiểm settling/sai số thực tế |
| D24 | Ngưỡng pin (đo đã hiệu chuẩn): > 4.0 V bình thường, 3.9–4.0 V cảnh báo, < 3.9 V dừng thu; giới hạn vật lý sơ bộ 3.8 V tại VIN AP2112 khi có tải. Nếu tổng sai số > 0.1 V thì tăng biên hoặc hiệu chuẩn từng board | Người dùng, PROVISIONAL |
| D25 | AP2112K-3.3 giữ ở trạng thái CONDITIONAL; tắt Wi-Fi (chỉ BLE); bàn giao giới hạn dòng liên tục theo VIN/T_A (θJA 184 °C/W SOT-25) và yêu cầu đo dòng đỉnh/trung bình/nhiệt cho kỹ sư phần cứng | Người dùng |
| D26 | Pin yếu: firmware kiểm pin khi khởi động, chỉ thu khi đủ nguồn, dừng khi yếu, không tự thu lại; ngắt nguồn hoàn toàn (UVLO/latch) là việc phần cứng nếu cần. C07 = PENDING_HARDWARE | Người dùng |
| D27 | Breakout INMP441 tham chiếu: Hshop SKU HS1271V (https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone); kích thước/pinout xác nhận trên mẫu thật, CAD giữ PROVISIONAL | Người dùng |
| D28 | Pin map sơ bộ: I²S SCK GPIO4, WS GPIO5, SD GPIO6; VBAT ADC GPIO1 (ADC1_CH0); USB D−/D+ GPIO19/20; UART0 console 43/44; stream UART1 TX GPIO17 (giữ theo firmware); BOOT GPIO0; INMP441 L/R → GND. Tránh GPIO0/3/45/46 và GPIO35–37 (N8R8 Octal PSRAM) | Người dùng + firmware hiện tại |
| D29 | Không thêm IC mới vào BOM khi chưa cần hoặc chưa xác nhận được nguồn mua; supervisor thay MAX809T phải có bán thật ở Hshop/icdayroi/thegioiic | Người dùng |
| D30 | Supervisor: mạch ghép TL431 + LM393 (linh kiện có ở shop VN), thay MAX809T; cần chỉnh/kiểm ngưỡng, hysteresis, nhiệt và power-up chậm. Ưu tiên model SPICE hãng (TI TL431/LM393) khi mô phỏng | Người dùng chọn, 2026-11-28 |
| D31 | Thay ngưỡng D24: dừng thu < 4.0 V, cảnh báo 4.0–4.1 V, bình thường > 4.1 V (biên 0.2 V so 3.8 V) vì ngân sách sai số ADC bảo thủ 127–130 mV > 0.1 V. Behavioral model AP2112 chấp nhận cho DC/dropout/nhiệt; quá độ tải và ổn định vòng chờ T01 | Người dùng, 2026-11-28; nguồn `hardware/schematic/reset_power_notes/C07_adc_error_budget.md` |
| D32 | Thay D23: cầu chia VBAT **160 kΩ / 51 kΩ 1 %** + 100 nF (tỉ số 0.2417) để V_ADC ≤ 1.4 V trong 5 ms đầu khởi động theo Espressif (mục ADC, schematic checklist) — worst-case 1 % tại VIN 5.5 V ≈ 1.35 V. 120k/47k vi phạm ở chế độ USB. Ngưỡng D31 giữ nguyên; ngân sách sai số ADC cần tính lại theo tỉ số mới | Người dùng chọn (a), 2026-11-28 |
| D33 | Bảo vệ đầu vào: Q1 AO3401A (P-MOSFET, cổng qua R25 10 kΩ xuống GND) chống lắp ngược pin 3×AA; U5 USBLC6-2SC6 ESD cho D+/D−/VBUS sát J3. Backfeed USB↔pin do SW1 break-before-make chặn, không thêm diode để giữ headroom 3.8 V. Linh kiện có ở icdayroi/thegioiic (D29) | Coordinator thực hiện theo yêu cầu người dùng, 2026-11-28; ERC 0, netlist 33 net PASS |
| D34 | Sửa theo review schematic D (D02/D04/D08) và BOM-01: header UART0 J4 chỉ còn GND/TX/RX (bỏ chân 3V3 để USB-TTL không cấp ngược rail); shield USB-C S1 nối GND; mọi linh kiện có footprint KiCad (R/C 0603, tụ ≥ 4.7 µF 0805, J1 JST-XH 2P, J3 GCT USB4105, header 2.54 mm, nút 6×6, trimmer 3296W, TP pad 1.5 mm); SW1 = công tắc gạt MTS-103 ON-OFF-ON nối dây 3 pad. Footprint là PROVISIONAL cho kỹ sư layout | Coordinator, 2026-11-28; ERC 0, netlist PASS, 62/62 dòng BOM có footprint |
| D35 | Thay D30: bỏ supervisor rời TL431 + LM393 (SIM02 Rev.D bằng model TI + review D01: EN nhả sớm khi comparator/chuẩn áp thiếu nguồn, biên −348 ms ở ramp 500 ms; tụ định thời 1 µF không bắt được sụt 2,9 V/2 ms). Reset = **RC 10 kΩ / 1 µF** trên EN theo Espressif + nút RESET + **brownout nội ESP32-S3 mức 2,98 V** (`CONFIG_ESP_BROWNOUT_DET_LVL_SEL_3`, BUILD_PASS). Rủi ro còn lại: nguồn tăng chậm (SIM02 RC-only FAIL ramp 50 ms) — đo ramp VIN/3V3/EN ở T01 | Người dùng chọn, 2026-11-28 |
| D36 | Ngân sách sai số VBAT tính lại cho D32 (160k/51k) và D31: overread tĩnh 110,4 mV, bound bảo thủ 117,1 mV tại 4,0 V khi chờ 30 ms — trong biên 200 mV. Firmware `CAPTURE_VBAT_SETTLE_MS` 20 → **30 ms** (chờ 20 ms cho bound 166,5 mV). DERIVED, chưa đo | Coordinator theo yêu cầu người dùng, 2026-11-28; `c07_budget_d32.py`, BUILD_PASS, test 54/54 |

## V2 dual-path (2026-11-29, đề xuất Wave 0 — chi tiết `docs/design/02_decision_register.md`)

| ID | Quyết định | Trạng thái |
|---|---|---|
| D-V2-01 | Hai nhánh: INMP441 I²S + ICS-40730 analog; ESP32-S3-WROOM-1-N8R8; FT-801 | DESIGN_ASSUMPTION; số cảm biến/thu đồng thời PENDING_INSTRUCTOR_CONFIRMATION |
| D-V2-02 | Thay cartridge khi tắt nguồn, một nhánh mỗi lần; không hot-swap, không nối hai SD | DESIGN_ASSUMPTION |
| D-V2-03 | Raw native + metadata → mono 16 kHz → DSP → PCM16; cùng chuẩn hiệu chuẩn cho A/B | DESIGN_ASSUMPTION |
| D-V2-04 | Nguồn mua Hshop → Linh Kiện Đây Rồi → Shopee VN, exact MPN | Gate A |
| D-V2-05 | AFE/ADC: so A1/A2/A3; MCLK ứng viên GPIO8/GPIO18 (chưa freeze) | CONDITIONAL, chờ Gate C1 |
| D-V2-06 | Giữ AP2112 + RC/brownout + D31–D36; power tree riêng cho analog (5 V nếu ADC cần) | CONDITIONAL |
| D-V2-07 | Adapter V2: đế chung + cartridge riêng; barb Ø5 mm tham chiếu | DESIGN_ASSUMPTION, G0 pending |
| D-V2-08 | AFE primary: A1 — ICS-40730 OUT+ → MCP6022 gain 10× → PCM1808 (5 V analog / 3,3 V digital); coupling Cin/Cout 2,2 µF (hiệu dụng ≥ 1,1 µF). Gain 20×/40× clip ở 110 dB SPL (giữ FAIL). Cross-check độc lập (default) khớp | CONDITIONAL — Gate C1; noise thực, PSRR, 5 V, sourcing còn mở |
| D-V2-09 | MCLK PCM1808 = **GPIO8** (256 Fs = 4,096 MHz), FMT/MD0/MD1 = 0/0/0, PCM1808 slave; BCLK/WS/DIN giữ GPIO4/5/6 | Coordinator chốt: firmware Gate D và ICD đã dùng GPIO8; CONDITIONAL đến khi đo scope/LA |
| D-V2-10 | Nguồn analog: bench dùng nguồn lab 3,30 V + 5,00 V (5 V cho PCM1808 VCC + MCP6022, ~14,2 mA DC). Pin: MT3608 boost + LC damping là CONDITIONAL (ripple mô hình 18,8 mVpp ở ca 2 kHz > mốc 1 mVpp). Ngưỡng dừng **chế độ analog** chưa chốt: 4,00 V thiếu biên ở 22/24 kịch bản → mốc thử 4,05 V / 4,25 V chờ trace; ngưỡng digital D31 giữ nguyên | CONDITIONAL — `docs/design/power/power_tree.md` |
| D-V2-11 | Firmware PCM1808: stream `I2S3` (header 64 byte, có `settling_discarded_samples`), bật MCLK GPIO8 trước RX, bỏ mặc định 3500 ms (219 block = 56.064 mẫu), gain metadata 20000 milli-dB (10×), kênh VINL/slot 0 | FIRMWARE_BUILD; settling thực đo ở A-B02/A-B03 |
| D-V2-12 | Main V2: thêm sheet `08_Cartridge_V2` với J_CART JST XH 8 chân (1 3V3_CART, 2 GND_PWR, 3 BCLK GPIO4, 4 WS GPIO5, 5 GND_IO, 6 DIN GPIO6, 7 MCLK GPIO8, 8 5V_ANA); 5 V lab vào J6 → F1 (100 mA ban đầu, thay bởi D-V2-16) → Q2 AO3401A chống ngược cực → 5V_ANA; strap PCM1808 MD0/MD1/FMT qua 10 kΩ xuống DGND (review D F02/F04) | TOOL_CHECK (ERC 0, 25 net V1 giữ nguyên); bench PENDING_HARDWARE |
| D-V2-15 | Fixture bench: J_CART ↔ J1 nối 1:1 là sơ đồ duy nhất; kiểm continuity/cách ly khi tắt nguồn và đo điện áp từng hốc khi cartridge rời trước khi cấp điện; 5 V chỉ ở chân 8 | Theo review D F01 + review A; bắt buộc trước A-B01 |
| D-V2-16 | F1 đường 5V_ANA đổi từ PTC 100 mA (~15 Ω, làm VCC PCM1808 < 4,50 V ở xung khi lab 4,75 V) sang **Bourns MF-NSMF020X-2 (1206, hold 200 mA)**; tiêu chí R ≤ 3,5 Ω @25 °C, ≤ 5 Ω @60 °C; dự phòng fixture RXEF050 THT (IC Đây Rồi). FT-2R giữ 5,00 V / giới hạn 30 mA, bảo vệ chập dựa vào giới hạn dòng nguồn lab | MODEL_SIM (`docs/design/power/f1_selection.md`, góc nóng 4,636 V xung); nguồn mua PENDING_PROCUREMENT; R nóng PENDING_HARDWARE |
| D-V2-17 | Firmware: Kconfig `CAPTURE_VBAT_BENCH_BYPASS` (mặc định n) + preset `sdkconfig.defaults.bench_ft2r` cho fixture FT-2R cấp 3,30 V vào TP2; khi bật vẫn đo VBAT, cảnh báo UART0, ghi `vbat_bypass=1`/`vbat_mv` vào header I2S4 (parser đọc I2S1–I2S4). Chỉ dùng với nguồn lab giới hạn dòng | FIRMWARE_BUILD 3/3 preset, SYNTHETIC_TEST 54/54 ×2 + 14/14 bypass; thu thật PENDING_HARDWARE |
| D-V2-18 | MAIN.J1 (pin AA) và MAIN.J6 (5 V lab) đồng bộ MPN `B2B-XH-A(LF)(SN)` với BOM; chống cắm nhầm bằng nhãn silkscreen "AA" / "5 V LAB" + màu dây khác nhau; chặn cơ khí (boss/khác số chân) để kỹ sư chốt (14_OPEN_ISSUES CR15) | TOOL_CHECK (ERC 0/0, netlist 30 net không đổi); CONDITIONAL |
| D-V2-20 | Thêm R nối tiếp 0 Ω (thử 22–33 Ω, DESIGN_ASSUMPTION) trên MCLK sát GPIO8 (main) và DOUT sát PCM1808 U3.9 (A1), cùng kiểu R2/R3 BCLK/WS — cho kỹ sư chỉnh ringing/EMI mà không đổi net giao diện (cold-read CR07) | Đề xuất coordinator; áp dụng bởi gói w4-series-r |
| D-V2-21 | Đề xuất MPN tụ A1: C2/C7 TDK C2012X7R1E225K125AB (X7R 25 V 0805, Ceff ≈ 1,60 µF @V_DC); C10/C12/C14 Nichicon UWT1C100MCL1GB (10 µF/16 V, Ø4×5,4). Chưa áp vào BOM/schematic | DERIVED (`docs/design/afe/cap_selection.md`); PENDING_PROCUREMENT; pad 0805 cần kỹ sư duyệt |
| D-V2-13 | Hợp đồng harness V2: circuit 1:1 MAIN.J7 (J_CART) ↔ A1.J1 tại baseline KiCad là nguồn sự thật duy nhất (đề xuất `v2_w5-review-bench`) — gộp vào D-V2-15 | Xem D-V2-15 |
| D-V2-14 | Tổng hợp review D: J2 chỉ cho fixture V1, cấm gắn đồng thời J2 và J7; strap 10 kΩ; 5V_ANA chỉ qua J6/F1/Q2, không lấy từ USB/VBAT thô — đã thực hiện qua D-V2-12/15/16 | Xem D-V2-12/15/16 |
| D-V2-19 | Năm README thư mục (`hardware/`, `simulation/`, `docs/`, `dsp/`, `scripts/`) là điểm vào theo thư mục; `hardware/HANDOFF.md` là điểm vào cho kỹ sư | TOOL_CHECK (link checker 31 link mới PASS) |
| D-V2-22 | D-V2-21 đã áp vào schematic/BOM A1 (ERC 0/0, 21 net khớp baseline); thiết kế giữ CONDITIONAL, LCSC ngoại lệ và land/stencil 0805 chờ owner/kỹ sư | TOOL_CHECK; PENDING_PROCUREMENT |
| D-V2-24 | Kiểm độc lập F1 (Codex-A, `docs/design/xcheck/f1_verify.md`) và LTspice PWR_SIM05V (Codex-C) xác nhận giữ MF-NSMF020X-2: R1max 3,3 Ω @23 °C, hold 140 mA @60 °C; 5V_ANA đáy 4,628 V ở xung 1 ms góc nóng (LTspice ↔ Python lệch ≤ 1,03 mV); F1 cũ 4,430 V FAIL giữ làm bằng chứng | MODEL_SIM, CONDITIONAL; R thực PENDING_HARDWARE |
| D-V2-25 | Rủi ro cắm ngược J6 khi tụ 5V_ANA còn điện: mô hình nguồn lý tưởng cho Q2 dẫn ngược ~1,67 A (FAIL chặn ngược). Biện pháp bench: chỉ dùng nguồn lab CC 30 mA (FT-2R), dây J6 có khóa XH + nhãn/màu (D-V2-18), tắt nguồn và chờ xả rail trước khi rút/cắm lại J6; thiết kế cuối (ideal-diode/Schottky nối tiếp/khóa cơ khí) để kỹ sư quyết trong 14_OPEN_ISSUES | MODEL_SIM (PWR_SIM05V_04); OPEN cho kỹ sư |
| D-V2-23 | Mã thay thế duyệt cho A1.C2/C7 khi TDK C2012X7R1E225K125AB hết hàng: Samsung CL21B225KAFNNNE (Ceff ≈ 1,515 µF; JLC VN 1.300 đ, LCSC tồn lớn) hoặc Yageo CC0805KKX7R8BB225 (Ceff ≈ 1,599 µF); cùng 0805 X7R 25 V. MPN chính giữ TDK; alternates ghi trong BOM | DERIVED (`docs/design/afe/cap_selection.md`); CONDITIONAL (nguồn mua, land, Ceff thực PENDING) |
| D-V2-26 | Cắm ngược J6 khi tụ còn điện (bổ sung D-V2-25): CC 30 mA không đủ vì tụ ra 100 µF của nguồn lab xả qua Q2 (~1,59 A mô hình); Schottky nối tiếp làm 5V_ANA còn 4,373 V (< 4,50 V, loại); Zener + bleeder không sửa được. Ứng viên thiết kế cuối: ideal-diode **TI LM66100** (CONDITIONAL, chờ kỹ sư + mua được). Đến khi đó giữ quy trình bench D-V2-25 | MODEL_SIM (PWR_SIM05V_05, 47 ca × 2); OPEN cho kỹ sư |

## Mechanical V3 (adapter A/B, một main PCB)

| ID | Quyết định | Mức |
|---|---|---|
| D-V3M-01 | Supersede một phần D-V2-02/14 chỉ cho cấu hình B trên main revision mới: lắp đồng thời 01 INMP441 + 01 ICS-40730 trên hai cổng điện độc lập (hai DIN). Giữ: không nối chung SD/DOUT, không harness Y, không hot-swap. Legacy V2 giữ nguyên quy trình một cartridge | DESIGN_ASSUMPTION · CONDITIONAL_ELECTRICAL |
| D-V3M-02 | BOM lắp máy đúng 01 INMP441 + 01 ICS-40730; A-D/A-A/B là cấu hình lắp thay thế, dự phòng ghi riêng | Owner |
| D-V3M-03 | Artifact V3 ở `mechanical/adapter/`, CAD V2 giữ đường dẫn làm legacy. Spec `docs/design/MASTER_PROMPT_MECH_V3.md` | DESIGN_ASSUMPTION |
| D-V3M-04 | Owner 29/11: ưu tiên **B2** manifold T/Y hai đường âm ngắn, ít thể tích khí thừa; chuyển B1 chỉ khi kiểm âm học hoặc khả năng in tốt hơn rõ | Owner |
| D-V3M-05 | Owner: tái dùng hai gá cảm biến cho cả A và B nếu khả thi; đúng 1 INMP441 + 1 ICS-40730 | Owner |
| D-V3M-06 | Owner: sửa **duy nhất main schematic hiện tại** (`hardware/schematic/main/`) cho dual, không tạo main PCB thứ hai | Owner |
| D-V3M-07 | Owner: ưu tiên BCLK/WS chung, hai DIN riêng, giữ MCLK GPIO8 cho PCM1808; **codex-D tự kiểm GPIO và kiến trúc clock trước khi chốt** chân DIN2 | Owner |
| D-V3M-08 | Owner: USB cho dual raw capture; giữ UART cho hồi quy single capture; không BLE/APP | Owner |
| D-V3M-09 | Owner: chỉ hỏi owner khi phát sinh chi phí, đổi linh kiện chính hoặc đổi phạm vi đồ án; quyết định nhỏ worker tự giải bằng tài liệu/mô phỏng/kiểm chứng. Giữ G0 và PENDING_HARDWARE, không PRINT_READY khi chưa đo mẫu thật | Owner |
| D-V3M-10 | DIN_ANA (PCM1808 DOUT, J7.6) vào **GPIO21 / pad 23** qua MAIN.R28 + TP10; DIN_DIG giữ GPIO6. GPIO9/GPIO2 loại vì có glitch mức thấp ~60 µs lúc cấp nguồn (ESP32-S3 SoC v2.2 Bảng 2-1/2-2). I²S0 RX master phát BCLK/WS/MCLK (GPIO4/5/8), I²S1 RX slave nhận BCLK/WS qua GPIO matrix. Dual raw qua USB CDC-ACM (I2S5), UART giữ cho single | DATASHEET, TOOL_CHECK, FIRMWARE_BUILD; timing/alignment PENDING_HARDWARE; kỹ sư duyệt |
| D-V3M-11 | Chọn **B2** (manifold T rãnh mở 2,15 × 1,45 mm) làm cấu hình B: âm học tốt hơn B1 (khí 555 vs 606 mm³, suy hao chung nhỏ hơn, đỉnh cộng hưởng cao hơn ~150 Hz). A dùng top một cổng. Đề xuất PVC tự do ≤ 30 mm, mục tiêu ~15 mm; test rò từng port là điều kiện MG5/MG7 | MODEL_SIM, TOOL_CHECK; G0 PENDING_HARDWARE |
| D-V3M-12 | Dọn cấu trúc repo: bản hiện hành chỉ giữ thiết kế hiện tại; V1/V2 truy lại bằng tag `v1-handoff` (cbcb494) và `v2-handoff` (263ed2e). Thư mục đặt theo chức năng (`hardware/schematic/main`, `hardware/schematic/cartridge_a1`, `mechanical/adapter`, `docs/design`) | Owner 29/11 |

## V4 — Đổi mic số ICS-43434, BLE GATT & App StethoMonitor (2026-12-13)

| ID | Quyết định | Mức / Nguồn |
|---|---|---|
| D-V4-01 | Đổi cảm biến MEMS I²S nhánh số từ INMP441 sang **TDK InvenSense ICS-43434** (DS-000069): độ nhạy −26 dBFS ±1 dB @ 94 dB SPL/1 kHz, dải 60 Hz–20 kHz, I²S Philips 24 bit trong slot 32 bit stereo (64 BCLK/WS), L/R → GND (kênh trái), giữ nguyên chân GPIO4 BCLK / GPIO5 WS / GPIO6 SD trên J_DIG. Tại Fs = 16 kHz (SCK = 1,024 MHz), ICS-43434 tự chạy **Low-Power Mode** (6,25–18,75 kHz, 230 µA typ, SNR 64 dBA); wake-up < 20 ms. Mã backend mới `CAPTURE_ICS43434 = 3`, `adc_mpn = "ICS43434"` (8 byte); giữ `CAPTURE_INMP441 = 1` cho hồi quy legacy | Owner 13/12; DATASHEET (DS-000069); phần cứng/đo bench `PENDING_HARDWARE` |
| D-V4-02 | Tách phát triển bằng hai git worktree cô lập sparse-checkout `--no-cone`: `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware` (nhánh `firmware`, chỉ chứa `firmware/`) và `E:/PROJECTS/ongnghe/ong_nghe_wt/app` (nhánh `app`, chỉ chứa `app/`). Khóa hợp đồng BLE GATT custom (`57E70001..0004`: Control Write, Audio Notify `seq_u32_le \| sample_index_u32_le \| PCM16_LE[]` theo §9.2, Status Notify JSON) và USB Serial/CDC (`I2S2`–`I2S5`) giữa firmware ESP32-S3 và ứng dụng .NET 8 MAUI `StethoMonitor` Mobile-First Android/iOS (chuyển thể từ template `PulseMonitor`, nền trắng `#FFFFFF` + xanh dương `#0284C7` / xanh lục `#16A34A` / navy trung tính `#0F172A`, bỏ màu đỏ theo yêu cầu owner) | Owner 13/12; `DESIGN_ASSUMPTION`; thực đo BLE/PCB `PENDING_HARDWARE` |
