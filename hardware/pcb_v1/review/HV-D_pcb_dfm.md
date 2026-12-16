# HV-D: PCB + sản xuất (Main_board, Cartridge_board)

Ngày: 2026-12-16. Phạm vi: `hardware/pcb_v1/{Main_board,Cartridge_board}` (snapshot chỉ đọc, không sửa). Mức bằng chứng: `TOOL_CHECK` (kicad-cli 10.0.8 + pcbnew), trừ khi ghi khác.

Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T105723Z_HWV1_HV-D/` (ngoài repo) gồm `{Main_board,Cartridge_board}/{erc,drc}.json`, `*.dump.txt`, `gerber_regen/`, `manifest.json` (sha256 46 input, phiên bản, lệnh). Bản sao chạy: `E:/PROJECTS/ongnghe/temp/scratch/HV-D/`. Script: `hardware/pcb_v1/review/sim/HV-D/` (`summarize.py`, `pcb_dump.py`, `decoupling.py`, `antenna.py`, `analog_digital.py`, `narrow_power.py`, `gnd_pour.py`, `misc.py`, `make_manifest.py`).

## 1. Kết luận ngắn

- Không có BUG chặn sản xuất hoặc làm board hỏng từ góc nhìn layout. DRC `--schematic-parity`: 0 unconnected, 0 clearance, 0 track/short, 0 outline lỗi trên cả hai board. ERC: không có output xung đột; mọi lỗi đều là thiếu PWR_FLAG hoặc loại chân "Unspecified" của thư viện EasyEDA.
- Các RISK đáng xử lý trước khi đặt: lỗ âm ICS-40730 chỉ 1,5 mm (đúng bằng cổng âm, datasheet khuyến nghị 2,0 mm); thiếu lớp Paste trong bộ Gerber; BCLK/MCLK chạy sát đường analog vào ADC trên cartridge; footprint standoff `REF**` (hole_clearance = 0, không có trong BOM/sch); ít via GND; connector sát anten ESP32.
- Gerber của designer khớp PCB hiện tại về đồng/mask/outline/drill; silkscreen khác (xem 5).

## 2. ERC (từng board)

| Board | Tổng | Lỗi thật | Artefact môi trường (thiếu lib PCM_*/EasyEDA/Snapeda) | Cảnh báo schematic |
|---|---|---|---|---|
| Main | 123 | 0 | 33 `footprint_link_issues` + 35 `lib_symbol_issues` | 3 error "không phải lỗi mạch": `pin_not_connected` (chân phân cấp GND ở sheet gốc, @138.43,99.31; GND vẫn nối qua power symbol/netlist), `power_pin_not_driven` ×2 (#PWR01 @196.85,27.94; U1 AP2112K IN pin 1 @110.49,81.28, do net VBAT chưa có PWR_FLAG); 37 `pin_to_pin` (loại chân Unspecified); 14 `multiple_net_names` (alias nhãn, ví dụ 3V3/VDD, SCK/I2S_SCK); `same_local_global_label`, 2 `isolated_pin_label` (ESP_UART_RX/TX @104.14,64.77/67.31) |
| Cartridge | 114 | 0 | 29 `footprint_link_issues` + 41 `lib_symbol_issues` | 1 error `power_pin_not_driven` (#PWR01 ẩn GND @158.75,80.01, thiếu PWR_FLAG); 7 `unconnected_wire_endpoint` (đoạn dây thừa @57.15,124.46..142.24 và @73.66,142.24; cả 8 chân CN3 vẫn nối đúng trong `.net`); 28 `pin_to_pin`; `multiple_net_names` GND/GND_IO, OUT_A/AMP_OUT |

Phân loại: pin không nối thật = 0 (kiểm bằng `.net`: CN3 Cartridge pin 1..8 đều có net; CN3 Main GND/5V_ANA/3V3_MIC/I2S/MCLK/DIN_ANA đều có). Output xung đột = 0 (mọi `pin_to_pin` là Unspecified/Passive/Input). `ESP_UART_RX/TX` chỉ nối pad U2.36/37 (UART0 không ra header/test pad; lập trình qua USB native; thuộc HV-B).

## 3. DRC + parity

| Board | Error | Warning thật/đáng chú ý | Artefact môi trường |
|---|---|---|---|
| Main | 4 `hole_clearance` | `silk_edge_clearance` ×6, `silk_over_copper` ×6, `silk_overlap` ×29, `nonmirrored_text_on_back_layer` ×1 ("3V3_MIC"), `duplicate_footprints`/`extra_footprint` ×2 `REF**`, `footprint_symbol_field_mismatch` (USB1 thiếu trường Manufacturer) | `lib_footprint_issues` ×33, `lib_footprint_mismatch` ×2 (Q1, Q2 SOT-23 khác bản KiCad stock: lệch phiên bản lib 9↔10) |
| Cartridge | 2 `hole_clearance` | `silk_overlap` ×59, `silk_over_copper` ×3, `duplicate_footprints`/`extra_footprint` ×2 `REF**` | `lib_footprint_issues` ×29, `lib_footprint_mismatch` ×3 (TP3, TP8, TP11) |

Giải thích các mục chính:

| Mức | Vị trí | Bằng chứng | Ý nghĩa / đề xuất |
|---|---|---|---|
| RISK | `REF**` Main @(102.97,91.27) và @(140.57,108.28); Cartridge @(78.56,65.08) và @(108.31,44.18) | DRC: `extra_footprint` + `duplicate_footprints` (cả 2 chỗ cùng ref `REF**`); `hole_clearance` 0,000 mm (pad 1 không net D0,95 mm @+1,53 mm sát NPTH 2,1 mm). Footprint `Mounting_Wuerth_WA-SMSI-M1.6_H1mm_9774010633` (standoff SMD) | Không phải linh kiện thiếu trong schematic: là 2 standoff cơ khí/board, không có symbol, không có trong CSV BOM. Đề xuất: đặt ref H1/H2 + thêm vào BOM nếu lắp bằng PCBA, hoặc thay bằng lỗ NPTH thuần (MountingHole). Nhà máy có thể cảnh báo pad chạm mép lỗ (0 mm) |
| NOTE | Main USB1 pad B1 (127,02;105,55), B12 (120,92;105,55) | `hole_clearance` 0,140 mm < 0,17 mm (ràng buộc board) so với NPTH 0,65 mm của chính USB1 | Do footprint EasyEDA `TYPE-C-SMD_SBC-160S1A-20-S412`; lệch nhỏ, chấp nhận nếu nhà máy cho ≥0,1 mm; hỏi nhà máy hoặc bỏ pad GND B1/B12 sát lỗ |
| NOTE | Main silk | `silk_edge_clearance` U2, USB1, CN3 chạm Edge.Cuts; `silk_over_copper` ref F1/R7/Q2/U1 | Chỉ ảnh hưởng đọc ký hiệu; silk bị cắt khi sản xuất |
| NOTE | Cartridge silk | `silk_overlap` 59 | Chữ ref chồng nhau trên 0603 dày; khó đọc khi hàn tay; không ảnh hưởng điện |
| NOTE | Main `nonmirrored_text_on_back_layer` "3V3_MIC" | DRC | Chữ đọc ngược khi nhìn từ mặt sau; sửa cho đọc đúng |
| NOTE | `04_INMP441.kicad_sch` (12/6) còn trong thư mục Main | Sheet đang dùng là `04_ ICS-43434` (tên có dấu cách) | File tồn đọng, không nằm trong hierarchy; dễ nhầm khi mở |

Parity: không có linh kiện trên PCB thiếu trong sch (chỉ 2 `REF**`/board nói trên) và không có symbol thiếu footprint. 0 `unconnected_items`.

## 4. Board, track nguồn, vùng đồng, anten

| Hạng mục | Main | Cartridge | Bằng chứng |
|---|---|---|---|
| Lớp | 2 (F.Cu/B.Cu) | 2 | `pcb_dump.py` |
| Outline | kín, 43,0 × 41,7 mm (bbox gồm nét; x 100,73..143,71, y 69,9..111,5), có khuyết ở mép trên cho anten | kín, 35,1 × 26,3 mm, bo góc | Edge.Cuts liền chuỗi, DRC không báo outline |
| Lỗ gắn | 2 NPTH D2,1 (chéo) | 2 NPTH D2,1 (chéo) | `*-NPTH.drl` |
| Track tối thiểu | 0,2 mm; via 0,7/0,3 (một phần 0,8/0,4) | 0,2 mm; via 0,7/0,3 | drill report |
| Vùng GND | 1 zone F+B đã fill (~2020 mm²), `island mode` = bỏ đảo, 0 đảo chết, thermal | 1 zone F+B đã fill (~968 mm²) | `gnd_pour.py` |
| Via GND | 8 | 4 | `gnd_pour.py` |

Độ rộng track nguồn (mục tiêu ≥0,4 mm cho ~500 mA):

| Mức | Net | Đoạn hẹp | Đánh giá |
|---|---|---|---|
| NOTE | Main /VBUS | thân 0,25–0,3 mm (121,5;99,6 → 121,8;101,6, ~2,5 mm, F.Cu), fanout USB-C 0,2 mm (≈10 mm tổng) | Dưới 0,4 mm nhưng ngắn; IPC-2221 (1 oz, ΔT 10 K) ≈0,7–0,9 A cho 0,2–0,25 mm; nhưng đây là đường USB 5 V có thể 500 mA+; nên nới ≥0,4 mm phần thân |
| NOTE | Main /3V3_SYS | 0,25 mm dài ~10,4 mm (106,7;99,2 → 106,7;88,8) và các đoạn nối TP2 | Nhánh tải nhỏ (TP/điện trở kéo); trục chính tới ESP32 và AP2112K là 0,4 mm |
| NOTE | Main /3V3_MIC | 0,2 mm (107,4..111,3; 83,5) | Dòng mic vài mA, đạt |
| OK | Main /VBAT 0,4 và 0,6 mm; /5V_ANA 0,4; /5V_RAW, /5V_LAB_FUSED 0,4; BAT_RAW, VBAT+ 0,4 | | |
| NOTE | Cartridge /3V3_CART 0,35 (trục), 0,2 (nhánh ngắn vào U3, C9..C11); /5V_ANA 0,4 (trục) và 0,2 (stub tụ) | | Tải vài chục mA, đạt |

Không có track nguồn nào mỏng tới mức gây sụt áp/nóng đáng kể (R ≈ vài chục mΩ). Via 0,3 mm drill/0,7 mm: vòng khuyên 0,2 mm, nằm trong khả năng nhà máy phổ thông; nhớ chọn quy trình cho 0,3 mm.

Anten ESP32-S3-WROOM-1 (Main U2 @124,05;77,81):

- Module nhô ra ngoài mép board: courtyard y 64,78, mép board trên y 69,88 (chỗ khuyết y 71,67): phần anten (≈y 65..71,7) nằm ngoài board, 5,1 mm tính từ mép board cao nhất. Đây là bố trí tốt.
- Trong dải anten ước lượng (x 114,27..133,82; y 64,78..72,05), lưới 585 điểm: 0 điểm có track; đồng GND chỉ ở dải mép y 71,67..72,05 và hai góc x<115 / x>133,6 (33 điểm F, 42 điểm B). Không có rule-area keepout nào được khai báo (`rule areas: []`); vì anten nhô ra ngoài board nên không bắt buộc, nhưng nên thêm keepout đồng ở hai góc board (x 113,65..115, y 69,9..72 và phía phải) để chắc chắn.
- RISK: kim loại gần anten: CN3 B8B-XH-A (B.Cu, @139,28;81,4, dài ~17,5 mm theo y 72,7..90,2) cách mép phải module (133,1) chỉ ≈3,2 mm; U3 B6B-XH-A (B.Cu, @105,01;79,54) cách mép trái module (113,65) ≈5,6 mm. Dây và vỏ connector có thể làm lệch/đục cộng hưởng anten. Đề xuất: đo RSSI/VSWR trên mẫu, hoặc dời connector xa ≥10–15 mm, hoặc quay board cho connector ra phía đối diện anten.

## 5. Gerber / drill

Có đủ: F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge_Cuts, PTH.drl, NPTH.drl, drill report, `.gbrjob`, mỗi board (xuất bằng KiCad 9.0.8 trên Linux).

| Mức | Hạng mục | Bằng chứng | Đề xuất |
|---|---|---|---|
| RISK | Thiếu F.Paste (và B.Paste) | Không có file paste trong `Gerber/`; footprint có khẩu paste (Main F.Paste 12,9 kB, Cartridge 30,6 kB khi xuất lại ở `gerber_regen/`) | Cần nếu làm stencil/PCBA (đặc biệt LGA mic ICS-40730, TSSOP-14, WROOM EPAD). Xuất thêm F.Paste |
| NOTE | Gerber so với PCB | Main: Gerber 16:56:58–16:57:12, PCB lưu 16:59:27 (PCB mới hơn 2,5 phút); Cartridge: Gerber 16:24:33, PCB 16:23:54 (đồng bộ). Xuất lại bằng KiCad 10.0.8 rồi so (bỏ header): Mask, Edge, PTH, NPTH giống hệt cả hai board; F.Cu/B.Cu chỉ khác dòng header và 3 điểm bắt đầu vùng (cùng số dòng 9259 / 4600 và 6119) = cùng hình học; F.Silkscreen khác lớn (Main 82,2 kB so 75,8 kB; Cartridge 78,1 kB so 54,8 kB) | Đồng/mask/drill khớp PCB hiện tại. Silk lệch do font/chữ (KiCad 9 Linux so với 10 Windows) hoặc sửa silk sau 16:57: chưa phân biệt được. Nên designer xuất lại Gerber từ PCB cuối cùng sau khi chốt |
| NOTE | PTH Main | T3 0,7 mm (4 lỗ có 4 slot): slot chân vỏ USB-C | Nhà máy cần hỗ trợ slot mạ; ghi chú trong đơn |
| NOTE | Drill | Main: PTH 73 lỗ (0,3 ×34, 0,4 ×6, 0,7 ×4, 0,9 ×8, 1,0 ×7, 1,1 ×14), NPTH 4 (2,1 ×2 lỗ gắn, 0,65 ×2 USB1). Cartridge: PTH 39 (0,3 ×27, 0,4 ×4, 0,9 ×8), NPTH 3 (1,5 ×1 lỗ âm mic, 2,1 ×2) | Hợp lý |

## 6. Decoupling (khoảng cách pad-pad thẳng, `decoupling.py`)

| Chân | Tụ gần nhất | Khoảng cách | Đánh giá |
|---|---|---|---|
| Main U2 ESP32 pin 2 (3V3) | C4 100nF | 2,1 mm | Tốt |
| | C5 22uF | 3,7 mm | Tốt |
| Main U2 EN | C3 1uF | 6,6 mm | Chấp nhận (RC reset) |
| Main U2 IO1 (VBAT_ADC) | C8 100nF | 2,5 mm | Tốt |
| Main U1 AP2112K IN / OUT | C1 1uF 2,5/1,7 mm; C2 1uF 1,7 mm | | Tốt |
| Cartridge U1 mic VDD | C1 100nF | 1,9 mm | Tốt |
| Cartridge U2 MCP6022 VDD | C4 10uF 1,4 mm; C3 100nF 2,1 mm | | Tốt |
| Cartridge U3 PCM1808 VCC (5V_ANA) | C9 100nF 1,9 mm; C8 10uF (điện phân 6,3 mm) 8,1 mm | | 100nF sát; 10uF xa |
| Cartridge U3 VDD (3V3) | C11 100nF 2,2 mm; C10 10uF 6,0 mm | | Chấp nhận |
| Cartridge U3 VREF | C13 100nF 1,9 mm; C12 10uF điện phân 11,6 mm | | NOTE: 10uF xa chân VREF; có 100nF sát nên chấp nhận, nhưng nên dời C12 gần hơn (hoặc thêm 10uF/1uF 0603 sát) |

VMID: C15 100nF cách MCP6022 pin 5 (VINB+) 1,7 mm, tốt.

## 7. Tách analog/digital trên cartridge, MCLK/BCLK (`analog_digital.py`, `misc.py`)

Bố trí: mic U1 (90,0;52,3), MCP6022 U2 (87,6;59,1), PCM1808 U3 (96,8;56,1), connector CN3 (89,8;44,7). Digital (MCLK/BCLK/WS/ADC_DOUT) từ CN3 phía trên và ra test pad TP4/5/6 phía dưới; analog nằm giữa.

| Mức | Cặp | Bằng chứng | Đề xuất |
|---|---|---|---|
| RISK | BCLK song song ADC_L (đầu vào ADC) | B.Cu: 10,3 mm của BCLK có khe hở <1,0 mm tới ADC_L (min 0,59 mm @95,4;54,8), 8,6 mm tới ADC_VREF (min 0,48 mm @98,8;54,8), 2,0 mm tới MIC_P (0,47 mm @88,0;46,6), 1,7 mm tới VMID | Tăng khe hở ≥1,5–2 mm hoặc chèn guard GND giữa hai đường; kẹp VREF/VINL bằng GND |
| RISK | MCLK gần ADC_VREF | 4,4 mm trong <1,0 mm; WS gần ADC_VREF 2,2 mm, ADC_L 0,7 mm; ADC_DOUT gần ADC_L 3,0 mm | Như trên; thêm điện trở nối tiếp 22–47 Ω gần nguồn phát để giảm cạnh |
| RISK | Via GND rất ít | Cartridge 4 via GND cho cả hai mặt; Main 8 | Thêm via stitching (mỗi ~5–8 mm, và sát mic, MCP6022, PCM1808, dọc đường clock) để đường hồi GND ngắn |
| NOTE | Đường clock đi ngang dưới/gần TP thử | MCLK 35,6 mm, WS 39,4 mm, BCLK 30,5 mm trên board 35×26 mm | Dài hơn cần thiết do đi vòng; test pad vẫn là stub chung với net |

## 8. Footprint và linh kiện

| Mức | Hạng mục | Bằng chứng | Đề xuất |
|---|---|---|---|
| RISK | Lỗ âm mic ICS-40730 (Cartridge U1) | NPTH D1,50 mm @(90,49;52,27), tâm lệch +0,52 mm so với tâm footprint (89,97;52,27); `Cartridge_board-NPTH.drl` T1 1,5 mm ×1. Datasheet DS-000139 Rev 1.1: lỗ PCB không nhỏ hơn cổng âm 1,5 mm, khuyến nghị 2,0 mm (`references/datasheets/ICS-40730_DS-000139_Rev1.1.pdf.txt`, dòng 724–729) | Đã có lỗ xuyên. Tăng lên 2,0 mm để hết nguy cơ che cổng khi lệch tâm; xác minh tâm port theo hình land pattern của datasheet (chưa đo được tâm port từ tệp này: NOT_RUN) |
| RISK | Mặt B quanh lỗ âm | Test pad B.Cu TP14 (91,88;55,17) và TP7 (89,05;55,22) cách tâm lỗ ≈3,2–3,5 mm | Gioăng/đệm kín ở mặt B cần mặt phẳng, bỏ TP trong bán kính gioăng (xem phiếu cơ khí) |
| NOTE | ICS-43434 trên Main | Không có footprint mic trên Main_board (BOM không có ICS-43434); mic nối qua U3 B6B-XH-A (6 chân, B.Cu) | Không có lỗ âm trên Main, đúng thiết kế; kiểm lỗ âm ở board mic bên ngoài |
| NOTE | Tụ điện phân SMD cực tính | Cartridge C5 47uF 35V (pad1 = /VMID, pad2 = GND), C8/C10/C12 10uF 50V (pad1 = 5V_ANA/3V3_CART/ADC_VREF, pad2 = GND); footprint `CAP-SMD_BD6.3-...` có đánh dấu cực (vạt chéo + polygon) trên F.Silk ở phía pad 1 | Dấu cực có mặt; xác nhận pad1 = (+) theo datasheet LCSC C14162 / C3344 trước khi hàn. Kiểm chiều cao tụ so với vỏ cơ khí |
| NOTE | Tụ 0603 22uF/10uF: định mức điện áp chưa ghi | CSV BOM chỉ ghi giá trị. Main C5 22uF (3V3_SYS), C6 10uF (3V3_MIC); Cartridge C2 22uF (ghép AC mic, DC ≈0,72 V), C4 10uF **trên 5V_ANA** | C4 phải ≥10 V (khuyến nghị 16 V X5R/X7R); 22uF/10uF 0603 mất 50–70% điện dung ở 3–5 V DC bias (C5 ≈7–10 uF thực dụng). Ghi định mức vào BOM (chuyển cho HV-E) |
| NOTE | Q1, Q2 AO3401A | `lib_footprint_mismatch` SOT-23 | Chỉ lệch bản lib; xác nhận pinout G/S/D theo datasheet AO3401A trong HV-A |

## 9. Đã kiểm

ERC cả 8+3 sheet (JSON); DRC `--schematic-parity --all-track-errors --severity-all` cả hai board; số lớp, outline kín, kích thước, lỗ gắn; độ rộng track theo net và toạ độ; via; zone GND đã fill (không đảo chết); anten (lưới 585 điểm); khoảng cách decoupling tới chân nguồn; khe hở digital-analog cùng lớp; Gerber đủ lớp, xuất lại và so sánh nội dung; drill; BOM so với PCB (ref, footprint); cực tính tụ điện phân trên silk.

## 10. Chưa kiểm / NOT_RUN

- Tâm cổng âm thật của ICS-40730 so với tâm NPTH (cần hình land pattern của datasheet).
- Định mức điện áp và loại điện môi tụ 0603 (BOM không ghi) và chiều cao tụ điện phân so với vỏ cơ khí.
- Kiểm tra mô phỏng EMC, trở kháng USB D+/D− (0,2 mm; ngắn), crosstalk bằng tool số: chỉ đo khe hở hình học.
- Đối chiếu Gerber với CAM viewer của nhà máy (DFM online); kiểm tra stencil, paste (chưa có file).
- Silkscreen của Gerber so với PCB (không phân biệt được lệch font và sửa nội dung).
- Thư viện PCM_*/EasyEDA/Snapeda: không có trên máy này, nên mọi `lib_*`/`footprint_link_issues` (62 Main + 70 Cartridge ERC, 33+29 DRC) coi là artefact môi trường, không đánh giá footprint theo thư viện.
