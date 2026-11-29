# Interface cơ khí V3 · FT-801 A/B

**M-W2 · PROVISIONAL.** Đơn vị mm. `parameters.csv` là nguồn kích thước của builder, Spreadsheet trong FCStd lưu snapshot của run. Các biên PROVISIONAL là cửa sổ khảo sát và cần thỏa guard theo tổ hợp. Dung sai chế tạo và giới hạn chấp nhận thực chờ G0/coupon.

## Datums và fit

- Datum Z=0 là mặt kín trên đế gặp mặt dưới top. Gốc X=Y=0 tại tâm bore inlet. +Z từ barb về phía PCB. Nhìn từ +Z, +X đi từ D (trái) tới A (phải), +Y theo tai dây digital. Analog đi về −Y. Trên top A hai hướng dây dùng luân phiên.
- Mặt PCB quay bottom-port về −Z. Tâm gasket/seat/port thiết kế A-D và A-A là (0, 0), B-D là (−12,25, 0), B-A là (+12,25, 0). Đo datum từ lỗ mỗi PCB. Đáy seat tại `TopT - SeatDepth`, mặt dưới carrier tại `TopT + BoardGap`.
- A, B1 và B2 dùng ba lỗ M3, nominal (−21, −11,15), (+21, −11,15), (−21, +11,15). Góc (+X,+Y) trống làm khóa hướng. Vít Ø3/lỗ Ø3,3 có hở 0,15 mỗi bán kính. Sweep phân bố độ dịch đế/top về hai phía trục vít. Lắp thử phải xác nhận vị trí trục, góc và hở giữa bản in. Dùng dấu căn hoặc jig để kiểm dịch tâm.
- Mỗi gá có hai tai ép rời, dùng hai vít pilot chéo tại (−9,7, −4,75) và (+9,7, +4,75) tương đối tâm port. Đặt PCB theo dấu D/A và hướng dây. Kẹp dựa cữ đối diện theo mép PCB. Xác nhận hướng carrier thật, căn tâm và vùng trống hai mặt tại G0. Pilot bắt vít tạo ren M2.5 là ứng viên. Dài vít, độ ăn ren, mô-men và số chu kỳ chờ coupon.

| Interface | Nominal | Biên khảo sát, bằng chứng |
|---|---|---|
| PVC Y-05 | ID 4 | DATASHEET IFU tr.1. Đo ID/OD, độ ôvan, chiều sâu cắm và bán kính uốn. Giữ đầu ống nguyên bản trên shaft. |
| Barb/đế | Ø tip/peak/root 3,85/5/4; bore Ø2,05; đế dày 4 | PROVISIONAL tip 3,80–3,90; peak 4,80–5,10; root 3,90–4,10; bore 1,95–2,10; đế 3,8–4,2. Thành nominal 0,90, biên mỏng 0,85 DERIVED. |
| Đế/top | Rộng × dài 50 × 31; top dày 5; lỗ ghép Ø3,3 | PROVISIONAL 50–52 × 30,9–31,5; top 4,9–5,2; lỗ Ø3,2–3,4. Ba vít M3, đệm OD 7 và ê-cu dưới đế. |
| Gioăng ghép | Tròn cho A, obround đoạn thẳng bằng PortSpacing cho B. Trong/ngoài 4,9/7,5, tự do 1,25, rãnh sâu 1 | PROVISIONAL rãnh 0,96–1,04, khe lắp mỗi mép 0,08–0,15. Hai mặt cứng chạm nhau khi nén nominal 20%. |
| Vị trí, đường âm | Khoảng D–A 24,5; lỗ đứng B/A Ø2,6; rãnh B2 mỗi bên 2,15 × 1,45 | PROVISIONAL spacing 24,4–25; bore 2,50–2,65; dịch tâm mỗi mối 0,10–0,20. |
| Gioăng mic, mỗi port | Silicone ID/OD mục tiêu sau nén 2,8/5,4; hốc Ø5,6 sâu 0,2; cữ 0,8; tự do 1,25; ép còn 1,0 / 20% | PROVISIONAL hốc Ø5,55–5,60, sâu 0,18–0,22, cữ 0,79–0,81, gioăng tự do 1,23–1,27. Cửa sổ nén 15–25% DESIGN_ASSUMPTION. Kiểm vòng tỳ phẳng 360° và khẩu độ khi ép thực. |
| Digital | HS1271V proxy Ø14 × 1,6; lỗ PCB Ø0,8 | PROVISIONAL Ø13,9–14,2, dày 1,55–1,65, lỗ 0,7–0,9. INMP441 package port Ø0,225–0,275 DATASHEET, khuyến nghị PCB Ø0,5–1,0 (tr.17). |
| Analog | Carrier proxy 14 × 16 × 1,6; lỗ Ø2,05; A1 TBD | PROVISIONAL carrier 13,9–14,2 × 15,9–16,2 × 1,55–1,65, lỗ Ø2,04–2,10. ICS-40730 port Ø1,5, dung sai chung ±0,10 (tr.13); lỗ PCB Ø2 được khuyến nghị (tr.11). |
| Chỗ đặt A1 | Khối tham chiếu 28 × 32 × 10 phía −Y, ngoài tai dây | PROVISIONAL, vùng minh họa cần xin outline A1 thật, chiều cao, điểm gá và bố trí connector. Đưa A1 gần ICS-40730; chiều dài analog tối đa do kỹ sư chốt. |

Material concept là PETG, gioăng silicone tấm, ốc kim loại rời. Giữ lỗ mic và các lớp lỗ đồng trục. Vùng ép silicone cần sạch thiếc, lỗ via, pad và linh kiện. Hai gờ cữ đối diện chặn PCB ở ngoài vùng ép gioăng để tránh uốn PCB; kiểm đồng phẳng và bề mặt ép ở G0. Chỉ dùng blank cùng vòng kín của port thay mic.

## Dây và keep-out

- Dùng hai tai rút trên top với lỗ Ø3,0, D đi +Y và A đi −Y. Nominal tham khảo bó D 4,5 × 3,0, bó A 6,0 × 3,0. Sau tai cần khoảng uốn với bán kính danh nghĩa 10 mm (khảo sát 10–15 mm); đo dây, cos và lớp bọc để xác nhận. Bó phải nằm trong vùng trống giữa hai lỗ rút và đi bên ngoài gioăng. Tải kéo dừng ở tai; chừa độ chùng giữa tai và PCB. Dùng gá riêng cho thân, dây tránh shaft xoay.
- XH 2,50 mm DATASHEET, theo [dual ICD](../../docs/design/electrical/dual_icd.md). D dùng 6P B6B-XH-A/XHP-6, A dùng 8P B8B-XH-A/XHP-8. Bề rộng header D/A 17,4/22,4, sâu 5,75, thân cao 7,0. Housing D/A rộng 17,3/22,3, sâu 5,7, cao 7,5 cộng phần nhô 0,25. Bao ghép cao 9,8 tính từ mặt PCB main. Datasheet eXH tr.1, 4 (Housing) và 5 (Header top entry).
- Dự trù keep-out trên mặt PCB bằng bao header, mở rộng theo vỏ housing/dây và ngón tay/đồ gá cầm. Theo pháp tuyến trên main dành tối thiểu bao ghép 9,8 + hành trình thử rút 8 (PROVISIONAL, biên 8–12); chừa vùng riêng cho uốn cong dây theo hướng thực. Nếu vòng uốn kế tiếp hành trình rút, cộng không gian uốn tương ứng. Chừa khoảng tới nắp, vít/kẹp, giá đỡ, từng dây và thân A1. Tọa độ/vùng PCB định lượng cuối **BLOCKED** vì thiếu outline main, J_DIG/J_ANA và A1. Đầu cắm nằm ngoài buồng âm và ngoài tai rút.
- Tắt nguồn và chờ xả trước khi rút. Nới dây rút, giữ trực tiếp housing khi rút, tháo kẹp hai phía rồi nhấc carrier theo +Z. Nếu đổi top, tháo 3 vít ghép, giữ gioăng sạch, soi rãnh, đặt top theo góc lỗ thiếu, siết đều 3 điểm. Gắn kẹp đến cữ, kiểm không cong PCB, lực dây và shaft xoay được. Lắp trên main theo pinout được duyệt.

## Tương thích

| Cấu hình | Cơ khí | Main/capture |
|---|---|---|
| A-D | Đế V3 + top một cổng + một gá HS1271V tại X=0 | Main revision chung, cổng digital, DIGITAL_ONLY |
| A-A | Đế V3 + cùng top + một gá ICS-40730 tại X=0; giữ A1 | Cùng main, cổng analog, ANALOG_ONLY, PENDING_HARDWARE |
| B | Đế V3 + B2, 2 gá và 2 bó riêng; 01 INMP441 + 01 ICS-40730, 1 A1. B1 dùng đối chứng | Cùng main revision; hai DIN riêng, DIGITAL_ONLY / ANALOG_ONLY / DUAL_CAPTURE, CONDITIONAL_ELECTRICAL |
| Legacy V2 | Đế V2 + một mount V2. Barb V3 kế thừa profile PVC; pattern face-seal và gá V3 là giao diện mới, không hoán đổi trực tiếp top/mount giữa revision | Main V2 J_CART, tắt nguồn khi đổi cartridge; cấm gắn đồng thời J2/J7 |

A-D, A-A và B dùng chung chính hai mic của thiết bị. Giữ D-V3M-01, D-V2-02/14/15/25 và 26 theo phạm vi revision. Xem [hướng dẫn lắp](assembly_guide.md) và [sweep CAD](verification_matrix.csv). Outline main, A1 và gá thật đang chờ.

[Tham số và guard](parameters.csv) · [Decisions V3](design_decisions.md) · [ICD V2/11](../../hardware/handoff/11_connector_mechanical.md)

[Nguồn FT-801 tr.1](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf) · [INMP441 tr.17, 19](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730 tr.11, 13](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) · [JST eXH tr.1, 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)
