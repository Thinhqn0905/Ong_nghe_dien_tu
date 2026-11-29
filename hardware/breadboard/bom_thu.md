# BOM thử bench

BOM này phục vụ fixture thử từng nhánh trên DevKit (DIN GPIO6). Vật tư main V3 được đối chiếu theo [BOM lắp máy](../handoff/07_bom.csv) và [ICD](../handoff/08_pin_map_icd.md), với đúng 01 INMP441 và 01 ICS-40730 dùng chung bộ A/B.

Số lượng cho một setup mỗi lần. Xác nhận nhãn, lô, rating và continuity trên mẫu. Tình trạng mẫu PENDING_HARDWARE. ICS-40730 và carrier còn PENDING_PROCUREMENT. Dùng thiết bị sẵn của lab theo cấu hình đã kiểm.

| Nhóm | Mục | SL | Ghi chú |
|---|---|---:|---|
| Chung | ESP32-S3 DevKit được phép hoặc fixture ESP32-S3-WROOM-1-N8R8 với EN/BOOT/nạp | 1 | Xác định schematic/nhãn của mẫu, 3,3 V logic và chế độ nguồn |
| Chung | USB–UART mức logic 3,3 V, cáp USB/cổng console | 1 bộ | Không lấy rail từ dây VCC USB–UART. TC/fixture phải hỗ trợ nguồn được chọn |
| Chung | Nguồn giới hạn dòng có 3,3/5 V, DMM, scope ≥3 kênh và LA, đầu dò và ESD | 1 bộ | Đo riêng mass, rail, logic. Lưu trace đã time-align |
| D-B01/02 | HS1271V / INMP441 | 1 | Kiểm chân theo ảnh và chữ trên mẫu |
| D-B01/02 | Tụ 100 nF, R 100 kΩ | 1 mỗi loại | Chỉ thêm nếu breakout thiếu |
| D-B01/02, A-B01–03, P-B02 | R 160 kΩ, 51 kΩ 1% và C 100 nF | 1 bộ | Sense VIN → GPIO1 theo D32, lấy ở đầu nguồn trước LDO của MCU đã xác minh |
| A-B01–03 | PCM1808PWR TSSOP-14 trên carrier đã hàn hoặc module được phép | 1 | Trace nhãn → chân IC. Kiểm rail tách biệt, clock ngoài, strap thấp và linh kiện có sẵn |
| A-B01–03, A1 bare | R7/R8/R9 10 kΩ 1% | 3 | MD0/MD1/FMT, mỗi chân kéo riêng xuống DGND theo D-V2-12 |
| A-B01–03 | C7 TDK C2012X7R1E225K125AB (2,2 µF X7R 25 V 0805, D-V2-21), C8 2,2 µF MLCC không phân cực ≥10 V, C9/C11/C13 100 nF, C10/C12/C14 Nichicon UWT1C100MCL1GB (10 µF/16 V điện phân SMD, D-V2-21) | 1 / 1 / 3 / 3 | C7 hiệu dụng ≥1,1 µF ở DC bias. C10/C12/C14 cực dương lần lượt ở VCC/VDD/VREF, cực âm về GND. Đếm linh kiện sẵn trên module |
| A-B01–03 | B8B-XH-A(LF)(SN), XHP-8, SXH-001T-P0.6 và dây theo ICD | 1 header / 1 housing / 8 cos | Khi dùng J_ANA và hàn trực tiếp phía A1. Nếu tháo được cả hai đầu, thêm J1 cùng mã header, 1 XHP-8 và 8 cos phía A1. Kiểm pin 1, hai dây hồi GND và continuity từng sợi |
| Main V3, digital và analog | MAIN.R5 0 Ω, MAIN.C9 100 nF, MAIN.C11 4,7 µF | 1 mỗi loại | Giữ R5 và hai tụ trên 3V3_MIC khi lắp main riêng analog. Kiểm continuity qua R5 và 3,3 V tại MAIN.J7.1 trước khi nối A1. [BOM main](../handoff/07_bom.csv) |
| A-B01–03, FT-2R | F1 Bourns MF-NSMF020X-2, PTC 1206 giữ 200 mA tại 23 °C | 1 | LCSC C210358 chờ ngoại lệ. RXEF050 THT dự phòng cho fixture rời sau xác minh hãng/lô. Xem [BOM main](../handoff/07_bom.csv) và [điều kiện thử](fixture_two_rail.md). |
| A-B01/02 | Generator sine, kết cuối, attenuator, dây shielded và dây hồi ngắn | 1 bộ | Đo Vrms dưới tải, ratio từng tần số, trở ra gồm generator và nhiễu ở băng đo |
| A-B02/03 | MCP6022-I/SN SOIC-8 đã hàn carrier | 1 | VDD 5 V, hai nửa dùng cho gain và đệm VBIAS |
| A-B02/03 | R1 100 kΩ 1%, R2 9 kΩ 0,1%, R3 1 kΩ 0,1%, R4/R5 10 kΩ 1%, R6 100 Ω 1% | 1 / 1 / 1 / 2 / 1 | Bias đầu vào, hồi tiếp gain 10×, chia VMID và cách ly tải |
| A-B02/03 | C2 TDK C2012X7R1E225K125AB (2,2 µF X7R 25 V 0805, D-V2-21), C3 47 µF 10 V, C4 100 nF, C5 1 µF 10 V, C6 10 nF C0G | 1 mỗi loại | C2 hiệu dụng ≥1,1 µF ở DC bias. C3 cực dương tại VMID. C7/C8 dùng lại từ A-B01 |
| A-B02 | Trở nguồn giả và kết cuối MIC_P khoảng 180 Ω | 1 bộ | Trở ra tổng của pad khi kích, trở kết cuối tương đương khi đo nền |
| A-B03 | ICS-40730, carrier bottom-port đã lắp, C1 100 nF | 1 bộ | `BLOCKING_ANALOG_BENCH`, `PENDING_PROCUREMENT`. Kiểm lỗ âm thông, pin 1, lô và nhãn carrier. [Procurement](../../docs/design/sourcing/procurement_decision.md) · [Carrier](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md) |
| P-B01 | AP2112K-3.3TRG1 SOT-25 và fixture, tụ 1 µF X7R/X5R | 1 + 2 | Tụ thử theo datasheet, đo C hiệu dụng, kiểm revision cụm nguồn sau đó |
| P-B01/02 | Tải điện tử hoặc RL tải có rating, probe nhiệt, nguồn lập trình ramp/dip | 1 bộ | Tải 10/33/100/150 mA. Giới hạn nhiệt và công suất theo fixture đã duyệt |
| P-B02 | R 10 kΩ, C 1 µF, nút RESET thường hở. Fixture chọn nguồn AA/OFF/USB nếu thử đúng baseline | 1 bộ | Xác minh mạng EN của board, tránh lắp song song với RC có sẵn. Q1/SW1 và đầu vào theo [mạch tham chiếu](../handoff/reference_circuits.md) |
| G1–G4 | FT-801 nguyên bản, ống PVC Y-05, 1 thân, 2 loại kẹp, gioăng, 2 bộ vít M3/đệm/ê-cu, dây rút, tee kiểm kín | 1 bộ | Ba chiều dài 15/30/60 mm tự do. Các thông số fit chờ G0 |
| G1–G4 | Phantom/fixture, bộ kích và reference dải 20–2000 Hz, gauge lực, gá đỡ thân và dây | 1 bộ | Kiểm nguồn ở 20–60 Hz và thông tin hiệu chuẩn reference. Giữ setup ảnh/rating |

Chọn vật tư fixture analog theo cấu hình ADC/A1 và cách kết thúc dây. Trên main V3, A-A gắn J7 và để J2 rỗng. MAIN.R4 lắp cố định, chỉ kéo xuống DIN_DIG. A1.R5 10 kΩ thuộc mạch VMID. [ICD main](../handoff/08_pin_map_icd.md)

Giá trị và designator analog theo [BOM KiCad A1](../schematic/cartridge_a1/bom_analog.csv) và [netlist A1](../schematic/cartridge_a1/cartridge_a1.net). A-B01 thực hiện khi có PCM1808 và fixture phù hợp. A-B02 thêm MCP6022 cùng mạng A1 và dùng lại ADC đã hiệu chuẩn. Hai ca điện độc lập với việc có mẫu ICS-40730.
