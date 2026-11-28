# R02 · Ống nghe không dây INMP441

Torre-Cruz và cộng sự, *Computers and Electrical Engineering* 129(A), 110810, số tháng 01/2026, trực tuyến năm 2025. Wave 3 đã đối chiếu PDF người dùng cung cấp `references/papers/R02.pdf` trong repo chính, SHA256 `6225cbacd5d6efe702db5dca4397f05a78221300800359dcbd1c2f9837559248`. Trang dưới đây theo PDF. [Bài báo và DOI](https://doi.org/10.1016/j.compeleceng.2025.110810)

| ID | SOURCE_REPORTED | Vị trí và điều kiện |
|---|---|---|
| R02-MOUNT | INMP441 đa hướng, I²S 24 bit, vào M5Stack Core 2 (ESP32). Adapter in 3D ghép mic với chuông Littmann Classic III. M5Stack phát UDP multicast qua Wi‑Fi để Raspberry Pi 4 ghi và chuyển sang Bluetooth. | Tr. 4, §2.1, Fig. 3 và Table 1. Dùng cho tham khảo bố trí, chưa có kích thước hay độ kín của mối ghép. |
| R02-FS | 4.5 kHz là Fs bài mô tả cho tín hiệu và xử lý. Bài dùng mốc tập trung năng lượng hô hấp tới 1.6 kHz để giải thích lựa chọn. | §2.1 và §2.5. BCLK/WS và đường lấy mẫu nội bộ của INMP441 chưa xác minh được từ phần đọc. |
| R02-MIC | Đáp tuyến danh định 60–15 000 Hz, SNR 61 dBA, sensitivity −26 dBFS. | Table 1, thông số linh kiện được trích trong bài. |
| R02-COMP | So ban đầu trên người bằng năm đoạn hô hấp 20–32 s với Thinklabs ONE và các cấu hình đầu nghe/mic. Trong đánh giá nghe mù với năm chuyên gia, điểm trung bình chất lượng âm mục tiêu là 1,8 (mẫu đề xuất) và 3,4 (Thinklabs ONE), điểm nhiễu là 2,2 và 3,6 tương ứng, thang 1–5 với 1 tốt nhất. | Tr. 4–5, §2.2.1 và Table 2. Tham khảo cách đánh giá âm mục tiêu và nhiễu khi ghi nhận T06. |

Cho Phase 1, dùng Fig. 3 để tham khảo cách cố định mic bằng chi tiết in 3D. Kích thước adapter phải lấy từ FT-801 và breakout đã đo. Giữ 16 kHz theo cấu hình dự án; chọn 2 kHz làm mốc trên của T06 theo đặc tả.
