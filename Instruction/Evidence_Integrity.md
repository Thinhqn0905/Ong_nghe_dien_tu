# Bằng chứng và giới hạn kết luận

Quy tắc chuyển thể từ `Instruction/Evidence_Integrity.md` của repo mẫu.

| Mức | Dùng cho |
|---|---|
| SOURCE_REPORTED | Giá trị datasheet/paper kèm bản tài liệu, trang/hình và điều kiện |
| DERIVED | Tính toán có công thức, đầu vào và đơn vị |
| TOOL_CHECK | Kiểm tra định dạng, môi trường hoặc smoke test của công cụ |
| MODEL_SIM | Python/MATLAB với giả định model, file nguồn và đầu vào ghi rõ |
| CIRCUIT_SIM | LTspice với netlist, model và giới hạn đã khai báo |
| BENCH_MEASURED | Logic analyzer, scope, WAV/raw phantom và metadata của mẫu thật |
| SYSTEM_DEMO | Pipeline PCB, I²S, DSP, BLE/app cùng điều kiện demo và log |
| NOT_RUN / BLOCKED | Chưa thực thi hoặc đang thiếu đầu vào cụ thể |

Mỗi claim cần ID, giá trị, đơn vị, mức bằng chứng, nguồn, điều kiện, đường dẫn và hash của raw hoặc tài liệu, cách tính và giới hạn. Dùng `PASS` khi có actual, expected độc lập và tiêu chí định trước. Thiếu file, hàm đo lỗi hoặc kết quả mâu thuẫn thì ghi BLOCKED/FAIL theo nguyên nhân. Giữ dữ liệu gốc bất biến và tạo thư mục mới mỗi lần chạy. Smoke test RC chỉ kiểm tra công cụ.
