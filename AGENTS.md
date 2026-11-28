# Quy tắc làm việc cho dự án ống nghe điện tử

- Trả lời bằng tiếng Việt. Mở `STATUS.md`, `SESSION_STATE.md` và `Instruction/Session_Checklist.md` đầu phiên. Đọc đúng mục của `ong_nghe_dien_tu.md` theo task và dùng `decisions/DECISIONS.md` cho các cập nhật đã chốt.
- Phase hiện tại chuẩn bị kiểm tra cảm biến và mô phỏng. Đọc `docs/01_phase1_sensor_simulation.md`, `docs/02_output_contract.md` và `Instruction/Evidence_Integrity.md` trước khi chạy hoặc báo cáo.
- Chỉ đưa vào context tệp cần cho task. Giữ `references/upstream/` như nguồn đối chiếu riêng. Ghi commit, vị trí và điều khoản khi dẫn hoặc tái sử dụng code.
- Phase 1 dùng MATLAB, Python và LTspice. Sau mỗi phiên cập nhật checklist, trạng thái, bằng chứng và bước kế tiếp. Phân biệt dữ liệu công bố, mô hình, phép đo bench và tích hợp BLE.
- Baseline dùng một mic INMP441. Chỉ mở nhánh electret + AFE theo quyết định G2. Giữ WAV/raw, metadata và cấu hình để chạy lại. Thử vật lý ban đầu trên phantom theo mục 1.2 của đề bài.
- Task implementation tiếp theo do người dùng giao.
