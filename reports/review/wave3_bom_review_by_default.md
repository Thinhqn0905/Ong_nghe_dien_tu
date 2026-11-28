# HISTORY — Review BOM, schematic và bàn giao phần cứng V1 trước D35

Review dưới đây giữ nguyên kết quả của revision đã kiểm. BOM đặt hàng và tình trạng từng finding ở [handoff D35](../handoff/wave3_bom-fix.md).

**Kết luận:** schematic tham chiếu áp dụng D30–D32. BOM đặt hàng còn **PROVISIONAL**. Thiếu footprint, mã mua và xác nhận giá cho một số vị trí. Hai bảng nguồn hiện hành thiếu các dòng của supervisor rời và còn một ghi chú sai về R12. Các kiểm tra bên dưới ở mức TOOL_CHECK, SOURCE_REPORTED hoặc DERIVED. Nghiệm thu phần cứng chờ T01.

Đối chiếu tại commit nền **fbedf0c** của `wave3/bom-review` ngày 28/11/2026. KiCad 10.0.8 xuất 59 dòng, tất cả có số lượng 1 theo designator. Netlist có 61 designator, gồm 12 điểm đo và hai vị trí C6/R13 có cả cờ DNP lẫn exclude-from-BOM. Các trường Reference, Value, MPN, Datasheet, Footprint, Quantity và DNP có trong export. Năm vị trí có đủ MPN, PDF hãng và footprint là U1–U4, D1. J2/J3 có trường Datasheet nhưng chứa trang sản phẩm. C6/R13 được phục hồi từ netlist với số lượng lắp và mua bằng 0. [Schematic PDF 8 trang](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf) · [BOM tổng và truy vết từng designator](../../hardware/handoff/bom_v1_summary.csv)

## Finding và đề xuất

| ID | Mức | Phát hiện và bằng chứng | Đề xuất |
|---|---|---|---|
| BOM-01 | Cao | 54/59 dòng xuất thiếu MPN và footprint. Mọi R/C, J1–J5, SW1–SW3, RV1 và TP1–TP12 còn thiếu footprint CAD. J2 có giá trị HS1271V và trường MPN trống. J3 có trang GCT USB4105 nhưng MPN trống, BOM ứng viên ghi USB4105-GF-A. `bom_raw.csv` dòng 2–60, PDF tr.2–8, `bom_candidates.csv` dòng 3, 16–17. | Chốt MPN, loại tiếp điểm và land pattern sau khi có mẫu đầu pin, mic, USB-C, công tắc và trimmer. Tách trường URL nhà bán khỏi datasheet hãng. |
| BOM-02 | Cao | U3 TL431ACDR, U4 LM393DR và D1 BAT54S-7-F có trong BOM ứng viên và tài liệu reset, thiếu dòng riêng trong `bom_sourcing_vn.csv`. D1 tại IC Đây Rồi là BAT54S chung. U3 tiêu đề đúng mã, mô tả liệt kê thêm TL431ACDT. U4 link đúng tiêu đề. Hãng, grade và lô giao cần xác nhận. `bom_candidates.csv` dòng 5–7, `reset_alt_selection.md` dòng 37–42, HTTP #4–6, #61. | Bổ sung dòng theo designator và MPN dứt khoát. Đối chiếu SOIC D TI, diode Diodes và nhãn bao bì trước khi áp kết quả model cho mẫu. |
| BOM-03 | Cao | R14–R24, RV1 và C12 có trong schematic, chưa có dòng riêng trong BOM ứng viên và CSV nguồn mua. C5 chỉ được phủ gián tiếp qua nhóm 100 nF. R19 yêu cầu 7,5 kΩ ±1%, nguồn VN đang dẫn ±5%. R14 10 kΩ ±1% có listing 1206. R16–R18 (1 kΩ) và R24 (1,2 kΩ) có listing 0603 ±1%. R15/R20/R21/R22/R23 có listing ±1% dạng axial 1/4 W, chưa khóa package CAD. RV1 có 3266W-502 5 kΩ, chưa khóa hãng/kích thước/pin. C12 có ứng viên 105J 1 µF để thử. `reset_alt_selection.md` dòng 43–46, PDF tr.3, HTTP #46–57, #62. | Đưa revision supervisor vào hai CSV. Dùng mã thử đúng dung sai R19, đo mẫu và chốt package cho các R axial, C12 và RV1 trước khi dùng giá cho BOM PCB. |
| BOM-04 | Cao | R11 = 160 kΩ ±1% và R12 = 51 kΩ ±1% đúng D32 trên CAD, có dòng ứng viên trống MPN/nguồn, chưa có dòng riêng trong sourcing. `bom_sourcing_vn.csv` dòng 69 vẫn ghi R12 0,1% cạnh listing 10 kΩ. Giá trị 36/10 kΩ dòng 71–74 có ghi lịch sử. PDF tr.7, `VBAT.pins`, `VBAT_ADC.pins`, HTTP #58–59. | Sửa ghi chú R12 khi cập nhật sourcing. Hai mã UNI-ROYAL 0603 dưới đây là ứng viên. Xác nhận dạng lắp, khả năng giao và MOQ 100 cái/mã. |
| BOM-05 | Trung bình | MAX809T, TLV803, MAX803, MCP130 và R1 8,2 kΩ còn ở mục lịch sử. `R_BOARD` dòng 69 là một trường còn sót như nêu BOM-04. 120/47 kΩ xuất hiện trong D23 và các snapshot cũ ngoài gói, đã thay bằng D32. R23 47 kΩ đang lắp thuộc timer GOOD–TD của D30. `max809t_model_params.md` dòng 24 mô tả sơ đồ trước D30 bằng tên sheet hiện hành, dù tài liệu có banner lịch sử. | Ghim tài liệu MAX809T vào commit lịch sử và ghi nhãn U_RST/ALT/R1/R_ADC trên bản mua. Giữ R23 trong bảng lắp. |
| BOM-06 | Trung bình | C6/R13 có cờ DNP và exclude-from-BOM. CSV KiCad mặc định bỏ cả hai. R4 100 kΩ tại SD vẫn lắp dự kiến, nguồn combo chưa xác nhận đúng biến thể. `cad_instances.csv`, PDF tr.3/5, `bom_sourcing_vn.csv` dòng 62–66, 79–83. | Giữ hai dòng DNP số lượng 0. Xác nhận trở kéo SD có sẵn trên breakout trước khi chốt R4. |
| BOM-07 | Cao | `U_ESD` là TPD2EUSB30DRTR trong BOM ứng viên, yêu cầu USB-02 nêu ESD sát cổng. PDF tr.6 nêu USBLC6-2SC6 trong ghi chú, chưa lắp symbol ESD hoặc tụ shunt. SHIELD vẫn NC. Hai biến thể TVS ở nguồn mua có package khác TPD2EUSB30DRTR. `reference_circuits.md` dòng 84, HTTP #10, #22–23. | Kỹ sư chốt ESD/SHIELD/CC/VBUS và các footprint dự phòng theo D29 và review USB. Dự toán baseline hiện có số lượng ESD bằng 0. |
| BOM-08 | Trung bình | SW1 là AA–OFF–USB, BOM ứng viên ghi MN13SS1W01. Listing DigiKey nêu đúng mã trong chỉ mục nhưng GET 403. Chưa xác nhận break-before-make trên mẫu. J1 là đầu nối 2P, nguồn Hshop cáp 3P là sai đối tượng. J2 là breakout 6 chân, J4/J5 là header riêng. `bom_sourcing_vn.csv` dòng 50–58, 93–97, PDF tr.2/4/5, HTTP #26, #39–42. | Chốt selector DC, cơ khí, mating, cực tính và giá khay 3×AA. Kiểm đầu nối breakout và dây riêng. |
| BOM-09 | Trung bình | 12 TP hiện diện, handoff thêm yêu cầu tiếp cận đầu pack, 3V3_MIC, VBUS và VSENSE. Các node bổ sung chưa có TP riêng trong schematic. `test_points_bringup.md` dòng 7–16, PDF tr.3/8. | Chốt đường tiếp cận với kỹ sư layout. Dự toán giả định TP1–TP12 là pad PCB. Terminal vật lý có thể cần báo giá bổ sung. |
| BOM-10 | Trung bình | `README.md`, `requirements.md`, `reference_circuits.md` và `open_questions.md` còn ghi chờ SIM05 Rev.B hoặc dẫn kết quả Rev.B như mốc mới nhất. Handoff power-reset đã có số **117/7/168** case PASS/FAIL/OUT của SIM05 Rev.B và cảnh báo bảy FAIL nhiệt. AP2112 vẫn CONDITIONAL theo D25. [Handoff power-reset](../handoff/wave3_power-reset.md) · [Handoff power-budget](../handoff/wave3_power-budget.md) | Dẫn đúng revision và case nhiệt. Chốt tải liên tục theo VIN/nhiệt độ đo được, kiểm quá độ và ổn định vòng trên T01. |
| BOM-11 | Trung bình | Một số URL shop trả HTTP 200 kèm trang chặn, trang khung hoặc sai biến thể. Hai lần GET thu 57 mã 200 và 7 mã 403 trên 64 URL, 0 mã 404/410. Một số mức giá và quy cách gói khác dữ liệu trong bảng gốc. FT-801 đang hiện 235.000 đ chưa VAT, giá 120.000 đ trong đề bài là giá cũ. `http_status.csv`, HTML #1, #11–15, #20–21, #64. | Xác nhận nội dung sản phẩm, giá, giao hàng và MOQ bằng nguồn đúng mã. |

## Đối chiếu từng dòng

`bom_v1_summary.csv` chứa toàn bộ 61 designator đúng một lần ở cột `reference`. Các vị trí cùng quy cách được gộp để tính gói mua, ví dụ R16/R17/R18 có 3 chiếc/bộ. Tệp `source_crosswalk.csv` trong hai run lần lượt truy vết đủ 17 dòng ứng viên và 96 dòng tra nguồn về designator hoặc trạng thái lịch sử/ứng viên ngoài CAD. Mười một dòng ứng viên ánh xạ trực tiếp đến CAD. Các mục ngược gồm bốn supervisor lịch sử, U_ESD chưa hiện thực và pin E91 là vật tư ngoài CAD đi cùng J1. BOM tổng gắn dữ liệu theo nhóm dưới đây. [CSV ứng viên](../../hardware/handoff/bom_candidates.csv) · [CSV nguồn mua](../../hardware/handoff/bom_sourcing_vn.csv) · [Chọn supervisor](../../hardware/handoff/reset_alt_selection.md)

| Vị trí CAD | Đối chiếu tới BOM/nguồn cũ | Kết quả |
|---|---|---|
| U1, U2 | U_MCU, U_LDO | MPN CAD khớp. N8R8 dạng module, AP2112K 3,3 V SOT-25. |
| J2, J3, SW1 | J_MIC, J_USB, SW_PWR | CAD cho chức năng/giá trị, MPN và package chưa khóa. J2 là HS1271V, INMP441 trong ứng viên là tên die. USB4105-GF-A và MN13SS1W01 là mã ứng viên. |
| J1, J4, J5, SW2, SW3 | J_HEADER, SW_BUTTON | Có nhóm tra nguồn. Đầu cáp Hshop 3P sai J1 2P. SL ngoài CAD gồm khay kèm dây, 3 viên AA và cụm nối mic. |
| C1, C4, C7, C11 | C_BULK | Giá trị 10/22/4,7 µF khớp phạm vi nhóm. C7 chưa có giá biến thể xác định. |
| C2, C3, C5, C8, C9, C10 | C_100N và C10 riêng trong candidates | 100 nF mỗi vị trí. C5 bypass và C10 lọc ADC có yêu cầu bố trí riêng. C6 là C_EN, DNP. |
| U3, U4, D1, RV1, C12 và R14–R24 | Mạch D30; `reset_alt_selection.md` dòng 37–46 | Xác minh hết giá trị từ PDF tr.3/netlist. Thiếu nguồn theo BOM-02/03. R23 47 kΩ timer. |
| R2, R3, R5, R8, R9, R6, R7, R10 | R_BOARD | Năm link 0 Ω, hai Rd 5,1 kΩ và R10 10 kΩ. Thiếu nguồn rõ SKU 0 Ω và 5,1 kΩ. |
| R4, R13 | R4_R13 | Cùng 100 kΩ, khác trạng thái lắp. |
| R11, R12 | R11/R12 trong candidates, thiếu trong sourcing | D32 160/51 kΩ ±1%. R_ADC 36/10 kΩ là lịch sử. |
| TP1–TP12 | Bring-up, không có dòng mua | 12 vị trí pad dự kiến. |

## Link mua chính

HTTP dưới đây là GET theo redirect từ worktree. Bản trang do công cụ tra web trả về được dùng khi GET trực tiếp bị chặn. `http_status.csv` giữ mã, URL cuối, tiêu đề và đường dẫn HTML cho cả hai lần chạy. HTTP 200 của Shopee #14, #18–20, #25, #28, #31, #33–34, #37–38 là HTML khung, chưa xác minh giá/biến thể. Các mã 403 và Access Denied cần kiểm bằng phiên truy cập hợp lệ hoặc hỏi nhà bán.

| Mã | HTTP trực tiếp | Nội dung đã xác minh |
|---|---|---|
| INMP441 HS1271V | #2 200 | Hshop đúng breakout mã HS1271V, 45.000 đ/cái, hiển thị còn hàng. Hãng/lô die và pinout cần đọc mẫu. [Hshop](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) |
| ESP32-S3-WROOM-1-N8R8 | #1 200 Access Denied, #15 403 | Bản web JLC có đúng suffix, 260.400 đ/cái bậc 1–9. Các link #12 và #13 lần lượt là họ WROOM-1 và DevKit N16R8. Shopee #14 thiếu nội dung còn Hshop #12 hết hàng theo bảng nguồn gốc. [JLC](https://jlc.com.vn/linh-kien/wifi-modules/esp32-s3-wroom-1-n8r8-espressif-systems/) |
| AP2112K-3.3TRG1 | #3 TME 403, #20 Shopee 200 khung, #60 DigiKey 403 | Chỉ mục DigiKey đúng Diodes 3,3 V SOT-25 và 0,28 USD/cái (cut tape 1+). FUVITECH #21 nêu AP2112K 3.3, thiếu hãng và suffix. Datasheet AP2112 tr.12 xác nhận G3P. [DigiKey](https://www.digikey.com/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4470746?s=N4IgTCBcDaIIYAcwEZlgNYFoDMA6bIAugL5A) · [FUVITECH](https://fuvitech.vn/shop/ic-ap2112k-3-3-sot23-5/) |
| TL431ACDR | #4 200 | Tiêu đề đúng, SOIC-8, 3.000 đ/cái. Thân trang có thêm TL431ACDT nên cần xác nhận TI và suffix giao. [IC Đây Rồi](https://icdayroi.com/tl431acdr) |
| LM393DR | #5 200 | Tiêu đề đúng LM393DR open-collector 8-SOIC. Giá 5.130 đ/cái và hãng TI lấy từ lần tra trong handoff reset. Lần này chỉ đọc được tiêu đề của trang. Nguồn #43 giá cũ 2.000 đ có cùng tên nhưng hãng chưa xác nhận. [Thế Giới IC](https://www.thegioiic.com/lm393dr-ic-dual-comparator-open-collector-8-soic) · [IC Đây Rồi](https://icdayroi.com/lm393dr) |
| BAT54S-7-F | #6 và #61 200 | Shop VN BAT54S SOT-23 chung, 4.000 đ/gói 5. Dự toán lấy đúng mã Diodes BAT54S-7-F LCSC C83574, bậc 5 chiếc giá 0,73 USD theo dữ liệu giá trong HTML #61. [IC Đây Rồi](https://icdayroi.com/bat54s) · [LCSC](https://www.lcsc.com/product-detail/C83574.html) |
| USB-C USB4105-GF-A | #11 200 Access Denied | Bản web Mouser đúng GCT USB4105-GF-A, 0,80 USD cut tape bậc 1+. #24 là trang danh mục cổng USB. Mẫu 16P generic có thể lệch land pattern. [Mouser](https://www.mouser.vn/en/ProductDetail/GCT/USB4105-GF-A?qs=KUoIvG%2F9IlY%2FMLlBMpStpA%3D%3D) |
| 160 kΩ ±1% / 51 kΩ ±1% | #58 và #59 200 | LCSC C22813/C23196, UNI-ROYAL 0603, 100 mW. Bậc 100 chiếc có giá đọc được lần lượt 0,22 USD và 0,16 USD cho 100 chiếc. Nguồn có đúng trị số, chờ xác nhận giao Việt Nam và chốt footprint. [160 kΩ](https://www.lcsc.com/product-detail/C22813.html?is_substitute=1&original_product_code=C137793&original_unit_price=0.0022) · [51 kΩ](https://www.lcsc.com/product-detail/C23196.html?is_substitute=1&original_product_code=C107231&original_unit_price=0.0034) |
| Trimmer 5 kΩ và R19 7,5 kΩ ±1% | #46, #47, #62 200 | 3266W-502 5 kΩ 4.000 đ/cái. Listing cùng shop R19 là 7,5 kΩ ±5%, sai dung sai. LCSC C23234 có đúng ±1% 0603, bậc 100 chiếc giá 0,18 USD theo dữ liệu giá trong HTML #62. [Trimmer](https://icdayroi.com/bien-tro-3266w-502-5k) · [R19 sai dung sai](https://icdayroi.com/dien-tro-7-5k-1-2w-5-goi-10-con) · [R19 đúng dung sai](https://www.lcsc.com/product-detail/C23234.html) |

## D15–D32 và liên kết tương đối

Đã rà 10 Markdown trong `hardware/handoff/`. Có 51 link tương đối, cả 51 đích tồn tại, 5/5 anchor Markdown khớp tiêu đề bằng kiểm tra slug. Xem `relative_links.csv` theo tệp và dòng. Các mục superseded vẫn truy vết được trong [DECISIONS](../../decisions/DECISIONS.md#L18).

| Quyết định | Đối chiếu hiện hành |
|---|---|
| D15 | README dòng 21, PDF tr.1/4/5, MIC-03 giữ INMP441, ESP32-S3-WROOM-1-N8R8, Fs 16 kHz và FT-801. BLE/APP ở phase sau. |
| D16 | Supervisor nguyên khối nằm trong lịch sử Rev.B. D30 là phương án hiện hành ở RST-01. |
| D17 | PWR-01 và PDF tr.2 giữ 3×AA alkaline, AP2112, VIN có tải ≥3,8 V sơ bộ. D31 quy định riêng mốc vận hành thu. |
| D18 | README dòng 24 giữ G2 sau phantom, electret dự phòng. |
| D19 | README dòng 25 ghi default bàn giao. |
| D20 | README dòng 27 đánh dấu R03 ngoài phạm vi tải, R02/R04 do người dùng cấp. |
| D21 | README dòng 25 giao schematic/layout/hồ sơ chế tạo cho kỹ sư. Bản KiCad ghi PROVISIONAL. |
| D22 | MAX809T là lịch sử. AP2112 và tra shop Việt Nam vẫn được giữ ở sourcing. |
| D23 | Cầu chia 120/47 kΩ bị D32 thay, ADC1, atten 6 dB, hiệu chuẩn và 20 ms vẫn là mốc thử ở PDF tr.7. |
| D24 | ADC-02 và PDF tr.7 dùng D31 thay ngưỡng cũ. |
| D25 | PDF tr.2 ghi AP2112 CONDITIONAL, chỉ BLE. PWR-05 nêu θJA 184 °C/W và đo nhiệt. Dẫn Rev.B/nhiệt cần làm mới theo BOM-10. |
| D26 | ADC-02 và bring-up yêu cầu giữ dừng qua hồi áp. Handoff firmware đã test giữ STOP trong phiên, đánh giá lại khi reboot. Việc kiểm re-arm và ngắt nguồn trên mẫu vẫn mở. |
| D27 | PDF tr.5 và Hshop #2 ghi HS1271V, pinout breakout còn PROVISIONAL. |
| D28 | Pinmap và PDF tr.4/5 khớp GPIO4/5/6, GPIO1, USB19/20, UART0 43/44, UART1 TX17 và BOOT0. Ghi chú chân strap và PSRAM vẫn đúng. |
| D29 | Tài liệu reset nêu kênh VN và giữ ứng viên. Xác nhận mã/suffix giao, quy cách R và ESD còn mở. |
| D30 | TL431ACDR + LM393DR, D1, R14/R21 pull-up, C5 bypass, C12 timer, RV1, DNP được xác minh theo trang 3 và netlist. Giá trị reset PROVISIONAL, T01 NOT_RUN. |
| D31 | PDF tr.7, ADC-02 và Kconfig dòng 61/66 khớp dừng <4,0 V, cảnh báo 4,0–4,1 V, bình thường >4,1 V ở mốc khởi động. Firmware thu có hồi WARN→NORMAL 4,15 V. Behavioral AP2112 áp dụng DC/dropout/nhiệt theo quyết định, đáp ứng quá độ/loop chờ T01. [Handoff ngưỡng](../handoff/wave3_fw-thresh.md) |
| D32 | PDF tr.7, Kconfig dòng 31/36 và `VBAT_ADC.pins` khớp 160/51 kΩ ±1% + C10 100 nF. Tính biên tĩnh 1,34965 V tại VIN 5,5 V với tải/rò ADC bằng 0. Ghi chú sourcing 0,1% là finding BOM-04. C07 cần cập nhật sai số và xác nhận cửa sổ 5 ms trên mẫu. |

## Dự toán V1

| Chỉ tính 26 nhóm đã có giá | 1 bộ | 3 bộ |
|---|---:|---:|
| Giá linh kiện phân bổ theo số dùng | 607.460 VND + 1,2316 USD | 1.822.380 VND + 3,6948 USD |
| Chi mua theo số gói nguyên / MOQ | 661.030 VND + 2,37 USD | 1.871.090 VND + 4,53 USD |

Chi theo gói = `ceil(số cần / số chiếc mỗi gói) × giá gói`. Ví dụ 6 tụ 100 nF/bộ, dùng gói 10 nên mua 1 gói cho một bộ và 2 gói cho ba bộ. Hai header UART/bộ dùng 6 chân, ba bộ dùng 18 chân, dự trù một thanh 40 chân. Pin E91 tính 3/9 viên, giá HACOM 49.000 đ/vỉ 3, đọc từ trang web trong khi GET trực tiếp trả 403. Hai đồng tiền giữ nguyên, chưa cộng phí giao, VAT ngoài giá niêm yết và công lắp. Giá gói và số lượng có thể đổi tại checkout. [BOM tổng](../../hardware/handoff/bom_v1_summary.csv) · [Pin Energizer](https://hacom.vn/pin-energizer-max-aa-e91-bp21-e303247400-pina0126) · [Ống nghe FT-801](https://www.ytesonhuong.com/products/ong-nghe-huyet-ap-alpk2-ft-801)

12 nhóm chưa có giá dùng được trong dự toán gồm J1, SW1, SW2/SW3, C7, jumper 0 Ω, R4, R6/R7, khay pin, cụm nối mic, PCB, adapter/gioăng và vỏ/bộ lắp. Dự toán vẫn phụ thuộc mẫu trimmer, tụ và R axial phù hợp với footprint, cùng việc xác nhận lô TL431ACDR, LM393DR và BAT54S-7-F. Các phần tử DNP, pad PCB và ứng viên ESD hoặc TP bổ sung có số lượng mua 0 trong kịch bản này.
