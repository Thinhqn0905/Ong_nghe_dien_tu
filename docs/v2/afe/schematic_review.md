# Tự kiểm schematic A1 — V2-W2C

Ngày 2026-11-29 (Asia/Bangkok). **CONDITIONAL / DESIGN_ASSUMPTION**. PASS dưới đây chỉ là kiểm source CAD, tài liệu và khả năng tái tạo; không phải đo phần cứng. Nguồn đầy đủ URL/revision/hash/ngày truy cập: [sources.json](sources.json) và manifest run. Bảng kỳ vọng net được viết trong `check_netlist.py` trước khi tạo `generate.py` của V2.

| Dòng yêu cầu | Đối chiếu độc lập | Kết quả/artifact |
|---|---|---|
| Chỉ sửa phạm vi giao; không layout/V1 | Brief, master §1–3/6.3/15/16; D15–36 | Diff trong ba vùng cho phép; V1 chỉ import, hash snapshot |
| KiCad 10, source/PDF/netlist | Master §6.3 | Project 4 trang A3, KiCad 10.0.8, source sinh lại được |
| A1 SE, đúng mic, bottom-port | DS-000139 Rev1.1 tr.6 bảng4/tr.8 | U1.1 3V3; .2 MIC_P; .3 NC; .4 GND; netlist PASS |
| U1 custom từng chân | DS tr.6 bảng4 | 1 VDD, 2 OUTPUT+, 3 OUTPUT−, 4 GND; tên OUT+/OUT− viết gọn đúng nghĩa; 4/4 PASS |
| Decouple mic | DS tr.9 Fig7 | C1 100 nF VDD–GND; ghi yêu cầu đặt sát chân |
| Land/hole mic | DS tr.11 Fig8/9, tr.13 Fig10; top view tr.6 | Pad Ø0,9, pitch1,2, offset2,34; ring Ø2,9/2,3; NPTH2,0; package4,72×3,76×3,50; kiểm số pad/kích thước và xem PNG |
| Bias/Cin | D-V2-08; bảng C1; DS tr.8/9 | C2 2,2 µF/R1 100k về VBIAS; effective≥1,1 µF; chưa xác nhận exact part |
| Gain 10× | D-V2-08; gain noninverting | R2 9k0,1%/R3 1k0,1%, 1+9/1=10; feedback trước R6 |
| U2 custom từng chân | DS20001685F tr.15 bảng3-1 cột MCP6022 SOIC | 1 OUTA, 2 INA−, 3 INA+, 4 VSS, 5 INB+, 6 INB−, 7 OUTB, 8 VDD; 8/8 PASS |
| Buffer/nguồn op-amp | DS tr.15 §3.5, C1 reference | 5 V; R4/R5 10k, C3 47 µF (+) VMID; B follower .6=.7 VBIAS; C4/C5 100nF/1µF |
| Cout/RC | D-V2-08; SLES177B tr.19 Fig26/tr.21 §10.1.3 | R6 100Ω/C6 10nF, C7 2,2µF, không phân cực; không gọi RC159kHz là lọc Nyquist |
| U3 custom từng chân 1–5 | SLES177B tr.3 Pin Functions | 1 VREF, 2 AGND, 3 VCC5V, 4 VDD3V3, 5 DGND; 5/5 PASS |
| U3 custom từng chân 6–10 | SLES177B tr.3 | 6 SCKI, 7 LRCK, 8 BCK, 9 DOUT, 10 MD0; 5/5 PASS |
| U3 custom từng chân 11–14 | SLES177B tr.3 | 11 MD1, 12 FMT, 13 VINL, 14 VINR; 4/4 PASS |
| Hai rail ADC/decouple | SLES177B tr.4/19 Fig26/tr.21 §10.1.1–2 | VCC5 V C9/C10 100nF ceramic+10µF electrolytic; VDD3,3 V C11/C12 tương tự; cực + về rail; tụ sát IC |
| VREF chỉ decouple | SLES177B tr.19 Fig26/tr.21 §10.1.4 | U3.1 C13/C14 100nF ceramic+10µF electrolytic xuống GND, cực + ở VREF; không nối VBIAS; PASS |
| AGND/DGND | SLES177B tr.21 §10.1.2 | U3.2/.5 cùng GND; yêu cầu nối dưới IC ghi trên trang4; routing chưa làm |
| Strap 000 cứng | Brief Wave2, D-V2-09; SLES177B tr.16 bảng2/3 | U3.10/.11/.12 trực tiếp GND; không lắp R7–9; khác pull-down10k của ICD/C1, đề xuất coordinator cập nhật sau |
| Clock/slave/I2S | D-V2-09; SLES177B tr.14 bảng1/tr.16 bảng2/3/tr.17 Fig24 | GPIO8 MCLK4,096MHz, GPIO4 BCLK1,024MHz, GPIO5 WS16kHz, DOUT GPIO6; 64 BCK/frame, 24/32bit |
| VINL/VINR | SLES177B tr.19 Fig26; C1 reference | VINL C7; VINR C8 2,2µF AC-ground, giữ DC bias nội; DESIGN_ASSUMPTION chờ A-B01 |
| JST custom từng chân | ICD08 bảng J_CART; JST eXH tr.1/4/5 | 1 3V3, 2 GND_PWR, 3 BCLK, 4 WS, 5 GND_IO, 6 DIN, 7 MCLK, 8 5V; 8/8 PASS |
| Connector/mechanical | ICD08/11; JST tr.4/5 | B8B-XH-A/XHP-8/SXH-001T-P0.6; 1:1 theo circuit, hai mặt phản chiếu; J1 cartridge fixture PROVISIONAL, chưa chứng minh fit |
| Test point yêu cầu + C1 | Brief, C1 netlist | 14 TP gồm VBIAS, AMP_OUT, ADC_VREF, MCLK/BCLK/WS/DOUT,5V/3V3/GND,MIC_P,AFE_IN,VMID,ADC_L; từng ref/net/value kiểm độc lập |
| ERC | KiCad mặc định, không thêm exclusion/suppress | 0 lỗi/0 cảnh báo; 4 loại check bị bỏ qua mặc định KiCad được liệt kê nguyên văn ở erc.rpt |
| Netlist riêng, expected trước | `check_netlist.py` | 17 net,87 đầu chân nối,1 NC; so toàn bộ tập chân, không chỉ số net |
| BOM/footprint đầy đủ | Sourcing CSV đã có, thư viện KiCad/local | 38/38 value/footprint PROVISIONAL; file footprint có thật và hash; 3 IC có sourcing lead, phần còn lại pending |
| Chống tự kiểm cùng lỗi | Three negative controls | Đảo J1.1/.8, đổi R2 thành19k, nối OUT− xuống GND: checker phải trả mã khác0, cả3 bị bắt |
| Render/tự xem từng trang | Brief/D34/D35 | PDF4trang,PNG150dpi; xem mỗi trang và mic footprint, nhật ký ở handoff |
| Chạy lại mới | Output contract | Hai run mới so source/net/4PNG/footprint; đường dẫn chính xác ở handoff |
| Bảo toàn FAIL | Evidence Integrity | Run đầu lỗi export SVG do thiếu thư mục, và PDF chữ xoay chồng được giữ trong run175334Z; không dùng làm kết quả cuối |

Ba khả năng sai và phép kiểm tương ứng: (1) pinout header cũ cấp nhầm rail → so từng chân ICD + thử đảo J1; (2) symbol tự vẽ đúng tên sai số pad hoặc footprint mic phản chiếu → bảng 34 chân từ datasheet, hình top-view tr.6 xoay90° đối chiếu PNG footprint và kiểm pad1/2/3; fit/marking thật còn pending; (3) ERC0 vẫn sai gain/OUT−/VREF → bảng net đầy đủ + 38 giá trị + negative controls, xác nhận VREF không tải VBIAS. Các kiểm này không chứng minh noise, độ ổn định, nguồn hay dữ liệu I2S thực tế.
