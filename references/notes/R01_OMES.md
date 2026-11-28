# R01 · OMES

Schatz, Vande Velde, Segers và da Silva, *Applied Sciences* 15(21), 11569 (2025). Đã đọc bản xuất bản `papers/OMES_2025.pdf` trong repo chính. Số trang theo bản PDF 28 trang. SHA256 `0d2d3f9081563ef058fc9028e66d14869ef6bd0e4faab7984da428423e44de25`. [Bài báo MDPI](https://doi.org/10.3390/app152111569)

Các mục sau là `SOURCE_REPORTED`.

| ID | Giá trị hoặc phương pháp | Vị trí và điều kiện |
|---|---|---|
| R01-SENSOR | Board electret CMA-4544PF-W với AFE, piezo CEB-20D64 và MEMS số DMM-4026-B-I2S-R là ba nhánh tháo đổi trên cùng nền. Bài nêu dải danh định MEMS 20 Hz–20 kHz và SNR 64 dBA tại 1 kHz. | §4.1, tr. 10–13, Figs. 5–10. Dải/SNR danh định của linh kiện trong bài. |
| R01-FS | I²S 48 kHz, nhánh ADC lấy mẫu 16 kHz, ESP32 chuyển buffer UDP. | §4.3, tr. 16 và §5.1.3, tr. 22. |
| R01-MOUNT | Vỏ bắt vít ôm chestpiece thường, mặt cảm biến và màng được bố trí đồng phẳng để dùng đồng thời. | §4.4, tr. 16–17, Figs. 13–14. |
| R01-FIXTURE | Loa và mic cách nhau 30 mm trong hộp tiêu âm cho nền, SNR và đáp tuyến, khoảng 500 mm cho phép thử độ nhạy. Phép thử độ nhạy dùng tone 300 Hz, mỗi mức ghi 30 s. Ca nền ghi 30 s khi loa không phát. | §5.1–5.1.1, tr. 18–19, Fig. 15. Phép thu tim trên người được mô tả riêng trong §5.2. |
| R01-SNR | `SNRmax` electret/piezo/MEMS lần lượt 63.7/110.4/87.0 dB. `SNR_HeartBeat` lần lượt 27.0/36.9/61.4 dB, đối chiếu Littmann CORE 60.3 dB. | §5.1.2, tr. 21–22, Table 6. SNR tối đa dùng RMS lý thuyết và nền đã thu. SNR tim ước lượng qua hồi quy độ nhạy với một mẫu tim ghi bằng thiết bị thương mại. |
| R01-FR | Chirp 2 Hz–20 kHz, 3 ca trung bình theo thời gian, bỏ DC, chuẩn hóa theo đỉnh và làm trơn phổ 32 Hz. Electret có notch 50 Hz và suy hao trên 2 kHz; MEMS có hõm 50 Hz, nguyên nhân là diễn giải của tác giả. | §5.1.3, tr. 22–23, Fig. 17. Đường phổ được chuẩn hóa theo từng ca, trong cấu hình loa–mic qua không khí. |

Cho Phase 1, dùng bố trí nguồn cố định, ca nền và lặp tháo–gắn. T04 cần thêm reference bề mặt phantom, chuẩn hóa về 100 Hz và giữ độ phân giải đủ để thấy 20–60 Hz. T05/T06 dùng SNR ON/OFF trên phantom theo công thức dự án. Tài liệu này dùng bài báo. Upstream theo D13 ở commit `3818b5be59b533b6e0da007fec261e6146b47676`, README khai báo CC BY-SA 4.0. [Kho OMES](https://gitlab.com/etrovub/embedded-systems/publications/omes)
