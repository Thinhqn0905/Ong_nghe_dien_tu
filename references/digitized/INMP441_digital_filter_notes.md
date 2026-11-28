# Bộ lọc số nội bộ của INMP441

Nguồn là InvenSense **DS-INMP441-00 Rev.1.1**, bản R05 ở `references/datasheets/INMP441.pdf`, SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`. Ảnh nguồn và giá trị đối chiếu nằm trong run `20261128T121758Z_DSP01_fig5digitize`. [Hồ sơ số hóa](datasheet_fig5_metadata.json) · [PDF R05](https://atta.szlcsc.com/upload/public/pdf/source/20260302/0362EE0C534AF925A98E012804182F4D.pdf)

Bảng 1 ở trang 4 nêu điều kiện chung Tₐ từ −40 đến 85 °C, VDD từ 1,8 đến 3,3 V, CLK 2,4 MHz, tải 30 pF, trừ khi có điều kiện riêng. Bảng ghi rõ Fs cho hai giá trị trễ. Trang 13 nêu các tần số đặc trưng của bộ lọc số tỷ lệ với Fs.

| Đặc tính | Fs = 48 kHz | Fs = 16 kHz | Bằng chứng |
|---|---:|---:|---|
| Mép passband LPF, 0,423 × Fs | 20,3 kHz | 6,768 kHz | Bảng 1, tr. 4 và tr. 13 công bố 20,3 kHz (`SOURCE_REPORTED`). Giá trị 16 kHz suy ra theo công thức (`DERIVED`). |
| Điểm −6 dB của LPF, 0,5 × Fs | 24 kHz | 8 kHz | Tr. 13 và Fig. 12, tr. 14. Giá trị 48 kHz là `SOURCE_REPORTED`, giá trị 16 kHz là `DERIVED`. |
| Gợn passband LPF, tối đa | ±0,04 dB | ±0,04 dB | `SOURCE_REPORTED`, Bảng 1, tr. 4. |
| Suy hao stopband LPF, tối thiểu | 60 dB | 60 dB | `SOURCE_REPORTED`, Bảng 1, tr. 4. Tr. 13 mô tả suy hao lớn hơn 60 dB. Fig. 12 thể hiện vùng chuyển tiếp theo Fs. |
| Group delay của bộ lọc số, tối đa, dạng 17,2/Fs giây | 359 µs | 1078 µs | `SOURCE_REPORTED`, các giá trị ghi trực tiếp ở Bảng 1, tr. 4. |
| HPF số tại −3 dB | 3,7 Hz | ≈1,2333 Hz | Bảng 7, tr. 13 công bố ở 48 kHz. Cột 16 kHz là `DERIVED`, nhân 16/48. |
| HPF số tại −0,5 dB | 10,4 Hz | ≈3,4667 Hz | Bảng 7, tr. 13, cùng quy đổi. |
| HPF số tại −0,1 dB | 21,6 Hz | 7,2 Hz | Bảng 7, tr. 13, cùng quy đổi. |

Trang 13 mô tả HPF số khử DC và thành phần rất thấp. Phần tử âm học MEMS có roll-off tự nhiên với điểm −3 dB tại 60 Hz. Có thể ghép HPF số một lần nếu mô hình fc = 60 Hz chỉ đại diện cho phần tử MEMS và đã có đáp tuyến số phù hợp với Fs. Ba điểm ở Bảng 7 chỉ ràng buộc độ lớn tại các tần số đã nêu. Hệ số, bậc lọc và pha cần thêm dữ liệu.

Fig. 4 là mặt nạ đáp tuyến. Fig. 5 là đáp tuyến typical đo của mic hoàn chỉnh, trên cùng trang 9. Cộng thêm HPF 60 Hz vào đường Fig. 5 sẽ áp roll-off MEMS lần thứ hai. Gắn thêm HPF số vào Fig. 5 cũng có nguy cơ lặp phần lọc số đã nằm trong phép đo. Với DSP01, vẽ hai đường để đối chiếu và trừ giá trị tại 100 Hz của từng đường nếu dùng cùng mốc. Phần Fig. 5 trên 8 kHz nằm ngoài Nyquist của baseline 16 kHz. Trang 9 để ngỏ Fs của phép đo, nên việc dùng đường hãng ở baseline 16 kHz cần ghi rõ giới hạn này.
