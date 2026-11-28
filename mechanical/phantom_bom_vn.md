# Danh sách mua hoặc mượn cho phantom r1

Các liên kết là đầu mối tại Việt Nam. Xác nhận tồn kho và variant trước khi đặt. Ưu tiên dùng đồ lab sẵn có cho nguồn kích, ampli, mic reference và bộ đo rung.

| Ưu tiên | Hạng mục | Số lượng | Quy cách đặt và nguồn |
|---|---|---:|---|
| P0 | ALPK2 FT-801 | 1 | Có chestpiece, màng nguyên bản và ống gốc để đo mối ghép. [Y tế Sơn Hương](https://www.ytesonhuong.com/products/ong-nghe-huyet-ap-alpk2-ft-801) |
| P0 | Breakout INMP441 I²S | 2–3 | Chọn cùng kiểu PCB, xin ảnh hai mặt và xác nhận lỗ xuyên PCB. [Hshop](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) |
| P0 | Thước cặp và chốt đo trơn | 1 bộ | Mượn xưởng. Kiểm zero, lấy ảnh macro có thước chuẩn cho lỗ âm PCB. |
| P0 | PETG và TPU | 1 ít mỗi loại hoặc đặt in | PETG cho thân/kẹp/coupon, TPU cho cặp nút. Xin thông tin vật liệu, hướng in, lưu profile slicer và kiểm thành kín. [Kim Đô PETG](https://kimdo3d.vn/nhua-petg-basic/), [Tony Swift PETG/TPU](https://www.tonyswift3d.com/) |
| P0 | Tấm silicone và ống mềm cùng lô | 1 tấm + ~0,5 m ống | Tấm silicone khoảng 1 mm cho vòng cắt. Chọn ống theo OD barb thật và khả năng uốn. ID 4 mm là giá trị CAD chế thử, đo FT-801 trước khi đặt. Hỏi cửa hàng vật tư gioăng/ống silicone địa phương theo ID × OD. |
| P0 | Silicone mềm đúc khuôn, tấm kích và gá | 1 bộ | Mặt mềm 120 × 120 × 20 mm cần khoảng 0,29 L mỗi miếng, dự trù hai miếng và phần hao. Chọn grade mềm theo trao đổi với nhà cung cấp, ghi độ cứng/loại. Tấm kích cứng, khuôn, đế nặng, chân cao su, ray gá, vít M3 và vòng đệm mua/xin tại xưởng cơ khí. [TKV Silicone làm khuôn](https://siliconelamkhuon.com/) |
| P0 | Cân hoặc load cell | 1 | Mượn cân kiểm lực bằng cấu hình đặt thật hoặc dùng combo load cell 1 kg + HX711 + khung mica. Kiểm hai điểm với quả cân trước khi dùng. Trang Đức Huy trả HTTP 200 ngày 29/11/2026 (ICT) và ghi đủ ba món. Tồn kho và giao hàng ở mức `PENDING_PROCUREMENT`. [Linh Kiện Điện Tử Đức Huy](https://dientuduchuy.com/products/combo-loadcell-1kg-hx711-loadcell-khung-mica) |
| P0 | Nguồn kích và đo chuẩn chính | 1 bộ | Mượn exciter/ampli/interface và accelerometer nhẹ kèm conditioner/DAQ hoặc vibrometer; yêu cầu cho xem dữ liệu/hiệu chỉnh ở 20–2000 Hz và chạy pilot ngay trên tấm. Mượn mic đo 20 Hz có file hiệu chỉnh theo serial để kiểm loa, có thể tra đầu mối nhập khi lab thiếu. [miniDSP UMIK-1](https://www.minidsp.com/products/acoustic-measurement/umik-1?lang=en), [đầu mối nhập tại Việt Nam](https://www.ubuy.vn/vi/product/1VQYCKO-minidsp-umik-1-usb-measurement-calibrated-microphone) |
| P0 nếu thiếu nguồn | Ứng viên exciter/loa | 1 theo pilot | BST-1 được hãng nêu 10–80 Hz, dùng thử vùng thấp; xem 100 Hz là điểm cần xác minh, và chỉ dùng nhóm G2 khi cùng nguồn qua toàn 20–100 Hz. Ứng viên exciter dải trên DAEX32EP-4 cần xác nhận đúng model và đo trên tấm tới 2 kHz. Dùng ampli phù hợp tải, xác minh roll-off của ampli và interface. [Dayton BST-1](https://www.daytonaudio.com/product/1245/bst-1-high-power-pro-tactile-bass-shaker-50-watts), [Auto Car Club BST-1](https://shop.autocarclub.com.vn/san-pham/dayton-audio-tactile-bst-1-bass-shaker-engine-single), [Maybelle DAEX32EP-4](https://maybelle.com.vn/cu-loa-exciter-dayton-audio-daex32ep-4-pd138373.html) |
| Sau pilot | Loa ngoài cho T07 | 1 nếu lab có | Loa chủ động, chân độc lập và gain cố định, thu reference mic tại phantom để định mức. |

Đặt FT-801 và breakout trước để đo mối ghép. Chốt cỡ ống và in coupon theo số đo. Ưu tiên mượn nguồn kích và reference để chạy thẩm định 20–100 Hz trên gá trước khi quyết định mua nguồn riêng.
