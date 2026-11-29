# Interface cơ khí V3 · FT-801 A/B

**M-W1 · PROVISIONAL.** Đơn vị mm. `parameters.csv` là nguồn kích thước của builder, Spreadsheet trong FCStd lưu snapshot của run. Các biên PROVISIONAL là cửa sổ khảo sát từng biến và cần thỏa guard theo tổ hợp. G0 chưa có cột MEASURED; dung sai chế tạo và giới hạn chấp nhận thực chờ G0/coupon.

## Datums và fit

- Datum Z=0 là mặt kín trên đế gặp mặt dưới top. Gốc X=Y=0 tại tâm bore inlet. +Z từ barb về phía PCB. Nhìn từ +Z, +X đi từ D (trái) tới A (phải), +Y theo tai dây digital. Analog đi về −Y. Trên top A hai hướng dây dùng luân phiên.
- Mặt PCB quay bottom-port về −Z. Tâm gasket/seat/port thiết kế A-D và A-A là (0, 0), B-D là (−12, 0), B-A là (+12, 0). Đo datum từ lỗ mỗi PCB. Cao độ đáy seat bằng `TopT - SeatDepth`, mặt dưới carrier bằng `TopT + BoardGap`.
- Thân ghép B1 và A dùng pattern 3 lỗ M3, nominal (−21, −10,75), (+21, −10,75), (−21, +10,75). Góc (+X,+Y) trống làm khóa hướng; khuyến nghị đánh dấu trên đế và top. Cặp lỗ cùng vị trí cạnh −X làm mốc khi đặt chi tiết. Độ hở danh nghĩa vít Ø3/lỗ Ø3,3 là 0,15 mm mỗi bán kính, chưa xác nhận tổng sai lệch giữa hai bản in. Không dùng lực vít để ép chi tiết lệch tâm vào nhau.
- Gá kẹp có hai tai ép cứng rời, đặt vào hai vít pilot chéo tại (−9,5, −4,75) và (+9,5, +4,75) so với tâm port. Đặt PCB theo dấu D/A và hướng dây. Kẹp dựa cữ đối diện theo từng mép PCB. G0 xác nhận hướng carrier thực và thêm chốt định hướng PCB nếu hình tròn/độ lệch tâm cần, cũng như vùng trống hai mặt PCB. Lỗ pilot bắt vít tạo ren M2.5 chỉ là ứng viên. Dài vít, độ ăn ren, mô-men và số vòng tháo lắp chờ coupon.

| Interface | Nominal | Biên khảo sát, bằng chứng |
|---|---|---|
| PVC Y-05 | ID 4 | DATASHEET IFU tr.1. Đo ID/OD, độ ôvan, chiều sâu cắm và bán kính uốn. Giữ đầu ống nguyên bản trên shaft. |
| Barb/đế | Ø tip/peak/root 3,85/5/4; bore Ø2,05; đế dày 4 | PROVISIONAL tip 3,80–3,90; peak 4,80–5,10; root 3,90–4,10; bore 1,95–2,10; đế 3,8–4,2. Thành nominal 0,90, biên mỏng 0,85 DERIVED. |
| Đế/top | Rộng × dài 50 × 29; top dày 5; lỗ ghép Ø3,3 | PROVISIONAL 49–52 × 28,5–30; top 4,9–5,2; lỗ Ø3,2–3,4. Ba vít M3 có đệm OD 7 và ê-cu dưới đế; kiểm vùng chìa giữ ê-cu và đường tháo. |
| Gioăng ghép | Obround với đoạn thẳng bằng PortSpacing, bề rộng trong/ngoài 4/6,6; dày tự do 1,25; rãnh sâu 1 | PROVISIONAL ID 3,9–4,1, OD 6,5–6,7; rãnh 0,95–1,05, khe lắp quanh mép 0,08–0,15. Hai mặt cứng chạm nhau khi nén nominal 20%. |
| Vị trí, đường âm | Khoảng D–A 24; lỗ đứng B/A Ø2,6; căn tâm mỗi interface 0,15 bán kính | PROVISIONAL spacing 23,5–25; bore 2,50–2,65; ngân sách 0,10–0,20. Sweep gá và sai số thật ở M-W2/G0. |
| Gioăng mic, mỗi port | Silicone ID/OD dự kiến sau nén 2,8/5,4; hốc Ø5,6 sâu 0,2; cữ cao 0,8; dày tự do 1,25; ép còn 1,0 / 20% | PROVISIONAL ID 2,7–2,9, OD 5,3–5,5, hốc Ø5,55–5,75, sâu 0,15–0,25, cữ 0,75–0,85, gioăng tự do 1,20–1,30. Cửa sổ coupon 15–25% DESIGN_ASSUMPTION, cần chọn bộ kích thước theo stack. Kiểm vòng tỳ phẳng 360° sau ép. |
| Digital | HS1271V proxy Ø14 × 1,6; lỗ PCB Ø0,8 | PROVISIONAL Ø13,9–14,2, dày 1,55–1,65, lỗ 0,7–0,9. INMP441 package port Ø0,225–0,275 DATASHEET, khuyến nghị PCB Ø0,5–1,0 (tr.17). |
| Analog | Carrier proxy 14 × 16 × 1,6; lỗ Ø2,0; A1 TBD | PROVISIONAL carrier 13,9–14,2 × 15,9–16,2 × 1,55–1,65, lỗ 1,9–2,1. ICS-40730 port Ø1,5 nominal và general tolerance ±0,05 (tr.13), lỗ PCB Ø2 được khuyến nghị (tr.11). |
| Chỗ đặt A1 | Khối tham chiếu 28 × 32 × 10 phía −Y, ngoài tai dây | PROVISIONAL, vùng minh họa cần xin outline A1 thật, chiều cao, điểm gá và bố trí connector. Đưa A1 gần ICS-40730; chiều dài analog tối đa do kỹ sư chốt. |

Material concept là PETG, gioăng silicone tấm, ốc kim loại rời. Giữ lỗ mic và các lớp lỗ đồng trục. Vùng ép silicone cần sạch thiếc, lỗ via, pad và linh kiện. Hai gờ cữ đối diện chặn PCB ở ngoài vùng ép gioăng để tránh uốn PCB; kiểm đồng phẳng và bề mặt ép ở G0. Chỉ dùng blank cùng vòng kín của port thay mic.

## Dây và keep-out

- Dùng hai tai rút trên top với lỗ Ø3,0, D đi +Y và A đi −Y. Nominal tham khảo bó D 4,5 × 3,0, bó A 6,0 × 3,0. Sau tai cần khoảng uốn với bán kính danh nghĩa 10 mm (khảo sát 10–15 mm); đo dây, cos và lớp bọc để xác nhận. Bó phải nằm trong vùng trống giữa hai lỗ rút và đi bên ngoài gioăng. Tải kéo dừng ở tai; chừa độ chùng giữa tai và PCB. Dùng gá riêng cho thân, dây tránh shaft xoay.
- XH 2,50 mm DATASHEET. Ứng viên dành chỗ D 6P B6B-XH-A/XHP-6, A 8P B8B-XH-A/XHP-8, chờ dual ICD chốt. Bề rộng header D/A 17,4/22,4, sâu 5,75, thân cao 7,0. Housing D/A rộng 17,3/22,3, sâu 5,7, cao 7,5 cộng phần nhô 0,25. Bao ghép cao 9,8 tính từ mặt PCB main. Datasheet eXH tr.1, 4 (Housing) và 5 (Header top entry). Các bao là nominal; xác nhận mã, dung sai, dây được hỗ trợ và vùng thao tác trước freeze.
- Dự trù keep-out trên mặt PCB bằng bao header, mở rộng theo vỏ housing/dây và ngón tay/đồ gá cầm. Theo pháp tuyến trên main dành tối thiểu bao ghép 9,8 + hành trình thử rút 8 (PROVISIONAL, biên 8–12); chừa vùng riêng cho uốn cong dây theo hướng thực. Nếu vòng uốn kế tiếp hành trình rút, cộng không gian uốn tương ứng. Chừa khoảng tới nắp, vít/kẹp, giá đỡ, từng dây và thân A1. Tọa độ/vùng PCB định lượng cuối **BLOCKED** vì thiếu outline main, J_DIG/J_ANA và A1. Đầu cắm nằm ngoài buồng âm và ngoài tai rút.
- Tắt nguồn và chờ xả trước khi rút. Nới dây rút, giữ trực tiếp housing khi rút, tháo kẹp hai phía rồi nhấc carrier theo +Z. Nếu đổi top, tháo 3 vít ghép, giữ gioăng sạch, soi rãnh, đặt top theo góc lỗ thiếu, siết đều 3 điểm. Gắn kẹp đến cữ, kiểm không cong PCB, lực dây và shaft xoay được. Lắp trên main theo pinout được duyệt.

## Tương thích

| Cấu hình | Cơ khí | Main/capture |
|---|---|---|
| A-D | Đế V3 + top một cổng + một gá HS1271V tại X=0 | Main revision chung, cổng digital, DIGITAL_ONLY |
| A-A | Đế V3 + cùng top + một gá ICS-40730 tại X=0; giữ A1 | Cùng main, cổng analog, ANALOG_ONLY, PENDING_HARDWARE |
| B | Đế V3 + B1, 2 gá và 2 bó riêng; 01 INMP441 + 01 ICS-40730, 1 A1 | Cùng main revision; hai DIN riêng, DIGITAL_ONLY / ANALOG_ONLY / DUAL_CAPTURE, CONDITIONAL_ELECTRICAL |
| Legacy V2 | Đế V2 + một mount V2. Barb V3 kế thừa profile PVC; pattern face-seal và gá V3 là giao diện mới, không hoán đổi trực tiếp top/mount giữa revision | Main V2 J_CART, tắt nguồn khi đổi cartridge; cấm gắn đồng thời J2/J7 |

A-D, A-A và B dùng chung chính hai mic của thiết bị. Giữ D-V3M-01, D-V2-02/14/15/25 và 26 theo phạm vi revision. Gói này xuất cơ khí; pinout, nguồn, outline và 3 assembly hoàn chỉnh chờ các gói tương ứng.

[Tham số và guard](parameters.csv) · [Decisions V3](design_decisions.md) · [ICD V2/11](../../hardware/handoff/11_connector_mechanical.md)

[Nguồn FT-801 tr.1](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf) · [INMP441 tr.17, 19](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730 tr.11, 13](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) · [JST eXH tr.1, 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)
