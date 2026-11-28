# Nguồn dữ liệu âm phổi KAUH v3

Mohammad Fraiwan, Luay Fraiwan, Basheer Khassawneh và Ali Ibnian (2021), *A dataset of lung sounds recorded from the chest wall using an electronic stethoscope*, Mendeley Data, v3, công bố ngày 28/01/2021, DOI 10.17632/jwyy9np4gv.3. Bộ dữ liệu theo giấy phép CC BY 4.0. [Trang Mendeley Data](https://data.mendeley.com/datasets/jwyy9np4gv/3), [DOI](https://doi.org/10.17632/jwyy9np4gv.3), [giấy phép](https://creativecommons.org/licenses/by/4.0/).

Âm phổi được thu ở thành ngực tại King Abdullah University Hospital, Jordan, bằng ống nghe điện tử 3M Littmann 3200. Nhóm tác giả mô tả ba chế độ xuất WAV Bell, Diaphragm và Extended. Mỗi đối tượng có một bản thu với ba bản xuất. Wave 3 dùng chế độ Diaphragm (tiền tố `DP`), được nguồn mô tả ở dải 20–2.000 Hz và nhấn 100–500 Hz. [Bài mô tả dữ liệu, mục 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7937981/).

| Tệp nguồn dưới `references/samples/kauh_lung_v3/` của repo chính | SHA256 |
|---|---|
| `jwyy9np4gv-3.zip` | `346e852fc3c3ba14e1083d150866f82ec1c0023fe26202b4b6df5951fb9613cb` |
| `Data annotation.xlsx` | `a54f46a5fb6b2cf290ad7edc6c97ad1524be109dfe71054922c5693b918bf4cf` |

Wave 3 sao nguyên byte các WAV đã chọn vào thư mục run và đọc nhãn từ `Sheet1`, cột A–E. Các WAV replay là bản dẫn xuất đã đổi thang, tăng mẫu 4→16 kHz và áp mô hình HPF. Danh sách file, SHA256, điều kiện chọn và kết quả nằm trong [handoff DSP02/03](../../reports/handoff/wave3_lung-replay.md).
