# Thông số đầu vào V2

Các số dưới đây là `SOURCE_REPORTED`, theo revision trong [kiểm kê nguồn](source_audit.md). Dấu “—” là ô hãng không công bố hoặc đại lượng không áp dụng. Giới hạn min/max thuộc điều kiện của hàng tương ứng. Đồ thị typical dùng làm đầu vào mô hình danh định, ở mức `DESIGN_ASSUMPTION` khi khái quát sang mạch V2.

## Hai cảm biến

| Thông số | INMP441 min / typ / max | ICS-40730 min / typ / max | Nguồn và điều kiện |
|---|---|---|---|
| Loại ngõ ra | I²S, 24 bit bù hai MSB trước, 64 SCK/frame, trễ MSB 1 xung | Analog vi sai hoặc lấy một ngõ đơn | INMP441 tr. 11–12, H. 8–10. ICS tr. 8. |
| Độ nhạy tại 94 dB SPL, 1 kHz | −29 / −26 / −23 dBFS | −34 / −32 / −30 dBV vi sai, −40 / −38 / −36 dBV đơn | INMP441 tr. 4 B. 1 chú thích 1 và tr. 10, 12. Hãng dùng kích thích 104 dB SPL rồi quy về 1 Pa. ICS tr. 3 B. 1. |
| SNR, 20 Hz–20 kHz, A-weighted | — / 61 / — dBA | — / 74 / — dBA, cả hai cách nối | INMP441 tr. 4 B. 1. ICS tr. 3 B. 1. |
| EIN, 20 Hz–20 kHz, A-weighted | — / 33 / — dBA SPL | — / 20 / — dBA SPL | INMP441 tr. 4 B. 1. ICS tr. 3 B. 1. |
| LFRO −3 dB | — / 60 / — Hz | — / 20 / — Hz | INMP441 tr. 4 B. 1, tr. 9 H. 4–5, tr. 13. ICS tr. 3 B. 1 và tr. 7 H. 3. Đồ thị normalized, không phải đáp tuyến của cả đầu nghe. |
| Điểm trên −3 dB | — / 15 / — kHz | — / >20 / — kHz | INMP441 tr. 4 B. 1 ở SCK 2,4 MHz, băng cao hữu ích ở 16 kHz còn bị giới hạn bởi Nyquist và lọc số. ICS tr. 3 B. 1. |
| VDD | 1,62 / — / 3,63 V | 1,50 / — / 3,63 V | INMP441 tr. 4 B. 1, các phép test mặc định ghi 1,8–3,3 V. ICS tr. 3 B. 1, mặc định 25 °C. |
| Dòng hoạt động | 1,8 V: — / 1,4 / 1,6 mA. 3,3 V: — / 2,2 / 2,5 mA | 1,8 V: — / 285 / 350 µA. 3,3 V: — / — / 375 µA | INMP441 và ICS, B. 1 tr. 4 và 3 tương ứng. |
| Clock vào | SCK 0,5 / — / 3,2 MHz. WS 7,8 / — / 50 kHz | — | INMP441 tr. 5 B. 3, tr. 11. 16 kHz × 64 = 1,024 MHz. |
| PSR | — / −75 / — dBFS | — / −77 / — dBV | INMP441 tr. 4 B. 1 và ICS tr. 3 B. 1. Ripple vuông 217 Hz, 100 mVpp trên VDD 1,8 V. ICS ghi A-weighted. |
| PSRR | — | — / −45 / — dB | ICS tr. 3 B. 1, ripple sin 1 kHz 100 mVpp trên VDD 1,8 V, tr. 7 H. 5 theo tần số. |
| Giới hạn âm lớn | 120 / — / — dB SPL, dòng “Maximum Acoustic Input”, peak | — / 123 / — dB SPL tại 10% THD | INMP441 tr. 4 B. 1. ICS tr. 3 B. 1, tr. 7 H. 4 và 6. THD tại 105 dB SPL tối đa 3% và 0,6% tương ứng. |
| Trở kháng ICS | — | — / 430 / — Ω vi sai. OUT+ — / 180 / — Ω. OUT− — / 250 / — Ω | ICS tr. 3 B. 1, tr. 8. Hai nhánh có trở kháng khác nhau. |
| Bias DC ICS | — | OUT+ — / 0,72 / — V. OUT− — / 0,66 / — V | ICS tr. 3 B. 1. Cần ghép AC rồi bias lại theo AFE/ADC, tr. 9 H. 7. |
| Biên độ output ICS | — | — / 0,79 / — Vrms vi sai. — / 0,40 / — Vrms đơn | ICS tr. 3 B. 1, đầu vào 123 dB SPL. Đây là biên độ điển hình tại AOP, giới hạn clipping phụ thuộc thêm tải và nguồn. |
| Tải điện dung trực tiếp ICS | — | — / — / — | ICS tr. 3 B. 1 không nêu giới hạn C tải. Tụ ghép nối tiếp và bypass ở tr. 9 H. 7 có chức năng riêng. Giới hạn C shunt `PENDING_HARDWARE`. Worker AFE cần kiểm trên bench. |
| Vỏ và cổng âm | Bare 4,72 × 3,76 × 1,00 mm danh định, bottom-port Ø0,25 mm. HS1271V là breakout 6 chân, đo mẫu để lấy kích thước | LGA_CAV 4 chân, 4,62/4,72/4,82 × 3,66/3,76/3,86 × 3,40/3,50/3,60 mm, bottom-port Ø1,50 mm | INMP441 tr. 1, 17, 19 H. 16 và [Hshop HS1271V](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone). ICS tr. 11 và 13 H. 10. |
| Lifecycle | TDK Product Center `Production (NRND)`. MPN có hậu tố đặt hàng cần đối chiếu PCN | `EOL` theo InvenSense. Xem audit sai khác | [TDK INMP441](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=INMP441), [InvenSense ICS-40730](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730). |

INMP441 có hai đặc tính tần thấp. Đáp tuyến phần tử có mốc 60 Hz typical. HPF số có mốc −3 dB tại 3,7 Hz ở 48 kHz theo B. 7 tr. 13. Theo tỉ lệ Fs hãng nêu, mốc suy ra ở 16 kHz là khoảng 1,23 Hz. Fig. 5 tr. 9 là đáp tuyến đo điển hình. ICS H. 3 tr. 7 là đường LF mẫu, tương đối theo 1 kHz. Mô hình gain cần quy cả hai về cùng kích thích Pa, rồi qua gain analog và full scale ADC để có cùng đơn vị. SNR A-weighted trên dải rộng chỉ cung cấp thông tin nhiễu tổng. Nhiễu tích phân 20–60 Hz cần PSD và phép đo. [INMP441 Rev. 1.1](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730 Rev. 1.1](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf)

### ICS-40730 · Áp dụng vào AFE và carrier

| Hạng mục | Điểm giao cho W1C/W1E | Nguồn |
|---|---|---|
| Cực tính và hướng nhìn | Pin 1 VDD, 2 OUT+ không đảo, 3 OUT− đảo, 4 GND (vành hàn). H. 2 nhìn từ trên, chân hướng xuống. Lấy OUT+ khi cần giữ pha thuận ở cấu hình đơn, để hở OUT−. | Tr. 6 H. 2, B. 4. Tr. 8. Lịch sử sửa cực tính ở tr. 14. |
| Coupling, bias và LF | Tụ nối tiếp trên đường tín hiệu, 100 nF sát VDD. Ví dụ hãng: C ≥ 2,2 µF và R vào 2 kΩ cho khoảng 37 Hz. Với V2, tính lại từng nhánh theo Z nguồn, trở vào hiệu dụng, sai số tụ và mục tiêu đáp tuyến 20–60 Hz. | Tr. 9 H. 7. |
| Land pattern và cổng âm | Land 1:1 theo pad, bước tâm dãy pad 1,20 mm + 1,20 mm, tâm cổng lệch 2,34 mm khỏi dãy (H. 8). Lỗ carrier ≥ Ø1,50 mm, Ø2 mm khuyến nghị. Căn cổng mic và lỗ carrier để tiết diện thông, giữ solder paste ngoài lỗ, đối chiếu stencil H. 9. | Tr. 11 H. 8–9, tr. 13 H. 10. |
| Reflow và handling | Pb-free: preheat 100–200 °C/60–75 s, liquidus 217 °C khoảng 50 s, đỉnh 255–260 °C, 20–30 s trong phạm vi 5 °C quanh đỉnh, ramp-up ≤ 1,25 °C/s, ramp-down ≤ 3 °C/s, 25 °C đến đỉnh ≤ 5 phút. Sn63/Pb37: liquidus 183 °C/45–75 s và đỉnh 215 ± 3 °C. Tránh hút/đẩy khí qua port, nước, siêu âm và lực ép >1 kg theo cách ghi của hãng. | Tr. 5 H. 1/B. 3, tr. 12. |
| Kiểm hàng và gá | Bare 4-terminal LGA_CAV, 2.000 chiếc/reel 13″ theo hãng, marking 730 + date/lot. `EV_ICS-40730-FX` là mã flex eval. Đo actual port/fit/gioăng trước khi bàn giao kích thước gá. | Tr. 13 H. 11 và Ordering Guide. |

## PCM1808 · SLES177B

| Thông số | Min / typ / max hoặc cấu hình | Nguồn và điều kiện |
|---|---|---|
| VCC analog, VDD số | 4,5 / 5,0 / 5,5 V analog, 2,7 / 3,3 / 3,6 V s? | Tr. 4 §6.3, tr. 19 H. 26, tr. 21 §9. |
| Dòng active | ICC — / 8,6 / 11 mA ở 48/96 kHz. IDD — / 5,9 / 8 mA ở 48 kHz và 10,2 mA typ ở 96 kHz | Tr. 6 §6.5, điều kiện chung 25 °C, VCC 5 V, VDD 3,3 V, 48 kHz/master/512×Fs trừ ngoại lệ ghi trong bảng. |
| Fs, SCKI | 8 / 48 / 96 kHz. SCKI 2,048 / — / 49,152 MHz, dùng 256×/384×/512×Fs theo mode | Tr. 4–5 §6.3/6.5, tr. 14–15 §7.3.2, B. 1. |
| Mode và chiều clock | MD1:MD0 = 00 slave (SCKI tự nhận 256×/384×/512×Fs), 01 master 512×, 10 master 384×, 11 master 256×. Master phát BCK/LRCK 64 BCK/frame. Slave nhận 64, hoặc 48 khi SCKI = 384×Fs. | Tr. 15–16 §7.3.3/7.3.5, B. 2. Chốt strap trước khi cấp nguồn. |
| Format | Pin 12 FMT = 0 I²S, FMT = 1 left-justified, 24 bit MSB trước, bù hai. | Tr. 5 §6.5, tr. 16–17 B. 3, H. 24. |
| Full scale và bias | VINL/VINR single-ended, toàn dải danh định 0,6×VCC Vpp (3 Vpp ≈ 1,061 Vrms sin tại 5 V), tâm 0,5×VCC | Tr. 4, 6 §6.3/6.5, tr. 19 H. 26. |
| Zin, anti-alias analog | — / 60 / — kΩ và — / 1,3 / — MHz tại −3 dB | Tr. 6 §6.5. Đặt coupling và lọc AFE theo mục tiêu dải hữu ích. |
| SNR A-weighted | 95 / 99 / — dB ở 48 kHz và — / 101 / — dB ở 96 kHz (SCKI 256×Fs) | Tr. 6 §6.5, chú thích 5–6. |
| HPF nội | — / 0,019×Fs/1000 / — Hz tại −3 dB. 0,912 Hz ở 48 kHz, 0,304 Hz ở 16 kHz theo công thức | Tr. 6 §6.5, tr. 11 H. 11–12. |
| Package và mạch điển hình | PW, TSSOP‑14. SCKI pin 6, LRCK 7, BCK 8, DOUT 9. H. 26 tách VCC 5 V và VDD 3,3 V, đặt bypass hai rail và tụ VREF. | Tr. 3 §5, tr. 19 H. 26. |

**Đề xuất bench `CONDITIONAL`**. Dùng ADC slave, ESP32-S3 phát BCLK 1,024 MHz, WS 16 kHz và SCKI đồng bộ 4,096 MHz (256×Fs). Kiểm chân SCKI, strap, rail 5 V/3,3 V và hướng clock trên board thực tế trước khi cấp. 3×AA V1 cần phân tích rail 5 V riêng nếu dùng PCM1808, xem §10 của master. [TI SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## PCM1860/PCM1861 · SLAS831D

| Thông số | Min / typ / max hoặc cấu hình | Nguồn |
|---|---|---|
| Nguồn ở mode 3,3 V | AVDD, DVDD, IOVDD đều 3,0 / 3,3 / 3,6 V. IOVDD 1,8 V là cấu hình riêng 1,62 / 1,8 / 1,98 V | Tr. 12 §7.3. |
| Công suất active | — / 80 / — mW cho ADC hai kênh, ba rail 3,3 V ở cấu hình test 48 kHz. Tương đương khoảng 24 mA trên nguồn 3,3 V. | Tr. 14 §7.6. |
| Analog / PGA | SE 2,1 Vrms hoặc diff 4,2 Vrms toàn dải ở gain 0. Zin — / 20 / — kΩ mỗi chân. Hardware strap 0/12/32 dB theo kênh và mode. Vi sai chỉ 0/12 dB. | Tr. 13 §7.5 và chú thích 1, tr. 29 B. 1. |
| SNR và dải Fs | PCM1860 103 dB(A), PCM1861 110 dB(A) theo so sánh họ. Bảng SE ở PGA 0 dB, tín hiệu −60 dB ghi 103/106 dB typ tương ứng. Dải Fs 8–192 kHz. | Tr. 1, 7 §5, tr. 13 §7.5, tr. 47 §9.3.10. |
| Format/clock | 24 bit I²S hoặc left-justified, MD4 thấp/cao. Master cần MCK/XTAL, slave có thể dùng MCK hoặc PLL lấy từ BCK ở sample rate phù hợp. B. 16 liệt kê 16 kHz trong nhóm dùng SCKI/LRCK 256× và BCK/LRCK 64×. Xác minh lock trên cấu hình strap thực tế. | Tr. 9 chân MD0/MD4, tr. 35–36 §9.3.9/B. 4–5, tr. 47 B. 16, tr. 58–59 §9.3.16. |
| HPF và package | §9.3.12.1.1 nêu HPF bỏ DC mặc định bật. Mốc −3 dB cho hardware strap tại 16 kHz cần xác minh trước khi dùng làm mô hình. DBT TSSOP‑30. | Tr. 8, 12, 53. |

Hai mã cùng datasheet, cùng nhóm hardware-controlled. PCM1861DBT là fallback duy nhất đề xuất vì có listing phân phối đúng mã, nguồn 3,3 V và ngõ vào vi sai. Việc thay ADC cần kiểm lại gain, noise, clock, HPF và tải nguồn. [TI SLAS831D](https://www.ti.com/lit/ds/symlink/pcm1860.pdf)

## MCP6022 và MCP6002

| Thông số | MCP6022 min / typ / max | MCP6002 min / typ / max | Nguồn và điều kiện |
|---|---|---|---|
| VDD | 2,5 / — / 5,5 V | 1,8 / — / 6,0 V | DS20001685F và DS20001733L tr. 3 B. 1-1. |
| eₙ | — / 8,7 / — nV/√Hz tại 10 kHz | — / 28 / — nV/√Hz tại 1 kHz | Hai datasheet tr. 4 B. 1-2, tần số công bố khác nhau. |
| iₙ | — / 3 / — fA/√Hz tại 1 kHz | — / 0,6 / — fA/√Hz tại 1 kHz | Hai datasheet tr. 4 B. 1-2. |
| Nhiễu thấp tần, 1/f | — / 2,9 / — µVpp, 0,1–10 Hz | — / 6,1 / — µVpp, 0,1–10 Hz | Tr. 4 B. 1-2. eₙ(f) tăng ở LF, tương ứng tr. 8 H. 2-8 và tr. 8 H. 2-12. Hãng không cho góc 1/f dạng tham số bảo đảm. |
| GBW | — / 10 / — MHz | — / 1 / — MHz | Tr. 4 B. 1-2. |
| RRIO, range common-mode, swing | VSS−0,3 / — / VDD+0,3 V. Swing VSS+15 mV / — / VDD−20 mV | VSS−0,3 / — / VDD+0,3 V. Swing VSS+25 mV / — / VDD−25 mV | Tr. 3 B. 1-1. Hai swing với overdrive 0,5 V. MCP6002 dùng VDD 5,5 V. Xem tải/bias trong điều kiện đầu bảng. Không suy rail headroom trên 3,3 V của toàn AFE từ số này. |
| CMRR | 74 / 90 / — dB | 60 / 76 / — dB | Tr. 3 B. 1-1 ở VDD 5 V, VCM −0,3 đến 5,3 V. Xem CMRR theo tần số ở tr. 8 H. 2-9 (MCP6022) và H. 2-10 (MCP6002). |

AN‑1165 Rev. 1.0, tr. 1–4/H. 1–3, dùng mic analog đơn làm ví dụ về nhiễu voltage/current, 1/f, headroom và GBW. AFE V2 cần tích phân eₙ(f), iₙ và nhiễu điện trở qua transfer thực tế. Tỉ số nguồn/trở và mismatch các nhánh chi phối CMRR toàn mạch. MCP6022 là ứng viên chính cho mô hình, MCP6002 để đối chiếu noise/chi phí. [AN-1165 Rev. 1.0](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1165%20%E2%80%93%20Op%20Amps%20for%20MEMS%20Microphone%20Preamp%20Circuits.pdf?VersionId=kIrX2XKkBnGl5CFvqF5u5npSKUgx.U_x) · [MCP6022](https://www.microchip.com/en-us/product/MCP6022) · [MCP6002](https://www.microchip.com/en-us/product/MCP6002)
