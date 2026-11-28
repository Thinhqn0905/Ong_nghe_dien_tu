# Netlist tham chiếu A1 — V2-W1C

Ngày 2026-11-29 · owner w1-afe · **CONDITIONAL / MODEL_SIM**. Đây là bảng nối dây để Wave 2 dựng schematic, chưa phải schematic đã ERC hay BOM sản xuất. Không sửa V1. Giá trị tính toán và nguồn: [thiết kế](design.md), [provenance](sources.json).

## Quy ước net và linh kiện

`GND` là cùng một tham chiếu; AGND/DGND nối trở kháng thấp ngay dưới PCM1808 theo SLES177B tr.21 §10.1.2. `+5VA` cấp ADC analog và MCP6022; `+3V3` cấp mic/ADC digital. Chưa có mạch tạo 5 V từ pin; thử bằng nguồn lab giới hạn dòng, không ghép song song nguồn USB/pin. Không nối 5 V vào mic hay ESP32.

| Ref | MPN/giá trị dự kiến | Chân/net chính xác | Ghi chú |
|---|---|---|---|
| U1 | ICS-40730 | 1 VDD→+3V3; 2 OUTPUT+→MIC_P; 3 OUTPUT−→NC; 4 GND→GND | DS-000139 Rev1.1 tr.6 bảng4, tr.8; không short chân3 |
| C1 | 100 nF | U1.1–U1.4 | Sát mic, tr.9; port dưới không bị che |
| C2 | 2,2 µF, ≥10 V, điện dung hiệu dụng ≥1,1 µF | MIC_P–AFE_IN | Nếu phân cực, cực + phía AFE_IN; kiểm leakage, bias/tolerance trên part thật |
| R1 | 100 kΩ 1% | AFE_IN–VBIAS | Đường DC cho input |
| U2 | MCP6022-I/SN, SOIC-8 ứng viên | 1 OUTA→AMP_OUT; 2 INA−→FB; 3 INA+→AFE_IN; 4 VSS→GND; 5 INB+→VMID; 6 INB−→VBIAS; 7 OUTB→VBIAS; 8 VDD→+5VA | DS20001685F tr.15 bảng3-1; B làm buffer, không bỏ floating |
| R2 | 9 kΩ 0,1% | AMP_OUT–FB | G=10; mua đúng giá trị hoặc chọn cặp có ratio được đo |
| R3 | 1 kΩ 0,1% | FB–VBIAS | Không có feedback HPF; DC noise gain cũng 10 |
| R4 | 10 kΩ 1% | +5VA–VMID | Divider riêng, không tải VREF ADC |
| R5 | 10 kΩ 1% | VMID–GND | VMID≈2,5 V |
| C3 | 47 µF, ≥10 V | VMID–GND | Cực + VMID; τ divider = 0,235 s; không đặt tụ lớn trực tiếp ở output buffer |
| C4, C5 | 100 nF + 1 µF | U2.8–U2.4 | Decoupling MCP6022; không phải capacitor tải signal |
| R6 | 100 Ω 1% | AMP_OUT–AA | Isolation khỏi C6 và ADC; feedback lấy trước R6 |
| C6 | 10 nF C0G hoặc film | AA–GND | RC ngoài khoảng159 kHz, theo khoảng gợi ý SLES177B tr.21 §10.1.3 |
| C7 | 2,2 µF, ≥10 V, hiệu dụng ≥1,1 µF | AA–ADC_L | Ưu tiên bipolar/film/ceramic đã kiểm hiệu dụng; hai đầu cùng xấp xỉ2,5 V, không mặc định chiều electrolytic |
| C8 | 2,2 µF, ≥10 V | GND–ADC_R | Kênh phải không dùng: nối AC xuống GND, giữ bias nội; không short DC VINR xuống GND. Đây là DESIGN_ASSUMPTION cần A-B01 xác nhận, datasheet không có chỉ thị riêng cho kênh unused |
| C9,C10 | 100 nF + 10 µF | U3.3–U3.2 | Sát VCC analog |
| C11,C12 | 100 nF + 10 µF | U3.4–U3.5 | Sát VDD digital |
| C13,C14 | 100 nF + 10 µF | U3.1–U3.2 | VREF chỉ decouple, không dùng làm VBIAS; SLES177B tr.19 Fig26, tr.21 |
| R7,R8,R9 | 10 kΩ mỗi điện trở | U3.10→GND; U3.11→GND; U3.12→GND | MD0=0, MD1=0, FMT=0, cố định trước power-on |

Phần lõi AFE là 6R+4C (C2/C3/C6/C7), hai amplifier trong một IC; tổng bảng gồm 9R+14C+mic+op-amp+ADC, chưa tính connector/testpoint. MCP6022-I/SN và PCM1808PWR là ứng viên package, **PENDING_PROCUREMENT**. Không thêm switch gain tự động: thay điện trở khi tắt nguồn.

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
| 3 | VCC | +5VA | 4,5–5,5 V recommended |
| 4 | VDD | +3V3 | 2,7–3,6 V recommended |
| 5 | DGND | GND | Nối AGND tại IC |
| 6 | SCKI | MCLK | Input từ ESP32 master, 4,096 MHz |
| 7 | LRCK | WS | Input từ GPIO5, 16 kHz |
| 8 | BCK | BCLK | Input từ GPIO4, 1,024 MHz |
| 9 | DOUT | ADC_DOUT | Output 3,3 V tới GPIO6 |
| 10 | MD0 | strap R7 | Low, slave auto256/384/512Fs |
| 11 | MD1 | strap R8 | Low |
| 12 | FMT | strap R9 | Low, Philips I²S 24-bit |
| 13 | VINL | ADC_L | Input analog từ C7, 3 Vpp fullscale tại5 V |
| 14 | VINR | ADC_R | C8 xuống GND cho unused channel; vẫn clock/capture hai slot |

## Giao diện đề xuất cho D/E, chưa freeze

Header analog riêng 8 chân: 1 GND; 2 +3V3; 3 +5VA; 4 BCLK; 5 WS; 6 ADC_DOUT; 7 MCLK; 8 GND. Connector/MPN/cable do Wave 2 review. Không tương thích cách cắm header digital 6 chân; cần key/nhãn chống cắm sai. Dây analog mic→AFE càng ngắn càng tốt (đặt cùng cartridge); dây clock/digital bench đề xuất ≤10 cm, là giả định cần scope.

MCLK **GPIO8 (D-V2-09, coordinator chốt 2026-11-29: firmware Gate D và ICD đã dùng GPIO8; GPIO8 là đề xuất ban đầu của C)**. D28 đã dùng GPIO4/5/6 cho BCLK/WS/DIN; GPIO8 không thuộc các chân cần tránh được ghi ở D28. D phải đối chiếu GPIO matrix/board thực, conflict với phần khác và scope tại ADC. V1 không phát MCLK, không đổi pin map V1. Tháo cartridge khi tắt nguồn; chỉ một DOUT nối GPIO6.

Testpoint: MIC_P, AFE_IN, VMID, VBIAS, AMP_OUT, ADC_L, ADC_VREF, +5VA, +3V3, GND, SCKI/BCK/LRCK/DOUT. Wave 2 phải thêm schematic KiCad, kiểm pin/footprint độc lập, ERC và nguồn5 V; bảng này không thay ERC.
