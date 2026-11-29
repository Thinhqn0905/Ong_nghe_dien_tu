# FT-801 V3 · Chọn top A và manifold B

**M-W1 · PROVISIONAL.** Giữ đầu nghe FT-801, màng và chức năng xoay Bell/Diaphragm. Giữ PVC Y-05 trên shaft, lấy đoạn thẳng trước chỗ chia Y để nối barb. Đỡ adapter và dây trên gá ngoài, giảm tải lên shaft. Đo chiều dài ngập hai đầu trước khi chọn chiều dài cắt. IFU tr. 1 cho ID danh nghĩa 4 mm. Đường kính ngoài, độ ôvan, kích thước shaft và lực cắm/rút chờ G0.

Một đế V3 và mặt ghép bất đối xứng nhận **top A một cổng** hoặc **top B1 hai cổng**. A-D và A-A dùng cùng top A; đổi cặp kẹp, carrier và dây. B dùng chính HS1271V/INMP441 và ICS-40730/carrier đã dùng cho A; mỗi mic có gioăng và cữ nén riêng. A1 MCP6022 + PCM1808 vẫn là một cụm điện analog gần ICS-40730. Bao gá carrier 14 × 16 mm là proxy V2; kích thước A1 **TBD**. Một main PCB revision mới phục vụ cả A-D, A-A và B. Legacy dùng đế và cartridge V2 theo ICD riêng.

![Hình tách chi tiết của đế chung, top A và B1 từ FreeCAD](drawings/modular_preview.png)

| Tiêu chí | B1 · plenum obround hở ở mặt ghép | B2 · phác T hai nhánh tròn |
|---|---|---|
| Hình học phân phối | Rãnh rộng 3,2 × sâu 1,6 mm, tâm port cách nhau 24 mm; mỗi đầu lên bore Ø2,6 mm dài 3,2 mm | Hai nửa ống ngang Ø2,6 × 12 mm, đầu vào giữa và hai lỗ đứng Ø2,6 mm; giữ cao độ port và bao carrier |
| Thể tích danh định | Rãnh 135,748 mm³. Từ mặt ghép đến đáy hai seat 169,727 mm³ | Từ mặt ghép đến cùng đáy seat 158,180 mm³ (trừ phần giao của các lỗ bằng hợp B-rep), giảm 11,547 mm³ |
| Mối kín | 1 PVC/barb, 1 gioăng obround đế/top, 2 vòng kín riêng ở mic | 1 PVC/barb, 1 gioăng đế/top, 2 vòng kín mic nếu in một khối; thêm 1 mối ghép nếu bổ đôi để mở hai nhánh, hoặc 2 mối bịt nếu khoan ngang từ hai đầu |
| L/A nhánh đối xứng, DERIVED | 12/5,12 + 3,2/5,309 ≈ 2,946 mm⁻¹ trước gioăng và carrier. Tiết diện hộp ở giữa, vùng giao và hai đầu bo được giản lược | (12 + 3,2)/5,309 ≈ 2,863 mm⁻¹ trước gioăng và carrier. Vùng giao đầu vào và khuỷu 90° được giản lược |
| In và làm sạch | Thử đặt mặt ghép của top xuống. Mái rãnh bắc ngang 3,2 mm, rãnh mở cho phép soi và gỡ ba via sau in. Dựng barb hướng lên và trục bore thẳng đứng khi in đế | Lỗ ngang kín dài 24 mm có rủi ro sụp nóc, hẹp bore, và khó lấy vật liệu thừa. Đường giọt nước, split in mở hoặc drill-jig đều thay đổi geometry/mối kín, cần một vòng thiết kế và coupon nữa |
| Fit và thay | Tâm port ±12 mm; gá thẳng đứng, hai cặp kẹp nhấc theo +Z, hai tai dây rút ở ±Y. Tháo 3 vít ghép để tiếp cận toàn bộ rãnh | Có thể giữ bao và vị trí port, nhưng split và nắp của B2 đòi kiểm lại fit và thao tác; phần ngang kín khó soi khi lắp |

![Mặt cắt B1 qua hai port và hình miền khí so sánh từ CAD](drawings/plenum_section.png)

**Chọn B1 cho M-W1.** Thể tích tăng 11,55 mm³ so với phác T, đổi lại có thể soi và làm sạch cả hai đường ngay khi nhấc top. Cửa ra A và D đối xứng ở phần nhựa. Với mỗi nhánh B1, phần đứng từ mái plenum đến đáy seat 3,2 mm, gioăng 1,0 mm, lỗ PCB 1,6 mm, và proxy cửa package 0,25 mm. Thể tích lỗ PCB D/A lần lượt 0,804/5,027 mm³, cửa package proxy 0,012/0,442 mm³. Tổng L/A đơn giản từ tim plenum tới hết proxy lần lượt khoảng 11,39 và 3,76 mm⁻¹. Mô hình dùng L/A như chỉ báo quán tính hình học; vùng giao, hiệu chỉnh đầu ống, độ nhớt, tải mic, rò và khoang trong package phụ thuộc M-W2/M-W5–6. Chênh lệch lỗ carrier/package có thể lớn hơn chênh lệch giữa hai concept. Chờ đo trước khi chủ động bù một nhánh.

**Chọn stream hoặc tháo mic.** Trong B, để nguyên hai mic và hai vòng kín khi đổi stream. `blank_insert` vét theo đúng cụm vít/gioăng B và có bề mặt kín tại datum đáy carrier. Sau khi bịt A, phần lỗ đứng Ø2,6 và nòng gioăng giữ khoảng 23,15 mm³ khí phía trên plenum, kể cả khi đầu bịt kín. Trường hợp model bỏ riêng A; có thể dời cùng blank sang vị trí D sau khi M-W2 kiểm. Dùng top một cổng cho A để bỏ cả plenum lẫn nhánh cụt. Khe hở quanh vòng obround và nhám mặt ghép được loại khỏi miền khí lý tưởng; cần thử rò và thể tích hữu hiệu thực.

**Barb.** Giữ biên dạng ngoài V2 (Ø3,85/5/4 mm, côn 4,5 + 2,5 mm). Với bore V2 Ø2,6, thành tip 0,625 mm tương đương 1,49 đường đùn 0,42 mm. V3 thu bore xuống Ø2,05, thành tip 0,900 mm nominal, 0,850 mm khi phối tip min và bore max. Hai đường 0,42 mm cần 0,840 mm. Diện tích inlet giảm từ 5,309 xuống 3,301 mm² (−37,8%); đường âm 11 mm qua barb và đế. So hai coupon, xem đường chạy slicer và đo đường kính lỗ, thành, lực cắm/rút. Nếu bore hẹp làm bất lợi âm học hoặc in lỗ hụt, owner có thể chọn line width nhỏ hơn đã thử hoặc barb dạng insert riêng sau khi G0 xác nhận fit. PETG cho mẫu, PLA có thể dùng coupon sớm. Mặt kín dùng silicone tấm. Giữ mặt ghép và lòng lỗ sạch ba via.

[ICD và hướng lắp](interface_control.md) · [CSV tham số](parameters.csv) · [Audit V2](audit_baseline.md) · [FT-801 IFU, tr. 1](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf)
