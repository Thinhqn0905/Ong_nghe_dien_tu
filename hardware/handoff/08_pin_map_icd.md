# 08 · ICD pin map main V3 dual và V2 legacy

## V3 dual — source hiện hành, CONDITIONAL_ELECTRICAL

D-V3M-06/07 sửa cùng project `stethoscope_v1`; không có main PCB thứ hai. **GPIO21/pad23 chốt D-V3M-10 (codex-D), chờ kỹ sư duyệt**; hằng số `DIN_ANA_GPIO` trong `generate.py`. Main V2 bên dưới là legacy, không dùng bảng GPIO6 analog hoặc preset analog V2 cho main V3. Xem [dual ICD](../../docs/v3m/electrical/dual_icd.md) và [khả thi firmware](../../docs/v3m/fw/dual_capture_feasibility.md).

| Cổng V3 | Pin | Net main | GPIO / pad module | Đích |
|---|---:|---|---|---|
| J2 J_DIG | 1 | 3V3_MIC | — | INMP441 VDD |
| J2 J_DIG | 2 | GND | — | GND mic |
| J2 J_DIG | 3 | I2S_SCK | 4 / 4 qua R2 | INMP441 SCK |
| J2 J_DIG | 4 | I2S_WS | 5 / 5 qua R3 | INMP441 WS |
| J2 J_DIG | 5 | I2S_SD (DIN_DIG) | 6 / 6 | INMP441 SD; R4 100 kΩ, TP7 |
| J2 J_DIG | 6 | GND | — | L/R = GND, slot trái |
| J7 J_ANA | 1 | 3V3_MIC | — | A1.J1.1 3V3_CART |
| J7 J_ANA | 2 | GND | — | A1.J1.2 GND_PWR |
| J7 J_ANA | 3 | I2S_SCK | 4 / 4 qua R2 | A1.J1.3 BCLK |
| J7 J_ANA | 4 | I2S_WS | 5 / 5 qua R3 | A1.J1.4 WS |
| J7 J_ANA | 5 | GND | — | A1.J1.5 GND_IO |
| J7 J_ANA | 6 | DIN_ANA | 21 / 23 qua MAIN.R28 | A1.J1.6 ADC_DOUT |
| J7 J_ANA | 7 | MCLK | 8 / 12 qua R27 | A1.J1.7 → SCKI |
| J7 J_ANA | 8 | 5V_ANA | — | A1.J1.8; chỉ nguồn J6/F1/Q2 |

J2 đổi sang **B6B-XH-A(LF)(SN)**, footprint XH6P 2,50 mm; housing XHP-6 + 6 terminal SXH-001T-P0.6 phía main. Không drop-in header 2,54 mm V2. J7 giữ B8B-XH-A(LF)(SN), XHP-8 + 8 terminal; **8P 1:1 với A1.J1**, A1 không đổi. Pin header ghi theo số circuit JST, không theo ảnh nhìn phích. [JST eXH tr.1,3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf).

Đường analog: A1.U3.9 → A1.R28 → A1.J1.6 → MAIN.J7.6 → MAIN.R28.2 → MAIN.R28.1 → U1.23 / **TP10** (`DIN_ANA_MCU`). MAIN.R28 khác **A1.R28**, cùng MPN 0603WAF0000T5E/0603/0 Ω như R2/R3/R27. R28 main dùng cách ly tại MCU; damping nguồn phát vẫn là A1.R28. R4 chỉ tải digital, giữ lắp trên main cố định kể cả A-A. TP7 đo digital, TP10 đo analog phía MCU; không nối chúng.

Một master GPIO4/5 fan-out BCLK/WS tới **cả J2 và J7**, MCLK GPIO8 chỉ tới J7.7 (ngoài TP8). Giữ R2/R3 trước điểm rẽ; R riêng từng nhánh chỉ xét khi trace chứng minh cần, chưa thêm buffer. Xem [ràng buộc clock](10_pcb_constraints.md#fan-out-clock-v3-và-hai-din).

| Cấu hình trên main V3 | Cổng / mode | Điều kiện |
|---|---|---|
| A-D | J2; DIGITAL_ONLY | J7 rỗng, nguồn J6 tắt |
| A-A | J7; ANALOG_ONLY V3/GPIO21 | J2 rỗng; hai rail ổn định trước clock |
| B | J2 + J7; DIGITAL_ONLY / ANALOG_ONLY / DUAL_CAPTURE | Đúng 01 INMP441 + 01 ICS-40730 của bộ A, giữ nguồn cả hai nhánh; chọn stream bằng phần mềm |

Bỏ cấm lắp J2+J7 **chỉ cho main V3 đã tách DIN**. Giữ cấm nối SD/DOUT, harness Y và hot-swap. Hai harness/strain relief riêng; không gom 14 dây vào khe V2 7 mm. Native USB J3 dùng cho dual raw; J4/J5 UART giữ hồi quy single. Không sửa firmware trong gói schematic; analog V2 vẫn GPIO6 trên main V2. Giữ FT-2R, CH2 5,00 V/30 mA, không power gating; tắt/ngắt/xả mọi nguồn trước thay dây, TP9 <0,5 V trước thao tác J6. Reverse-current D-V2-25/26 còn FAIL, G0 và phép đo nguồn/clock/DIN/alignment **PENDING_HARDWARE**.

## V2 legacy — chỉ áp dụng main trước revision dual

Toàn bộ các bảng và quy trình từ đây xuống mô tả V2 draft 6, giữ để hồi quy. Cấm J2+J7 đồng thời trên main V2 vì chung DIN. Không dùng source/PDF hiện hành để lắp theo bảng V2; tái tạo V2 bằng `generate.py --case v2_main --output-dir <run>`.

**Phiên bản** V2 draft 6 · **Owner** w2-icd / Codex-E · **Đầu vào** D28–D36, D-V2-16, main sheet 08 và KiCad A1 `6f008fa`, review D, datasheet hãng và ESP-IDF 6.1.1 · **Điểm mở** review lại, nguồn pin 5 V, mẫu connector/carrier và trace I²S · **Ngày** 2026-11-29

Giao diện tham chiếu `CONDITIONAL` cho ESP32-S3-WROOM-1-N8R8. Cùng một cổng trên main cho hai cartridge, mỗi lần lắp một cartridge khi đã tắt mọi nguồn. Digital GPIO4/5/6 và preset analog GPIO4/5/6/8 có bằng chứng `FIRMWARE_BUILD`. Đầu nối và dây là `DESIGN_ASSUMPTION`, fit và tín hiệu điện `PENDING_HARDWARE`. [Firmware w1-fw](../../reports/handoff/v2_w1-fw.md)

## Tên rail và tín hiệu giữa hai board

| Vị trí | Tên trên main | Tên trên A1 / ý nghĩa |
|---|---|---|
| MAIN.TP1 | `VBAT` | VIN sau SW1, trước AP2112. Cực dương pack tại MAIN.J1.1 là `BAT_RAW`. |
| MAIN.J7.1 → A1.J1.1 | `3V3_MIC` sau MAIN.R5 | `3V3_CART`, nguồn 3,3 V từ main tới cartridge. |
| A1.J1.6 → MAIN.J7.6 | `I2S_SD`, gọi là `DIN` theo chiều vào MCU | `ADC_DOUT`, dữ liệu từ A1.U3.9 qua A1.R28 tới MCU GPIO6. |
| MAIN.J7.7 → A1.J1.7 | `MCLK` sau MAIN.R27 | `MCLK`, clock từ GPIO8 tới SCKI A1.U3.6. |

## J_CART · đầu nối đề xuất

Trên schematic main V2, `J7 = J_CART` (reference `J7`, Value `J_CART`).

Main dùng header có vỏ định hướng JST XH **B8B-XH-A(LF)(SN)**, top entry, 8 chân bước 2,50 mm. Bó dây cartridge dùng housing **XHP-8** và terminal **SXH-001T-P0.6**, dự kiến dây AWG26 có OD cách điện 0,9–1,9 mm phù hợp dải terminal. XH giữ bằng gờ ma sát, cần giữ dây riêng tại gá. Main V2 giữ J2 sáu chân cho fixture V1. Chỉ gắn J2 hoặc J_CART mỗi lần. [JST XH, tr. 1, 3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [Kiểu khóa JST](https://www.jst-mfg.com/product/index.php?lang=en&series=277)

Số chân là **No. 1 circuit** theo bản vẽ JST ở cả header và housing. Đánh dấu pin 1 trên main và dây, theo đúng số hốc khi bấm cos. Hai mặt ghép nhìn trực diện có thứ tự phản chiếu. Xác nhận 1→1, …, 8→8 trên jig đối chiếu, hoặc kiểm từng hốc tới pad cartridge nếu đầu kia hàn trực tiếp. Chiều bên dưới nhìn từ main.

> **CẢNH BÁO CẤP ĐIỆN — 5 V chỉ ở chân 8. Chân 3 là BCLK logic 3,3 V.**
>
> Khi đã tắt mọi nguồn, kiểm continuity cả 8 đường của dây analog theo số circuit và kiểm cách ly rail với nhau, với GND và với các chân tín hiệu. Giữ cartridge rời, cấp nguồn giới hạn dòng cho fixture và đo từng hốc so với GND, đối chiếu bảng dưới. Xác nhận chân 1 có 3,3 V và chỉ chân 8 có 5 V ở fixture analog. Tắt nguồn, chờ rail về 0 V rồi mới gắn cartridge và cấp điện lại. Dừng nếu sai pin, sai rail hoặc có chập. Bảng Gate C1 cũ đưa 5 V vào chân 3 nên không dùng để lắp.

| Chân | Net / WROOM | Chiều / mức danh định | Cartridge INMP441 | Cartridge ICS-40730 + AFE + PCM1808 |
|---|---|---|---|---|
| 1 | 3V3_CART / rail main | Main → cartridge · 3,3 V | VDD mic (IC chân 7), CHIPEN (chân 8) lên VDD tại mic nếu đưa ra | VDD PCM1808 chân 4 và VDD ICS-40730 chân 1 theo A1 |
| 2 | GND_PWR | Hồi nguồn · 0 V | GND chung của mic | Hồi nguồn 3,3 V/5 V, AGND PCM1808 chân 2 qua mass cục bộ |
| 3 | BCLK / GPIO4, pad 4 | Ra · logic 3,3 V · 1,024 MHz | SCK chân 1 | BCK chân 8, input ở slave |
| 4 | WS / GPIO5, pad 5 | Ra · logic 3,3 V · 16 kHz | WS chân 3 | LRCK chân 7, input ở slave |
| 5 | GND_IO | Hồi tín hiệu · 0 V | GND chung, đường hồi clock/SD | DGND PCM1808 chân 5 qua mass cục bộ, đường hồi clock/DOUT |
| 6 | DIN / GPIO6, pad 6 | Vào · logic 3,3 V | SD chân 2 | DOUT chân 9 |
| 7 | MCLK / GPIO8, pad 12 | Ra ở preset analog · logic 3,3 V · 4,096 MHz | Hốc bỏ cos, NC. Firmware digital đặt MCLK unused | SCKI chân 6, đồng bộ với BCK và LRCK |
| 8 | 5V_ANA | Main → cartridge · 5,0 V danh định | Hốc bỏ cos, NC. Rail tắt với fixture digital | VCC PCM1808 chân 3 và VDD MCP6022 chân 8 theo A1. Cần rail 5 V đã được duyệt và đo dưới tải |

GND_PWR và GND_IO là hai dây hồi của cùng một GND main. Nối cả hai ở cartridge. Với PCM1808, nối trực tiếp AGND và DGND dưới IC như TI §10.1.2, giữ dòng hồi clock tránh đường mic/bias. Bó dây mẫu dùng hai dây hồi GND, không có dây shield riêng. Đường analog mic → AFE → ADC ở cùng cartridge. [PCM1808 tr. 3–4, 21](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Lắp main theo nhánh

| Linh kiện / cổng | Digital qua J7 | Digital fixture V1 qua J2 | Analog qua J7 |
|---|---|---|---|
| MAIN.R5 0 Ω, MAIN.C9 100 nF, MAIN.C11 4,7 µF | Lắp | Lắp | Lắp. Kiểm 3,3 V tại MAIN.J7.1 trước khi gắn A1. |
| MAIN.R4 100 kΩ trên SD | Lắp theo phương án V1 sau khi kiểm pull-down trên breakout | Như cấu hình J7 | Để trống khi lắp riêng analog theo nhóm BOM. Nếu dùng lại main đã lắp R4, ghi cấu hình và kiểm DOUT khi đo A-B01. |
| Cổng cảm biến | Gắn INMP441 vào J7 và để J2 rỗng | Gắn INMP441 vào J2 và để J7 rỗng | Gắn A1 vào J7 và để J2 rỗng. Có thể giữ header J2 trên main dùng chung. |

Lọc BOM main theo `COMMON` và nhóm nhánh tương ứng. Đối chiếu bảng lắp với schematic main trang 5 và 9, netlist, BOM và FT-2R. [BOM V2](07_bom.csv) · [Fixture](../breadboard/fixture_two_rail.md)

## Chế độ và chân cục bộ

- **INMP441.** ESP cấp clock, mic ở slave. Philips I²S, 24 bit MSB trước, trễ một BCLK, hai slot 32 bit. L/R (chân 4) nối GND trên cartridge để lấy slot trái lúc WS thấp. Nối các chân GND 5/6/9 và decouple VDD sát IC. Đặt pull-down SD 100 kΩ trên bus tại main theo phương án V1 R4, kiểm breakout trước khi cộng thêm điện trở. Các số chân IC tra theo datasheet, thứ tự header HS1271V cần đo continuity trên mẫu D27. [INMP441 Rev. 1.1, tr. 4–5, 8, 10–12](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)
- **PCM1808 tham chiếu.** Ở `6f008fa`, bare A1 kéo **MD0 chân 10, MD1 chân 11 và FMT chân 12** xuống DGND qua **R7, R8 và R9, mỗi điện trở 10 kΩ**, lần lượt. Dùng netlist đúng revision để lắp. SLES177B tr. 16 Bảng 2/3 quy định 000 cho Philips I²S slave. ESP master 16 kHz, 24 bit, 64 BCK/frame, SCKI = 256 × Fs. AFE vào VINL chân 13 qua C7 2,2 µF, preset đọc slot 0. VINR chân 14 ghép AC về AGND qua C8 2,2 µF để giữ bias DC nội, cần xác nhận A-B01. VREF chân 1 chỉ decouple về AGND. VDD số 2,7–3,6 V, VCC analog 4,5–5,5 V tại chân chip, danh định 3,3 V và 5 V. [PCM1808 tr. 3–4, 7, 14–17, 19–21](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Đồng bộ F02](14_OPEN_ISSUES.md)
- **ICS-40730 A1.** VDD chân 1 dùng 3V3_CART trong dải 1,5–3,63 V, chân 4 về GND. OUT+ chân 2 tới MCP6022 qua tụ ghép A1 C2, OUT− chân 3 để NC. MCP6022 gain 10× tham chiếu dùng 5V_ANA và tạo VBIAS cục bộ. CONDITIONAL theo D-V2-08. [Schematic KiCad A1](../schematic/analog_v2/) · [ICS-40730 DS-000139 Rev. 1.1, tr. 3, 6, 8](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/DS-000139-ICS-40730-v1.1.pdf?VersionId=IVQKr8vz7woyQPI5EBsWrZWWRALQNIAC)
- **Đối chiếu header.** D-V2-09 chốt GPIO8. J_CART main và J1 của A1 dùng cùng thứ tự theo bảng trên. Dây có header hai đầu nối 1:1 theo số circuit. Khi hàn trực tiếp phía A1, đấu mỗi hốc J_CART đến đúng net tương ứng trên cartridge. Ghi revision ICD và đánh dấu chân 1 trên bó dây. [Bảng J1 và điểm đến từng chân](../../docs/v2/afe/reference_netlist.md#giao-diện-j1-theo-icd-08-và-d-v2-09) · [Netlist KiCad A1](../schematic/analog_v2/analog_v2.net)

## Kiểm xung đột WROOM-1-N8R8

Tập GPIO cartridge **4, 5, 6, 8** có bốn pad riêng **4, 5, 6, 12**. So với Bảng 3-1 và §4 của datasheet WROOM v1.8, giao của tập này với từng nhóm giữ riêng dưới đây đều rỗng. GPIO8 có chức năng phụ TOUCH8/ADC1_CH7/SUBSPICS1. D28, schematic V1 và preset hiện tại cho phép thử GPIO8 làm I²S MCLK ở V2 analog. Review lại nếu đổi variant, sơ đồ main hoặc preset. [WROOM v1.8, Bảng 1-1 tr. 3, Bảng 3-1 tr. 11–12, §4 tr. 13–15](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)

| Chức năng giữ riêng | GPIO / pad | Xử lý |
|---|---|---|
| Strap | GPIO0 / 27, GPIO3 / 15, GPIO45 / 26, GPIO46 / 16 | Giữ BOOT, JTAG, VDD_SPI và ROM/boot theo cấu hình module. GPIO3 theo eFuse và mạch strap của main. |
| Octal PSRAM N8R8 | GPIO35–37 / 28–30 | Dành cho PSRAM theo chú thích Bảng 3-1. |
| Native USB | GPIO19–20 / 13–14 | D−/D+ hai chiều qua R9/R8, U5 tại J3. Shield J3 về GND. |
| UART | GPIO43 / 37, GPIO44 / 36, GPIO17 / 10 | UART0 TX/RX J4 chân 2/3, chân 1 GND. UART1 TX J5 chân 1, chân 2 GND, 921600 baud 8N1. Logic 3,3 V với mass chung, để hở VCC USB–UART. |
| Đo VBAT | GPIO1 / 39 | Analog vào ADC1_CH0, 160 kΩ/51 kΩ + 100 nF, chờ 30 ms. D31 dừng digital dưới 4,0 V. Preset bench PCM1808 giữ mặc định này khi dùng sense nguồn MCU. Ngưỡng pin analog chờ D-V2-10. |
| LED, EN và nguồn MCU | GPIO7 / 7, EN / 3, VDD / 2, GND / 1, 40, EPAD 41 | LED tùy chọn. D35 dùng EN RC 10 kΩ/1 µF + nút reset và brownout nội. ESP-IDF 6.1.1, `components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power` dòng 33–34, ghi `ESP_BROWNOUT_DET_LVL_SEL_3` là 2,98 V. Firmware bật `CONFIG_ESP_BROWNOUT_DET=y` và chọn mức 3. Ngưỡng silicon trên mẫu `PENDING_HARDWARE` (T01). VDD/GND theo hướng dẫn module. [sdkconfig.defaults](../../firmware/capture_i2s/sdkconfig.defaults#L6-L8) |

## Dây, trình tự lắp và điểm đo

- **Chiều dài dây điện `DESIGN_ASSUMPTION`.** Mẫu đầu 50 mm, giới hạn thử ban đầu 100 mm, đo theo đường dây từ đầu header main tới đầu hàn hoặc đầu nối trên cartridge. Giữ dây clock và đường hồi gần nhau, cố định bó dây, tránh đường mic/bias và antenna. Theo D-V2-20, MAIN.R27 và A1.R28 lắp 0 Ω mặc định, lần lượt ở nguồn phát MCLK và DOUT. MAIN.TP8 và A1.TP7 nằm phía đầu nối sau điện trở. [Ràng buộc PCB](10_pcb_constraints.md#điện-trở-nối-tiếp-mclk-và-din) · [Ghi chú gá và khe dây PROVISIONAL](11_connector_mechanical.md)
- **Lắp nguội.** Dừng capture, tắt SW1, ngắt AA, USB, nguồn bench và adapter USB–UART đang cấp điện. Xác nhận 3V3_CART và 5V_ANA đã về 0 V trước khi tháo. Tháo cartridge cũ, chọn preset tương ứng, kiểm cực tính và continuity hai GND, kiểm cách ly rail/clock, strap và pin 1, rồi lắp đến hết gờ giữ. Dùng duy nhất một cartridge, một nguồn phát DIN, **cấm hot-swap và cấm dây Y/DIN song song**.
- **Cấp nguồn và thu.** Chọn AA hoặc USB cho baseline digital theo SW1. Analog chỉ chạy khi đã cấp được rail VDD và VCC đúng tại ADC, chung GND, kiểm chống cấp ngược và trình tự rail trước khi phát clock. Gate nguồn `PENDING_HARDWARE`. Nguồn 3×AA/VIN/USB thô chưa được duyệt làm 5V_ANA. Với bench, rail 5 V điều chỉnh chỉ đi qua đường nguồn fixture đã kiểm cách ly, tránh cấp đồng thời qua module ADC và J_CART. Digital dùng warm-up 512 ms của preset. Analog firmware bỏ mặc định 3,5 s = 56.064 mẫu (`CAPTURE_PCM1808_SETTLING_MS` = 3500, D-V2-11, FIRMWARE_BUILD). Mốc A1 ≥3,5 s tính từ khi hai rail và clock ổn định là DESIGN_ASSUMPTION để kiểm settling AFE. C/D đối chiếu bằng trace trước khi chốt. [Nguồn và giới hạn](09_power_budget.md) · [Firmware w1-fw](../../reports/handoff/v2_w1-fw.md)
- **Điểm đo V2.** Ghi cả tên board và net theo bảng dưới. Dùng MAIN.TP2 khi cấp CH1 theo FT-2R và đo MAIN.TP9 sau Q2. J6 nhận CH2 5,00 V / 30 mA qua F1 Bourns MF-NSMF020X-2 (PTC 1206, giữ 200 mA tại 23 °C) và Q2 AO3401A đến J_CART.8 theo D-V2-16. Nguồn 3V3 main đi qua AP2112/R5. Cách ly đầu ra LDO nếu fixture cấp trực tiếp 3,30 V theo D-V2-10. Trên cartridge đo rail tại chân IC, GND gần tín hiệu, SCK/BCK, WS/LRCK, SD/DOUT, MIC_P, AFE_IN, VMID, VBIAS, AMP_OUT, ADC_L và ADC_VREF. Dùng probe điện dung thấp, đường mass ngắn, trace clock tại đầu nhận và DIN tại MCU. Kiểm overshoot, 64 BCLK/frame, trễ một bit, slot trái, đồng bộ SCKI và setup/hold. TI đặc tả tải DOUT 20 pF. Ghi LA/scope/raw cùng chiều dài dây và preset. [PCM1808 tr. 4, 7, 21](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Mạch tham chiếu](reference_circuits.md)
- **Đối chiếu V1.** J2 chân 1–6 lần lượt 3V3_MIC, GND, SCK, WS, SD, GND cho L/R. MAIN.TP1–TP7 giữ các net trong bảng dưới. Dùng sơ đồ J2 V1 cho fixture cũ và Bảng J_CART cho bó V2. [Netlist V1](../schematic/stethoscope_v1/check_netlist.py) · [Điểm đo V1](test_points_bringup.md) · [Dây bench](../breadboard/wiring.md)

| Pad trên main | Net main | Pad cùng số trên A1 | Net A1 |
|---|---|---|---|
| MAIN.TP1 | VBAT (VIN sau SW1) | A1.TP1 | VBIAS |
| MAIN.TP2 | 3V3_SYS | A1.TP2 | AMP_OUT |
| MAIN.TP3 | EN | A1.TP3 | ADC_VREF |
| MAIN.TP4 | GND | A1.TP4 | MCLK |
| MAIN.TP5 | I2S_SCK | A1.TP5 | BCLK |
| MAIN.TP6 | I2S_WS | A1.TP6 | WS |
| MAIN.TP7 | I2S_SD | A1.TP7 | ADC_DOUT |
| MAIN.TP8 | MCLK | A1.TP8 | 5V_ANA |
| MAIN.TP9 | 5V_ANA | A1.TP9 | 3V3_CART |

Các pad còn lại trên A1 gồm A1.TP10 GND, A1.TP11 MIC_P, A1.TP12 AFE_IN, A1.TP13 VMID và A1.TP14 ADC_L. [Netlist main](../schematic/stethoscope_v1/stethoscope_v1.net) · [Netlist A1](../schematic/analog_v2/analog_v2.net)
