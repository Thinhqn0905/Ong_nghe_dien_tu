# FT-801 · Thông số đã đối chiếu

Đối tượng là ống nghe hai mặt ALPK2 Standard No. FT-801 (K2D-0302). Bản hướng dẫn tiếng Nhật số sản phẩm FT-801, ngày 17-05-2008, bản 5, dài một trang. Hình «セット図» là cụm ống nghe, «ヘッド部» là đầu nghe, hình dưới bên phải chỉ cách nối ống. [ALPK2 · mô tả sản phẩm](https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/), [Hướng dẫn do Matsuyoshi lưu](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf)

| ID | Giá trị | Đơn vị | Mức bằng chứng và trạng thái | Vị trí |
|---|---|---|---|---|
| FT801-01 | Chestpiece No.801C, nhôm, loại hai mặt | — | SOURCE_REPORTED · VERIFIED | ALPK2, Description, mục Chestpiece. PDF tr. 1, mục «形状・構造等», đầu nghe ghi nhôm. |
| FT801-02 | Bell Ø30 | mm | SOURCE_REPORTED · VERIFIED | PDF tr. 1, mục «形状・構造等», dòng «ベル型». |
| FT801-03 | Mặt diaphragm Ø47 | mm | SOURCE_REPORTED · VERIFIED | PDF tr. 1, mục «形状・構造等», dòng «ダイアフラム型». |
| FT801-04 | Màng nhựa Ø44, giữ bằng vành | mm | SOURCE_REPORTED · VERIFIED | PDF tr. 1, chú thích «振動板» cạnh hình «ヘッド部». |
| FT801-05 | Xoay shaft để chọn bell hoặc diaphragm | — | SOURCE_REPORTED · VERIFIED | PDF tr. 1, «使用方法» bước 3, và nhãn «切り替えシャフト» ở hình «ヘッド部». |
| FT801-06 | Y-tube PVC No.Y-05, ID Ø4, chiều dài 600 (60 cm) | mm | SOURCE_REPORTED · VERIFIED | Mã No.Y-05 và vật liệu PVC theo mục Description → Y-Tube của [ALPK2](https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/). ID 4 mm và chiều dài 60 cm theo dòng «Yチューブ», mục «形状・構造等» trên [PDF hướng dẫn, tr. 1](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf#page=1). |
| FT801-07 | OD ống PVC, độ ôvan, độ dày thành, dung sai ID | mm | UNVERIFIED · PROVISIONAL | Đo mẫu. Con số Ø5 mm trên PDF nằm ở mục ống kim loại của gọng tai. |
| FT801-08 | OD đỉnh/chân gờ shaft, ID lỗ âm, độ dài hữu dụng, độ ngập tới vai, hình học và góc đầu ra | mm, ° | UNVERIFIED · PROVISIONAL | PDF tr. 1 có ảnh và sơ đồ lắp, thiếu kích thước giao diện. Đo trực tiếp ở đầu tháo ống và ghi mặt đang mở. |
| FT801-09 | Bề dày màng, dung tích đầu nghe, biên dung sai cơ khí | mm, mm³ | UNVERIFIED · PROVISIONAL | Chưa có số công bố trong hai nguồn đã đọc. Đo khi thiết kế cần các giá trị này. |

Chiều dài 600 mm mô tả ống Y theo bộ FT-801. Khi dùng đoạn ống âm ngắn cho adapter, ghi riêng chiều dài tự do, chiều dài cắt và độ ngập mỗi đầu. Đo ID bằng chốt trơn và OD bằng thước cặp lực nhẹ trên mẫu rời. Với shaft, đo hai phương, ghi đỉnh gờ, chân gờ và vai. Đối chiếu quy trình đo và thử ba chiều dài trong [hồ sơ adapter](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.md).

Tệp `references/datasheets/FT-801_Matsuyoshi_att_00115788.pdf` ở repo chính. Bản tải trực tiếp bắt đầu bằng `%PDF` và có SHA256 `eda449ac27c9562fb37bcb915497241fe5795bc273d8201bfefc9d687dc3f194`, trùng bản đã lưu. PNG tr. 1 đã đọc nằm ở `runs/20261128T160043Z_CAD_REUSE_sources/FT801-1.png`.
