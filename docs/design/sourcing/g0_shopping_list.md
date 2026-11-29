# Danh sách mua G0 — nhánh digital

**29/11/2026 · CONDITIONAL.** Giỏ dưới đây phục vụ một setup bench. Kiểm tồn, quy cách, VAT và giao hàng trước khi owner đặt. Bằng chứng trang sản phẩm và hai lần kiểm nằm trong [handoff](../../../reports/handoff/v2_w3-shopping.md). [CSV danh sách mua](g0_shopping_list.csv) ghi từng dòng với URL, số cần lắp, số đơn vị mua và giá theo đơn vị bán. Nguồn giỏ linh kiện là [BOM sourcing V1](../../../hardware/handoff/bom_sourcing_vn.csv) và [sourcing V2](sourcing_v2.csv). Cỡ và mã linh kiện theo [BOM V1](../../../hardware/handoff/bom_candidates.csv).

## Mua theo thứ tự chạy bench

| Ưu tiên | Gom hàng và kiểm trước | Bài mở được |
|---|---|---|
| 1 · Thu I²S | Hshop HS1271V, **3 cái** (1 hoạt động, 2 dự phòng), 45.000 đ/cái. Chuẩn bị 1 thanh header đực 1×40 2,54 mm, 1 bộ dây ngắn, 1 host N8R8 theo mục dưới và nguồn phát tone 1 kHz. Dùng C 100 nF X7R sát VDD và R 100 kΩ SD→GND nếu breakout thiếu. Mua 1 gói mỗi loại. Chuẩn bị 160 kΩ, 51 kΩ ±1% và 100 nF nếu dùng capture có VBAT. [HS1271V Hshop](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) | **D-B01** thu WAV 1 kHz. **D-B02** cửa sổ 30 s với 480.000 mẫu mono PCM16 sau chuẩn hóa, log drop và peak theo FFT bin. |
| 2 · Làm song song với ưu tiên 1 | Một AP2112K-3.3TRG1 của Diodes, carrier SOT-25, cặp 1 µF X7R/X5R đủ C hiệu dụng cho bài datasheet và tải điện tử hoặc tải đã đo có rating. Giỏ P-B02 có thêm tụ 10 µF vào/ra, 22 µF bulk, 4,7 µF rail mic, 100 nF bypass, jumper 0 Ω, bộ EN/BOOT 10 kΩ, 1 µF và hai nút theo CSV. | **P-B01** đo riêng VOUT/nhiệt theo VIN với 10/33/100/150 mA. Sau đó **P-B02** dùng WROOM hoặc điểm cấp/đo cô lập đã xác minh trên host, scope VIN/3V3/EN và log reset fast/slow ramp, dips, power cycle, recovery. |
| 3 · Hoàn tất nguồn V1 và đo G0 cơ khí | 1 AO3401A, 1 MTS-103, 1 JST-XH 2P, cáp mating, khay 3×AA và 1 vỉ E91 cho bài chọn AA/OFF/USB. Nếu ráp đường USB V1 thì thêm USB4105-GF-A, USBLC6-2SC6 và 2×5,1 kΩ. FT-801 mua 1 bộ nếu thiếu, dùng ống Y-05 dự phòng cho 3 chiều dài tự do 15/30/60 mm và 1 bộ gioăng silicone mẫu. [FT-801 Y Tế Sơn Hương](https://www.ytesonhuong.com/products/ong-nghe-huyet-ap-alpk2-ft-801) | **P-B02** hoàn tất cấu hình chọn nguồn/recovery với pin thật. Đo G0 cơ khí và chuẩn bị G1/phantom. FT-801, gioăng và ống có thể chuẩn bị sau khi đã bắt đầu bài tone. |

- Thiết lập nhánh số ở 3,3 V, SCK/WS/SD tại GPIO4/5/6, L/R nối GND theo nhãn mẫu. Kiểm BCLK 1,024 MHz, WS 16 kHz và 64 BCLK/frame. Dùng rail trước LDO đã xác minh cho mạch sense firmware có VBAT. D32 dùng 160 kΩ/51 kΩ + 100 nF, D36 chờ 30 ms, D31 dừng dưới 4,0 V. Chuẩn bị rail sense ổn định trên 4,1 V cho bài tone. D35 áp dụng RC EN 10 kΩ/1 µF và BOR nội 2,98 V. [Đấu dây bench](../../../hardware/breadboard/wiring.md) · [Quyết định D28, D31–D36](../../../decisions/DECISIONS.md)
- Kiểm EN của ESP32 tách với EN AP2112. Khi mô phỏng ramp/dip bằng nguồn lab, cô lập USB và pin ở điểm cấp. Board lab phải đưa được EN và rail MCU ra điểm đo để đánh giá P-B02. Kiểm phục hồi pin thật khi đã có khay, switch, giắc đã rà cực và pin. [Phiếu đo bench](../../../hardware/breadboard/phieu_do.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Các mục chưa có listing trong hai CSV gồm dây jumper, carrier hàn, vật liệu ống và gioăng. Owner kiểm vật tư có thể mượn hoặc lấy báo giá sau khi xác nhận quy cách. Giữ ống FT-801 nguyên bản để đo. [Phiếu kiểm hàng](incoming_inspection.md) · [Checklist đo cơ khí](../../../mechanical/measurement_checklist.md)

## Host lab N8R8

**PENDING_INSTRUCTOR_CONFIRMATION.** Nếu được dùng DevKit trong lab, cần 1 board với ESP32-S3-WROOM-1-N8R8, anten PCB, 8 MB Quad flash và 8 MB Octal PSRAM. Kiểm ảnh tem module và khả năng nạp ở đúng biến thể N8R8, tránh nhầm N8, N8R2 hoặc 1U. Khi lab có board đúng mã và được phép dùng, chi phí mua host bằng 0. [Espressif, bảng ordering code](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html#ordering-information)

Ba kênh dưới đây là khảo sát DevKit theo yêu cầu, nằm ngoài hai CSV nguồn. Giỏ chính dùng nguồn đã có trong hai CSV. Các kênh này chờ xác nhận của giảng viên và giá giao thực tế.

| Kênh | Mã và đơn giá cho 1 board | Quan sát |
|---|---|---|
| ProE | Waveshare ESP32-S3-DEV-KIT-N8R8-M, **400.000 đ** | Board tương thích pinout DevKitC-1, đúng module WROOM-1-N8R8 được ghi trên trang. Xác nhận sơ đồ/ảnh board và biến thể chân cắm trước khi dùng. [Listing ProE](https://www.proe.vn/esp32-s3-wroom-1-n8r8) |
| SOS electronic | Espressif ESP32-S3-DEVKITC-1-N8R8, **16,29 EUR** trước VAT | Hiển thị 39 chiếc và MOQ 1 ở trang theo vùng VN. Xác nhận điều kiện bán, cước và thời gian giao. [Listing SOS](https://www.soselectronic.com/en-vn/products/espressif/esp32-s3-devkitc-1-n8r8-1-389396) |
| Ubuy VN | Espressif ESP32-S3-DevKitC-1-N8R8, **1.629.159 đ** theo chỉ mục | Hiển thị nhập từ Nhật và còn hàng trên bản chỉ mục. Chưa mở lại được trang trực tiếp. Chờ kiểm lại giá, giao/thuế và ảnh SKU. [Listing Ubuy](https://www.ubuy.vn/vi/productjp/8PMV2PLAK-ESP32-S3-DEVKITC-1-N8R8-Development-Board) |

TME VN có đúng **ESP32-S3-DEVKITC-1-N8R8** ở **14,70 USD** trước thuế, hiển thị 0 tồn ở snapshot mở lại. DigiKey hiển thị 0 tồn trên catalog Mỹ, Mouser VN báo hạn chế giao khu vực. Như vậy có ba đầu mối có tín hiệu bán với đúng cấu hình N8R8, trong đó chỉ SOS và Ubuy niêm yết đúng board Espressif kèm tín hiệu còn hàng. [TME VN](https://www.tme.com/vn/vi/details/esp32s3devkc-8r8/bo-cong-cu-phat-trien-de-truyen-du-lieu/espressif/esp32-s3-devkitc-1-n8r8/) · [DigiKey](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894) · [Mouser VN](https://www.mouser.vn/en/ProductDetail/Espressif-Systems/ESP32-S3-DevKitC-1-N8R8?qs=7D1LtPJG0i2PiuUUKucutQ%3D%3D)

Nếu chỉ được dùng fixture, hàn **1 ESP32-S3-WROOM-1-N8R8** lên carrier cho pad castellated và EPAD GND, có khoảng trống anten và header **2,54 mm**. Dùng thêm 1 thanh header đực 1×40, carrier, dây ngắn và USB–UART **logic 3,3 V** cùng cáp data. Nguồn 3V3 gồm bypass/bulk theo BOM, EN 10 kΩ/1 µF và nút RESET, GPIO0 pull-up 10 kΩ và nút BOOT, UART0 GPIO43/44 và GND để nạp, UART1 TX GPIO17 để ghi raw theo wiring. Cấp nguồn fixture riêng và chỉ nối TX/RX/GND của USB–UART. Xác nhận carrier đưa GPIO1, 4, 5, 6, 17, 43, 44, EN và BOOT ra điểm phù hợp. [WROOM-1 JLC](https://jlc.com.vn/linh-kien/wifi-modules/esp32-s3-wroom-1-n8r8-espressif-systems/) · [BOM bench](../../../hardware/breadboard/bom_thu.md)

## Dụng cụ cần có hoặc mượn

- Logic analyzer **≥ 8 MS/s** cho BCLK 1,024 MHz, ít nhất ba kênh BCLK/WS/SD, ngưỡng tương thích logic 3,3 V.
- Oscilloscope **≥ 3 kênh đo đồng thời** cho VIN/3V3/EN, đầu dò đúng thang và dây mass ngắn. Nguồn lab giới hạn dòng có chế độ ramp/dip phù hợp hoặc nguồn lập trình tương đương.
- DMM đo continuity/Ω/diode/áp, tải điện tử hoặc tải điện trở đúng công suất, đầu dò nhiệt, kính lúp/ảnh macro, ESD và dụng cụ hàn. USB–UART 3,3 V và máy ghi capture, nguồn âm phát tone 1 kHz để thử nhánh số.
- Thước cặp, chốt trơn GO/NO-GO đo ID ống, chuẩn mm chụp macro cho lỗ âm. Xác nhận khả năng mượn trước khi lên lịch.

## Dự toán G0 digital

Giá trị VND làm tròn theo đơn vị mua. Dòng giá ngoại tệ giữ nguyên trong CSV. Quy đổi minh họa **26.000 đ/USD** là `DESIGN_ASSUMPTION` lập ngân sách.

| Hạng mục | Tạm tính |
|---|---:|
| Hàng chung cho D-B01/02 và P-B01/02, gồm 3 mic, chưa gồm host | 175.210 đ + 0,28 USD ≈ **182.490 đ** |
| Chuỗi pin/AA-OFF-USB, có Q1, SW1, JST, cáp, khay và 3 pin | 73.042 đ |
| Đầu USB V1, ESD và hai Rd | 27.200 đ |
| FT-801 nếu thiếu | 235.000 đ |
| **Cộng hàng đã biết giá, có FT-801, trước host** | **517.732 đ** |
| WROOM N8R8, 1 thanh header riêng | 254.500 đ |
| Dự trù chung, chưa có báo giá | 150.000–400.000 đ |
| Dự trù thêm cho phương án WROOM carrier và phụ kiện nạp | 60.000–150.000 đ |

Dự trù chung gồm 30.000–80.000 đ dây và fixture SOT-25, 20.000–70.000 đ PVC/gioăng, 100.000–250.000 đ ship/VAT và phần bù tối thiểu đơn. Ví dụ, shop của R11 ghi tối thiểu 50.000 đ cho đơn ship, có thể phải cộng 48.000 đ nếu chỉ mua dây điện trở 2.000 đ. Giỏ dùng một gói 51 kΩ **100 cái** theo MOQ và một gói 10 kΩ chung cho ba vị trí. Giá CXT/J1 cần xác nhận ý nghĩa `(10c)` trước khi lấy tổng thanh toán. [Điện trở 160 kΩ](https://banlinhkiendientu.com/dien-tro-dan-0603-160k-1-day-50c/) · [Điện trở 51 kΩ](https://dientuminhanh.vn/san-pham/rtt035102ftp-dien-tro-0603-51k/) · [JST-XH CXT](https://linhkien.cxtvn.com/5340-b2b-xh-alfsn-connector-header-2p-25mm.html)

| Kịch bản đầy đủ một setup G0 digital | Ước tính | So với ngân sách đề tài 1–3 triệu |
|---|---:|---|
| Mượn DevKit được phép | **667.732–917.732 đ** | Dư ≥82.268 đ so mốc 1 triệu |
| Mua board ProE nếu được phép, cần chốt nguồn ngoài CSV | **1.067.732–1.317.732 đ** | Dư 1.682.268 đ tới trần 3 triệu tại đầu cao |
| Fixture WROOM, cộng carrier và nạp | **982.232–1.322.232 đ** | Dư 1.677.768 đ tới trần 3 triệu tại đầu cao |

Giảm 235.000 đ nếu đã có FT-801. Các tổng giả định dụng cụ đo và nguồn kích được mượn hoặc đã có. Cước thực tế, thiết bị thiếu và giá mua kit quốc tế cần báo giá riêng. **Analog `PENDING_PROCUREMENT`**, ICS-40730/AFE/ADC/carrier chờ quyết định và không thuộc tổng digital. [Dự toán analog riêng theo sourcing V2](bom_budget.md)

Đường 5V_ANA của main dùng F1 Bourns MF-NSMF020X-2 (1206) theo D-V2-16. LCSC C210358 chờ ngoại lệ và báo giá giao VN. RXEF050 THT từ IC Đây Rồi là dự phòng cho fixture rời sau xác minh hãng/lô. Hai nguồn này thuộc phần analog `PENDING_PROCUREMENT`, ngoài tổng digital của CSV G0. [BOM](../../../hardware/handoff/07_bom.csv) · [Hồ sơ F1](../power/f1_selection.md)
