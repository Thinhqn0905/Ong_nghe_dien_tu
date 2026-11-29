# Ràng buộc giao kỹ sư PCB

## Fan-out clock V3 và hai DIN

**Source hiện hành V3 dual · CONDITIONAL_ELECTRICAL**, D-V3M-06/07. GPIO9/pad17 PROVISIONAL, codex-D chốt M-W3. Các mục V2 bên dưới giữ cho legacy; dòng DIN chung GPIO6 chỉ áp dụng main V2.

| Tuyến V3 | Kết nối / placement cần review |
|---|---|
| BCLK | U1.4 → R2 0 Ω → J2.3 + J7.3 + TP5; R2 sát nguồn trước điểm fan-out trên main |
| WS | U1.5 → R3 0 Ω → J2.4 + J7.4 + TP6; R3 sát nguồn trước điểm fan-out |
| MCLK | U1.12 GPIO8 → R27 0 Ω → J7.7 + TP8; không tới J2 |
| DIN_DIG | J2.5 → U1.6 + R4 100 kΩ + TP7; không nối J7.6 |
| DIN_ANA | J7.6 → R28.2 / R28.1 → U1.17 GPIO9 + TP10; R28 0 Ω sát MCU để cách ly. Damping tại nguồn DOUT vẫn A1.R28 sát A1.U3.9 |

Hai tải clock dùng hai harness riêng, mẫu 50 mm/nhánh và thử 100 mm (`DESIGN_ASSUMPTION`), hồi GND liên tục, không nhánh cụt dài khi chỉ gắn A. Chưa có trace/stackup/C tải thật: giữ R2/R3 chung là delta tối thiểu; **R riêng mỗi nhánh/buffer PENDING_HARDWARE**, kỹ sư xét nếu ringing/setup/hold fail rõ trên trace. Không lấy RC sweep làm mô hình ringing. Không nối hai clock output; I²S0 master là nguồn duy nhất, I²S1 RX slave đọc lại clock trong MCU.

Đo đồng thời tại cả SCK mic và BCK ADC, WS/LRCK, SCKI ADC, GPIO6/9. Tại Fs16 kHz: 64 BCLK/WS, 256 MCLK/WS, MCLK/BCLK=4. INMP441 tr.5/11–12: SCK high/low ≥50 ns, WS hold ≥20 ns. TI SLES177B tr.7/16–18: slave BCK high/low ≥1,5 tSCKI (366,211 ns danh định), LRCK setup/hold ≥50/10 ns, rise/fall ≤20 ns; DOUT delay tới40 ns tại tải20 pF. Kiểm abs max và VIH/VIL tại rail thực, overshoot/undershoot, duty và skew; không suy timing từ tần số 1 MHz. [Nguồn/hash và giới hạn](../../docs/v3m/electrical/dual_icd.md#clock-topology-phần-điện).

Không routing/Gerber trong gói này. Giữ FT-2R, rail/backfeed/nhiệt/inrush/ripple chưa qua bench; không tắt riêng rail một nhánh khi clock còn chạy. USB19/20 và UART giữ nguyên; firmware analog V2 không tương thích DIN GPIO9 trên V3. [ICD V3/legacy](08_pin_map_icd.md).

## Ràng buộc kế thừa V2

**Phiên bản** V2 draft 4 · **Owner** Kỹ sư / C / E · **Đầu vào** D21/D33–D35, D-V2-09/12/15, schematic main/A1, ICD 08 và datasheet · **Điểm mở** review điện/cơ, chốt footprint và đo trên mẫu · **Ngày** 2026-11-29

| Khối | Ràng buộc và điểm review |
|---|---|
| MCU/RF | Dùng footprint ESP32-S3-WROOM-1 cho N8R8. Kiểm vùng anten theo mục bên dưới. Giữ EN/strap xa nguồn nhiễu. |
| USB và nguồn | U5 sát J3, đường hồi ESD ngắn, shield GND, cặp USB 90 Ω theo stackup kỹ sư. Kiểm chân/footprint U5 và J3, DC rating selector, switching/backfeed, nhiệt AP2112 theo copper/vỏ và tụ hiệu dụng. |
| Digital mic | Xác nhận HS1271V G0, port trùng gioăng và đường âm. Tụ local sát nguồn mic; chừa footprint damping tại driver, đo cạnh tại đầu nhận, GND hồi liên tục dưới clock. |
| Analog mic/AFE/ADC | DS-000139 Rev.1.1 tr. 11 H. 8–9 đề xuất lỗ PCB Ø2 mm cho port package Ø1,5 mm. Kiểm đồng tâm, solder mask/paste, dấu pin 1 và vùng gioăng theo carrier thật. Footprint mic tham chiếu đã có trong source A1. Land pattern, lỗ và keep-out cuối chờ kỹ sư đối chiếu mẫu (`PENDING_HARDWARE`). Giữ đường mic/AFE ngắn, xa RF, clock và boost. [Source KiCad A1](../schematic/analog_v2/) · [Netlist](../../docs/v2/afe/reference_netlist.md) |
| Handoff | Kỹ sư review ERC/netlist, sample fit, test point truy cập được và cách cách ly bench. [Checklist V1](../REVIEW_CHECKLIST.md) · [G0 cơ khí](../../mechanical/measurement_checklist.md) |

Mức DESIGN_ASSUMPTION và PROVISIONAL cho footprint. CAD cơ khí và source schematic là đầu vào để kỹ sư thực hiện layout/routing/DFM sau review.

## Điện trở nối tiếp MCLK và DIN

| Tín hiệu | Schematic hiện tại | Đề xuất cho kỹ sư |
|---|---|---|
| MCLK | GPIO8 (MAIN.U1 pad 12) → MAIN.R27 → MAIN.J7.7 → A1.J1.7 → SCKI (A1.U3.6). | Đặt MAIN.R27 sát GPIO8, trước nhánh rẽ TP8 và đường tới J7. Giữ nhánh rẽ MAIN.TP8 ngắn. |
| DIN_ANA (V3) | DOUT (A1.U3.9) → A1.R28 → A1.J1.6 → MAIN.J7.6 → MAIN.R28 → GPIO9 (MAIN.U1 pad 17, PROVISIONAL) + MAIN.TP10. | Đặt A1.R28 sát U3.9, trước nhánh rẽ A1.TP7 và J1.6. MAIN.R28 sát MCU để cách ly. |
| DIN_DIG (V3) | INMP441 SD → MAIN.J2.5 → GPIO6 (MAIN.U1 pad 6) + R4 100 kΩ + TP7. Không nối J7.6. | Damping (nếu cần) sát chân SD của INMP441 nếu carrier cho phép. |
| DIN (legacy V2) | DOUT → A1.R28 → A1.J1.6 → MAIN.J7.6 → GPIO6, MAIN.J2.5 dùng chung net. Chỉ áp dụng main V2, cấm gắn J2 + J7 đồng thời. | Như V2. |

D-V2-20 quy định lắp **0 Ω** mặc định cho R27/A1.R28 (V3 thêm MAIN.R28), footprint 0603. Có thể để trống (DNP) khi cần cách ly tín hiệu. Dải thử **22–33 Ω** là `DESIGN_ASSUMPTION`, cùng dải với R2/R3 trên main (BCLK/WS). BCLK/WS fan-out tới cả J2 và J7: giữ hai nhánh ngắn, cân đối. Giữ mặt hồi GND liên tục dưới các tuyến số và tách MCLK khỏi MIC_P/AFE_IN. Đo cạnh tại chân nhận SCKI, GPIO6 và GPIO9 với bó dây 50 mm rồi 100 mm theo ICD. So ringing, mức logic và timing trước khi chọn điện trở. TI lưu ý giảm tải điện dung DOUT, cân nhắc buffer sát ADC khi đường DOUT dài và kiểm timing SCKI so với BCK/LRCK ở slave. [Schematic main tr. 4, 5, 9](../schematic/stethoscope_v1/stethoscope_v1.pdf) · [Schematic A1 tr. 4](../schematic/analog_v2/analog_v2.pdf) · [ICD 08](08_pin_map_icd.md) · [TI SLES177B tr. 7, 21 §10.1.5–6](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Điểm nối mass và tụ bypass trên A1

U3 PCM1808 có **AGND chân 2** và **DGND chân 5**. Nối hai chân trực tiếp tại một điểm trở kháng thấp ngay dưới thân U3 theo TI. Trong schematic cả hai cùng net GND. GND_PWR (J1.2) và GND_IO (J1.5) cũng cùng GND. Gom hồi dòng mic, MCP6022, VINL/VINR, VCC và VREF về vùng AGND. Gom hồi VDD, các strap và đường số SCKI/LRCK/BCK/DOUT về vùng DGND. Bố trí theo vùng để dòng xung tránh input/bias, đồng thời duy trì mặt hồi liên tục dưới clock từ connector đến U3. [TI SLES177B tr. 3, 21–22 §10.1.1–4 và Hình 28](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

| Tụ trên A1 | Chân cấp và chân hồi cục bộ | Kiểm bố trí |
|---|---|---|
| U3 C9 100 nF / C10 10 µF 16 V | VCC chân 3 (5V_ANA) → AGND chân 2 | Ưu tiên C9 sát VCC, C10 ngay sau C9 trên cùng nhánh cấp cục bộ. |
| U3 C11 100 nF / C12 10 µF 16 V | VDD chân 4 (3V3_CART) → DGND chân 5 | Ưu tiên C11 sát VDD, C12 ngay sau C11 trên cùng nhánh cấp cục bộ. |
| U3 C13 100 nF / C14 10 µF 16 V | VREF chân 1 → AGND chân 2 | Ưu tiên C13 sát VREF, C14 cạnh C13. Giữ vòng VREF riêng khỏi đường hồi xung số. |
| U2 C4 100 nF / C5 1 µF | MCP6022 VDD chân 8 (5V_ANA) → VSS chân 4 | C4 cách VDD tối đa 2 mm, đường hồi ngắn về VSS. C5 là tụ đệm trên cùng rail, đặt trong 100 mm theo hãng. |
| U1 C1 100 nF | ICS-40730 VDD chân 1 (3V3_CART) → GND chân 4 | Đặt C1 sát chân VDD và GND của mic. |

Với U3, đặt tụ 100 nF ceramic và 10 µF điện phân sát chân, giữ vòng hồi cục bộ ngắn. D-V2-21 dùng Nichicon UWT1C100MCL1GB, pad 1 (+) về 5V_ANA/3V3_CART/ADC_VREF tương ứng, pad 2 (−) về mass. Dùng Hình 28 để rà vị trí tụ, đồng hồi và via. Với U2, dùng giới hạn 2 mm và 100 mm do Microchip công bố. [Chọn tụ A1](../../docs/v2/afe/cap_selection.md) · [TI SLES177B tr. 21–22 §10.1.1/4 và Hình 28](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Microchip DS20001685F tr. 3, 19 §4.7](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf) · [TDK DS-000139 Rev. 1.1 tr. 6, 8](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf)

C2/C7 dùng TDK C2012X7R1E225K125AB. Kỹ sư duyệt pad 0805 và stencil trước khi dùng footprint tham chiếu. [CR12](14_OPEN_ISSUES.md)

## Keep-out anten ESP32-S3-WROOM-1

Datasheet v1.8 tr. 45 Hình 11-1 cho vùng anten trên module **18 × 6 mm**. Tr. 46 §11.2 dẫn sang hướng dẫn đặt module trên PCB chính. Ưu tiên để toàn bộ đầu anten nhô khỏi mép PCB và điểm cấp RF sát mép. Chừa vùng keep-out trống đồng ở mọi lớp, đường mạch, via và linh kiện. Phía thân module vẫn cần đồng GND và via GND theo hình hãng. Nếu anten phải nằm trong giới hạn outline, dùng phần khoét dưới anten và hai bên theo hình Espressif. Với hình feed bên phải, hình ghi ≥ 15 mm về phía trái, ≤ 2 mm về phía phải và ≤ 1 mm từ đầu anten đến mép ngoài phía trên. [Datasheet WROOM v1.8 tr. 45–46](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Hướng dẫn Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#general-principles-of-pcb-layout-for-modules-positioning-a-module-on-a-base-board)

```text
Nhìn từ trên, phác vị trí ưu tiên

        ngoài mép PCB
           ┌─────────────────┐
           │ anten 18 × 6 mm │
═══════════╪═══════════════●═╪══════ mép PCB chính
           │ thân WROOM      │  ● điểm cấp RF gần mép
           └─────────────────┘
        phía trong PCB chính        J7 và bó dây ở xa anten
```

Khi ráp vào vỏ, dùng khuyến nghị **≥ 15 mm theo mọi hướng** quanh anten để rà khoảng hở với chi tiết vỏ, khay pin, vít kim loại, J7 và bó dây qua các vị trí lắp. Kiểm throughput và tầm liên lạc trên cụm lắp hoàn chỉnh (`PENDING_HARDWARE`). [Hướng dẫn Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#general-principles-of-pcb-layout-for-modules-positioning-a-module-on-a-base-board)
