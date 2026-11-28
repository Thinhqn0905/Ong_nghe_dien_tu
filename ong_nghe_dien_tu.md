# PROJECT — ỐNG NGHE ĐIỆN TỬ BLUETOOTH

**Tên đề tài:** Thiết kế và đánh giá hệ thống ống nghe điện tử chi phí thấp thu nhận âm tim và âm phổi, kết nối ứng dụng di động  
**English:** Design and Evaluation of a Low-Cost Bluetooth Electronic Stethoscope for Heart and Lung Sound Acquisition  
**Phiên bản:** v0.1 — 28/11/2026  
**Trạng thái:** Baseline thiết kế để triển khai; chưa có kết quả mô phỏng hoặc thực nghiệm.  
**Phạm vi:** Đồ án tốt nghiệp đại học, 2 thành viên, ngân sách 1–3 triệu VNĐ, có phòng lab.  
**Nguyên tắc:** Một cảm biến hoạt động tốt trước; không tăng số linh kiện hoặc độ phức tạp nếu không có nhu cầu đo được.

> Đây là tài liệu gốc (single source of truth) của project. Các quyết định, giá trị linh kiện và kết quả phải được cập nhật theo từng phiên bản. Những thông số đề xuất không phải kết quả đã được xác nhận. Sản phẩm là prototype kỹ thuật, không phải thiết bị chẩn đoán đã được kiểm định.

## 0. Mục lục

1. Yêu cầu và phạm vi
2. Tài liệu nền và hướng đóng góp
3. System design và thông số
4. Lựa chọn linh kiện, nguồn cung
5. Thiết kế cơ khí và ghép âm
6. Reference schematic — thiết kế điện
7. Mô phỏng và mô hình hóa
8. PCB layout, chế tạo và bring-up
9. Firmware, DSP và kết nối
10. Phương pháp thực nghiệm và tiêu chí nghiệm thu
11. Research flow, milestones và phân công
12. BOM, ngân sách và quản trị rủi ro
13. Cấu trúc repository và nhật ký quyết định
14. Tài liệu tham khảo

## 1. Yêu cầu và phạm vi

### 1.1. Đối chiếu yêu cầu giảng viên

Nguồn: hai ảnh bảng do sinh viên cung cấp, ảnh đầu ghi ngày 10/11/2025. Không coi cách đọc chữ viết tay là xác nhận chính thức của giảng viên.

| Nội dung đọc được | Cách áp dụng |
|---|---|
| 2 thành viên; teamwork, plan, đánh giá | Phân công, nhật ký công việc và Git commit rõ ràng |
| Làm PCB, tự hàn; cấm kit | Main PCB tự thiết kế và tự lắp, không dùng ESP32 DevKit làm sản phẩm |
| Module SMD; module cắm có ngoại lệ LED/cảm biến SMD không có MCU | WROOM hàn trực tiếp và INMP441 breakout là lựa chọn dự kiến; cần xác nhận cách hiểu |
| MCU bất kỳ, phải có mã nguồn; có ghi liên quan Arduino/ESP | ESP-IDF + firmware C/C++ do nhóm phát triển, không phụ thuộc Arduino |
| Open Source, Freeware hoặc License; cấm crack | KiCad, FreeCAD, ESP-IDF, Python/SciPy, LTspice theo điều khoản sử dụng |
| IoT + Sensor; Multiple Sensor (>=3 sensor); Mobile App + Sensor (1 sensor) | Chọn nhánh Mobile App + Sensor, với giả định các nhánh độc lập |
| Dòng ở ảnh đầu về 3 loại cảm biến khác vật lý | Cần xác nhận nhánh App + 1 sensor là ngoại lệ cho dòng này |

**Gate G0 — xác nhận trước khi mua nhiều linh kiện/in PCB:**

- [ ] ESP32-S3-WROOM-1 dạng SMD hàn trực tiếp lên PCB tự thiết kế được phép sử dụng?
- [ ] Nhánh Mobile App + Sensor chỉ yêu cầu một cảm biến và không phải đáp ứng ba nguyên lý vật lý?
- [ ] INMP441 breakout (không MCU) và đầu ống nghe cơ mua sẵn được phép dùng? Người dùng đã xác nhận hiểu rằng breakout này được dùng; vẫn cần đảm bảo đúng quy định giảng viên.

Nếu WROOM không được phép, chuyển sang ESP32 SoC rời và reference RF chính hãng. Nếu nhánh một cảm biến không được phép, phải sửa phạm vi trước khi thiết kế PCB, không tự ý thêm cảm biến để đủ số lượng.

### 1.2. In-scope / out-of-scope

- In-scope: thu âm tim và phổi, ghép cơ khí, một cảm biến số, thiết kế nguồn và main PCB, I²S/DMA, xử lý số, ghi WAV phục vụ đánh giá, kết nối BLE và demo trên app riêng ở phase cuối.
- Out-of-scope: AI chẩn đoán, sensor fusion, nhiều ADC chuyên dụng, màn hình riêng, loa/tai nghe trên thiết bị, cloud/server, chuẩn y tế thương mại, sản xuất hàng loạt.
- App: sinh viên tự xây dựng. Chỉ thống nhất giao thức dữ liệu phần cứng; không phát triển UI app trong tài liệu này.
- An toàn: ưu tiên phantom/bộ gá thử nghiệm. Không chẩn đoán bệnh. Không kết nối USB/nguồn lab/oscilloscope nối đất với thiết bị khi tiếp xúc cơ thể; chỉ xem xét đo người sau khi có chấp thuận, quy trình an toàn được kiểm chứng và đồng ý của người tham gia.

## 2. Tài liệu nền và hướng đóng góp

| Tài liệu | Điều có thể kế thừa | Điều không được mặc định |
|---|---|---|
| [R1] OMES (2025) | Kiến trúc ống nghe điện tử, các dạng cảm biến, quy trình đánh giá nhịp tim | Không cần sao chép kiến trúc đa cảm biến/ADC cao cấp; không coi kết quả nhịp tim là xác nhận thu âm phổi |
| [R2] Respiratory rate estimation (2025) | Tiền lệ INMP441 + ESP32 + đầu nghe Littmann và adapter in 3D | Bài dùng M5Stack Core 2, Wi-Fi/UDP và Raspberry Pi để chuyển Bluetooth; không chứng minh BLE trực tiếp hay chất lượng âm tim. Fs báo cáo 4.5 kHz thấp hơn min 7.8 kHz của datasheet INMP441 nếu đó là tốc độ clock trực tiếp; có thể là tốc độ xử lý, không giả định |
| [R3] DIY digital stethoscope (2021) | Kế thừa ống nghe cơ, microphone và các vị trí lắp khác nhau | Bài chọn electret ở tai nghe; không phải bằng chứng INMP441 tương đương |
| [R4] Diaphragm Design (2025) | Ý nghĩa cấu trúc ghép âm, phantom và đánh giá nhiễu ngoài | Không áp dụng nguyên xi kết quả màng nghe electret cho MEMS |
| [R5] INMP441 datasheet | Đặc tính điện, timing, mạch ứng dụng | Đáp tuyến hệ thống còn phụ thuộc adapter/đầu nghe |
| [R6] ESP32-S3-WROOM datasheet | Pinout, peripheral schematic, footprint | Không dùng sơ đồ SoC QFN cho module WROOM |

Repo OMES: https://gitlab.com/etrovub/embedded-systems/publications/omes . Dùng làm nguồn tham khảo schematic/code; không phụ thuộc vào việc tái lập toàn bộ repo. Lưu commit ID và giấy phép nếu tái sử dụng code. Chưa kiểm thử repo trên thiết bị trong phiên bản tài liệu này.

### Câu hỏi nghiên cứu đề xuất

Với một microphone MEMS I²S có thể mua trong nước, liệu tối ưu kết cấu ghép âm với đầu ống nghe cơ và bộ lọc số hai chế độ có cải thiện chất lượng thu nhận âm tim/phổi so với thiết kế ghép âm ban đầu không?

- Baseline: đầu nghe + adapter ban đầu + INMP441, lưu raw; DSP chỉ bỏ DC.
- Cải tiến: thay chiều dài ống hoặc độ kín adapter có kiểm soát, sau đó thêm DSP. So sánh riêng từng thay đổi để biết nguyên nhân cải thiện.
- Đóng góp dự kiến: thiết kế có thể tái lập, chi phí thấp, kết quả đo ghép âm/đáp tuyến/nhiễu/SNR và PCB hoạt động thực tế. Không tuyên bố tính mới khoa học tuyệt đối: đã có công bố dùng INMP441 với đầu ống nghe.

## 3. System design và thông số

```mermaid
flowchart TD
    A[Heart or lung acoustic source] --> B[Mechanical chestpiece and diaphragm]
    B --> C[Short tube and sealed adapter]
    C --> D[INMP441 sensor: MEMS + AFE + ADC]
    D -->|I2S| E[ESP32-S3-WROOM-1 on custom PCB]
    E --> F[DMA buffer and raw samples]
    F --> G[Bench USB export to PC and WAV]
    F --> H[DSP: heart or lung mode]
    H --> I[BLE GATT notifications]
    I --> J[Mobile app - final phase]
    P[Battery or bench USB power - exclusive selection] --> Q[3.3 V regulator]
    Q --> D
    Q --> E
```

| Thông số | Giá trị khởi tạo / điều kiện |
|---|---|
| Số cảm biến/kênh hữu ích | 1 mono |
| Dải âm tim mục tiêu | 20–500 Hz; vùng 20–60 Hz là rủi ro chính |
| Dải âm phổi mục tiêu | 50–2000 Hz |
| Sampling rate thu | 16 kHz, có thể thử 48 kHz trong lab; không clock trực tiếp dưới 7.8 kHz với INMP441 |
| I²S | Philips standard, MCU master RX, 2 slot x 32 bit, dữ liệu có ý nghĩa 24 bit |
| BCLK tại Fs=16 kHz | 64 x 16000 = 1.024 MHz |
| WS | 16 kHz, 50% duty; L/R=0 chọn slot trái |
| Dữ liệu raw lab | Signed 24 bit lưu trong int32, metadata về scale và sample rate |
| Dữ liệu stream | PCM16 mono, 8 hoặc 16 kHz; 8 kHz chỉ sau lọc chống alias và decimation |
| Nguồn | 3.3 V; cấp dòng tối thiểu 500 mA theo hướng dẫn ESP; kiểm tra mức tối đa và nhiệt |
| BLE | GATT custom audio service; không phải A2DP/Bluetooth Classic |
| PCB | 2 lớp cho V1 nếu layout đáp ứng, 4 lớp chỉ khi cần; module anten ở mép board |
| Tiêu chí chất lượng | Thực nghiệm mục 10, không dùng SNR danh định microphone làm SNR toàn hệ |

## 4. Lựa chọn linh kiện và nguồn cung

### 4.1. Cảm biến

| Ưu tiên | Cảm biến | Lý do chọn / hạn chế | Quyết định |
|---|---|---|---|
| A | INMP441 breakout I²S | Có AFE/ADC/filter tích hợp, ít linh kiện ngoài, dễ giao tiếp và có nghiên cứu tiền lệ. Natural HPF -3 dB tại 60 Hz, OEM cần đo từng mẫu | Mua 2–3 chiếc, một chiếc dùng chính |
| B | Electret 9.7 mm / 9x7 mm hai chân | Rẻ, dễ hàn và lắp adapter, có thể thiết kế AFE để thu vùng thấp. OEM thiếu datasheet đáp tuyến | Mua 2–3 mẫu dự phòng; chỉ triển khai nếu A không đạt Gate G2 |
| C | MAX4466 + electret | Có khuếch đại chỉnh được, nhanh khảo sát analog. ADC vẫn cần bên ngoài hoặc trong MCU | Chỉ dùng nếu được phép và cần khảo sát nhanh, không bắt buộc trên main PCB |
| Không ưu tiên | ICS-43434, MSM261S, piezo | Không có lợi thế đủ rõ cho MVP; thêm nguồn cung, cơ khí hoặc AFE | Không mua giai đoạn đầu |

Không sử dụng ADS1299/INA333 hoặc ADC cao cấp ngay từ đầu. INMP441 có word 24 bit không có nghĩa là 24 bit hiệu dụng; SNR 61 dBA đo theo điều kiện datasheet, không phải SNR âm tim. Datasheet [R5] nêu -26 dBFS ở 94 dB SPL/1 kHz và đáp tuyến 60–15 kHz. Vùng thấp có suy giảm, không phải mất hoàn toàn.

### 4.2. MCU

**Baseline thực tế: ESP32-S3-WROOM-1-N8R8** (8 MB Flash, 8 MB PSRAM, anten PCB), hàn trực tiếp trên main PCB. Cập nhật từ bản N8 vì đã tìm được nơi bán cụ thể trong nước. N8/N4 cũng đủ cho MVP nếu nguồn cung tốt hơn; chọn đúng target flash/PSRAM trong firmware và kiểm tra pin theo variant. Tránh GPIO35–37 (bị sử dụng cho PSRAM ở N8R8), các chân strapping GPIO0/3/45/46 cho I²S, và GPIO19/20 nếu dùng USB.

WROOM có sẵn thạch anh, Flash, RF matching và anten; không cần tự thiết kế RF ở bản này, nhưng phải tuân thủ anten keepout. Nếu giảng viên bắt buộc SoC rời, dùng reference SoC [R7], không thay QFN vào schematic WROOM.

### 4.3. Nơi mua (kiểm tra trang bán 28/11/2026)

Giá niêm yết/dự toán, không phải báo giá chốt. Gọi hỏi tồn kho và đúng mã trước khi thanh toán.

| Linh kiện | Nguồn trong nước | Giá / ghi chú |
|---|---|---|
| ALPK2 FT-801 | [Y tế Sơn Hương](https://www.ytesonhuong.com/products/ong-nghe-huyet-ap-alpk2-ft-801) | 120.000đ; mua nguyên ống nghe lấy chestpiece + dây |
| INMP441 breakout | [Hshop](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) | Có trang sản phẩm, giá dự toán 35–65k/chiếc; xác nhận tồn kho |
| INMP441 breakout | [Thế Giới IC](https://www.thegioiic.com/san-pham/microphone), mã IC43722 | 33.264đ theo ảnh sinh viên cung cấp; chưa xác minh tồn kho trực tiếp từ trang |
| ESP32-S3-WROOM-1-N8R8 | [Điện tử Tuyết Nga](https://dientutuyetnga.com/products/esp32-s3-wroom-1-n8r8-thu-phat-wifi-ble-esp32-8mb) | 125.000đ; chi nhánh Thủ Đức/Gò Vấp; xác nhận tồn kho |
| ESP32-S3-WROOM-1 | [Hshop](https://hshop.vn/mach-thu-phat-wifi-ble-soc-esp32-s3-esp32-s3-wroom-1-chinh-hang-espressif) | Trang báo hết hàng tại thời điểm rà soát; không dùng làm nguồn chính |
| AP2112K-3.3 LDO | [Vật tư điện tử](https://vattudientu.vn/ap2112k3.3-sot235-3.3v-600ma-ic-on-ap-p34266775.html) | 2.500đ; kiểm tra hãng, mã và datasheet khi nhận hàng |
| Electret 9x7 mm | [Điện tử Á Châu](https://dientuachau.com/micro-9-x-7mm), nguồn tham khảo trước | Cần xác nhận lại giá/tồn kho |
| MCP6002-I/SN | [Thế Giới IC](https://www.thegioiic.com/mcp6002-i-sn-ic-opamp-general-purpose-amplifier-2-circuit-1mhz-8-soic), nguồn tham khảo trước | Chỉ mua dự phòng; xác nhận lại |
| R/C 0603/0805, header, nút, dây, gioăng | Cửa hàng linh kiện phổ thông | Ưu tiên 0805 để tự hàn; chốt sau schematic |

## 5. Thiết kế cơ khí và ghép âm

### 5.1. Nguyên lý lắp đặt

Đầu ống nghe không nối dây điện. Nó dẫn dao động áp suất âm đến microphone. Breakout gắn vào adapter; dây điện nối breakout với main PCB. INMP441 là bottom-port [R5]: xác định lỗ thật ở mặt PCB phía sau chip, không nhầm lỗ hàn chân header.

```text
      DA / PHANTOM
      ~~~~~~~~~~~~
       [diaphragm]
      / chestpiece \
      \____________/----[short acoustic tube]---[adapter chamber]
                                                        |
                                              gasket around port
                                                        v
                                         +--------------------------+
                                         | PCB INMP441 - acoustic hole |
                                         +--------------------------+
                                              [MEMS chip other side]
                                                       |
                                        VCC, GND, BCLK, WS, SD, L/R
                                                       |
                                           +---------------------+
                                           | Custom ESP32 PCB    |
                                           | power, MCU, USB     |
                                           +---------------------+
```

- Mua FT-801, tháo đầu nghe và giữ đoạn ống dẫn nguyên bản; nếu có hai mặt, cố định mặt màng nghe để đảm bảo so sánh nhất quán.
- Đo thực tế bằng thước cặp: đường kính ngoài/trong ống và đầu nối, kích thước PCB mic, vị trí lỗ âm, chiều cao chip/linh kiện và vị trí lỗ bắt vít nếu có. Chưa có số đo thực nên không đặt kích thước CAD giả.
- Thiết kế adapter dạng nắp/hộp nhỏ: một đầu barb vừa ống cao su, đầu kia chứa microphone; khoang âm thông tới lỗ âm, không thông sang khoang dây/PCB nếu gây rò. Gioăng silicone/TPU bao quanh vùng lỗ âm, không đè vào lỗ.
- Cố định mic bằng ngàm/vít/nắp, tránh lực lên package. Không bôi keo vào port; tránh bụi, dung dịch, hơi ẩm. Cố định dây để giảm tiếng cọ, rung và đứt dây.
- Main PCB đặt ở phía sau/riêng với đầu nghe; anten cách metal chestpiece, pin và dây; dùng vỏ nhựa.

### 5.2. Bản vẽ tham số cho FreeCAD

| Biến CAD | Giá trị |
|---|---|
| D_tube_ID / D_tube_OD | Đo thật |
| D_barb | Chọn theo ID ống và độ đàn hồi, in thử fit coupon |
| D_mic_board | Đo breakout thật (tròn/vuông tùy shop) |
| X_port, Y_port | Đo từ cạnh/mốc cố định PCB |
| t_gasket | Thử 1–2 mm, điều chỉnh độ nén không che lỗ |
| V_chamber | Tối thiểu hợp lý, tính từ CAD; không giả định buồng càng nhỏ luôn tốt |
| L_tube | Thử 0 (ghép trực tiếp nếu vừa), 30, 60 mm; giá trị thí nghiệm, không phải kích thước bắt buộc |

Ưu tiên prototype bằng ống nguyên bản + adapter in 3D đơn giản, chưa sửa màng nghe. Giữ lực tiếp xúc, vị trí nguồn, gain, sample rate và môi trường giống nhau giữa các thử nghiệm. Nếu kết quả yếu, thử thay độ kín/chiều dài trước khi thay MCU hoặc ADC.

## 6. Reference schematic — thiết kế điện V1

**Đây là reference net-level để bạn vẽ KiCad và mô phỏng. Chưa phải sơ đồ CAD đã ERC/DRC, chưa được chứng nhận chạy.** Tham chiếu [R5] Fig.7 và [R6] Fig.9-1 (số trang thay đổi theo revision), [R7] guidelines.

### 6.1. Schematic hierarchy

```text
TOP
├─ 01_POWER: J_BAT, J_USB, source selector, LDO, decoupling
├─ 02_MCU: U1 ESP32-S3-WROOM-1, EN, BOOT, UART, USB
├─ 03_SENSOR: J_MIC, supply filter option, I2S, test points
└─ 04_USER_IO: power switch, status LED, optional button
```

### 6.2. Kết nối INMP441 (breakout 6 chân)

| J_MIC signal | ESP32-S3-WROOM-1 | Hướng / ghi chú |
|---|---|---|
| VCC | 3V3_MIC | Nguồn 3.3 V, xác minh nhãn module |
| GND | GND | Chung mass |
| SCK/BCLK | GPIO4 (pad 4) | MCU output |
| WS/LRCLK | GPIO5 (pad 5) | MCU output |
| SD/DOUT | GPIO6 (pad 6) | MCU input |
| L/R | GND | Chọn left slot; không để floating |

Pin order header phải theo đúng nhãn module mua được, không mặc định thứ tự từ ảnh. Giữ dây I²S ngắn nhất có thể, VCC/GND đi cạnh tín hiệu; thiết kế connector khóa chiều. Với IC rời: CHIPEN nối VDD, tất cả pin GND nối mass theo bảng chân [R5]; breakout thường đã xử lý CHIPEN, phải kiểm tra.

```text
3V3_SYS --- R10 (0R default, option filter) --- 3V3_MIC ---- J_MIC.VCC
                                               |     |
                                         C10 100n  C11 4.7u
                                               |     |
                                              GND   GND
GPIO4 ---- R11 0R (option 22R) ---------------- J_MIC.SCK
GPIO5 ---- R12 0R (option 22R) ---------------- J_MIC.WS
GPIO6 <--------------------------------------- J_MIC.SD
           |
         R13 100k  (if not present on module)
           |
          GND
GND ------------------------------------------ J_MIC.GND, J_MIC.L/R
```

| Ref | Giá trị/footprint đề xuất | Lý do / nguồn |
|---|---|---|
| C10 | 100 nF X7R, 0805, >=10 V | Datasheet mic khuyến nghị decoupling sát VDD; nếu breakout đã có, vẫn có thể đặt thêm tại đầu cắm main board |
| C11 | 4.7 µF X7R, 0805/1206 | Dự phòng dòng tức thời tại đầu cắm; đề xuất |
| R13 | 100 kΩ, 0805 | Datasheet khuyến nghị kéo SD xuống khi tri-state; kiểm tra breakout đã có trước khi lắp |
| R10 | 0 Ω, 0805 | Tách nhánh đo dòng; chỉ thay ferrite/RC nếu đo thấy nhiễu, kiểm tra sụt áp |
| R11/R12 | 0 Ω mặc định, dự phòng 22–33 Ω | Damping clock nếu ringing; đặt gần MCU, xác nhận bằng scope |
| TP | 3V3_MIC, GND, BCLK, WS, SD | Debug logic analyzer/scope |

Không dùng pull-up kiểu I²C; không cần MCLK tới INMP441; không cần AFE ngoài/ADC ngoài hoặc chia áp đầu vào mic số. Không cấp clock khi mic chưa có nguồn. Kiểm tra 64 BCLK trên mỗi chu kỳ WS, dữ liệu MSB trễ một BCLK chuẩn Philips, slot trái đúng.

### 6.3. ESP32-S3-WROOM-1-N8R8

| Net / phần tử | Kết nối dự kiến |
|---|---|
| 3V3 | pad 2; C20=22 µF + C21=100 nF sát module |
| GND | pad 1, 40; EPAD 41 theo hướng dẫn footprint/hàn |
| EN (pad 3) | R20=10 kΩ lên 3.3 V, C22=1 µF xuống GND, nút RESET xuống GND |
| BOOT GPIO0 (pad 27) | R21=10 kΩ lên 3.3 V (đề xuất, có pull nội), nút BOOT xuống GND |
| UART0 | TXD0 GPIO43 (pad 37), RXD0 GPIO44 (pad 36), GND; header debug 3.3 V TTL |
| USB native | GPIO19 pad 13 = D−; GPIO20 pad 14 = D+; giữ chân này riêng |
| LED | GPIO7 (pad 7) -> 1 kΩ -> LED -> GND; dòng khoảng 1–2 mA tùy Vf |
| Strapping | Không gắn tải ngoại vi làm đổi mức GPIO0/3/45/46 khi reset; xem [R6] |

```text
3V3_SYS ---+--- R20 10k ---+--- EN
           |              |
     C20 22u + C21 100n   C22 1u
           |              |
          GND            GND
                          |
                   RESET switch: EN to GND

3V3_SYS --- R21 10k --- GPIO0 --- BOOT switch to GND
GPIO7 ---- R22 1k ---- LED ----- GND
```

Tính tau reset: R x C = 10 kΩ x 1 µF = 10 ms. Đây là hằng số thời gian, không phải thời gian EN vượt ngưỡng; đo actual ramp. EN/BOOT được chọn theo application/reference. Không dùng mạch auto-download nếu không cần; giữ BOOT, nhấn RESET, thả RESET rồi thả BOOT để vào bootloader theo tài liệu hãng.

### 6.4. Nguồn 3.3 V — chọn giải pháp dễ chế tạo

Baseline V1: pin 3 x AA alkaline (không sạc) cho standalone; USB 5 V cho bench, hai nguồn chọn bằng công tắc/jumper loại break-before-make. Không đấu song song USB 5 V và pin. LDO AP2112K-3.3 (Diodes hoặc đúng hãng được mua, kiểm tra pinout) 600 mA, tham chiếu [R8]. Nếu thiết kế nguồn không đạt kiểm tra nhiệt/transient, đổi LDO có dòng lớn hơn/package tản nhiệt tốt hoặc buck phù hợp sau khi kiểm tra nguồn cung; không ép dùng AP2112.

```text
USB VBUS 5V ----o
                 \  SW_PWR (choose one source only) -- VIN -- U2 LDO -- 3V3_SYS
3xAA BAT+ ------o                                     |               |
                                                      C30 10u          C32 10u
                                                      C31 100n         C33 100n
                                                      |               |
GND -------------------------------------------------+---------------+
U2.EN -> VIN (always on when selected); U2.NC -> no connection
```

| Linh kiện | Giá trị dự kiến |
|---|---|
| U2 | AP2112K-3.3TRG1, SOT-23-5: kiểm tra pin 1 VIN, 2 GND, 3 EN, 4 NC, 5 OUT theo hãng thực tế |
| C30, C32 | 10 µF X7R, điện áp >=10 V; đảm bảo điện dung hiệu dụng, đáp ứng tối thiểu datasheet |
| C31, C33 | 100 nF X7R |
| C20/C21 | 22 µF + 100 nF tại WROOM |
| SW_PWR | Selector không đồng thời nối hai nguồn, dòng danh định >=1 A |
| J_BAT | Connector có khóa cực, cầu chì/PTC và chống cắm ngược nếu phù hợp; tính thêm sụt áp |
| TP_VIN / TP_3V3 | Test point đo startup, ripple và load transient |

Tính kiểm tra sơ bộ: P_LDO ≈ (Vin−3.3) × I. 5 V và 100 mA trung bình -> 0.17 W; 5 V và 500 mA liên tục -> 0.85 W, có thể quá nóng với SOT-23. Rating 600 mA không đồng nghĩa chịu được liên tục ở mọi Vin và nhiệt độ. Với pin yếu, cần Vin sau sụt áp bảo vệ lớn hơn 3.3 V + dropout tại dòng đỉnh; chưa có cam kết thời lượng pin. Đo Vin/Vout và nhiệt độ khi thu + BLE. VDD module phải luôn trong 3.0–3.6 V và không reset/brownout. Nên thiết kế để gần 3.3 V (mục tiêu ±5% khi có đủ headroom, cũng kiểm tra giới hạn nguồn mic).

**Đầu tiên:** chạy bằng nguồn lab/USB trên phantom; chỉ đưa pin vào khi nguồn và firmware đã được xác nhận. Không thiết kế sạc Li-ion trong MVP. Nếu cần nâng cấp pin sạc, tạo phase riêng với mạch sạc/protection/power-path đúng datasheet.

### 6.5. USB-C (bench nạp và xuất dữ liệu)

- Connector USB 2.0 Type-C receptacle; CC1 và CC2 mỗi chân kéo xuống GND bằng 5.1 kΩ (không nối chung hai CC).
- D+/D− của hai hướng cắm nối về cặp tương ứng, ESP GPIO20/GPIO19. R_USB_DP/DM dự kiến 22 Ω theo [R7], có footprint chọn 0/22/33 Ω; Fig.9-1 module dùng 0 Ω, giá trị cuối theo reference/đo. Footprint C xuống GND để DNP nếu chưa cần.
- TVS/ESD điện dung thấp gần connector nếu có; route USB theo impedance 90 Ω differential và stackup nhà PCB [R7]. USB 5 V chỉ là nguồn bench; không mặc định cổng USB cấp đủ dòng trước khi thương lượng. Dùng nguồn lab có giới hạn dòng khi kiểm tra tải lớn.
- Không cắm USB khi dùng thiết bị tiếp xúc cơ thể; tháo nguồn lab/USB trước khi chuyển pin. Không cần USB-UART IC tích hợp nếu native USB hoạt động, vẫn giữ UART header để cứu board.

### 6.6. Nhánh analog dự phòng (chỉ thiết kế nếu INMP441 không đạt)

Electret hai chân + MCP6002 hoặc op-amp phù hợp. Mạch sau là ví dụ khởi tạo để mô phỏng, chưa phải BOM cuối. Chọn op-amp rail-to-rail, nguồn 3.3 V, noise thấp, input bias phù hợp, GBW đủ; MCP6002 GBW khoảng 1 MHz, cần đánh giá nhiễu vùng thấp. Không dùng AGC nếu đang so sánh biên độ.

```text
3V3_A -- Rbias 2.2k --+--- Electret (+)
                     |       Electret (-) -> GND
                   Ccouple 220n
                     |
                     +--- Rin_bias 100k --- VREF_1V65 (buffered)
                     |
                 Opamp non-inverting (+)

Opamp OUT --- Rf 100k --- (-) --- Rg 4.7k --- VREF_1V65
Opamp OUT --- RLP 6.8k ---+--- buffer / ADC interface
                         CLP 10n
                         |
                        GND
VREF: 3V3_A -- 10k -- midpoint -- 10k -- GND; filter 10u + 100n, buffer if needed.
```

- Rbias=2.2 kΩ là giá trị thử, chỉnh theo dòng và điện áp capsule mua được.
- HPF gần 1/(2π·100k·220n) = 7.23 Hz nếu trở kháng nguồn nhỏ so với 100k. Mô hình đầy đủ dùng trở kháng microphone và input bias thực tế.
- Gain không đảo = 1+100k/4.7k ≈ 22.3 (27 dB); thử Rf=47k, 100k, 220k với gain tương ứng 11, 22.3, 47.8. Kiểm tra clipping, output swing, noise và gain-bandwidth; không mặc định gain lớn nhất tốt nhất.
- LPF RC 6.8k × 10nF -> fc≈2.34 kHz. Một pole chưa đủ đảm bảo anti-alias; tính attenuation yêu cầu tại Nyquist và tín hiệu ngoài dải, thêm pole/active filter buffer nếu cần, kiểm tra ADC settling và mạch lái ADC. LPF tụ nối GND vẫn giữ bias DC qua R. Mô phỏng toàn mạch thay vì nhân đáp tuyến lý tưởng nếu các tầng tải lẫn nhau.
- ADC nội ESP32-S3 chỉ làm baseline analog dự phòng; kiểm tra continuous ADC/DMA, calibration, noise, attenuation và input range theo ESP-IDF. Nếu ADC không đạt mới chọn ADC ngoài phổ biến. Không cần ADS1299/INA333. Không gắn nhánh analog lên V1 nếu mic số đạt.

## 7. Mô phỏng và mô hình hóa — việc cần làm trước PCB

### 7.1. Cái gì mô phỏng được và không được

INMP441 đã tích hợp MEMS/AFE/ADC, không có yêu cầu mô phỏng khuếch đại bên trong; không giả định có SPICE model chính hãng của mic. LTspice có thể mô phỏng nguồn, reset RC, ringing/đường tín hiệu với mô hình gần đúng, và AFE analog dự phòng. Python/MATLAB mô hình hóa đáp tuyến giả định + DSP. Không thể chứng minh chất lượng thu âm thật từ sơ đồ điện hoặc mô phỏng điện trở/tụ; cần thực nghiệm ghép âm.

### 7.2. Các bài mô phỏng đề xuất

| ID | Công cụ | Bài mô phỏng | Đầu ra cần lưu |
|---|---|---|---|
| SIM01 | LTspice | VIN=3.8–5.0 V; LDO theo model vendor (nếu không có, dùng nguồn/mô hình xấp xỉ có giới hạn), tải pulse 50–400 mA; lặp với 500 mA nếu an toàn | Vout min/max, settling, ripple, dòng và công suất; xác nhận lại bằng đo |
| SIM02 | LTspice | EN: 10k/1u, nguồn ramp và reset; thử tolerance R ±1%, C ±20% và hiệu ứng DC bias | V_EN(t), thời gian ngưỡng thực, kiểm tra power-up |
| SIM03 | LTspice/IBIS nếu có | Đường clock với R 0/22/33 Ω, tải C ký sinh, dây ngắn/dài | Ringing/overshoot; model thiếu IBIS thì chỉ minh họa, dùng scope làm chính |
| SIM04 | Python/SciPy | Mic HPF 60 Hz xấp xỉ, thêm nguồn âm tham khảo và noise; sweep 20–2000 Hz | So sánh mất biên độ và SNR theo vùng tần số |
| SIM05 | Python/SciPy | IIR Butterworth BPF heart 20–500 Hz, lung 50–2000 Hz, FS=16k; kiểm tra đáp tuyến, group delay, clipping và transient | Bode, waveform, FFT/STFT trước/sau |
| SIM06 | LTspice (dự phòng) | Electret model + AFE: AC, transient, noise, tolerance, bias, input impedance, output swing, load ADC | Bode/gain/noise/clipping; chỉ nếu chọn analog |
| SIM07 | Python / mô hình acoustic | Thử mô hình buồng/ống đơn giản theo kích thước thật, không giả định không khí lý tưởng là cơ thể | Giả thuyết thay đổi chiều dài, rò khí; so sánh đo thật |

### 7.3. Mô hình đáp tuyến INMP441 gần đúng

Để khảo sát nhanh vùng dưới 60 Hz, dùng high-pass bậc một:

`H(s) = s / (s + 2π·60)`

`|H(f)|_dB = 20 log10(f / sqrt(f² + 60²))`

Ví dụ theo mô hình: 20 Hz ≈ −10 dB; 40 Hz ≈ −5.1 dB; 60 Hz ≈ −3 dB. Đây chỉ là xấp xỉ giả định từ một điểm cutoff, không phải đường đáp tuyến do hãng công bố hay kết quả đo của microphone. Datasheet còn mô tả bộ lọc số high-pass và low-pass bên trong; không đồng nhất cutoff bộ lọc số với cutoff cơ học [R5].

Script minh họa, có thể lưu riêng thành `simulation/mic_dsp_model.py`:

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfreqz, sosfilt

fs = 16000
f = np.geomspace(10, 5000, 1000)
h_mic = 20*np.log10(f / np.sqrt(f*f + 60**2))
plt.semilogx(f, h_mic, label='Mic: illustrative HPF 60 Hz')
for name, band in [('Heart', (20,500)), ('Lung', (50,2000))]:
    sos = butter(2, band, btype='bandpass', fs=fs, output='sos')
    w, h = sosfreqz(sos, worN=f, fs=fs)
    plt.semilogx(w, 20*np.log10(np.maximum(abs(h), 1e-12)), label=name)
plt.xlabel('Frequency (Hz)'); plt.ylabel('Magnitude (dB)')
plt.ylim(-60,5); plt.grid(True, which='both'); plt.legend(); plt.show()
# Use sosfilt with preserved state for real-time streams.
# Validate coefficients and waveform on measured recordings before porting.
```

Nếu cần equalization vùng thấp, thử trên dữ liệu thật, giới hạn gain để tránh khuếch đại noise; so sánh với raw và reference. Không cố phục hồi tín hiệu đã chìm trong nhiễu.

## 8. PCB layout, chế tạo và bring-up

### 8.1. KiCad checklist

- [ ] Symbol và footprint WROOM-1 theo [R6], kiểm tra pad number/pitch, variant và orientation; in 1:1 so linh kiện thật.
- [ ] Dùng hai lớp nếu GND plane đủ liên tục; nếu nhiều đường cắt mass hoặc USB khó route, cân nhắc 4 lớp. Không chia ground tùy tiện.
- [ ] WROOM đặt mép PCB, anten tốt nhất nhô ra mép; nếu không, thực hiện keepout >=15 mm mọi hướng quanh anten theo [R7], không đồng/linh kiện/đường mạch, giữ cả vỏ/pin/kim loại tránh vùng anten.
- [ ] Tụ decoupling sát chân nguồn; power trace đủ dòng; kiểm tra độ rộng theo copper thickness/nhiệt; ground return ngắn.
- [ ] I²S ngắn, GND liên tục, test point dễ đo; không route dưới anten. Đặt connector mic cách cạnh anten.
- [ ] USB D+/D− route theo stackup và 90 Ω differential; TVS gần đầu nối, resistor gần module, hạn chế via.
- [ ] Reset/BOOT, UART, test point VIN/3V3/GND/EN/I²S, connector pin phân cực, silkscreen net và rev rõ ràng.
- [ ] Tự hàn; WROOM castellated pads có thể hàn thủ công/hot air theo hướng dẫn, không dùng kit. Kiểm tra short/bridge dưới kính.
- [ ] ERC/DRC sạch hoặc mọi ngoại lệ có lý do; xuất Gerber, drill, BOM, assembly drawing, schematic PDF, PCB 3D.

**V1:** có test points, connector mic, nguồn đơn giản và khả năng đo. **V2:** chỉ làm nếu V1 cần cải tiến hoặc còn ngân sách; không bắt buộc làm hai PCB nếu V1 đạt. Dự trù 2 revision để giảm rủi ro.

### 8.2. Bring-up sequence

1. Chưa cấp nguồn: kiểm tra lắp ráp, thông mạch GND, không chập VIN/3V3, đúng cực nguồn và connector. Không kết nối mic ở lần cấp nguồn đầu.
2. Dùng nguồn lab có giới hạn dòng, kiểm tra LDO ra 3.3 V và EN startup. Tăng giới hạn dòng theo nhu cầu boot, không ép chạy nếu nóng/short.
3. Nạp firmware blink và log version qua UART hoặc native USB. Xác nhận boot/reset và heap.
4. Cắm mic khi đã tắt nguồn; cấp lại nguồn, đo BCLK/WS/SD, đúng slot và clock. Không bật BLE ngay.
5. Thu tone chuẩn (ví dụ 500 Hz/1 kHz) trên bench, lưu raw/WAV và kiểm tra FFT, sample count, sign, clipping.
6. Ghép đầu nghe; đo phantom, sau đó áp dụng DSP. Cuối cùng bật BLE, đo nguồn/nhiễu/dropout lại.

## 9. Firmware, DSP và kết nối

### 9.1. Firmware architecture

```mermaid
flowchart TD
    S[Boot: clock, GPIO, I2S RX] --> A[DMA reads stereo slots]
    A --> B[Extract left slot signed 24-bit]
    B --> C[Timestamp and raw ring buffer]
    C --> D[Bench data export]
    C --> E[DC removal and gain]
    E --> F{Mode}
    F -->|Heart| G[Bandpass 20-500 Hz]
    F -->|Lung| H[Bandpass 50-2000 Hz]
    G --> I[Scale and saturate PCM16]
    H --> I
    I --> J[BLE packet queue - final phase]
```

- ESP-IDF stable release, pin version in README, target `esp32s3`, module variant flash 8 MB/PSRAM octal if N8R8. [R9] I²S standard driver.
- `driver/i2s_std.h`: master RX, Philips standard, 32-bit slot, stereo frame để chắc chắn có 64 BCLK/WS, nhận cả hai slot rồi chỉ chọn left. Kiểm tra timing và packing trước khi chọn cấu hình mono tối ưu. GPIO4/5/6. Không trộn driver legacy/new.
- Với DMA buffer int32 chứa dữ liệu MSB-aligned 24 bit, giải mã bằng arithmetic shift 8 bit **chỉ khi đã xác minh** packing thực tế (logic analyzer + tone); log raw vài mẫu, min/max. Lưu raw trước xử lý, không cố định shift/gain khi chưa đo.
- 16 kHz mono: raw 4 byte/sample -> 64 kB/s, export PC native USB dạng binary có metadata; không `printf` từng sample. Nếu UART 115200, không đủ tốc độ cho raw; dùng baud phù hợp/USB hoặc ghi block ngắn rồi dump.
- Filter IIR ở dạng SOS, state riêng từng mode; kiểm tra float/fixed-point, transient khi đổi mode và latency. Giữ raw để đối chứng. Không dùng notch 50 Hz mặc định vì có thể loại âm tim hữu ích.
- V1 chưa cần DAC, headphone, microSD. PC tạo WAV; app cuối phát lại/hiển thị.

### 9.2. BLE contract (phase cuối, chuẩn bị từ đầu)

ESP32-S3 chỉ hỗ trợ BLE, không Bluetooth Classic/A2DP. Dùng GATT service custom, control characteristic write (start/stop, mode, fs), audio characteristic notification, status characteristic (sample rate, encoding, sequence/drop count, battery nếu có).

- PCM16 mono 16k -> 32 kB/s = 256 kbps payload; 8k -> 16 kB/s = 128 kbps. Đây là payload chưa tính BLE overhead, không đảm bảo tốc độ thực.
- Thu 16k; nếu 16k stream không ổn, lọc chống alias rồi decimate 2:1 còn 8k, vẫn giữ dải 2 kHz mục tiêu. Không đổi I²S sang tốc độ dưới giới hạn mic. Có thể thử block compression sau nếu thật cần.
- Packet đề xuất: `seq_u32_le | sample_index_u32_le | PCM16_LE[]`. Thỏa `len <= ATT_MTU - 3`, thương lượng MTU trên điện thoại, payload chẵn. Ví dụ MTU 247 cho 244 byte characteristic value, còn 236 byte PCM sau header =118 mẫu. Không hardcode MTU mặc định. Kiểm tra queue overflow, packet gap, latency, reconnect.
- App do sinh viên phát triển; kiểm thử giao thức bằng central test hoặc script có sẵn, sau đó tích hợp app. Không cần làm UI trong phase 1–5.

## 10. Thực nghiệm và nghiệm thu

### 10.1. Đồ gá và phương pháp

1. Kiểm tra điện/digital: nguồn lab, oscilloscope, logic analyzer và function generator (đưa tín hiệu điện vào nhánh analog nếu có; không đưa trực tiếp analog vào chân I²S).
2. Đo âm học: loa/exciter phát tín hiệu chuẩn hoặc phantom lồng ngực (ví dụ màng/tấm đàn hồi trên hộp), bộ gá giữ lực tiếp xúc đầu nghe. Có reference microphone/accelerometer thích hợp nếu lab có. Đo nguồn tại vị trí tương đương, tránh coi loa phát 20 Hz bằng phẳng. Nếu không hiệu chuẩn, gọi kết quả là relative transfer response, không báo absolute sensitivity.
3. Nguồn tham khảo: tone sweep và file tim/phổi từ dataset có quyền sử dụng; không coi tín hiệu phát qua phantom là bằng chứng lâm sàng. Dùng bản ghi xác định S1/S2 và chu kỳ hô hấp, giữ metadata và mức phát.
4. Đo mỗi cấu hình ít nhất 3 lần tháo/lắp lại (đề xuất) ở cùng điều kiện. Đo noise với nguồn tắt và cùng gain/mode. Nếu khảo sát tiếng ồn ngoài, kiểm soát vị trí và mức nguồn nhiễu. Ghi rõ nguồn điện, adapter, chiều dài ống, áp lực gá và phiên bản PCB.

### 10.2. Bảng test plan

| Test | Điều kiện / phép đo | Mục tiêu kỹ thuật sơ bộ (không phải chuẩn y tế) |
|---|---|---|
| T01 Power | VIN min/max, start-up, BLE on/off; Vout min/max, ripple, nhiệt | 3.0–3.6 V ở MCU luôn; không brownout; mic nằm trong giới hạn nguồn; không quá nhiệt |
| T02 I²S | LA đo BCLK, WS, SD, frame; tone FFT | BCLK=1.024 MHz, WS=16 kHz, 64 clock/frame; left slot đúng; không lỗi mẫu |
| T03 Data capture | Thu 30 s tone/raw, so số mẫu với Fs và timestamp | Đủ mẫu, không clipping, không DMA overflow; đỉnh FFT đúng theo resolution |
| T04 Acoustic response | Sweep 20, 30, 40, 60, 100, 200, 500, 1000, 1600, 2000 Hz | Báo relative magnitude theo tần số sau chuẩn hóa input; đặc biệt vùng 20–60 Hz |
| T05 Heart phantom | Bản ghi/tone-burst tham chiếu có S1/S2, 3 lần gá | S1/S2 nhận ra lặp lại trên waveform/audio; SNR in-band mục tiêu >=10 dB trong điều kiện yên tĩnh đã quy định |
| T06 Lung phantom | Nguồn tham chiếu hô hấp, có pha hít/thở | Nhận ra chu kỳ hô hấp lặp lại; SNR in-band mục tiêu >=10 dB ở điều kiện yên tĩnh |
| T07 Adapter A/B | Raw với chiều dài ống/độ kín khác nhau, giữ các biến còn lại | So sánh đáp tuyến, noise leakage, SNR và độ lặp; chọn thiết kế có dữ liệu tốt hơn |
| T08 DSP A/B | Cùng raw, trước/sau filter ở cả hai mode | Giảm nhiễu ngoài dải; không làm mất đặc điểm tín hiệu trong dải, đánh giá thêm similarity với reference |
| T09 BLE | Stream app 60 s, khoảng cách khoảng 1–3 m trong phòng, ghi seq | Mục tiêu demo packet loss <=1%, không reset, độ trễ <=300 ms nếu nghe realtime; đo và báo kết quả thực |
| T10 Battery | Dòng trung bình/đỉnh khi thu+BLE, thử pin yếu | Báo thời gian hoạt động đo được và dropout; không cam kết trước |

SNR với nguồn bật/tắt: tính cùng băng tần, cùng gain, cùng thời lượng; ước lượng P_signal = P_on − P_noise (chỉ khi P_on>P_noise), SNR=10 log10(P_signal/P_noise). Nếu giả định noise độc lập hoặc ổn định không đúng, ghi hạn chế. dBFS RMS noise floor và PSD có thể báo thêm, không so trực tiếp với 61 dBA datasheet. Đối với tín hiệu sạch chuẩn, dùng thêm correlation/RMSE sau align và gain normalization, không chỉ nhìn biên độ waveform.

**Gate G2 — chọn cảm biến:** Nếu INMP441 thu được tín hiệu S1/S2 và hô hấp ổn định theo T04–T06, dùng duy nhất INMP441. Nếu vùng 20–60 Hz suy giảm nghiêm trọng (ví dụ >12 dB so với 100 Hz sau chuẩn hóa nguồn là ngưỡng cảnh báo đề xuất) hoặc T05 không đạt, kiểm tra nguồn phantom/adapter/I²S trước. Nếu vẫn không đạt, chuyển thử electret + AFE, không mất thời gian thêm sensor fusion. Ngưỡng chỉ là tiêu chí kỹ thuật nội bộ cần nhóm/giảng viên duyệt, không phải tiêu chuẩn chất lượng lâm sàng.

### 10.3. Kết quả cần trình bày trong báo cáo

- Kiến trúc, sơ đồ cơ khí, schematic/PCB 2D/3D, BOM và ảnh sản phẩm tự hàn.
- Mô phỏng reset/nguồn và bộ lọc; bảng theory vs simulation vs measured.
- Bode/relative response, noise floor, PCG waveform, lung waveform, FFT/STFT, SNR trước/sau, độ lặp và chi phí.
- Bảng lỗi/khắc phục; đánh giá giới hạn INMP441 tại tần số thấp, giới hạn phantom, BLE packet loss/latency.
- Không tạo số liệu giả. Nếu mục tiêu không đạt, báo cả kết quả thất bại và hướng xử lý.

## 11. Research flow, milestones và phân công

```mermaid
flowchart TD
    A[Phase 0: Requirements and source review] --> G0{G0: Confirm course rules}
    G0 -->|Not accepted| A
    G0 -->|Accepted| B[Phase 1: Mechanical fit and sensor reference design]
    B --> C[Phase 2: Simulation and reference schematic]
    C --> G1{G1: Schematic review and bench test}
    G1 -->|Fix| C
    G1 -->|Pass| D[Phase 3: PCB V1, assembly, bring-up]
    D --> E[Phase 4: I2S capture and phantom test]
    E --> G2{G2: Heart and lung signal adequate?}
    G2 -->|Acoustic issue| B
    G2 -->|Sensor still fails after retest| X[Electret fallback: AFE design and test]
    X --> C
    G2 -->|Pass| F[Phase 5: DSP optimization and validation]
    F --> G3{G3: Meets electrical and signal targets?}
    G3 -->|PCB issue| D
    G3 -->|DSP issue| F
    G3 -->|Pass| H[Phase 6: BLE and app demo]
    H --> G4{G4: Stable integrated demo?}
    G4 -->|Fix| H
    G4 -->|Pass| I[Final report, source, product]
```

Để ra kết quả sớm: nếu phòng lab có fixture nạp/chip carrier được phép dùng làm dụng cụ thử, thực hiện T02/T04–T06 trước khi đặt main PCB; nếu không được dùng bất kỳ kit nào kể cả thử nghiệm, thực hiện trên PCB V1 tự thiết kế, không trì hoãn vì chờ kit. Mô phỏng và thiết kế cơ khí có thể làm song song.

| Phase | Việc chính | Bằng chứng hoàn thành |
|---|---|---|
| 0 | Xác nhận quy định, đọc datasheet, mua mẫu | Requirements/G0, list nguồn cung |
| 1 | Đo kích thước, thiết kế adapter, lập reference | FreeCAD bản vẽ, ảnh lắp, pin map |
| 2 | LTspice/Python, schematic, review | SIM01–05, schematic đã ERC và review |
| 3 | Layout, Gerber, tự hàn, bring-up | PCB V1, T01–03 |
| 4 | Thu raw tim/phổi phantom, chọn mic | T04–07, G2 |
| 5 | DSP, kiểm thử trước/sau, tối ưu cần thiết | T08, báo cáo kết quả/G3 |
| 6 | BLE app, demo, hoàn thiện tài liệu | T09–10, G4, toàn bộ source |

Kế hoạch tiến độ giả định (không phải deadline đã biết): tuần 1 G0 + đặt linh kiện + cơ khí; tuần 2 mô phỏng/schematic; tuần 3 layout; tuần 4–5 PCB và firmware chuẩn bị song song; tuần 6 thu âm và DSP; tuần 7 BLE; tuần 8 báo cáo/demo. Điều chỉnh theo thời gian gia công và lịch đồ án thực tế.

| Thành viên | Chủ trì | Review chéo |
|---|---|---|
| A | Hardware, nguồn, schematic, PCB, bring-up, adapter | Review firmware data format và test plan |
| B | Firmware I²S, Python DSP, data logging, BLE/app ở cuối | Review pin map/connector, đo điện cùng A |
| Cả hai | Literature, phantom, thực nghiệm, tổng hợp kết quả | Git commit, weekly review, cùng nắm được toàn bộ system |

## 12. BOM, ngân sách và rủi ro

### 12.1. Mua ngay sau G0 (chưa phải BOM chế tạo)

| Hạng mục | SL | Dự toán (VNĐ) |
|---|---:|---:|
| Ống nghe ALPK2 FT-801 | 1 | 120.000 |
| INMP441 breakout | 3 | 105.000–195.000 |
| WROOM-1-N8R8 | 2 | 250.000 |
| AP2112K-3.3 | 5 | 12.500–30.000 |
| Electret dự phòng | 3 | 10.000–30.000 |
| R/C, connector, LED, nút, dây, USB, pin/khay | 1 lô | 180.000–350.000 |
| PCB V1 + dự phòng V2 | 1–2 đợt | 350.000–800.000 |
| Adapter/vỏ/in 3D/gioăng | 1 lô | 150.000–350.000 |
| Dự phòng vận chuyển, vật tư hàn, linh kiện lỗi | 1 lô | 150.000–350.000 |
| **Tổng dự kiến** | | **1.327.500–2.475.000** |

Không bao gồm thiết bị lab và công lao động. Số trên là dự toán; giá và nguồn cung thay đổi. Nếu đổi regulator/AFE hoặc phải làm thêm PCB, dùng dự phòng còn lại trong mức 3 triệu. Hoàn thiện BOM thiết kế với refdes, MPN, package, quantity, vendor, voltage/power rating, trạng thái DNP trước khi đặt hàng. Không mua ADC ngoài, màn hình, loa, SD, piezo nếu chưa cần.

### 12.2. Risk register

| Rủi ro | Mức độ | Biện pháp / quyết định |
|---|---|---|
| WROOM/nhánh 1 sensor không được chấp nhận | Cao | G0 trước mua/in; dùng SoC reference hoặc sửa phạm vi nếu cần |
| INMP441 vùng 20–60 Hz suy giảm | Cao | Đo phantom, tối ưu ghép âm, fallback electret nếu G2 fail |
| Rò khí / nhầm lỗ mic | Cao | Adapter/gioăng, kiểm tra port, thử lặp và đo reference |
| Nhiễu/brownout khi BLE | Cao | Power transient, decoupling, đo tải, review nhiệt/regulator |
| Không tìm được SPICE model MEMS/LDO | Trung bình | Mô hình hành vi có giới hạn, đo thật; ghi rõ assumptions |
| BLE không đủ throughput | Trung bình | GATT packetization, 8k PCM sau decimation, kiểm tra seq/queue |
| OEM chip không đồng nhất | Trung bình | Mua 2–3 mẫu, kiểm tra tone/noise trước chọn |
| Lỗi hàn WROOM hoặc pinout | Trung bình | Footprint 1:1, test point, kính soi, source reference |
| Nguy cơ khi đo người | Cao | Phantom mặc định; chấp thuận/quy trình an toàn trước tiếp xúc, nguồn pin cách ly, không USB/lab |

## 13. Cấu trúc repository và nhật ký quyết định

```text
ong_nghe_dien_tu/
├── ong_nghe_dien_tu.md              # tài liệu gốc, cập nhật theo phiên bản
├── references/                     # datasheet, paper links, license, commit refs
├── requirements/                   # ảnh bảng, xác nhận giảng viên, test targets
├── mechanical/                     # FreeCAD, STL, bản vẽ và thông số adapter
├── hardware/
│   ├── schematic/                   # KiCad source, ERC, reviewed schematic
│   ├── pcb_v1/                      # layout, DRC, Gerber, BOM
│   └── pcb_v2/                      # chỉ khi cần
├── simulation/                     # .asc/.raw, Python, plots, model assumptions
├── firmware/                       # ESP-IDF source, sdkconfig, README
├── dsp/                            # Python analysis, filter coeffs
├── experiments/
│   ├── raw/                         # dữ liệu gốc bất biến + metadata
│   ├── processed/                   # kết quả script có thể tái tạo
│   └── reports/                     # CSV, hình, test report
├── app/                            # phase cuối, chủ sở hữu phát triển
└── decisions/                      # decision log, issue list, weekly progress
```

Dữ liệu mẫu: `YYYYMMDD_T04_micA_adapterL30_run01.wav`, cùng JSON/CSV metadata `sensor_id, pcb_rev, firmware_commit, fs_hz, gain, mode, adapter_id, tube_length_mm, source_id, reference_level, environment, power_source, run_id`. Không commit dữ liệu cá nhân của người tham gia lên repo công khai.

| ID | Quyết định | Trạng thái |
|---|---|---|
| D01 | Mobile App + 1 sensor | Dự kiến; G0 |
| D02 | INMP441 breakout | Ưu tiên, G2 chưa đạt/chưa thử |
| D03 | WROOM-1-N8R8 SMD | Dự kiến; G0 và xác minh hàng |
| D04 | FT-801 + adapter kín | Dự kiến; cần đo kích thước và T04–T07 |
| D05 | LDO 3.3 V, pin AA + USB bench độc lập | Dự kiến; mô phỏng và T01 |
| D06 | 16 kHz I²S, hai chế độ DSP | Dự kiến; T02–T08 |
| D07 | BLE GATT, app phase cuối | Dự kiến; T09 |
| D08 | Không thiết kế analog chính ngay | Chấp nhận có fallback; đánh giá G2 |

### Việc cần làm đầu tiên

- [ ] Xác nhận G0 (hai vấn đề WROOM và số cảm biến, cùng điều kiện dùng cảm biến breakout).
- [ ] Mua FT-801 + INMP441 + WROOM-1-N8R8; kiểm tra đúng hàng và đo kích thước.
- [ ] Tải [R5], [R6], [R7], [R8]; vẽ 01_POWER, 02_MCU, 03_SENSOR theo reference.
- [ ] Chạy SIM01/SIM02/SIM04/SIM05, lưu kết quả và giới hạn model.
- [ ] Vẽ adapter; review schematic và pinout trước khi đặt PCB.
- [ ] Thu raw tone trước, sau đó phantom tim/phổi; quyết định G2 trước khi tối ưu DSP.

## 14. Tài liệu tham khảo

Các link dưới đây là nguồn kiểm tra, không phải bản vẽ do nhóm đã nghiệm thu. Giá trị R/C đánh dấu 'đề xuất' cần mô phỏng/đo, không được gán cho hãng.

- [R1]: Schatz et al., *OMES: An Open-Source Multi-Sensor Modular Electronic Stethoscope*, Applied Sciences, 2025. https://doi.org/10.3390/app152111569 ; full text https://www.mdpi.com/2076-3417/15/21/11569 ; repo https://gitlab.com/etrovub/embedded-systems/publications/omes
- [R2]: *An orthogonal non-negative matrix factorization approach for respiratory rate estimation using a wireless stethoscope*, Computers & Electrical Engineering, 2025. https://doi.org/10.1016/j.compeleceng.2025.110810 — Fig.3, Table 1 và phần thiết bị/truyền dữ liệu.
- [R3]: Jain et al., *Development and validation of a low-cost electronic stethoscope: DIY digital stethoscope*, BMJ Innovations, 2021. https://innovations.bmj.com/content/7/4/609
- [R4]: Gaudio et al., *Diaphragm Design for an Electret Microphone Stethoscope*, IEEE Sensors Journal, 2025. https://pmc.ncbi.nlm.nih.gov/articles/PMC12363398/ ; https://doi.org/10.1109/JSEN.2025.3573907
- [R5]: InvenSense/TDK, INMP441 Datasheet, DS-INMP441-00 Rev.1.1, 2014. https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf — Table 3 (timing), Table 6 (pin functions), Fig.7 (reference system), Fig.9 (mono left), filter/decoupling/mounting sections.
- [R6]: Espressif, ESP32-S3-WROOM-1 & WROOM-1U Datasheet. https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf — module variants, pin definitions, Fig.9-1 Peripheral Schematics, PCB Land Pattern. Số trang có thể khác revision; dùng tiêu đề hình/mục.
- [R7]: Espressif Hardware Design Guidelines: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html ; https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html — power, EN/strap, USB, module antenna placement/keepout.
- [R8]: Diodes Incorporated, AP2112 600 mA LDO datasheet. https://www.diodes.com/datasheet/download/AP2112.pdf ; product overview https://www.diodes.com/part/view/AP2112 . Đối chiếu datasheet hãng thực tế nếu mua tương đương.
- [R9]: ESP-IDF I²S driver, ESP32-S3: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html
- [R10]: ESP-IDF programming guide, ESP32-S3 Bluetooth: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/bluetooth/index.html ; chọn stack NimBLE/Bluedroid phù hợp.

**Giới hạn v0.1:** chưa có xác nhận giảng viên, tồn kho thực tế, kích thước FT-801/breakout, schematic KiCad/PCB CAD, file SPICE đã chạy, firmware đã biên dịch, dữ liệu âm tim/phổi hay BLE throughput. Không gọi đây là thiết kế đã validate. Cập nhật các mục tương ứng sau khi sinh viên gửi kết quả mô phỏng và đo kiểm.
