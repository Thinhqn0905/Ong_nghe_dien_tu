# R02 · Ống nghe không dây INMP441

Torre-Cruz và cộng sự, *Computers and Electrical Engineering* 129(A), 110810, số tháng 01/2026, trực tuyến năm 2025. Đọc §2.1, §2.2.1, §2.5, Fig. 3 và Table 1 từ bản HTML/chỉ mục toàn văn của nhà xuất bản. PDF cục bộ `BLOCKED`. RUJA hết thời gian kết nối, các endpoint Elsevier thử từ máy trả 403/406. Tham chiếu định danh và lần tải ở [nhật ký](../papers_download_log.json). [Bài báo Elsevier](https://www.sciencedirect.com/science/article/pii/S0045790625007530), [hồ sơ accepted manuscript RUJA](https://hdl.handle.net/10953/7966)

| ID | SOURCE_REPORTED | Vị trí và điều kiện |
|---|---|---|
| R02-MOUNT | INMP441 đa hướng, I²S 24 bit, vào M5Stack Core 2 (ESP32). Adapter in 3D ghép mic với chuông Littmann Classic III. M5Stack phát UDP multicast qua Wi‑Fi để Raspberry Pi 4 ghi và chuyển sang Bluetooth. | §2.1, Fig. 3 và Table 1. |
| R02-FS | 4.5 kHz là Fs bài mô tả cho tín hiệu và xử lý. Bài dùng mốc tập trung năng lượng hô hấp tới 1.6 kHz để giải thích lựa chọn. | §2.1 và §2.5. BCLK/WS và đường lấy mẫu nội bộ của INMP441 chưa xác minh được từ phần đọc. |
| R02-MIC | Đáp tuyến danh định 60–15 000 Hz, SNR 61 dBA, sensitivity −26 dBFS. | Table 1, thông số linh kiện được trích trong bài. |
| R02-COMP | So ban đầu trên người bằng năm đoạn hô hấp 20–32 s với Thinklabs ONE và các cấu hình đầu nghe/mic. | §2.2.1. Chưa xác minh được sweep phantom hoặc SNR dB của cụm lắp trong phần đọc. |

Cho Phase 1, dùng Fig. 3 để tham khảo cách cố định mic bằng chi tiết in 3D. Kích thước adapter phải lấy từ FT-801 và breakout đã đo. Giữ 16 kHz theo cấu hình dự án; chọn 2 kHz làm mốc trên của T06 theo đặc tả.
