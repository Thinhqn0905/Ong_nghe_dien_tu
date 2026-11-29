# Phiếu kiểm nhận hàng G0 — digital

**PENDING_HARDWARE.** In hoặc sao chép một phiếu cho mỗi mẫu hoặc lô. Dùng từng ID riêng cho ba HS1271V. Kiểm nguội trước khi hàn/cấp nguồn, sau đó chuyển sang bài bench tương ứng. [Danh sách mua](g0_shopping_list.md) · [Phiếu bench](../../../hardware/breadboard/phieu_do.md)

| Trường | Người nhận điền |
|---|---|
| Ngày/giờ, người nhận, ID mẫu/lô | ___ |
| Shop, URL/SKU, đơn/hóa đơn, số đặt và số nhận | ___ |
| MPN/biến thể đặt, nhãn túi/cuộn, marking trên vật thật, lot/date code | ___ |
| DMM/thước cặp/chốt chuẩn, model, độ phân giải và điều kiện đo | ___ |
| Ảnh bao bì, ảnh macro hai mặt và cạnh, ảnh lỗ có chuẩn mm | Tên file ___ · SHA256 ___ |
| Trạng thái, mục lỗi hoặc thiếu, người review | ___ |

Lưu ảnh/trace gốc và hash cùng manifest tại `E:/PROJECTS/ong_nghe_dien_tu/runs/<yyyymmddThhmmssZ>_G0_<case>/`. Ảnh phải đọc được nhãn, hướng/chân 1 và lô nếu có. Ảnh mặt port chụp thẳng góc có thước chuẩn. Ghi `BLOCKED` nếu pad bị che hoặc thiếu dụng cụ, `FAIL` nếu mẫu sai tiêu chí đã xác định, `CONDITIONAL` khi bằng chứng còn thiếu nhưng có phép đối chứng khả thi. Mẫu nghi sai để riêng và chụp ảnh đối chứng trước khi hàn. [Quy cách lưu bằng chứng](../../02_output_contract.md)

## HS1271V — một phiếu cho mỗi breakout

1. Ghi ảnh nhãn **HS1271V** của đơn, bố trí 6 pad/header, lỗ âm mặt dưới và marking IC đọc được. PCB tham chiếu có hai cụm L/R–WS–SCK và GND–VDD–SD. Đánh số từ mốc góc nhìn trên ảnh của chính mẫu. Dùng DMM khi ngắt nguồn, xả tụ và ghi điện trở dây đo. Khi pad IC nằm dưới package, truy đến pad/test point/via đã xác định hoặc ghi chưa truy được. [Mạch bench và ảnh tham chiếu](../../../hardware/breadboard/wiring.md)
2. Điền bảng chân và điểm truy. Chân trong cột tài liệu là **chân IC**, số header theo ảnh của mẫu. Ghi Ω hoặc loại dấu vết, kết quả continuity và ảnh mốc cho mỗi chân. Dừng nếu thấy short cứng giữa VDD/GND hoặc các net tín hiệu khác nhau. Ghi số đo ổn định và chiều que khi đọc bất thường. [INMP441 Rev. 1.1, tr. 8 Bảng 6 và tr. 11 Hình 7](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)

| Nhãn trên mẫu | Đích theo datasheet và bench | Chân header / điểm truy / số đo / ảnh |
|---|---|---|
| VDD/VCC | IC pin 7 và đầu C bypass VDD. CHIPEN pin 8 phải ở VDD khi chạy, kiểm nếu truy được. Nguồn 3,3 V theo bài bench. | ___ |
| GND | Net GND chung, IC pin 5/6/9, đầu mass của C bypass và R kéo SD nếu có. | ___ |
| SCK/BCLK | IC pin 1, nối GPIO4 khi chạy. | ___ |
| WS/LRCLK | IC pin 3, nối GPIO5 khi chạy. | ___ |
| SD/DOUT | IC pin 2, nối GPIO6. Truy hai đầu R từ SD tới GND nếu breakout có. | ___ |
| L/R | IC pin 4, ghi strap sẵn nếu có. Low chọn slot trái. Chỉ nối GND sau khi đã kiểm chân và strap để tránh chập với VDD. | ___ |

| Kiểm trước khi cấp nguồn | Tiêu chí hoặc hướng xử lý | Giá trị / ảnh / trạng thái |
|---|---|---|
| C bypass 100 nF | Lập đường VDD–C–GND, đối chiếu BOM/đo phù hợp. Tụ gốm thường không in trị số. Bổ sung 100 nF X7R sát VDD khi xác định thiếu. | ___ |
| R kéo SD 100 kΩ | Tìm linh kiện và xác nhận hai đầu về SD/GND. Đo Ω đã xả nguồn, ghi hai chiều nếu nghi có đường song song qua IC. 100 kΩ có thể hiện marking 104. Nếu kết quả trong mạch mơ hồ, dùng BOM/đối chứng phù hợp, ghi trạng thái. Chỉ bổ sung R SD→GND khi xác định thiếu. | ___ |
| Cổng âm và hàn | Lỗ âm đúng mặt lắp và thông, thiếc/keo/bụi không che lỗ, PCB không nứt/cong, chân hàn không cầu thiếc. Dùng ảnh macro và chiếu sáng nhẹ, tránh chọc vào port. | ___ |
| Chạy riêng từng mẫu đã kiểm nguội | 3,3 V giới hạn dòng, L/R low, SCK 1,024 MHz, WS 16 kHz, 64 SCK/frame, delay I²S 1 bit, dữ liệu 24 bit signed ở slot trái. Bắt trace và thử tone 1 kHz theo D-B01. | ___ |

## Nguồn V1 và host

| Dòng hàng | Kiểm nhận và bằng chứng | Giá trị / ảnh / trạng thái |
|---|---|---|
| AP2112K-3.3TRG1 | Đối chiếu nhãn Diodes, mã dải, SOT-25 và **G3P** kèm mã lô nếu đọc được. SOT-25 nhìn từ trên có 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT. Đối chiếu hướng carrier; đo riêng 3,3 V theo P-B01 với giới hạn dòng và tụ chuẩn. [AP2112 DS39724 Rev. 2-2 tr. 1–2, 8, 12–13](https://www.diodes.com/datasheet/download/AP2112.pdf) | ___ |
| AO3401A | Đúng AOS P-MOS SOT-23, ảnh marking/lot và hướng theo datasheet. Top view G/S/D là 1/2/3. Nếu cần dùng diode mode trên linh kiện rời, kiểm diode thân theo chiều D→S khi G nối S. [AO3401A tr. 1, top view](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) | ___ |
| MTS-103 | Ba chân, gạt giữ ON–OFF–ON. Tìm COM bằng DMM, hai đầu ON thông lần lượt, OFF hở cả hai. Xác minh break-before-make bằng tài liệu/trace nếu đo chuyển trạng thái, và rating DC phù hợp trước bài AA/USB. | ___ |
| JST-XH, khay, cáp và pin | J1 B2B-XH-A(LF)(SN) 2P đứng, bước **2,50 mm**, lắp thử phích cáp rời và kéo nhẹ. Dòng cáp ghi 2,54 mm nên kiểm mating thực. Truy pin 1 BAT_RAW+, pin 2 GND và cực tính khay 3×AA nối tiếp bằng DMM. Xác nhận bao bì E91 **AA/LR6** alkaline, ba viên. [JST XH tr. 1–2, 4](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) | ___ |
| R/C, header, dây, nút | Ghi giá trị/size và dung sai theo gói. Đo R mẫu rời, kiểm riêng **160 kΩ, 51 kΩ, 5,1 kΩ**. Đo C bằng LCR ngoài mạch nếu có, dùng dữ liệu DC bias để đối chiếu C hiệu dụng và lưu thông tin X5R/X7R. Đo bước header 2,54 mm, continuity từng dây, kiểm cách điện và hai nút thường hở. | ___ |
| USB V1 nếu lắp | Đúng USB4105-GF-A và USBLC6-2SC6, kiểm kiểu gá/marking, chân và lô, CC 5,1 kΩ mỗi đường, shield theo D34, kiểm chân trước cấp nguồn. [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf) · [ST USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | ___ |
| DevKit hoặc fixture WROOM | Ghi xác nhận của giảng viên nếu dùng DevKit; xác minh nhãn ESP32-S3-WROOM-1-N8R8 và ảnh module/board, 8 MB flash + 8 MB PSRAM qua cấu hình nhận dạng thực tế khi đã cấp nguồn đúng cách. Với fixture, rà solder bridge, EPAD GND, hướng anten, 3V3/EN/BOOT/UART trước khi nạp. [Espressif WROOM-1, bảng 1-1 và 3-1, §4](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | ___ |

Dấu hiệu phải giữ mẫu để kiểm thêm gồm nhãn lô bị sửa, SKU/ảnh và package không khớp, marking lệch font hoặc có vết mài/sơn lại, oxy hóa hoặc dấu thiếc/hàn lại, lẫn lot trong một túi, lỗ MEMS bị che hoặc cấu trúc hai mặt sai so với mẫu đã ghi. Xác minh bằng ảnh, nhãn lô/chứng từ và phép đo khi có thể. Một marking đúng chỉ là một phần bằng chứng nhận dạng.

## Cơ khí — FT-801, PVC, PCB và gioăng

Lấy ít nhất ba số đọc mỗi hạng mục hoặc theo mẫu/lô như checklist. Ghi từng số mm, min–max, độ phân giải và ảnh thước. Thước cặp dùng cho kích thước ngoài và cạnh. Dùng chốt trơn cho ID ống, ảnh macro có chuẩn mm cho port. Lấy tâm lỗ âm tại mặt dưới PCB làm gốc X/Y theo checklist và ghi hướng ảnh. [Checklist M0-01–03, M0-06–08](../../../mechanical/measurement_checklist.md)

**Dòng ghi số đọc** · ID ___ · Kích thước/vị trí ___ · Lần 1 ___ · Lần 2 ___ · Lần 3 ___ · Min–max ___ · Đơn vị/độ phân giải ___ · Ảnh ___ · Trạng thái ___.

| Mục | Điền giá trị thực đo và ảnh |
|---|---|
| M0-01 FT-801/No.801C, hai mặt, mode diaphragm mở | ID/OD shaft hai phương, đỉnh/chân gờ, vai và độ ngập ___ |
| M0-02 PVC Y-05, giữ nguyên ống gốc | ID/OD hai trục, thành và ôvan, lực/độ bóp nếu đo được, độ ngập hai đầu, chiều tự do 15/30/60 mm và chiều cắt ___ |
| M0-03 HS1271V từng board | Biên/khuyết PCB, dày và độ phẳng, Ø và tọa độ tâm port PCB, vùng kín quanh lỗ, chân/thiếc nhô hai mặt, pitch/khoảng mở đầu cắm, hướng/radius dây ___ |
| M0-06 gioăng silicone | Mã vật liệu, ID/OD tự do và khi nén, độ dày ≥3 điểm, vết vòng 360°, hồi phục sau ≥3 lượt và lỗ vẫn thông ___ |
| M0-07/08 nếu có gá | Khe hở, giữ ống, lệch/kín, lực cắm/rút và lắp khô ≥3 lần; thiếu gá ghi PENDING_HARDWARE ___ |

Ø0,25 mm trên datasheet INMP441 là **lỗ package**. Ø0,5–1 mm là khuyến nghị cho **lỗ PCB**. Dùng số thực đo và ảnh G0 để cập nhật fit và kiểm port seal. [INMP441 tr. 17 Hình 14–15](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)

**Chuyển bench** khi đã ghi pin map, ảnh và các kết quả kiểm nguội liên quan. Ghi ID mẫu được dùng cho D-B01/D-B02 và lô AP2112/host cho P-B01/P-B02. Khi có số bench, lưu trace VIN/3V3/EN, log reset, WAV/raw và metadata theo phiếu đo. [Phiếu bench V2](../../../hardware/breadboard/phieu_do.md)
