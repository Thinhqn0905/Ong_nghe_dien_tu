# Nhật ký quyết định

| Tệp | Cách đọc |
|---|---|
| [Đề bài, mục 13](../ong_nghe_dien_tu.md) | Nguồn của D01–D08 |
| [`DECISIONS.md`](DECISIONS.md) | D09 trở đi, gồm quyết định, nguồn và trạng thái. Tra ID mới nhất cùng chủ đề khi có quyết định thay thế. |
| `STATUS.md` (`STATUS.md`, local) và `SESSION_STATE.md` (`SESSION_STATE.md`, local) | Tiến độ, ca FAIL, các gate và việc bàn giao theo phiên |

Bắt đầu từ ID trong brief hoặc handoff, đọc trạng thái và truy về report/manifest. Đầu vào là đề bài, chỉ đạo và bằng chứng có provenance. Kết quả tra cứu là quyết định đang áp dụng và các điều kiện còn phải xác minh. Thư mục này dùng để tra cứu, không cần công cụ chạy.

Ví dụ D30 chọn TL431 + LM393 để tiếp tục kiểm reset và D31 thay ngưỡng D24. Bằng chứng mô phỏng, build và bench vẫn đi theo từng run. G2 cần T04–T06 và việc đồng bộ phần cứng/firmware theo các quyết định mới xem ở [handoff](../reports/README.md).
