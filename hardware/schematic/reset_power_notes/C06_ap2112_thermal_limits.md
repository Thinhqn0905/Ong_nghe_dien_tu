# C06 — giới hạn dòng liên tục AP2112K-3.3TRG1, D25

**AP2112K vẫn CONDITIONAL.** Với VIN=4.95 V và TA=45 °C, giới hạn tính theo target Tj125 °C/VOUT3.3 V là 263 mA; đề xuất bàn giao có biên còn **191 mA** (VOUT3.135 V, chừa20% công suất nhiệt). Đây là DERIVED với θJA184 °C/W tham khảo, chưa cho phép sign-off PCB. Tắt Wi-Fi không tự bảo đảm dòng BLE đủ thấp.

## Datasheet, giả định và công thức

Nguồn [Diodes AP2112 DS39724 Rev.2-2, June2017](https://www.diodes.com/datasheet/download/AP2112.pdf), bản local `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/AP2112.pdf`, SHA256 `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f`:

| Trang | Thông số dùng / giới hạn áp dụng |
|---|---|
| 3 | θJA SOT25=184 °C/W, ghi “No Heatsink”; **Tj absolute max150 °C**. TA vận hành −40…85 °C, VIN2.5…6.0 V. Datasheet không mô tả đủ stack-up/copper để gán θJA này cho PCB cuối |
| 8 | Bản3.3 V: 600 mA tại VIN4.3 V; VOUT±1.5% ở1–30 mA; load regulation max±1%/A. IQ55 µA typ/80 µA max **ở không tải**; dùng80 µA ở tải là giả định kế thừa Rev.B, chưa phải bound ground current mọi tải |
| 8 | Dropout max8/200/400 mV tại10/300/600 mA; shutdown thermal khoảng160 °C là giá trị bảng, **không dùng làm target hoặc thay absolute max150 °C**. θJC96 °C/W không thay θJA |
| 12 | Suffix **K=SOT25**, M=SO-8; AP2112K-3.3TRG1 marking G3P. Không đổi package/MPN trong gói này |

Tái sử dụng target125 °C của Rev.B để chừa25 °C tới absolute max; không biến absolute max thành nhiệt độ được phép chạy liên tục. Với DC/steady thermal:

`Pchip=(VIN−VOUT)·IOUT+VIN·IQ`, `Tj≈TA+θJA·Pchip`.

`Ilimit=min(0.600 A, max(0, [(Tlimit−TA)/θJA−VIN·IQ]/(VIN−VOUT)))`.

VIN là điện áp **tại chân LDO khi có tải**, không phải OCV pack. Bảng không tính ngược battery Ri thành dòng rồi thay VIN cố định; nếu tải làm VIN đổi, phải dùng cặp VIN/IOUT thực. Nhiệt cần worst VIN cao nhất duy trì được; dropout cần VIN thấp nhất trong xung, hai điều kiện khác nhau.

Bảng đề xuất dùng `Pallow=0.8·(125−TA)/184` và VOUTmin=3.135 V (đáy envelope rail ±5%); sau đó trừ VIN·80 µA. **20% là dự phòng công suất**, không đơn giản nhân Iout với0.8 và không phải bảo đảm sai số θJA. Nếu rail thấp hơn3.135 V, điểm đã vi phạm envelope, không dùng bảng này. Cả cột target và đề xuất chỉ áp dụng steady DC và θ184; 600 mA ceiling không chứng minh điện áp/transient đạt mọi corner.

## Bảng dòng liên tục theo VIN × TA

Đơn vị **mA**, làm tròn **xuống**; CSV giữ số chưa làm tròn. Các cột target125 dùng VOUT3.3 V; các cột đề xuất dùng VOUT3.135 V và20% dự phòng công suất. Số chạm600 là cap dòng, không phải chỉ giới hạn nhiệt.

| VIN (V) | Target125 TA25 | TA35 | TA45 | Đề xuất TA25 | TA35 | TA45 |
|---:|---:|---:|---:|---:|---:|---:|
| 3.8 | 600 | 600 | 600 | 600 | 587 | 522 |
| 3.9 | 600 | 600 | 600 | 567 | 511 | 454 |
| 4.0 | 600 | 600 | 600 | 502 | 452 | 401 |
| 4.1 | 600 | 600 | 543 | 450 | 405 | 360 |
| 4.2 | 600 | 543 | 482 | 407 | 367 | 326 |
| 4.3 | 543 | 488 | 434 | 372 | 335 | 298 |
| 4.4 | 493 | 444 | 394 | 343 | 309 | 274 |
| 4.5 | 452 | 407 | 362 | 318 | 286 | 254 |
| 4.6 | 417 | 375 | 334 | 296 | 266 | 237 |
| 4.7 | 387 | 349 | 310 | 277 | 249 | 222 |
| 4.8 | 362 | 325 | 289 | 260 | 234 | 208 |
| 4.95* | 329 | 296 | 263 | 239 | 215 | 191 |

*4.95 V=3×1.65 V là **max khảo sát pin mới Rev.B**, không phải maximum hãng bảo đảm. [Energizer E91NA0426 tr.1](https://data.energizer.com/pdfs/E91NA0426.pdf) cho1.5 V nominal và Ri fresh150–300 mΩ/cell, không cho OCVmax được bảo đảm. Không đọc đỉnh trục đồ thị CCV thành OCVmax. Việc xác nhận max cho đúng loại/lô pack mới còn **BLOCKED**; phải đo pack mới/holder và lấy tolerance nhà cung cấp. Nếu VIN có thể >4.95 V thì dùng công thức tại VIN thực; bảng này chưa bao phủ. Không gán cùng envelope cho USB5 V/5.25 V.

Chỉ để đối chiếu **trần stress150 °C**, VOUT3.3 V, không phải dòng được khuyến nghị:

| VIN (V) | TA25 (mA) | TA35 (mA) | TA45 (mA) |
|---:|---:|---:|---:|
| 3.8 | 600 | 600 | 600 |
| 3.9 | 600 | 600 | 600 |
| 4.0 | 600 | 600 | 600 |
| 4.1 | 600 | 600 | 600 |
| 4.2 | 600 | 600 | 600 |
| 4.3 | 600 | 600 | 570 |
| 4.4 | 600 | 567 | 518 |
| 4.5 | 565 | 520 | 475 |
| 4.6 | 522 | 480 | 438 |
| 4.7 | 484 | 446 | 407 |
| 4.8 | 452 | 416 | 380 |
| 4.95 | 411 | 378 | 345 |

Ở TA45/VIN4.95 V, cột đề xuất cho Pallow0.347826 W, Tj≈109 °C nếu θ đúng184 (chừa16 °C tới target125 và41 °C tới absolute150). θJA tăng lên300 °C/W làm giới hạn cùng cách dự phòng giảm còn khoảng117 mA. Đây là sensitivity, không phải θ đo trên board; dự phòng20% không đủ bù một θ thực bất kỳ. Vỏ kín và nguồn nhiệt ESP32 lân cận phải tính vào TA local.

## Kiểm lại bảy FAIL SIM05 Rev.B

Run gốc `20261128T125736Z_SIM05_revb` giữ nguyên. Script đọc lại `.raw`, `.log`, `.cir`, kiểm SHA256 theo manifest cũ, tính lại toàn bộ `power_metrics` cho bảy case và so summary/status. Không chạy lại suite264case hay thay bộ envelope để có PASS. Các case đều **DC**, TA40 °C, θ184; công suất từ CIRCUIT_SIM, nhiệt DERIVED. Pbudget target125/TA40=0.461957 W.

| Case | OCV (V) | VIN loaded (V) | IOUT (mA) | Pavg (W) | Tj TA40 (°C) | Biên tới125 (°C) | Ilimit125 tại VIN/VOUT actual (mA) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 179 | 4.50 | 4.22494 | 500 | 0.471059 | 126.675 | −1.675 | 490 |
| 219 | 4.95 | 4.72994 | 400 | 0.577635 | 146.285 | −21.285 | 319 |
| 221 | 4.95 | 4.67494 | 500 | 0.696094 | 168.081 | −43.081 | 331 |
| 233 | 4.95 | 4.54989 | 400 | 0.505601 | 133.031 | −8.031 | 365 |
| 235 | 4.95 | 4.44989 | 500 | 0.583553 | 147.374 | −22.374 | 395 |
| 261 | 4.95 | 4.47490 | 500 | 0.620807 | 154.229 | −29.229 | 371 |
| 262 | 4.95 | 4.39988 | 500 | 0.533793 | 138.218 | −13.218 | 432 |

Mọi dòng thực lớn hơn giới hạn125 °C tính tại **chính VIN/VOUT của case**, nên giữ **FAIL_IN_ENVELOPE** cả7/7; case221 và261 còn vượt absolute150 °C. `revb_seven_failures.csv` giữ VOUT actual, biên150 và giới hạn đề xuất TA45 riêng. Không dùng VOUTnominal3.3 để che Vref−1.5% của261. Raw model không có thermal shutdown; rail đẹp trong các case này không chứng minh chip thật hoạt động liên tục.

## So với dòng ESP32-S3: SOURCE_REPORTED và ước lượng

Nguồn [ESP32-S3 Series Datasheet v2.2](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf), tr.67–68 bảng5-8/5-9, điều kiện3.3 V/25 °C. Dòng typical hoặc peak characterization bên dưới **không phải max dòng board N8R8**; không lấy số typ thành bound.

| Chế độ SoC được công bố | Dòng (mA) | Điều kiện |
|---|---:|---|
| Modem-sleep, 80 MHz, một core32-bit, core kia idle | 28.4 /42.6 | Typ1 tắt clock peripheral / Typ2 bật mọi clock peripheral |
| Modem-sleep, 80 MHz, dual core128-bit | 41.8 /56.3 | Cùng hai điều kiện clock |
| Modem-sleep, 160 MHz, một core32-bit | 39.9 /54.6 | Cùng hai điều kiện clock |
| Modem-sleep, 240 MHz, dual core128-bit | 91.7 /107.9 | Cùng hai điều kiện clock |
| BLE TX−15/0/9/21 dBm | 116 /176 /193 /335 | **Peak**; TX characterization duty100% |
| BLE RX | 93 | Peak; CPU idle/peripheral disabled trong điều kiện RX của mục5.6.1 |

**Chỉ I²S16kHz + UART, Wi-Fi/BLE tắt:** datasheet không có workload đúng firmware. Dải khảo sát khoảng30–60 mA **phần SoC** ở80–160 MHz với tải CPU vừa, dựa hàng một core/clock; nếu CPU240MHz nặng thì khoảng100–110 mA typ. Đây là ước lượng PROVISIONAL, không phải số đo I²S/UART. Cộng flash/PSRAM, INMP441, supervisor và phụ tải board sau khi có MPN/profile. Tr.68 ghi ví dụ flash80Mbit/s SPI2-line10 mA và cảnh báo truy cập flash làm tăng dòng; không áp10 mA này như bound cho N8R8 Octal PSRAM. Có thể dùng **100 mA DC** làm điểm khởi đầu stress cho capture nhẹ, nhưng vẫn cần đo peak boot/flash và trung bình thật, không tự giới hạn firmware theo nó.

**BLE phase sau:** dòng trung bình phụ thuộc TX power, duty kết nối, payload, CPU và memory. Không cộng máy móc peak TX176 mA với toàn bộ modem-sleep baseline vì số đo RF đã bao gồm một phần SoC. Có thể lập sensitivity `Iavg≈(1−D)·Ibase + D·IRF` khi Ibase/IRF được đo cùng cấu hình; ví dụ giả định baseline60 mA, TX0dBm176 mA, duty10/20% →71.6/83.2 mA **ước lượng**, chưa gồm chênh peripheral/memory của cấu hình thật. RX cũng cần duty riêng. Không suy các số này là BLE SYSTEM_DEMO.

So ở VIN4.95 V/TA45: capture100 mA khảo sát còn91 mA tới cột đề xuất191; BLE peak0dBm176 mA gần mức này (còn15 mA trước các phụ tải/chênh điều kiện), 9dBm193 mA và21dBm335 mA vượt. Bảng là giới hạn **liên tục**: peak vượt bảng không tự thành FAIL nhiệt khi duty thấp, nhưng cũng không được ký PASS bằng Pavg nếu chưa kiểm transient thermal, dropout, CIN/COUT và VINmin. Tính nhiệt từ tích phân **P(t)**; không nhân VINOCV với Iavg hoặc dùng Ipeak như dòng DC trừ khi stimulus đúng DC.

D25 giữ Wi-Fi tắt; BLE vẫn phase sau. Không đổi LDO/topology, không đưa thêm IC/package vào BOM. Nếu đo thất bại, bàn coordinator xem lại copper/package/regulator trước khi sửa kiến trúc.

## Bàn giao phép đo bắt buộc

| Phép đo | Điều kiện / bằng chứng cần giữ |
|---|---|
| Ipeak, waveform và độ rộng/duty | Boot, I²S+UART16k, flash/finalize, BLE riêng từng TX power/connection interval; shunt/current probe đủ băng thông; ghi profile, bandwidth, raw trace và uncertainty |
| Iavg và Pavg LDO | Cửa sổ đủ nhiều chu kỳ, sau ổn định và lúc thu liên tục; đo đồng thời VIN/VOUT/Iout, cộng ground current thực. Không bỏ startup/flash peak khi đánh giá rail |
| VINmin/3V3min và ringing | Pack mới tới yếu, Ri/holder/switch thực; tải đại diện và step50→500 mA nếu vẫn là stress dự án; đo tại pad, C hiệu dụng và ESR theo đúng MPN |
| Nhiệt LDO trên PCB | TA25/35/45 °C **local trong vỏ**, VIN cao nhất thật, soak đến plateau, thermocouple/IR có emissivity/cách gắn; ghi copper area/layer/vias/ảnh và lô AP2112 |
| Ước lượng Tj và biên | Case/top temperature không phải Tj. Không nhân θJA với Tcase; θJC96 chỉ dùng khi có mô hình đường nhiệt phù hợp. Kết hợp P đo, nhiệt môi trường/PCB, mô hình thermal được xác nhận; giữ target125 °C và margin |

**BLOCKED sign-off nhiệt và OCVmax:** chưa có PCB/copper/lô pin/trace dòng/nhiệt. Run mới chỉ tái xử lý điện và tính nhiệt, không có BENCH_MEASURED. Entry `python simulation/ltspice/tools/power_budget.py`; `thermal_limits.csv`, `revb_seven_failures.csv`, PNG/PDF `thermal_limits` và manifest trong run được dẫn ở [handoff](../../../reports/handoff/wave3_power-budget.md).
