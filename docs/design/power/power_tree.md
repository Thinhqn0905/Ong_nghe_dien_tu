# Nguồn V2 cho INMP441 và ICS-40730 + PCM1808

**Trạng thái** · AP2112 và nguồn pin analog **CONDITIONAL** · Mô hình **MODEL_SIM** · Bench và lựa chọn module **PENDING_HARDWARE / PENDING_PROCUREMENT**. Gate C1 đã chọn A1 (ICS-40730, MCP6022 và PCM1808) ở mức **CONDITIONAL** theo D-V2-08. Kiểm trên mẫu còn **PENDING_HARDWARE**. Thay cartridge khi tắt nguồn và chỉ cấp nguồn cho nhánh đang thử. [D-V2-02/05/06/08, D25/D31/D32/D35/D36](../../../decisions/DECISIONS.md)

Baseline = commit merge cuối trên `v2/dual-path` tại thời điểm release, xem `git log`.

## 1. Đường nguồn và điểm đo

| Chế độ | Đường cấp nguồn | Điểm kiểm |
|---|---|---|
| Digital từ pin hoặc USB | 3×AA alkaline → Q1 AO3401A → ngả AA SW1. USB VBUS đi vào ngả USB riêng. SW1 AA/OFF/USB kiểu break-before-make → `VBAT` → AP2112K-3.3 → 3V3_SYS cho WROOM và 3V3_MIC cho INMP441. | MAIN.TP1 trên `VBAT` sau SW1, VIN/VOUT tại AP2112, EN, 3V3 ngay tại WROOM và đầu mic. |
| Analog bench ưu tiên | Nguồn lab CH1 3,30 V giới hạn dòng → MAIN.TP2/`3V3_SYS` → WROOM và qua R5 → `3V3_MIC` tại MAIN.J7.1 → `3V3_CART` trên A1 cho ICS-40730 và PCM1808 VDD. CH2 5,00 V / 30 mA → J6 → F1 → Q2 → 5V_ANA cho MCP6022 + PCM1808 VCC. Common GND. Dùng fixture cô lập AP2112 khi cấp trực tiếp 3V3. | Đo 3V3 tại WROOM, mic và VDD số. Đo 5V_ANA tại PCM1808 VCC và MCP6022 VDD, cùng VREF, VBIAS, EN, SCKI và ground return. |
| Analog từ pin, thử có điều kiện | 3×AA → Q1 → SW1 ngả AA → `VBAT` → hai nhánh. AP2112 → `3V3_SYS` → R5 → `3V3_MIC` tại MAIN.J7.1 → `3V3_CART` trên A1. Boost từ `VBAT` → lọc → 5V_ANA cho PCM1808 VCC và MCP6022 VDD. | Thêm đo IN và OUT boost, trước/sau lọc, dòng pack, dòng vào boost, dòng 5V_ANA và trình tự rise/fall. |

Trong cấu hình pin analog, khóa cấu hình cấp boost ở phép thử AA, tháo USB VBUS và tháo thiết bị USB có thể cấp ngược. Nếu dùng UART ngoài, J4 có GND/TX/RX, giữ driver phía ngoài ở high-Z khi MCU tắt. Không nối song song USB/pin/nguồn lab, không đấu rail CH1 vào ngõ ra AP2112 khi LDO còn nối, không đưa 5 V vào mic, PCM1808 VDD hoặc GPIO. FT-2R cấp 3,30 V giới hạn dòng vào MAIN.TP2 sau khi cách ly pin/VOUT U2 dùng preset `bench_ft2r` theo D-V2-17. Firmware vẫn đo sense tại MAIN.TP1 qua cầu chia và phát I2S4. Kiểm `vbat_bypass=1` trong JSON. [D-V2-17](../../../decisions/DECISIONS.md) · [Build FT-2R](../../../hardware/breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r) Tránh cấp nguồn qua cầu chia ADC hoặc tín hiệu. [Schematic V1 và TP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md)

Theo D-V2-16, F1 main là Bourns MF-NSMF020X-2 (PTC 1206, giữ 200 mA tại 23 °C). CH2 giới hạn dòng khi chập. Đo ≥4,75 V tại cọc CH2 dưới tải trước dây, R vòng ngoài F1/Q2 ≤1 Ω và R F1 ≤3,5 Ω tại 25 °C / ≤5 Ω tại 60 °C. RXEF050 THT là dự phòng cho fixture rời sau xác minh hãng/lô. [Chọn F1 và tiêu chí](f1_selection.md)

D-V2-24 giữ F1 này sau kiểm độc lập R1max 3,3 Ω tại 23 °C và hold 140 mA tại 60 °C. LTspice PWR_SIM05V_01 cho đáy VCC PCM1808 **4,628 V** với CH2 mô hình 4,75 V, dây vòng 1 Ω, F1 5 Ω, Q2 120 mΩ và bước tải 14,2 → 20 mA trong 1 ms. F1 cũ 15 Ω cho **4,430 V**, **FAIL** so với mốc 4,50 V (SLES177B tr. 4 §6.3). Các ca DC/xung đối chiếu LTspice–Python lệch ≤ 1,03 mV. Kết quả là `MODEL_SIM`, phép đo R F1 và VCC vẫn `PENDING_HARDWARE`. [Kiểm F1](../xcheck/f1_verify.md) · [Run PWR_SIM05V_01–04](../../../reports/handoff/v2_w2-pwr-5v-sim.md)

D-V2-25 ghi ca cắm ngược J6 khi tụ còn điện **FAIL** chặn dòng ngược, khoảng 1,67 A qua kênh Q2 với nguồn lý tưởng và F1 5 Ω. Mô hình chưa có vòng CC của nguồn lab. Dùng CH2 giới hạn 30 mA, dây XH có khóa và nhãn/màu, tắt nguồn và đo MAIN.TP9 < 0,5 V so với GND sau khi chờ xả, trước khi rút/cắm J6. Kỹ sư xem xét giải pháp cuối cùng. [Quy trình FT-2R](../../../hardware/breadboard/fixture_two_rail.md#bật-thu-và-tắt) · [Điểm mở](../../../hardware/handoff/14_OPEN_ISSUES.md)

J_CART main và J1 A1 nối 1:1 theo số circuit của ICD `hardware/handoff/08_pin_map_icd.md`. Chân 1 của ICD là `3V3_CART`, tên net phía main là `3V3_MIC` tại MAIN.J7.1, 2/5 là GND, 3 là BCLK, 4 là WS, 6 là DIN từ ADC_DOUT, 7 là MCLK (GPIO8, D-V2-09), 8 là 5V_ANA cấp PCM1808 VCC chân 3 và MCP6022 VDD chân 8. Digital bỏ cos tại 7/8. **Kiểm continuity và cách ly khi tắt nguồn, đo điện áp từng hốc khi cartridge rời; 5 V chỉ ở chân 8.** Bảng J1 và netlist KiCad `hardware/schematic/cartridge_a1/` là nguồn sự thật (review D F01).

Giữ EN RC 10 kΩ/1 µF, nút reset và brownout nội danh định 2,98 V theo D35. Đo thứ tự VIN/3V3/EN, discharge khi tắt, power-cycle nhanh, ramp 50 ms và sag ngắn. Espressif v1.8 tr. 16 Bảng 4-6 yêu cầu rail ổn định ≥50 µs trước EN cao và EN giữ thấp ≥50 µs để reset. Brownout có thể reset ở sag và khởi động lại khi pin hồi. Firmware STOP cần kiểm dưới tải, trước và sau khi mất nguồn. [D35](../../../decisions/DECISIONS.md) · [Bằng chứng SIM02](../../../reports/handoff/wave3_power-reset.md)

## 2. Dòng tải và biên AP2112

| Tải và rail | Dải áp | Dòng hoạt động / đỉnh có công bố | Nguồn và giới hạn |
|---|---|---|---|
| ESP32-S3-WROOM-1-N8R8, 3V3_SYS | 3,0–3,6 V | Modem-sleep 80 MHz một core 28,4/42,6 mA typ, 160 MHz 39,9/54,6 mA typ, 240 MHz dual core 128-bit 91,7/107,9 mA typ. BLE đỉnh TX −15/0/+9/+20 dBm 119/187/202/344 mA, RX 93 mA. | Espressif v1.8 tr. 27 Bảng 6-2, tr. 28 Bảng 6-5 và tr. 29 Bảng 6-6. Các cặp typ ứng với tắt/bật clock ngoại vi. PSRAM có thể làm dòng tăng. RF ở 3,3 V/25 °C, TX được đặc trưng với duty 100%. Nguồn ngoài phải có khả năng cấp ít nhất 500 mA cho module. Boot peak và Iavg của firmware thu chưa có. |
| INMP441, 3V3_MIC | 1,62–3,63 V | 2,2 mA typ, 2,5 mA max ở 3,3 V normal. | DS-INMP441-00 Rev. 1.1 tr. 4 Bảng 1. Dòng startup và dòng breakout HS1271V chờ đo. |
| ICS-40730, 3V3_CART | 1,50–3,63 V | 0,375 mA typ ở 3,3 V, max để trống. Giá trị max 0,350 mA được công bố ở **1,8 V**. | DS-000139 Rev. 1.1 tr. 3 Bảng 1, 25 °C. Dòng đỉnh lúc bật và phụ tải carrier chờ đo. |
| MCP6022 (hai kênh), 5V_ANA | 2,50–5,50 V | 1,0 mA typ và 1,35 mA max mỗi khuếch đại ở IOUT = 0. Hai kênh 2,0/2,7 mA. | DS20001685F tr. 3, DC electrical characteristics. A1 bias 10 kΩ/10 kΩ thêm khoảng 0,25 mA ở 5,0 V. Đo tổng dòng cả tải tín hiệu, khởi động và clipping. |
| PCM1808 VDD, 3V3_CART | 2,70–3,60 V | 5,9 mA typ / 8 mA max ở Fs 48 kHz. 10,2 mA typ ở Fs 96 kHz. | TI SLES177B tr. 4 §6.3, tr. 6 §6.5, Hình 22. Bảng dòng ở 25 °C, VCC 5 V, VDD 3,3 V, mặc định master 48 kHz/512×Fs, tải I/O tối thiểu. Max/đỉnh tại 16 kHz slave chưa công bố. |
| PCM1808 VCC, 5V_ANA | 4,50–5,50 V | 8,6 mA typ / 11 mA max ở Fs 48/96 kHz theo điều kiện §6.5. | TI SLES177B tr. 4, 6. Dòng inrush do bypass, dòng của module thực, và dòng đỉnh ở 16 kHz slave chờ đo. |

Các dòng hãng và thông tin điều kiện lấy từ bản PDF nêu trong bảng. Dấu max chỉ áp dụng ở điều kiện công bố. [URL, phiên bản, trang và SHA256](sources.json)

**Ngân sách thử**, dùng 100 mA cho WROOM ở ca DC và 2 mA cho phụ tải 3V3 chung. Hai số là điểm thử theo C06/giả định thiết kế. Ca typ cộng số datasheet cho các linh kiện còn lại và 0,25 mA bias A1 ở 5 V. Ca stress 3V3 dùng 2,5 mA cho INMP441, hoặc 0,6 mA ICS-40730 và 11 mA PCM1808 VDD. Rail 5 V lấy 11 mA PCM1808 VCC + 2,7 mA MCP6022 + 0,5 mA bias/tải, tổng 14,2 mA DC. Ca boost thử bước tăng đến 20 mA tổng. Các trị số 0,6/11 mA trên 3V3 và 0,5/20 mA trên 5V_ANA là phân bổ thiết kế. Inrush thật chờ đo.

| Mode | 3V3 ca typ / DC stress | 3V3 đỉnh kịch bản TX 0/+20 dBm | 3V3 thử khả năng nguồn 500 mA tại WROOM | 5V_ANA typ / DC stress / bước tải |
|---|---:|---:|---:|---:|
| Digital | 104,2 / 104,5 mA | 191,5 / 348,5 mA | 504,5 mA | — |
| Analog | 108,275 / 113,6 mA | 200,6 / 357,6 mA | 513,6 mA | 10,85 / 14,2 / 20 mA |

Đối chiếu nhiệt ở VIN **4,95 V tại LDO**, TA 45 °C, θJA 184 °C/W SOT-25, VOUT 3,135 V và IQ 80 µA. Công thức C06 dùng `P = (VIN−VOUT)·Iavg + VIN·IQ`, `Tj ≈ TA + θJA·P` và 80% của `(125−45)/184` làm ngân sách công suất. Tính lại 191,42 mA, dùng giới hạn D25 **≤191 mA liên tục**. Kịch bản DC dư khoảng 86,9 mA (digital) và 77,8 mA (analog) theo giá trị chưa làm tròn, Tj mô hình khoảng 80,0/83,0 °C. Ở USB với VIN 5,0/5,25 V, cùng công thức cho khoảng 186/164 mA. IQ 80 µA lấy từ max **không tải** ở 4,3 V, dùng như giả định ở tải. θJA của fixture/PCB, TA local, dòng boot/RF, C hiệu dụng và ổn định vòng chờ đo. 4,95 V là góc khảo sát pack mới của C06.

Nếu giả sử dòng TX +20 dBm kéo dài liên tục tại 4,95 V, cả hai tổng đỉnh đều vượt 191 mA. Đo duty và tính trung bình công suất bằng đồng bộ trace VIN/I khi TX/RX/idle, cùng load step tại VIN thấp. Mốc 600 mA của AP2112 (tr. 8 tại VIN 4,3 V) không bảo đảm 3V3 trong quá độ. Giữ Wi‑Fi tắt theo D25. [C06 và bảy FAIL nhiệt](../../../hardware/schematic/reset_power_notes/C06_ap2112_thermal_limits.md) · [Diodes DS39724](https://www.diodes.com/datasheet/download/AP2112.pdf)

## 3. So sánh 5 V analog

| Phương án | Điều kiện dùng | Ripple, headroom và hiệu suất |
|---|---|---|
| Nguồn lab hai rail | **Bench chuẩn.** 3,30 V cho logic và mic. 5,00 V cho PCM1808 VCC và AFE A1. | Đo ripple và drift ngay tại chân trước khi thu baseline PCM. Loop ground, dây và cách nối probe vẫn ảnh hưởng. Cấp qua hai đường riêng với chung điểm tham chiếu. |
| USB 5 V + LDO sau VBUS | Chỉ bench khi đo được headroom. LDO 5,0 V cần `VBUS_pin,min ≥ Vset,max + Vdrop,worst + margin`; VBUS danh định 5 V thiếu headroom cho 5 V đã ổn áp. LDO dưới 5 V chỉ là góc thử nếu trọn dải output, kể cả tải và ripple, nằm trong 4,50–5,50 V và đủ headroom tại VBUS thấp nhất. | Kiểm sụt dây, loop qua USB, ripple VBUS/ripple sau LDO, và dự trữ nhiệt riêng AP2112 tại VIN USB. `Vout/Vin` là xấp xỉ hiệu suất LDO bỏ qua IQ. Capture so sánh chuẩn ở VCC 5,00 V vì biên độ toàn thang phụ thuộc VCC. |
| 3×AA + MT3608 chỉnh xấp xỉ 5,0 V + LC có damping | **CONDITIONAL**, ứng viên thử pin ưu tiên mua được theo listing. Căn chỉnh bằng tải giả, đo no-load/light-load, load step, rail lúc VIN sát VOUT, ripple và phổ PCM. Nguồn boost có đường dẫn từ IN qua cuộn cảm/diode ra OUT theo sơ đồ Aerosemi, kiểm off-state/xả tụ và tránh backfeed. | Một tầng chuyển mạch. Mô hình lọc đạt mốc 1 mVpp tại carrier 1,2 MHz, **FAIL** với thành phần giả định 2 kHz. PFM tải nhẹ và nhiễu ghép đường GND/không gian cần đo trên module thật. |
| 3×AA + boost lên khoảng 5,65 V + LDO 5,0 V | **CONDITIONAL**, nhánh dự phòng nếu cấu hình LC hụt mục tiêu. Ví dụ TPS7A2050 để tính headroom, chưa chọn vào BOM. Theo dõi `Vboost,min − Vout,max`, dropout theo tải/nhiệt, overshoot trước LDO, giới hạn VIN 6 V và reverse current. Với setpoint boost 5,65 V, góc thấp 5,45 V cho 0,375 V headroom nếu Vout,max 5,075 V. Chứng minh bằng mẫu trước khi dùng. | TI SBVS338H §5.5 cho 45 dB **typ** ở 1 MHz, 20 mA, headroom 1,0 V, không áp con số đó cho headroom 0,375–0,65 V của kịch bản. Kiểm suy hao tại tần số switching/PFM, và tụ đảm bảo ổn định LDO. Hệ số hiệu suất tầng LDO xấp xỉ 5/5,65 = 88,5%, nên nếu boost đạt 60–90% thì toàn tầng khoảng 53–80%, bỏ qua IQ bổ sung. |

**Dòng từ pin**, tính `Iboost ≈ Vboost·Iout/(η·VBAT)`, η giả định **60/75/90%** ở tải nhẹ. Ở `VBAT` 3,80 V và rail 5,0 V, tổng tải 14,2 mA đòi 20,8–31,1 mA từ TP, bước tải 20 mA đòi 29,2–43,9 mA. Với boost 5,65 V, các khoảng là 23,5–35,2 mA và 33,0–49,6 mA. Tại η60%/3,80 V, pack analog cấp khoảng 145 mA DC hoặc 402 mA kịch bản nặng với LC, lần lượt 149/407 mA với post-LDO. Chưa tính dòng nạp tụ lúc bật và biến thiên hiệu suất thật. Dòng nhánh boost đi từ `VBAT`, bỏ qua AP2112, vẫn làm tăng sụt áp trên pack/Q1/SW1.

### Listing đã mở ngày 29/11/2026, giờ địa phương

| Nơi bán | Quan sát | Xử lý |
|---|---|---|
| Hshop | DSN6000AUD buck-boost HS2258V, ghi còn hàng và 35.000 đ. Trang nêu VIN min 3,8 V, 400 kHz, dòng không tải khoảng 18 mA, ripple khoảng 50 mV. | Thử đối chứng nếu có mẫu. Chưa có điều kiện đo ripple/hiệu suất ở tải PCM1808, và không có headroom VIN tại đầu module với `VBAT` 3,8 V. [Hshop HS2258V](https://hshop.vn/mach-on-ap-dc-dc-automatic-buck-boost-dsn6000aud) |
| Linh Kiện Đây Rồi | Board boost MT3608, 12.000 đ, có nút thêm vào giỏ. Người bán công bố VIN 2–24 V và ra chỉnh từ 5 V. | Ứng viên chính để hỏi hàng, xác minh ảnh chip/board và giao hàng. Thông số người bán 2 A/đến 93% không dùng làm dòng/η tại điểm PCM1808. [Linh Kiện Đây Rồi](https://icdayroi.com/mach-nguon-tang-ap-dc-mt3608-2a) |
| Shopee VN | Board MT3608 của inventor.vn, shop ID 395117932 và item ID 13346631923, trang có khung giao hàng theo địa điểm của phiên truy cập. | Đầu mối dự phòng, xác minh pad VIN và liên kết với cổng Micro USB trên đúng biến thể, cùng điều kiện giao địa phương. [Shopee inventor.vn](https://shopee.vn/B%E1%BA%A3ng-m%E1%BA%A1ch-t%C4%83ng-%C3%A1p-Mt3608-DC-DC-2A-MICRO-USB-2V-24V-sang-5V-9V-12V-28V-ti%E1%BB%87n-d%E1%BB%A5ng-i.395117932.13346631923) |

**Nhiễu nguồn PCM1808.** TI §9 cho biết VCC làm thay đổi tham chiếu analog. §6.3/6.5 cho full scale SE 3 Vpp ở 5 V và tỷ lệ danh định 0,6·VCC. Datasheet SLES177B không công bố PSRR số hoặc đáp tuyến PSRR theo tần số. Ở phép tính gain tĩnh, ripple 1 mVpp ứng với biến thiên full scale 0,6 mVpp và tỷ lệ 0,02% p-p, chưa suy ra spur/THD+N/noise của PCM. PSR của ICS-40730 ở 1,8 V hoặc PSRR op-amp theo datasheet chỉ áp dụng cho linh kiện và điều kiện đo tương ứng. [TI §6.5, §9](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Nguồn mic và AFE](sources.json)

Benchmark cách cấp lab và boost với cùng board, gain, tone, Fs, tải, clock, chiều dài dây và ground. Ghi DC, min/max, ripple p-p và phổ rail với probe vòng mass ngắn, cả giới hạn băng thông 20 MHz để so ripple và băng rộng đã ghi để soi spike. So PCM tại đầu vào kết thúc AC phù hợp và tone tham chiếu, giữ raw. Đo PSD/spur 20–60, 20–500 và 50–2000 Hz, gồm lúc bắt đầu thu và load step. Phân biệt carrier, PFM/burst và nhiễu ghép return/EMI. Bố trí các vòng dòng xung ngắn, xa mic/AFE/VREF; đường hồi boost về nguồn, tránh chạy chung đoạn nhạy. Nối AGND/DGND trở kháng thấp ngay ADC theo TI §10.1 và giữ tụ mỗi rail cùng VREF sát chân theo Hình 26, gồm 100 nF + 10 µF theo ví dụ hãng. [TI Hình 26, §§9–10](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

Bench đưa từng rail lên đã đo, giữ SCKI/BCLK/LRCK ở mức thấp hoặc high-Z khi rail ADC chưa ổn. Với fixture ADC riêng, có thể bắt đầu current limit 30 mA mỗi rail rồi kiểm inrush và ổn định, còn fixture có WROOM cấp được ≥500 mA cho module cộng tải phụ. Khi tắt, dừng clock và output bên ngoài trước khi ngắt cả hai rail, kiểm backfeed. TI §7.3.4 ghi POR VDD 2,2 V typ, 1024 chu kỳ SCKI rồi 8960/Fs trước dữ liệu valid, sau đó fade-in thêm 48/fin hoặc 48/Fs. Riêng 16 kHz/4,096 MHz, phần 1024 + 8960 tương ứng khoảng 560,25 ms; vẫn chờ fade-in và AFE/VREF ổn định theo scope/raw. [TI §7.3.4 và Hình 2](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## 4. Tính lại biên ngưỡng dừng analog

- **Đáy điện áp có tải.** AP2112 bản 3,3 V: dropout max 0,2 V ở 300 mA và 0,4 V ở 600 mA tại điều kiện bảng hãng. Kiểm sơ bộ dùng điểm 0,4 V cho bước tải tới 514 mA, cộng mốc cao DC 3,3495 V (`3,3×1,015`, xác định ở tải 1–30 mA) còn khoảng 50,5 mV tại TP 3,80 V để rà độ nhạy. Mốc 3,8 V của D17 là điểm khảo sát static, cần đo độ sụt TP→VIN, load regulation, transient và 3V3 ≥3,135 V theo envelope C06. Với analog đặt tiêu chí thử boost giữ 5V_ANA ở **VIN tại module ≥3,80 V** và dành 50 mV sụt riêng từ TP tới module, nên đáy khảo sát tại TP = max(3,80; 3,80 + 0,05) = **3,85 V**. Nếu mẫu qua cùng yêu cầu tại VIN module 3,75 V, đáy TP có thể về 3,80 V với cùng phân bổ. Cả hai là điều kiện test, không dùng con số VIN 2 V của listing để đóng gate.
- **Cầu chia và sai số.** `VBAT` sau SW1 (đọc cả ngả USB) → 160 kΩ/51 kΩ 1% + 100 nF trên ADC1 GPIO1, chờ 30 ms. Tại 4,00 V, `c07_budget_d32.py` cho sai số tĩnh overread 110,4 mV, bound bảo thủ **117,07 mV**. Không có sag thì 4,00 V còn khoảng 82,9 mV biên đến tải 3,80 V, hoặc 32,9 mV đến 3,85 V. Sụt nhanh hơn đáp ứng RC hoặc kỳ đọc phải dành biên riêng. Mô hình ADC kế thừa giả định pad leakage và hiệu chuẩn, còn sai số nhiệt và điều kiện tải thực.
- **Sụt tải và ngưỡng đọc.** Với `Rcommon` là tổng Ri pack + holder/Q1/SW1 tới TP, tại cùng OCV lấy `OCV = V + Rcommon·(I3V3 + IQ + Pin/V)`. Giữ nhiều kịch bản bước tải, lấy nghiệm điện áp cao ở thời điểm đọc. Tìm `S − bound_D36(S) = VIN_read` tại OCV mà bước tải chạm đáy VIN. Giữ 60% ở ca yếu. E91 tr. 1 cho IR pin mới 150–300 mΩ/cell, khoảng 0,45–0,90 Ω cho ba pin mới trước holder/Q1/SW1. Dải Rcommon 0,5–2,0 Ω là quét độ nhạy, chưa đo tuổi pin/lô/holder. [Energizer E91](https://data.energizer.com/pdfs/E91NA0426.pdf) · [C07 D32/D36](../../../hardware/schematic/reset_power_notes/c07_budget_d32.py)

| Tải lúc đọc → MCU trong bước tải | Rcommon | Ngưỡng đọc tối thiểu digital | Ngưỡng đọc tối thiểu analog, LC | Ngưỡng đọc tối thiểu analog, post-LDO |
|---|---:|---:|---:|---:|
| 100 → 150 mA | 0,5 Ω | 3,941 V | 3,998 V | 3,999 V |
| 100 → 150 mA | 1,0 Ω | 3,967 V | 4,031 V | 4,032 V |
| 100 → 344 mA (+20 dBm) | 0,5 Ω | 4,040 V | 4,097 V | 4,098 V |
| 100 → 344 mA (+20 dBm) | 1,0 Ω | 4,164 V | 4,229 V | 4,231 V |
| 100 → 500 mA (stress nguồn) | 1,0 Ω | 4,323 V | 4,389 V | 4,391 V |

Bảng giữ 3 chữ số thập phân, mốc thử làm tròn lên theo bước 50 mV từ số chưa làm tròn. Với bước 150 mA và Rcommon ≤1,0 Ω, **4,05 V** là mốc stress bao trùm hai cấu hình analog. Với +20 dBm/Rcommon 1,0 Ω, mốc tương ứng là **4,25 V**. Đây là sàng lọc, trước inrush, sag nhanh/EN reset và drift. 4,00 V thiếu biên ở **22/24 ca analog** đã quét. Hai ca còn lại chỉ dư dưới 2 mV theo mô hình. Giữ D31 làm chính sách hiện hành cho V1. Kiểm riêng profile analog dưới tải bằng nguồn giả lập OCV/R và pack thật. Chốt threshold, hysteresis, khả năng ghi dữ liệu khi STOP và hành vi reboot sau khi có trace, trước khi giao chạy pin.

## 5. Bằng chứng mô hình và cửa kiểm T01

LC mô phỏng tải dòng 14,2 mA của ADC và AFE, L 10 µH, C hiệu dụng 10 µF/ESR 40 mΩ, R nối tiếp tổng 0,4 Ω. Nhánh damping thêm R 1 Ω nối tiếp C hiệu dụng 47 µF, song song tải. Điện áp kích đặt ở ngõ ra boost, giả định điện trở nối tiếp chung 0,1 Ω nằm trong 0,4 Ω của nhánh LC. Dùng LTspice 24.0.12, đối chiếu hàm truyền trở kháng giải tích và đối chiếu p-p từ `.meas` với RAW trong cùng cửa sổ. Mốc 1 mVpp và peaking +3 dB là mục tiêu sàng lọc rail đề xuất, không phải spec PCM1808. File [netlist](../../../simulation/ltspice/power_v2/) và [lệnh chạy](../../../reports/handoff/v2_w2-power.md) liên kết các run.

| ID | Ca kiểm | Diễn giải |
|---|---|---|
| PWR_SIM01 | 100 mVpp tại 1,2 MHz | Cấp thẳng 99,994 mVpp **FAIL**. LC 0,0559 mVpp và LC + RC 0,0537 mVpp đều dưới 1 mVpp trong mô hình. |
| PWR_SIM02 | 20 mVpp tại 2 kHz, kích giả định đại diện ripple tần thấp | Cấp thẳng/LC/LC + RC cho 20,000/20,289/18,786 mVpp, cả ba **FAIL**. Mức phổ PFM thật, cũng như spur do clock và ghép vùng này, cần đo. |
| PWR_SIM03 | AC 100 Hz–3 MHz | LC đơn cộng hưởng +7,35 dB tại 15,14 kHz **FAIL**; LC + RC có gain cao nhất khoảng 0 dB trong sweep. |

Netlist tuyến tính bỏ qua ESL của tụ, điện cảm dây, điện dung ký sinh, biến thiên effective C theo DC bias, startup, tải động, ổn định boost với post-filter và PSRR ADC. Đường lọc chỉ mô tả nhiễu đi dọc rail. Với mẫu thật, đo ripple trước/sau lọc tại tải/tần số thật, load step 14,2→20 mA cùng boot/radio bên 3V3, overshoot/no-load và hồi dòng GND. Đo hiệu suất từ dòng vào và ra. Đánh giá thêm nhiễu trong PCM theo §3 trước khi chọn LC hoặc LDO.

| Kiểm kế thừa | Phạm vi dùng tiếp |
|---|---|
| SIM01, AP2112/tải | Baseline behavioral của rail 3V3. T01 lặp load step theo tổng dòng ở §2 và đồng thời kéo boost, đo VIN/3V3/EN/C hiệu dụng và nhiệt. |
| SIM02, reset | Giữ kết quả RC-only FAIL ở ramp 50 ms; thêm ramp, inrush/xả tụ và short sag với boost gắn vào. |
| SIM05 Rev.B, nguồn/pin | Giữ 7 FAIL nhiệt. PWR_BUDGET01 bổ sung tải hai nhánh và biên ngưỡng, chưa mô phỏng switching của boost hoặc thay dữ liệu Rev.B. |

Kỹ sư và owner cùng kiểm Gate C1/T01, xác nhận 5V_ANA và các đường return của J_CART, xác nhận clock và chốt module/fixture theo quy định học phần. Cho tới khi có linh kiện và trace các rail/PCM thật, nhánh pin analog **CONDITIONAL**. Dùng nguồn lab hai rail để thiết lập baseline analog khi đủ linh kiện.
