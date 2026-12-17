# Tài liệu, thư viện và dữ liệu

[downloads.json](downloads.json) ghi đường dẫn, URL, byte, SHA256 và lỗi tải. Các tệp đã tải thuộc bộ tham chiếu cục bộ. PDF được kiểm tra chữ ký file và trích xuất trang đầu. Kiểm tra chương mục liên quan trước khi dùng giá trị.

| ID | Tài liệu và tình trạng | Phần dùng trong dự án |
|---|---|---|
| R01 | [OMES 2025 PDF](papers/OMES_2025.pdf), đã tải | Kiến trúc, test fixture và các nhánh cảm biến của bài. [Bài gốc](https://doi.org/10.3390/app152111569) |
| R02 | Bản tác giả đọc được trực tuyến; tải local hết thời gian | §2.1, Fig. 3 và Table 1 cho ví dụ INMP441 + M5Stack; 4.5 kHz là giá trị bài công bố, clock mic thực tế chưa rõ. [Accepted manuscript](https://ruja.ujaen.es/server/api/core/bitstreams/ea88d1da-1015-4077-b2aa-7b1f16e82ef8/content) |
| R03 | BMJ trả HTTP 403 đối với PDF; có trang bài đọc trực tuyến | Electret ở tai ống nghe và so sánh vị trí lắp, áp dụng cho nhánh dự phòng. [BMJ](https://innovations.bmj.com/content/early/2021/06/29/bmjinnov-2021-000715) |
| R04 | Bài đọc được trên PMC; PDF local chưa tải thành công | Phantom, màng nghe, ghép cơ và nhiễu ngoài. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12363398/) |
| R05 | [Datasheet INMP441 DS-INMP441-00 Rev.1.1](datasheets/INMP441.pdf), đã tải từ bản mirror | Trang 9 Fig.4/5, trang 13 đặc tính bộ lọc số, timing, reference và bottom port. [TDK](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=INMP441) |
| R06 | [WROOM-1/WROOM-1U](datasheets/ESP32-S3-WROOM-1.pdf), đã tải | Variant N8R8, pin, schematic module, footprint/keepout |
| R07/R09/R10 | Tài liệu online | [Checklist schematic](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html), [I²S standard driver](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html), [Bluetooth](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/bluetooth/index.html) |
| R08 | [AP2112 datasheet](datasheets/AP2112.pdf), đã tải bản Diodes qua SparkFun | Đọc đúng bảng 3.3 V, yêu cầu tụ, dropout và nhiệt. [Hãng](https://www.diodes.com/part/view/AP2112) |
| R11/R12 | [UG-303 Rev.1.0](datasheets/INMP441_UG303_eval.pdf) đã tải; Rev.1.1 ghi INMP441 xem online; UG-362 chưa tải được | Tham chiếu flex I²S, đối chiếu riêng với breakout mua thực tế. [UG-303 Rev.1.1](https://invensense.tdk.com/wp-content/uploads/2015/02/Bottom-Port-I2S-Output-MEMS-Microphone.pdf), [UG-362](https://invensense.tdk.com/wp-content/uploads/2015/02/I2S-Daughter-Board-User-Guide.pdf) |
| R13/R14 | [MAX4465–MAX4469 Rev.1](datasheets/MAX4465-MAX4469.pdf), [MCP6002](datasheets/MCP6002.pdf), đã tải | Gain, nguồn, noise và GBW cho SIM06 nếu mở nhánh dự phòng. [MAX4466 Rev.2 online](https://www.analog.com/en/products/max4466.html) |

## Thư viện theo linh kiện

| Hạng mục | Tình trạng | Cách dùng |
|---|---|---|
| INMP441 digital I²S | Datasheet có sẵn, chưa xác minh được SPICE macro-model hãng | Behavioral model MATLAB/Python, điều khiển qua I²S chuẩn từ ESP-IDF ở phase firmware. Breakout cụ thể cần ảnh/nhãn thực tế. |
| Electret 2 chân | MPN capsule chưa biết | Cần ảnh/model hoặc datasheet capsule mua thực tế để chọn bias và model; mô hình dòng nhỏ và trở kháng nguồn thuộc SIM06. |
| MAX4466 + electret | Datasheet có sẵn, chưa xác minh SPICE model MAX4466 | Module cần kiểm schematic, gain thực tế và ngưỡng clipping. MAX4466 là preamp. |
| MCP6002 | [Macro-model Microchip](vendor_models/MCP6001_MM_E.zip) đã tải và kiểm tra ZIP. Họ MCP6001/2/4, tên subcircuit `MCP6001` cho một op-amp | Đọc pin order bên trong model. Xác minh khả năng dùng trong LTspice nếu mở SIM06. |
| AP2112K-3.3 | Datasheet có sẵn, chưa xác minh model hãng | SIM01 dùng model datasheet có giả định nếu vẫn thiếu macro-model. |
| ICS-43434, MSM261S, piezo | Ứng viên chưa ưu tiên theo §4.1 | Chốt MPN và tài liệu theo task nếu nhánh này được mở. |

## OMES source

Checkout `upstream/omes/`, commit `3818b5be59b533b6e0da007fec261e6146b47676`. README của upstream ghi CC BY-SA 4.0. Ghi attribution, commit và điều khoản áp dụng nếu đưa một phần vào source. [GitLab](https://gitlab.com/etrovub/embedded-systems/publications/omes)

- `Code/Device/Main.c` dùng ESP-IDF standard I²S, hai peripheral, bốn kênh mic ở 48 kHz, kèm đường ADC và truyền Wi-Fi/UDP. Dùng để đối chiếu cấu hình RX và framing.
- `Code/Receiver/Receiver.py` nhận UDP và minh họa tách kênh, WAV và phổ. Baseline dự án là mono 16 kHz, cần kiểm packing khi có bench. Giao thức BLE của dự án theo §9.2 của đề bài.
- `PCBs/` có sơ đồ MEMS, electret, piezo, nguồn và main board. Đối chiếu, ghi khác biệt với V1 một mic. Checkout có các file ví dụ và schematic, chưa có CMakeLists/sdkconfig để chạy nguyên repo bằng ESP-IDF.

## Mẫu replay

- [PhysioNet a0001.wav](samples/physionet_2016/a0001.wav) đã tải, mono 2 kHz, 71.332 mẫu. SHA256 khớp danh mục chính thức. Mẫu dùng cho âm tim/replay, đường gốc giới hạn Nyquist 1 kHz. ODC-By 1.0. [PhysioNet Challenge 2016](https://physionet.org/content/challenge-2016/1.0.0/)
- ICBHI 2017: catalog mô tả bộ âm hô hấp công bố cho nghiên cứu; máy hiện báo lỗi chứng chỉ khi tải từ máy chủ. Khi đến DSP02, nếu tải vẫn lỗi, cần người dùng cung cấp một mẫu WAV hô hấp kèm tên file gốc và thông tin dataset. [ICBHI](https://bhichallenge.med.auth.gr/)
- Có thể bắt đầu DSP01 ngay với datasheet và tone tổng hợp theo đặc tả.

## Thư mục con

| Thư mục | Nội dung |
|---|---|
| `digitized/` | Dữ liệu số hóa từ datasheet (Fig. 5 INMP441, ghi chú bộ lọc số) |
| `notes/` | Ghi chú đọc tài liệu R01–R04 và bộ dữ liệu phổi KAUH v3 |
