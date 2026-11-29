# Netlist tham chiếu A1 — V2-W2C

Ngày 2026-11-29 · KiCad `6f008fa` · **CONDITIONAL / DESIGN_ASSUMPTION**. A1 có 20 net, 93 đầu chân nối, 1 NC và 41 linh kiện. Đo phần cứng **PENDING_HARDWARE**. [Schematic A1](../../../hardware/schematic/cartridge_a1/cartridge_a1.kicad_sch) · [PDF](../../../hardware/schematic/cartridge_a1/cartridge_a1.pdf) · [Thiết kế C1](design.md) · [Provenance](sources.json) · [Đối chiếu main/A1](../../../reports/handoff/v2_w5-fixture.md)

## Quy ước net và linh kiện

`GND` là cùng một tham chiếu; AGND/DGND nối trở kháng thấp ngay dưới PCM1808 theo SLES177B tr.21 §10.1.2. Tên net theo ICD: `5V_ANA` cấp ADC analog và MCP6022; `3V3_CART` cấp mic/ADC digital. Chưa duyệt nguồn 5 V từ pin/USB thô; thử bằng nguồn lab giới hạn dòng theo fixture đã kiểm cách ly, không ghép song song nguồn. Không nối 5 V vào mic hay ESP32.

| Ref | MPN/giá trị dự kiến | Chân/net chính xác | Ghi chú |
|---|---|---|---|
| U1 | ICS-40730 | 1 VDD→3V3_CART; 2 OUTPUT+→MIC_P; 3 OUTPUT−→NC; 4 GND→GND | DS-000139 Rev1.1 tr.6 bảng4, tr.8; không short chân3 |
| C1 | 100 nF | U1.1–U1.4 | Sát mic, tr.9; port dưới không bị che |
| C2 | TDK C2012X7R1E225K125AB, 2,2 µF / 25 V, X7R không phân cực | MIC_P–AFE_IN | Ceff ≥1,1 µF; pad 0805 chờ kỹ sư duyệt |
| R1 | 100 kΩ 1% | AFE_IN–VBIAS | Đường DC cho input |
| U2 | MCP6022-I/SN, SOIC-8 ứng viên | 1 OUTA→AMP_OUT; 2 INA−→FB; 3 INA+→AFE_IN; 4 VSS→GND; 5 INB+→VMID; 6 INB−→VBIAS; 7 OUTB→VBIAS; 8 VDD→5V_ANA | DS20001685F tr.15 bảng3-1; B làm buffer, không bỏ floating |
| R2 | 9 kΩ 0,1% | AMP_OUT–FB | G=10; mua đúng giá trị hoặc chọn cặp có ratio được đo |
| R3 | 1 kΩ 0,1% | FB–VBIAS | Không có feedback HPF; DC noise gain cũng 10 |
| R4 | 10 kΩ 1% | 5V_ANA–VMID | Divider riêng, không tải VREF ADC |
| R5 | 10 kΩ 1% | VMID–GND | VMID≈2,5 V |
| C3 | 47 µF, ≥10 V | VMID–GND | Cực + VMID; τ divider = 0,235 s; không đặt tụ lớn trực tiếp ở output buffer |
| C4, C5 | 100 nF + 1 µF | U2.8–U2.4 | Decoupling MCP6022; không phải capacitor tải signal |
| R6 | 100 Ω 1% | AMP_OUT–AA | Isolation khỏi C6 và ADC; feedback lấy trước R6 |
| C6 | 10 nF C0G | AA–GND | RC ngoài khoảng159 kHz, theo khoảng gợi ý SLES177B tr.21 §10.1.3 |
| C7 | TDK C2012X7R1E225K125AB, 2,2 µF / 25 V, X7R không phân cực | AA–ADC_L | Ceff ≥1,1 µF; pad 0805 chờ kỹ sư duyệt; hai đầu xấp xỉ 2,5 V |
| C8 | 2,2 µF, ≥10 V | GND–ADC_R | Kênh phải không dùng: nối AC xuống GND, giữ bias nội; không short DC VINR xuống GND. Đây là DESIGN_ASSUMPTION cần A-B01 xác nhận, datasheet không có chỉ thị riêng cho kênh unused |
| C9,C10 | 100 nF ceramic + Nichicon UWT1C100MCL1GB, 10 µF / 16 V | U3.3–U3.2 | Sát VCC analog; C10 pad 1 (+) ở 5V_ANA, pad 2 (−) về GND; SLES177B tr. 19/21 |
| C11,C12 | 100 nF ceramic + Nichicon UWT1C100MCL1GB, 10 µF / 16 V | U3.4–U3.5 | Sát VDD digital; C12 pad 1 (+) ở 3V3_CART, pad 2 (−) về GND |
| C13,C14 | 100 nF ceramic + Nichicon UWT1C100MCL1GB, 10 µF / 16 V | U3.1–U3.2 | C14 pad 1 (+) ở ADC_VREF, pad 2 (−) về GND; VREF chỉ dùng cho bypass; SLES177B tr. 19 H. 26, tr. 21 §10.1.4 |
| R7 | 10 kΩ 1% | U3.10 → MD0 → R7.1, R7.2 → GND | DGND tại U3.5 |
| R8 | 10 kΩ 1% | U3.11 → MD1 → R8.1, R8.2 → GND | DGND tại U3.5 |
| R9 | 10 kΩ 1% | U3.12 → FMT → R9.1, R9.2 → GND | DGND tại U3.5 |

Phần lõi AFE là 6R+4C (C2/C3/C6/C7), hai amplifier trong một IC. Tổng schematic gồm **10R + 14C + 3IC + J1 + 14TP = 42 linh kiện**. C2/C7 và C10/C12/C14 đã gán MPN theo D-V2-21, giữ `PENDING_PROCUREMENT` và footprint **PROVISIONAL**. Schematic cố định 10×, thay điện trở khi tắt nguồn và kiểm lại nếu thử gain khác. [BOM KiCad A1](../../../hardware/schematic/cartridge_a1/bom_analog.csv) · [Chọn tụ A1](cap_selection.md) · [Nguồn IC](../sourcing/sourcing_v2.csv)

| Gain | R2 | R3 | Cách lắp |
|---|---|---|---|
| 1× | 0 Ω | không lắp | Follower, không để input− hở |
| 10× | 9 kΩ | 1 kΩ | Cấu hình khởi đầu |
| 20× | 19 kΩ | 1 kΩ | Chỉ dùng sau kiểm headroom |
| 40× | 39 kΩ | 1 kΩ | Handling dễ clipping; giữ case FAIL |

## PCM1808PWR, TSSOP-14 — top view

Nguồn đối chiếu từng chân: SLES177B tr.3 bảng Pin Functions; mode tr.16 bảng2; format tr.17 Fig24. Không lấy số chân từ hình module bán hàng.

| Chân | Tên | Net | Hướng nhìn từ ADC / xử lý |
|---|---|---|---|
| 1 | VREF | ADC_VREF | Decoupling C13/C14 xuống GND, khoảng0,5VCC |
| 2 | AGND | GND | Ground analog |
| 3 | VCC | 5V_ANA | 4,5–5,5 V recommended |
| 4 | VDD | 3V3_CART | 2,7–3,6 V recommended |
| 5 | DGND | GND | Nối AGND tại IC |
| 6 | SCKI | MCLK | Input từ ESP32 master, 4,096 MHz |
| 7 | LRCK | WS | Input từ GPIO5, 16 kHz |
| 8 | BCK | BCLK | Input từ GPIO4, 1,024 MHz |
| 9 | DOUT | ADC_DOUT | Output 3,3 V tới GPIO6 |
| 10 | MD0 | MD0 | Low qua R7 10 kΩ, slave auto 256/384/512 × Fs |
| 11 | MD1 | MD1 | Low qua R8 10 kΩ |
| 12 | FMT | FMT | Low qua R9 10 kΩ, Philips I²S 24 bit |
| 13 | VINL | ADC_L | Input analog từ C7, 3 Vpp fullscale tại5 V |
| 14 | VINR | ADC_R | C8 xuống GND cho unused channel; vẫn clock/capture hai slot |

## Giao diện J1 theo ICD 08 và D-V2-09

**CẢNH BÁO ĐẤU DÂY:** bảng header Gate C1 cũ có **5VA ở chân 3** không được dùng cho J_CART/J1 hiện tại. **Chân 3 là BCLK logic 3,3 V; 5 V chỉ ở chân 8.** Cắm theo bảng cũ có thể đưa 5 V vào GPIO4/clock. Chân 4 là WS, chân 5 là GND_IO. Kiểm số circuit JST, dấu chân 1 và continuity từng dây khi tắt mọi nguồn trước khi cấp điện; hai mặt ghép nhìn trực diện bị phản chiếu. Fixture cũ phải chuyển theo tên net, không cắm thẳng dựa vào số chân cũ.

| Chân J_CART = J1 | Net theo ICD | Net KiCad main | Net KiCad A1 | Điểm đến trên cartridge analog |
|---|---|---|---|---|
| 1 | `3V3_CART` | `3V3_MIC` | `3V3_CART` | U1.1 VDD, U3.4 VDD; 3,3 V |
| 2 | `GND_PWR` | `GND` | `GND` | GND chung, hồi nguồn |
| 3 | `BCLK` | `I2S_SCK` | `BCLK` | U3.8 BCK ← GPIO4; logic 3,3 V |
| 4 | `WS` | `I2S_WS` | `WS` | U3.7 LRCK ← GPIO5; logic 3,3 V |
| 5 | `GND_IO` | `GND` | `GND` | GND chung, hồi tín hiệu |
| 6 | `DIN` | `I2S_SD` | `ADC_DOUT` | U3.9 DOUT → GPIO6; logic 3,3 V |
| 7 | `MCLK` | `MCLK` | `MCLK` | U3.6 SCKI ← GPIO8; logic 3,3 V |
| 8 | `5V_ANA` | `5V_ANA` | `5V_ANA` | U2.8 VDD, U3.3 VCC; 5 V |

Theo D-V2-12/16, J6.1 → F1.1 qua `5V_LAB_RAW`, F1.2 → Q2.3 qua `5V_LAB_FUSED`, Q2.2 → J_CART.8 và TP9.1 qua `5V_ANA`. J6.2 về GND. F1 là Bourns MF-NSMF020X-2 (1206, giữ 200 mA tại 23 °C). Q2 là AO3401A, cổng Q2.1 kéo về GND qua R26 10 kΩ trên `Q2_GATE`. Cấp 5,00 V / 30 mA qua J6 và kiểm từng hốc trước A-B01 theo D-V2-15. [Sheet 08](../../../hardware/schematic/main/08_Cartridge_V2.kicad_sch) · [Fixture hai rail](../../../hardware/breadboard/fixture_two_rail.md)

**Bỏ pinout header A1 cũ**, dùng [ICD 08](../../../hardware/handoff/08_pin_map_icd.md): **1 3V3_CART; 2 GND_PWR; 3 BCLK; 4 WS; 5 GND_IO; 6 ADC_DOUT (DIN main); 7 MCLK; 8 5V_ANA**. Hai GND cùng net. J1 B8B-XH-A(LF)(SN), pitch 2,50 mm, là đầu fixture trên cartridge; dây XHP-8/SXH-001T-P0.6 nối số circuit 1:1 tới J_CART main. ICD cho phép đầu cartridge hàn trực tiếp; J1 ở đây là phương án fixture có thể tháo, **DESIGN_ASSUMPTION**, cần engineer/E review envelope. Không ép header qua khe 7 mm; xem [cơ khí connector](../../../hardware/handoff/11_connector_mechanical.md). Không phải J2 V1 6 chân. Dây analog đặt cùng cartridge; dây digital mẫu 50 mm, giới hạn thử 100 mm theo ICD, cần scope. Không suy thứ tự chân từ hai mặt phích nhìn trực diện vì chúng phản chiếu.

MCLK **GPIO8 (D-V2-09, coordinator chốt 2026-11-29: firmware Gate D và ICD đã dùng GPIO8; GPIO8 là đề xuất ban đầu của C)**. D28 đã dùng GPIO4/5/6 cho BCLK/WS/DIN; GPIO8 không thuộc các chân cần tránh được ghi ở D28. D phải đối chiếu GPIO matrix/board thực, conflict với phần khác và scope tại ADC. V1 không phát MCLK, không đổi pin map V1. Tháo cartridge khi tắt nguồn; chỉ một DOUT nối GPIO6.

Testpoint theo số: TP1 VBIAS; TP2 AMP_OUT; TP3 ADC_VREF; TP4 MCLK; TP5 BCLK; TP6 WS; TP7 ADC_DOUT; TP8 5V_ANA; TP9 3V3_CART; TP10 GND; TP11 MIC_P; TP12 AFE_IN; TP13 VMID; TP14 ADC_L. SCKI=MCLK, BCK=BCLK, LRCK=WS. Bảng kỳ vọng đầy đủ đầu chân đã viết trước schematic trong [check_netlist.py](../../../hardware/schematic/cartridge_a1/check_netlist.py). Bảng pin custom độc lập: [pin_audit.json](../../../hardware/schematic/cartridge_a1/pin_audit.json). Nguồn 5 V/noise/timing/fit vẫn **PENDING_HARDWARE**.
