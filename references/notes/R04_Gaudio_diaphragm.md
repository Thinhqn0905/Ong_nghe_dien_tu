# R04 · Màng nghe electret và phantom âm học

Gaudio, Hahn, West và Elhilali, *IEEE Sensors Journal* 25(14), 26711–26722 (2025). Đã đọc accepted manuscript `papers/R04_diaphragm_design.pdf` trong repo chính, PMCID PMC12363398, NIHMS2097777, CC BY 4.0. Trang bên dưới theo PDF manuscript. SHA256 `9e71a0c038496f5c5d6ad0b88979966be58a87f4a90df41938a8056a15f505a8`. [Bài trên PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12363398/), [PDF từ kho PMC Open Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC12363398.1/PMC12363398.1.pdf), [bản IEEE trên trang nhóm tác giả](https://engineering.jhu.edu/lcap/data/uploads/pdfs/ieeesensors2025_gaudio.pdf)

| ID | SOURCE_REPORTED | Vị trí và điều kiện |
|---|---|---|
| R04-FIXTURE | Gelatin Humimic Gelatin 2 mới, dày 110 mm, đặt trong buồng cách âm. Nguồn phantom và loa nhiễu riêng, khoảng cách loa nhiễu đến phantom khoảng 650 mm. Replay và thu đồng bộ ở 44.1 kHz, gồm sáu đoạn âm phổi 5 s từ ICBHI/PERCH. Mức ồn trung bình dự kiến 57/68/79 dBA, SD 10 dBA mỗi mức. | §III-A, tr. 7–8, Fig. 3. Mức nhiễu được ghi tại vị trí đặt cảm biến. |
| R04-MOUNT | Electret Soberton EM6027 ép lắp trong vỏ TPU, cột khí khoảng 2.5 mm, đường kính màng 28 mm. Màng TPU/PLA/Elastic50A/PDMS, lỗ tâm 2 mm hoặc màng đặc. Lớp keo dày 0.4 mm, tải bổ sung 50 g giữ kín trên gelatin. | §III-B, tr. 8–9, Figs. 1–2. Ma trận 32 biến thể ở Eq. (2) có bốn độ dày 0.5/1.0/1.5/2.0 mm. Phần mở đầu nêu sáu độ dày; ghi chú này dùng ma trận đã mô tả ở Methods. |
| R04-QUALITY | TPU có lỗ 2 mm đạt fidelity 0.83 ± 0.13, leakage 0.33 ± 0.26 và `Q_freq = 0.56`. TPU đặc lần lượt 0.44 ± 0.29, 0.79 ± 0.21 và 0.09. | Table I, tr. 26, §IV tr. 14. Trung bình ± SD gộp qua mức ồn/độ dày. Fidelity và leakage là distance correlation miền tần số, đại lượng không thứ nguyên. |
| R04-SNR | Fig. 5b so phân bố SNR giữa màng có lỗ và màng đặc ở nhiều mức nhiễu, trên miền phân tích tới 4 kHz. Eq. (5) dùng công suất phổ tín hiệu mic thu và công suất phổ của nhiễu phát. | §III-C, tr. 12 và Fig. 5, tr. 24. Đồ thị tổng hợp, không số hóa giá trị dB ở đây. |
| R04-FR | Ở khoảng 68 dBA, vùng thấp giảm fidelity và tăng leakage so với khoảng 57 dBA. | §IV, tr. 14 và Fig. 6, tr. 25. Đường theo băng Bark dưới 4 kHz, trục tung là distance correlation. |

Cho Phase 1, lấy bố trí hai nguồn và phép giữ kín có kiểm soát. Lỗ tâm trong bài kéo dài cột khí tới phantom, khác về đường truyền so với rò từ môi trường qua adapter. Giữ màng FT-801 nguyên bản và kiểm độ kín tại mối nối trong T07. Kích thước gá, lực ép và kết quả với INMP441 còn cần đo.
