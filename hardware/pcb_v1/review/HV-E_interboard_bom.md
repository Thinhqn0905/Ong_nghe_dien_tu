# HV-E: Đầu nối liên board, nguồn/tín hiệu CN3, test point, BOM ↔ netlist

- Phạm vi: snapshot KiCad 10 chỉ đọc `hardware/pcb_v1/Main_board/` và `hardware/pcb_v1/Cartridge_board/`.
- Nguồn sự thật: `Main_board.net`, `Cartridge_board.net` (s-expr), BOM `*.csv`.
- Lưu ý: owner đã đổi IC so với định hướng ban đầu (ví dụ Main không có IC mic, mic nằm ngoài qua U3 B6B; cart dùng ICS-40730). Đổi IC không được tính là bug.
- Script: `hardware/pcb_v1/review/sim/HV-E/analyze_interboard.py` (parser s-expr nhỏ, chỉ dùng thư viện chuẩn).
- Kết quả chạy: `E:/PROJECTS/ongnghe/temp/runs/20261216T105919Z_HWV1_HV-E/` gồm `result.json` và `manifest.json` (sha256 input, Python 3.10.11, lệnh chạy). Các file lớn không đưa vào repo theo yêu cầu owner.

## Tóm tắt

- BUG (làm mạch không chạy/hỏng): **không phát hiện** ở mức netlist. Đầu nối CN3 đủ 8 chân, cùng chức năng trên cùng số chân, không có net bị đảo hay ngắn.
- RISK: 5 mục (R-01 đến R-05), cần xác nhận thiết kế hoặc datasheet.
- NOTE: 12 mục (N-01 đến N-12).
- BOM ↔ netlist khớp hoàn toàn trên cả hai board.

## 1. Đầu nối CN3 (B8B-XH-A, 8 chân), Main ↔ Cartridge

Giả định: cáp thẳng 1↔1, chân n nối chân n. Nếu hai board cắm đối mặt trực tiếp thì chiều chân có thể đảo; xem R-01.

| Pin | Net Main | Net Cartridge | Chức năng | Hướng | Kết quả |
|---|---|---|---|---|---|
| 1 | `/3V3_MIC` (từ 3V3_SYS qua R10 0R; C6, C7, U3.2) | `/3V3_CART` (C1, C10, C11, U1.1 VDD mic, U3.4 VDD PCM1808) | Nguồn 3V3 | Main → Cart | Khớp, xem R-04 |
| 2 | `GND` | `GND` | GND | — | Khớp |
| 3 | `/I2S_SCK` (R6 0R → ESP32 `I2S_SCK_MCU` U2.4; U3.6 SCK mic; TP_BCLK) | `/BCLK` (U3.8 BCK PCM1808) | Bit clock I2S | Main → Cart | Khớp, SCK = BCLK |
| 4 | `/I2S_WS` (R8 0R → U2.5; U3.5 WS mic; TP_WS) | `/WS` (U3.7 LRCK; TP6) | Word select | Main → Cart | Khớp |
| 5 | `GND` | `GND` | GND | — | Khớp |
| 6 | `/DIN_ANA` (R7 0R → ESP32 `DIN_ANA_MCU` U2.23) | `/ADC_DOUT` (PCM1808 DOUT U3.9 qua R7 0R; TP7) | Dữ liệu ADC | Cart → Main (về ESP32) | Khớp, đúng hướng |
| 7 | `/MCLK` (R9 0R → U2.12 `MCLK_MCU`; TP_MCLK) | `/MCLK` (U3.6 SCKI; TP4) | Master clock | Main → Cart | Khớp |
| 8 | `/08_Cartridge_Connector_V2/5V_ANA` (Q2.2; TP_5V_ANA) | `/5V_ANA` (U3.3 VCC, U2.8 V+, C4, C8, C9) | Nguồn 5V analog | Main → Cart | Khớp, xem R-03 |

Kiểm chiều tín hiệu: MCLK, BCLK, WS đều do ESP32 (Main) phát tới PCM1808 (Cart). PCM1808 MD0/MD1/FMT đều kéo xuống GND qua 10k (R8, R9, R10 cart). Nếu datasheet xác nhận đây là chế độ slave + I2S thì khớp với ESP32 làm master (N-08, chưa đối chiếu datasheet).

## 2. Các đầu nối khác (Main)

| Ref | Loại | Pin → net | Cực tính / ghi chú |
|---|---|---|---|
| CN1 | B2B-XH-A (2 chân) | 1 → `/01_Power_input/BAT_RAW` (Q1.D); 2 → `GND` | Pin 1 là (+), pin 2 là (−). Q1 (AO3401A) bảo vệ đảo cực, gate kéo về GND qua R1. Topology nhất quán với pin 1 là (+). |
| CN2 | B2B-XH-A | 1 → `/08_Cartridge_Connector_V2/5V_RAW` (CN2.1, F1.1); 2 → `GND` | Pin 1 là (+5V vào), đi qua F1 → `5V_LAB_FUSED` → Q2 → `5V_ANA` (CN3.8). |
| J1 | 1x03 header | 1 → `VBAT+` (Q1.S, phía pin); 2 → `/VBAT` (U1 LDO in, C1, R14, TP_VBAT); 3 → `VBUS` (D1, USB1) | Đây là jumper chọn nguồn. Giả định 1–2 = pin, 2–3 = USB, cần xác nhận vị trí jumper trên sơ đồ (N-09). |
| U3 | B6B-XH-A (mic module) | 1 → GND; 2 → `/3V3_MIC` (+3V3); 3 → `/I2S_SD` (R11 100k kéo xuống GND, TP_SD, ESP32 U2.6); 4 → GND; 5 → `/I2S_WS`; 6 → `/I2S_SCK` | Pin 2 là (+3V3), pin 1 và 4 là GND. Pin 4 được coi là L/R = GND (kênh trái), cần đối chiếu module (N-05). |

Lưu ý đầu nối: cả CN3 (Main), CN3 (Cart), CN1, CN2, U3 đều là **header** (B8B/B2B/B6B-XH-A). Không có hai header nối trực tiếp với nhau. Cần cáp có đầu XHP-8 (và XHP-2, XHP-6 cho các đầu còn lại). Trong repo không thấy BOM cho cáp hay module mic. Xem R-01.

## 3. BOM ↔ netlist

| Board | Ref trong netlist | Ref trong BOM | Khác biệt giá trị/footprint |
|---|---|---|---|
| Main | 47 | 47 | Không có ref thiếu, không có ref thừa, không có khác biệt |
| Cart | 43 | 43 | Không có ref thiếu, không có ref thừa, không có khác biệt |

Ghi chú mục NOTE: Main R10 có value `0R_0603` và footprint `PCM_4ms_Resistor:R_0603`. Các điện trở 0R khác dùng `0R` và `PCM_fab:R_0603`. Đây là khác biệt cosmetic, không ảnh hưởng mạch (N-10).

### Net chỉ có 1 node (treo hoặc NC)

Main (28 net):
- `/03_ESP32_S3/ESP_UART_RX` (U2.36) và `/03_ESP32_S3/ESP_UART_TX` (U2.37): **không ra header hay TP**. Chỉ có ý nghĩa nếu firmware dùng UART để debug (N-06).
- `unconnected-(U1-NC-Pad4)`: NC hợp lệ (AP2112K).
- `unconnected-(USB1-SBU1/SBU2)`: NC hợp lệ với USB 2.0 Type-C.
- Các chân GPIO U2 không dùng (IO2, IO3, IO7, IO9–IO18, IO35–IO42, IO45–IO48): NC cho chân không dùng. IO35–IO37 cần đối chiếu module N8R8 (N-07).

Cartridge (1 net):
- `unconnected-(U1-OUTPUT--Pad3)`: pin `OUTPUT-` (pintype `no_connect`) của mic ICS-40730 để hở. Chỉ dùng `OUTPUT+` (MIC_P). Xem R-02.

## 4. Tụ điện

| Board | Ref | Giá trị | Footprint | Net pin 1 / 2 | Rail | Nhận xét |
|---|---|---|---|---|---|---|
| Main | C5 | 22uF | 0603 | 3V3_SYS / GND | 3.3 V | Cần ≥10 V X5R, DC-bias (N-01) |
| Main | C6 | 10uF | 0603 | 3V3_MIC / GND | 3.3 V | Cần ≥10 V X5R, DC-bias (N-02) |
| Cart | C2 | 22uF | 0603 | AFE_IN / MIC_P | Ghép AC mic | Cần ≥10 V, DC-bias; tụ này nằm trên đường tín hiệu (N-01) |
| Cart | C4 | 10uF | 0603 | 5V_ANA / GND | 5 V | Cần ≥10 V, DC-bias giảm mạnh ở 5 V (N-02) |
| Cart | C5 | 47uF (điện phân, 35 V) | BD6.3 | VMID / GND | VMID | Định mức 35 V, dư lớn so với VMID. Pin 1 giả định (+) (N-04) |
| Cart | C8 | 10uF (điện phân, 50 V) | BD6.3 | 5V_ANA / GND | 5 V | Định mức 50 V, dư lớn. Pin 1 giả định (+) (N-04) |
| Cart | C10 | 10uF (điện phân, 50 V) | BD6.3 | 3V3_CART / GND | 3.3 V | Định mức 50 V, dư lớn. Pin 1 giả định (+) (N-04) |
| Cart | C12 | 10uF (điện phân, 50 V) | BD6.3 | ADC_VREF / GND | ADC_VREF | Định mức 50 V, dư lớn. Pin 1 giả định (+) (N-04) |

Không có BUG về điện áp định mức tụ điện: tất cả tụ điện phân có định mức 35 V hoặc 50 V, dư lớn so với rail 3.3 V và 5 V. Điện áp VMID chưa xác định từ netlist, nhưng 35 V vẫn dư lớn.

## 5. Test point

| Board | TP | Label | Net thực tế | Nhãn khớp |
|---|---|---|---|---|
| Main | TP1 | TP_VBAT | /VBAT | Khớp |
| Main | TP2 | TP_3V3 | /3V3_SYS | Khớp |
| Main | TP3 | TP_EN | /EN | Khớp |
| Main | TP4 | TP_GND | GND | Khớp |
| Main | TP5 | TP_WS | /I2S_WS | Khớp |
| Main | TP6 | TP_SD | /I2S_SD | Khớp |
| Main | TP7 | TP_BCLK | /I2S_SCK | Khớp (SCK = BCLK) |
| Main | TP8 | TP_5V_ANA | /08.../5V_ANA | Khớp |
| Main | TP9 | TP_MCLK | /MCLK | Khớp |
| Cart | TP1 | VBIAS | /VBIAS | Khớp |
| Cart | TP2 | AMP_OUT | /AMP_OUT | Khớp |
| Cart | TP3 | ADC_VREF | /ADC_VREF | Khớp |
| Cart | TP4 | MCLK | /MCLK | Khớp |
| Cart | TP5 | BCLK | /BCLK | Khớp |
| Cart | TP6 | WS | /WS | Khớp |
| Cart | TP7 | ADC_DOUT | /ADC_DOUT | Khớp |
| Cart | TP8 | 5V_ANA | /5V_ANA | Khớp |
| Cart | TP9 | 3V3_CART | /3V3_CART | Khớp |
| Cart | TP10 | GND | GND | Khớp |
| Cart | TP11 | MIC_P | /MIC_P | Khớp |
| Cart | TP12 | AFE_IN | /AFE_IN | Khớp |
| Cart | TP13 | VMID | /VMID | Khớp |
| Cart | TP14 | ADC_L | /ADC_L | Khớp |

Không có TP nào có label khác net thực tế (không có BUG nhãn). Net `/I2S_SD` không có TP trên cart. Không cần thêm TP nào trong phạm vi HV-E.

## 6. Bảng phát hiện

| ID | Mức | Vị trí | Bằng chứng | Đề xuất |
|---|---|---|---|---|
| R-01 | RISK | CN3 Main/Cart, CN1/CN2/U3 Main | Cả hai đầu CN3 đều là B8B-XH-A (header). Trong BOM không có cáp, không có đầu XHP. Không thấy BOM cho module mic (U3). | Bổ sung BOM cáp: 2 đầu XHP-8, pin 1↔1. Ghi rõ nếu nối trực tiếp đối mặt thì phải đảo chiều chân. Bổ sung BOM đầu XHP-2 cho CN1/CN2 và XHP-6 cho U3 nếu dùng cáp. |
| R-02 | RISK | Cart U1 (ICS-40730) pad 3 | `unconnected-(U1-OUTPUT--Pad3)`, pin `OUTPUT-`, pintype `no_connect`. Chỉ `OUTPUT+` (pad 2) đi tới MIC_P. | Đối chiếu datasheet ICS-40730: nếu đầu ra là vi sai thì bắt buộc nối OUTPUT- và thêm mạch. Nếu đầu ra đơn thì ghi rõ trong sơ đồ. |
| R-03 | RISK | Main 5V_ANA (CN3.8) | `5V_ANA` nguồn từ Q2.2 ← `5V_LAB_FUSED` ← F1 ← `5V_RAW` (CN2.1). Không có đường nối từ VBUS hay VBAT tới 5V_ANA hay 5V_RAW. | Xác nhận ý đồ thiết kế. Nếu cartridge phải chạy khi chỉ có pin hoặc USB thì cần đường nguồn 5V khác. |
| R-04 | RISK | Main 3V3_SYS → 3V3_MIC (R10) → CN3.1 → Cart 3V3_CART | Tải trên 3V3_SYS gồm U2 ESP32, mic module, và cartridge (U1, U3, C10 10uF điện phân). Không có số liệu dòng trong netlist. AP2112K-3.3 có dòng ra tối đa khoảng 600 mA theo datasheet (từ kiến thức, chưa đối chiếu). | Tính dòng đỉnh/trung bình tổng 3V3 và đo khi bench (nhóm T). Không kết luận BUG nếu chưa có số liệu. |
| R-05 | RISK | Main Q2 (AO3401A), gate Net-(Q2-G) | Gate chỉ nối R16 10k về GND (`Net-(Q2-G)` có Q2.1 và R16.1). Không có net điều khiển từ MCU. Nguồn S/D của Q2 đảo so với PMOS load switch thông thường (S = 5V_ANA phía tải, D = 5V_LAB_FUSED phía vào). | Q2 luôn dẫn khi có 5V_RAW, firmware không tắt được 5V cartridge. Xác nhận ý đồ và chiều S/D trên sơ đồ. |
| N-01 | NOTE | Main C5 22uF, Cart C2 22uF (AC coupling) | BOM không ghi điện áp định mức và điện môi. Tụ 0603 22uF có DC-bias làm giảm điện dung rất nhiều. | BOM ghi rõ ≥10 V X5R (hoặc tương đương), kiểm tra điện dung hiệu dụng ở điện áp rail. |
| N-02 | NOTE | Main C6 10uF (3V3_MIC), Cart C4 10uF (5V_ANA) | Tụ 0603 10uF, điện môi không ghi trong BOM. Cart C4 ở 5 V nên DC-bias mạnh. | Ghi ≥10 V X5R trong BOM. |
| N-03 | NOTE | Cart C2 ghép MIC_P–AFE_IN và R1 100k | Tần số cắt cao-thông rất thấp, tụ 22uF ở 0603 cần kiểm DC-bias tại điện áp DC của mic. | Kiểm đo khi bench. |
| N-04 | NOTE | Cart C5, C8, C10, C12 (điện phân) | Định mức 35 V và 50 V, dư lớn so với rail 3.3 V / 5 V. Pin 1 nối vào rail dương ở cả 4 tụ, nên giả định pin 1 là (+). Netlist không cho biết cực, chỉ có số pin. | Kiểm footprint/symbol trước khi đặt hàng. |
| N-05 | NOTE | Main U3 pin 4 | Pin 4 của đầu mic là GND. Giả định là chân chọn kênh L/R = GND. | Đối chiếu datasheet module mic đã chọn. |
| N-06 | NOTE | Main U2.36, U2.37 (UART0 RX/TX) | Chỉ có 1 node, không ra header hay TP. | Thêm TP hoặc header nếu cần log debug. |
| N-07 | NOTE | Main U2 IO35–IO37 | Hở. Trên module ESP32-S3-WROOM-1-N8R8, các chân này thường dùng cho PSRAM bên trong. | Chưa kiểm, đối chiếu datasheet module. |
| N-08 | NOTE | Cart PCM1808 MD0/MD1/FMT (R8, R9, R10 10k xuống GND) | Mode pin kéo xuống GND, giả định slave + I2S. | Đối chiếu datasheet PCM1808 cho mode và định dạng. |
| N-09 | NOTE | Main J1 (VBAT+, VBAT, VBUS) | Jumper: pin 1 nối Q1.S (phía pin), pin 2 là `/VBAT`, pin 3 là `VBUS`. Vị trí jumper không có trong netlist. | Ghi rõ vị trí jumper trên sơ đồ. |
| N-10 | NOTE | Main R10, BOM | Value `0R_0603` và footprint `PCM_4ms_Resistor:R_0603`, khác các điện trở 0R khác. | Chuẩn hoá tên trong BOM. |
| N-11 | NOTE | Cart PCM1808 VINR (U3.14) | Net `ADC_R` chỉ có C14 2.2uF xuống GND và U3.14. Kênh phải không có nguồn. | Xác nhận đây là chế độ mono có chủ đích. |
| N-12 | NOTE | Tên net CN3.6 | Phía Main gọi `DIN_ANA`, phía Cart gọi `ADC_DOUT`. Chỉ khác tên, chiều đúng. | Không cần sửa mạch. |

## Đã kiểm

- Parser s-expr của `Main_board.net` và `Cartridge_board.net`: 47 và 43 component, 62 và 22 net, đọc thành công.
- Đối chiếu BOM ↔ netlist: ref, value, footprint cho cả hai board.
- Bảng chân CN3 cả hai phía, đối chiếu từng chân: cùng số chân, cùng chức năng, đúng chiều tín hiệu.
- Bảng chân của U3, CN1, CN2, J1 (Main), U1, U3, CN3 (Cart) và USB1, U2 (Main).
- Net chỉ có 1 node trên mỗi board.
- Test point: 9 TP Main và 14 TP Cart, đối chiếu label với net thực tế.
- Tụ điện theo giá trị, footprint và rail trong netlist.
- Các truy vấn phụ (nút của từng net, pinfunction của U1 và U3 cart, net gate Q1/Q2, R11 pull-down) làm bằng Python đặc tả nhanh, không nằm trong `analyze_interboard.py`. Kết quả chính đã nằm trong `result.json` (CN3, pin tables, TP, single-node). Các truy vấn phụ được ghi lại trong báo cáo này.

## Chưa kiểm

- Datasheet thực tế: ICS-40730, PCM1808, AP2112K, AO3401A, ESP32-S3-WROOM-1-N8R8, B8B/B2B/B6B-XH-A. Mọi nhận xét về chức năng chân dựa trên kiến thức chung, chưa đối chiếu tài liệu.
- Cực tính của tụ điện phân (netlist không ghi cực).
- Dòng tải, dòng đỉnh 3V3_SYS, dòng 5V_ANA. Không có số liệu.
- Đảo chiều khi cắm đối mặt (không phải cáp thẳng). Chỉ kiểm giả định 1↔1.
- Sơ đồ nguyên lý chi tiết (sub-sheet) ngoài các net đã trích xuất. Không kiểm logic tín hiệu ở mức firmware.
- Mạch điều khiển Q2 (điều kiện bật/tắt) và jumper J1 trên bản in thực tế.
- DRC/ERC của KiCad, Gerber. Không nằm trong phạm vi HV-E.
- Mô phỏng (SIM) và đo bench (T). Thuộc nhóm khác.
