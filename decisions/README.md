# Nhật ký quyết định

| Tệp | Cách đọc |
|---|---|
| [Đề bài, mục 13](../ong_nghe_dien_tu.md) | Nguồn của D01–D08 |
| [`DECISIONS.md`](DECISIONS.md) | D09 trở đi, gồm quyết định, nguồn và trạng thái. Tra ID mới nhất cùng chủ đề khi có quyết định thay thế. |
| `STATUS.md` (`STATUS.md`, local) và `SESSION_STATE.md` (`SESSION_STATE.md`, local) | Tiến độ, ca FAIL, các gate và việc bàn giao theo phiên |

Bắt đầu từ ID trong brief hoặc handoff, đọc trạng thái và truy về report/manifest. Đầu vào là đề bài, chỉ đạo và bằng chứng có provenance. Kết quả tra cứu là quyết định đang áp dụng và các điều kiện còn phải xác minh. Thư mục này dùng để tra cứu, không cần công cụ chạy.

D35 thay phương án reset D30 bằng R14 10 kΩ/C6 1 µF trên EN, SW2 RESET và brownout nội ESP32-S3 mức danh định 2,98 V. D31/D32 áp dụng cho ngưỡng pin và cầu chia. D33/D34 áp dụng cho bảo vệ đầu vào và đầu nối. G2 cần T04–T06 trên phantom. [Handoff V1](../hardware/handoff/README.md)
