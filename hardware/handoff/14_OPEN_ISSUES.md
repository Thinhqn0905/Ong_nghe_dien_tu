# Điểm mở khi review phần cứng V2

**Phiên bản** V2 draft 3 · **Owner** Coordinator và người nhận từng việc · **Đầu vào** master §13, HANDOFF_V1, review D và audit trích dẫn · **Điểm mở** xem bảng · **Ngày** 2026-11-29

## Điểm mở V2 và ảnh hưởng tới bàn giao

V2-01 đến V2-07 lần lượt bao quát đủ bảy mục tối thiểu của master §13. V2-08 theo dõi điều kiện tiếp nhận. [Yêu cầu §13, dòng 347–355](../../docs/design/MASTER_PROMPT_V2.md#L347-L355)

| ID | Trạng thái / vấn đề | Owner | Việc tiếp theo và điều kiện đóng |
|---|---|---|---|
| V2-01 | ICS-40730 và flex EOL theo PCN-000772. PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH cho mic và carrier | Codex-A / owner | Duyệt ngoại lệ nguồn, xác nhận lô/marking, giao/DOA và carrier bottom-port; làm G0 khi có mẫu. [Sourcing](sourcing_vn.md) |
| V2-02 | AFE/ADC A1 `CONDITIONAL`: ICS-40730 OUT+ → MCP6022-I/SN gain 10× trên 5 V → PCM1808PWR VCC 5 V/VDD 3,3 V. Main và strap đã đối chiếu tại `467696a`. Noise, PSRR, gain, headroom và fit `PENDING_HARDWARE`. | Codex-C / Codex-D / owner | Kiểm harness/rail theo ICD, chạy A-B01/02 rồi A-B03 khi có mẫu. [Review](../../reports/review/v2_prerelease_by_D.md) · [Schematic](reference_circuits.md) · [Mô hình và FAIL](06_simulation_summary.md) |
| V2-03 / CR04 | `BLOCKED` cho chốt layout nguồn 5 V standalone. Main tham chiếu nhận 5 V lab qua MAIN.J6 theo D-V2-10. MT3608 `CONDITIONAL`, có ca ripple mô hình `FAIL`. Ngưỡng pin analog còn mở. | Codex-C / kỹ sư / Codex-D | Kỹ sư xác nhận phạm vi biến thể lab qua MAIN.J6. Với standalone, C giao schematic, footprint, envelope, đường hồi và tiêu chí ripple/sụt tải. Đo startup, backfeed, nhiệt, PSD và kiểm VCC PCM1808 4,5–5,5 V tại chân IC dưới tải. D kiểm ngưỡng pin analog 4,05/4,25 V theo ca thử trước khi đề xuất chốt. [Nguồn](09_power_budget.md) · [TI SLES177B mục 6.3 và 9](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| V2-04 | AP2112 `CONDITIONAL` về nhiệt/dropout; SIM02 RC ramp 50 ms `FAIL`; C07 reset loop `PENDING_HARDWARE` | Kỹ sư / Codex-D | T01 ghi VIN/3V3/EN, dòng/nhiệt, load step, rebound, BOR và log. Kỹ sư chọn giải pháp nguồn/reset cuối và cân nhắc UVLO/latch. [Nguồn](09_power_budget.md) · [SIM02/SIM05](06_simulation_summary.md) |
| V2-05 | `PENDING_HARDWARE`: G0, độ kín, tâm lỗ âm, chiều dài ống thực | Owner / Codex-E | Đo mẫu, chụp lắp, kiểm rò, lực giữ và độ lặp, cập nhật CAD/ICD theo sai khác. [Phiếu G0](../../mechanical/measurement_checklist.md) |
| V2-06 | Hai preset có FIRMWARE_BUILD, S01–S04 SYNTHETIC_TEST. Raw/LA digital và analog, gain/ID/calibration và G2/G3 PENDING_HARDWARE | D / owner / B | Flash, lưu hash và trace cùng raw, kiểm mẫu trái dấu và ADC scale. Thu A/B cùng nguồn kích/lực/lắp và budget uncertainty. [Firmware](12_firmware_handoff.md) · [Bench](13_bench_phantom_test.md) |
| V2-07 | `PENDING_INSTRUCTOR_CONFIRMATION`: số cảm biến, yêu cầu đồng thời, module và DevKit | Owner / giảng viên | Xin xác nhận điều kiện học phần; giữ WROOM fixture hàn sẵn cho bench nếu DevKit bị hạn chế. |
| V2-08 | `BLOCKED`: đã có review độc lập main/A1 tại `467696a`, hướng dẫn FT-2R đã đồng bộ theo PR01/02, chờ kỹ sư xác nhận tiếp nhận. | Codex-C / coordinator / kỹ sư | Ghi người, ngày và phạm vi tiếp nhận trên SHA tích hợp cuối. Kiểm fixture hai rail trên mẫu trước A-B01. [Review](../../reports/review/v2_prerelease_by_D.md) · [Điều kiện tiếp nhận](15_release_checklist.md) |

## Phát hiện đọc nguội cần kỹ sư xử lý

| ID | Trạng thái / vấn đề | Owner | Việc tiếp theo và điều kiện đóng |
|---|---|---|---|
| CR11 | `PENDING_HARDWARE`. G0 còn thiếu mẫu HS1271V, ICS-40730/carrier, kích thước lỗ âm/gioăng, bao linh kiện và hướng cắm. | Codex-E / Codex-A / kỹ sư | Sau G0, phát bản giao diện ghi tâm lỗ âm, mặt ép gioăng, bao hai mặt PCB, vùng cấm linh kiện, stencil và hướng pin 1. Chốt header A1.J1 hay hàn dây trực tiếp trước khi khóa bao kích thước. [Phiếu G0](../../mechanical/measurement_checklist.md) · [TDK DS-000139 Rev. 1.1 tr. 11–13, Hình 8–11](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) |
| CR12 | D-V2-21 đã áp vào schematic/BOM A1. C2/C7 dùng TDK C2012X7R1E225K125AB, C10/C12/C14 dùng Nichicon UWT1C100MCL1GB. `PENDING_PROCUREMENT`, LCSC ngoại lệ chờ duyệt. Pad 0805 và stencil chờ kỹ sư duyệt. | Owner / Codex-A / Codex-C / kỹ sư | Xác minh giá, MOQ, tồn và giao trước khi duyệt nguồn. So pad reflow 0805 với khuyến nghị TDK. Đo Ceff C2/C7 ≥1,1 µF tại bias làm việc và kiểm cực UWT trên mẫu. Đối chiếu 14 pad đo với BOM CAD và ICD, ghi mặt tiếp cận và đường hồi probe. [Chọn tụ](../../docs/design/afe/cap_selection.md) · [BOM V2](07_bom.csv) · [Điểm đo ICD](08_pin_map_icd.md#dây-trình-tự-lắp-và-điểm-đo) |
| CR15 | `CONDITIONAL`. MAIN.J1 (AA) và MAIN.J6 (5 V lab) dùng cùng JST XH 2P, có thể cắm chéo. Netlist và BOM cùng ghi `B2B-XH-A(LF)(SN)` theo D-V2-18 (`2c08dc0`). | Codex-C / Codex-E / kỹ sư | Ghi silkscreen và nhãn hai đầu dây `AA` / `5 V LAB`, phân biệt màu dây. Nếu cần chặn cắm chéo bằng cơ khí, đánh giá họ giắc khác hoặc khác số chân theo envelope rồi duyệt cập nhật CAD/BOM/ICD. Xác minh lắp thử, cực tính và khả năng cắm chéo trước khi chốt. [Đầu nối](11_connector_mechanical.md#phân-biệt-đầu-nguồn-main) · [JST XH tr. 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) |

## D-V2-25 · Cắm ngược J6 khi rail còn điện

**CONDITIONAL · MODEL_SIM; owner: kỹ sư + coordinator.** PWR_SIM05V_05 nối −5,00 V khi rail còn 4,90 V, F1 5 Ω, Q2 120 mΩ, dây vòng 1 Ω, R nguồn 0,2 Ω. CC tức thời 30/100 mA chỉ giới hạn nhánh điều khiển; tụ đầu ra nguồn giả định 100 µF/ESR 0,1 Ω vẫn gây đỉnh ngược kênh Q2 **1,592/1,593 A**. Với CC 30 mA, năng lượng tiêu tán proxy Q2 **17,03 µJ**, F1 **294,7 µJ** trong cửa sổ đến 20 ms; không suy SOA/trip từ số này. Không có tụ nguồn, đỉnh kênh gần **30/100 mA**. Rail thấp nhất ca 100 µF khoảng **+0,0351 V**, thời gian rail âm **0 ms** trong proxy; clamp IC/3V3/I²S chưa có model, không kết luận IC thật an toàn. PCM1808 tr.4 quy định VCC ≥−0,3 V; MCP6022 tr.3 không công bố minimum nguồn tương tự.

| Đề xuất, chưa sửa schematic | Số mô hình / điều kiện đóng |
|---|---|
| Q2 + Schottky nối tiếp | 5V_ANA đáy **4,373 V** tại nguồn 4,75 V, VF giả định 0,25 V: **FAIL** mức hoạt động PCM1808 4,50 V. Có thể đánh giá fixture 5,00 V (đáy 4,623 V) sau đo VF/nhiệt/leakage; SS14 generic có listing, exact hãng/lô còn `PENDING_PROCUREMENT`. |
| LM66100 thay Q2, CE=VOUT | Đáy đúng cực **4,624 V** tại 4,75 V; đỉnh ngược vẫn **1,592 A** với tụ nguồn 100 µF trước khi proxy trễ 2 µs ngắt. Năng lượng phần tử proxy **0,716 µJ**; **CONDITIONAL**, cần model/trace RPP dưới dải hoạt động, max tOFF, leakage ở chênh gần 10 V và CIN cục bộ. LCSC là ngoại lệ nguồn mua chờ owner; chưa chốt BOM. |
| Q2 + Zener 5,6 V + bleeder 1 kΩ | Đỉnh vẫn **1,592 A**: **FAIL** sửa cơ chế chặn ngược. Đáy đúng cực **4,595 V** tại nguồn 4,75 V; bleeder khoảng 25 mW tại 5 V. Không dùng riêng phương án này để đóng lỗi. |

Giữ FT-2R CC 30 mA, khóa/nhãn/màu dây D-V2-18, tắt cả nguồn và đo xác nhận rail đã xả trước khi thay dây. Kỹ sư xác định COUT/ESR/vòng CC của nguồn thật bằng tải giả khi cartridge rời; chọn giải pháp cuối sau kiểm xung/nhiệt và backfeed. [Handoff, bảng đầy đủ, giá/nguồn và tự kiểm](../../reports/handoff/v2_w2-hot-reverse.md). Mọi thử phần cứng `PENDING_HARDWARE`; schematic/BOM hiện hành giữ nguyên.

## Theo dõi F01–F07 của review schematic Codex-D

Review `982b253` là bằng chứng độc lập tại revision khi review ban đầu. Bảng ghi trạng thái tại baseline `1cdbc6f` và bản cập nhật handoff. Review bench của A ở `61b0db6` đối chiếu tiếp phần fixture. [Findings gốc, dòng 7–17](../../reports/review/v2_hw_review_by_D.md#L7-L17)

| Finding | Trạng thái và mốc commit | Owner / việc tiếp theo |
|---|---|---|
| F01 · harness | Đã sửa tài liệu theo `a91c7ec`, `5f189b0`. D-V2-15 tại `1cdbc6f` chốt J_CART ↔ J1 1:1, 5 V chỉ chân 8. D xác nhận 8/8 circuit tại `467696a`. [Bảng J_CART](08_pin_map_icd.md#j_cart--đầu-nối-đề-xuất) · [Power tree](../../docs/design/power/power_tree.md) | Owner đo continuity, cách ly và áp từng hốc trước khi gắn cartridge. |
| F02 · strap | **Đã đóng phần CAD/tài liệu.** D-V2-12 và CAD `6f008fa` dùng R7/R8/R9 10 kΩ kéo MD0/MD1/FMT xuống GND. Wiring và reference netlist đã đồng bộ tại `ef866c7`. D xác nhận trên `467696a`. [Strap trong ICD](08_pin_map_icd.md#chế-độ-và-chân-cục-bộ) · [BOM](07_bom.csv) | Owner đo strap 000 ở A-B01, `PENDING_HARDWARE`. [TI SLES177B tr. 16, Bảng 2–3](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| F03 · discard | Đã sửa tài liệu tại `e31995a`. D-V2-11 dùng 3500 ms/56.064 mẫu tính từ RX. [Trình tự thu trong ICD](08_pin_map_icd.md#dây-trình-tự-lắp-và-điểm-đo) · [Firmware](12_firmware_handoff.md) | Codex-D và owner lưu trace rail/clock/VBIAS/VINL để kiểm settling thật. |
| D-V2-16 · F1 | Main chọn Bourns MF-NSMF020X-2 1206, giữ 200 mA ở 23 °C. LCSC C210358 chờ ngoại lệ `PENDING_PROCUREMENT`. RXEF050 THT dự phòng fixture rời sau xác minh hãng/lô. [BOM](07_bom.csv) · [Tiêu chí](../../docs/design/power/f1_selection.md) | Owner duyệt nguồn mua. Kỹ sư/owner đo R F1 ở 25/60 °C, xác minh CH2 CC 30 mA, đo inrush và VCC ADC dưới tải trước A-B01. `PENDING_HARDWARE`. |
| F04 · main V2 | Tích hợp CAD ở `72f3a93`. D đã review main/A1 ở `467696a`, gồm F1 và R27/R28. [Mạch tham chiếu](reference_circuits.md) · [Review](../../reports/review/v2_prerelease_by_D.md) | C/owner kiểm cách ly LDO khi cấp trực tiếp 3,30 V và đo backfeed theo fixture hai rail. |
| F05 · tụ A1 | Đã cập nhật MPN, điện áp định mức và footprint theo D-V2-21. [BOM](07_bom.csv) | Theo dõi duyệt pad, mua đúng MPN và kiểm mẫu theo CR12. |
| F06 · BOM harness | Đã sửa số lượng theo hai cách kết thúc harness ở `a91c7ec`. [BOM](07_bom.csv) · [ICD](08_pin_map_icd.md) | Codex-E/owner chọn cách lắp và kiểm pin 1 cùng continuity. |
| F07 · tham chiếu A1 | Đã sửa đường dẫn và trạng thái source ở `a91c7ec`. Bản handoff này ghi revision main/A1 mới. [Mạch tham chiếu, dòng 7–13](reference_circuits.md#L7-L13) | C/D kiểm liên kết và artifact theo SHA khi review lại. |

## Theo dõi F01–F11 của audit trích dẫn

Mốc sửa dưới đây áp dụng cho tài liệu. Audit `20261128T182349Z_V2-W5A_citations` giữ `CONDITIONAL` theo kết quả truy xuất của snapshot đó. [Danh sách finding, dòng 49–65](../../docs/design/sourcing/citation_audit.md#L49-L65) · [Run audit](../../reports/handoff/v2_w5-audit-open.md)

| Finding | Trạng thái và mốc commit | Owner / việc tiếp theo |
|---|---|---|
| F01 · VBAT | Đã xử lý cách áp dụng ở `474e445`: master đánh dấu §10.2 lịch sử. D31/D32/D36 áp dụng 160 kΩ/51 kΩ, 30 ms, dừng <4,0 V. [Mục 09](09_power_budget.md) | Coordinator dẫn quyết định khi trích spec; kỹ sư đo T01 theo V2-04. |
| F02 · MCLK | Đã sửa ở `474e445` (đính chính Wave 1) và `a91c7ec` (ICD). D-V2-09 dùng GPIO8; thiết kế AFE đã dẫn quyết định. [Thiết kế AFE, dòng 67](../../docs/design/afe/design.md#L67) | C/D đối chiếu main và đo MCLK ở A-B01. |
| F03 · barb | Đã sửa ở `474e445`: Ø5 mm là giả định. [Đính chính đầu master](../../docs/design/MASTER_PROMPT_V2.md#L1-L7) | E/owner đo ở G0. |
| F04 · FT-801 | Đã sửa tại `62b38f9`: website xác nhận No.Y-05; PDF FT-801 tr. 1 cho ID 4 mm, chiều dài 60 cm. [Nguồn kích thước](../../mechanical/references/ft801_verified_specs.md) | E/owner ghi kích thước mẫu ở G0. |
| F05 · flex | Đã sửa tại `4c8c32c`, `62b38f9`: ghim AN-000012 Rev. 1.4, tr. 1 Hình 1/5, Bảng 1–2 và tr. 2 Hình 9. [Hồ sơ nguồn](../../docs/design/sourcing/source_audit.md) | A/E kiểm đúng flex và fit nếu owner chọn mẫu này. |
| F06 · ESD | Đã sửa tại `62b38f9`: ghim USBLC6-2 ST DS4260 Rev. 7, tr. 1 khớp sáu chân U5. [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) | A/kỹ sư kiểm marking và chân 1 theo Q10. |
| F07 · link DevKit | Đã sửa tại `39fa36f`: guide DevKitC-1 v1.0, bảng ordering. [Giỏ G0](../../docs/design/sourcing/g0_shopping_list.md) | A/owner xác nhận đúng board và quy định học phần theo V2-07. |
| F08 · AN-1165 | Đã sửa tại `39fa36f`: dẫn PDF AN-1165 Rev. 1.0 ở thông số sensor. [Thông số](../../docs/design/sourcing/sensor_specs.md) | A giữ revision và hash khi dùng số liệu. |
| F09 · package PCM186x | Đã sửa AFE tại `40abf84`, ghi lại ở `4c8c32c`, `62b38f9`. TI SLAS831D tr. PDF 136 xác nhận DBT 30 chân. [Handoff sourcing](../../reports/handoff/v2_w2-procurement.md) | A/C kiểm exact MPN nếu xét ADC dự phòng. |
| F10 · URL lịch sử | Đã sửa tại `94e297b`: phân biệt nguồn AN-1165 legacy và PDF Rev. 1.0 đã ghim. [Danh mục nguồn AFE](../../docs/design/afe/sources.json) | A/C dùng bản ghim, giữ log truy xuất lịch sử. |
| F11 · listing | Đã xử lý link CSV MCP6002 tại `4c8c32c`, kit cân tại `62b38f9` và seed lịch sử ở master tại `94e297b`. [CSV sourcing](../../docs/design/sourcing/sourcing_v2.csv) · [BOM phantom](../../mechanical/phantom_bom_vn.md) | A/owner xác nhận SKU, tồn, giá và giao trước khi mua. `PENDING_PROCUREMENT`. |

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
| Q11 | **Đã đóng 2026-11-29:** `17fb512` sửa chú thích sheet 06, `c2e9701` đặt mặc định `c07_budget_d32.py` chờ 30 ms (D36). | Run `20261128T181439Z_HW_SCH_rc_reset` kiểm ERC và netlist. | Coordinator |

Q03/Q04 bao quát dropout, PSRR, ổn định vòng và điều kiện nhiệt, Q05 bao quát sai số D36 và vòng reset C07. T01–T07 và G0–G4 cần mẫu, fixture và bằng chứng gốc. [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Bằng chứng Wave 1](../../reports/handoff/wave1_ltspice.md) · [Handoff BOM và D35](../../reports/handoff/wave3_bom-fix.md)
