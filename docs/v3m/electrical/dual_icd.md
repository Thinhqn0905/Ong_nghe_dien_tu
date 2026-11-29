# Dual ICD main V3 — hai harness độc lập

**M-W2: source main hiện hành đã sửa cho dual; GPIO6 DIN_DIG; GPIO21/pad23 DIN_ANA — chốt D-V3M-10 (codex-D), chờ kỹ sư duyệt.** `CONDITIONAL_ELECTRICAL`; main V2 legacy chưa hỗ trợ B. Căn cứ [spec §6.1–3/5–7/10](../MASTER_PROMPT_MECH_V3.md), D-V3M-06/07 và [pin/resource](pin_resource.md). [Source/PDF main](../../../hardware/schematic/stethoscope_v1/) giữ cùng project, A1 không đổi; ERC/netlist và run trong [handoff M-W2](../../../reports/handoff/v3_m2-sch-dual.md).

## Hai cổng và pinout

Chiều IN/OUT theo **main**. Mọi tín hiệu số logic 3,3 V; không đưa 5 V vào GPIO. `3V3_MIC` là rail sau R5 main; sang A1 đổi tên `3V3_CART`. GND_PWR/GND_IO cùng net GND, không là hai miền cách ly. Không thêm mic: BOM lắp máy tổng đúng **01 INMP441 + 01 ICS-40730**; chuyển cùng bộ này giữa A và B, không cộng dồn cartridge.

J_DIG reuse **reference/chức năng J2**; đổi header trần V2 bước 2,54 mm sang JST XH có vỏ 2,50 mm trên main revision mới. Đây là thay connector/footprint bắt buộc cho chống cắm nhầm; không hứa drop-in cơ khí vào footprint J2 cũ. Bó digital khác thứ tự hai chân cuối so với J_ANA.

| Cổng | Chân | Net | GPIO/pad | Hướng main | Mức danh định | Đích / màu dây đề xuất |
|---|---:|---|---|---|---|---|
| J_DIG | 1 | 3V3_MIC | — | OUT nguồn | 3,30 V | INMP441 VDD; đỏ |
| J_DIG | 2 | GND | — | Hồi nguồn | 0 V | GND mic; đen |
| J_DIG | 3 | BCLK | 4/4 | OUT | 3,3 V; 1,024 MHz | SCK mic; vàng |
| J_DIG | 4 | WS | 5/5 | OUT | 3,3 V; 16 kHz | WS mic; xanh lá |
| J_DIG | 5 | DIN_DIG | 6/6 | IN | Logic 3,3 V | SD mic; xanh dương |
| J_DIG | 6 | GND_LR | — | Tham chiếu | 0 V | L/R mic → GND (slot trái); xám |
| J_ANA | 1 | 3V3_MIC | — | OUT nguồn | 3,30 V | A1.J1.1 3V3_CART; đỏ |
| J_ANA | 2 | GND_PWR | — | Hồi nguồn | 0 V | A1.J1.2; đen |
| J_ANA | 3 | BCLK | 4/4 | OUT | 3,3 V; 1,024 MHz | A1.J1.3 → PCM1808 BCK chân 8; vàng |
| J_ANA | 4 | WS | 5/5 | OUT | 3,3 V; 16 kHz | A1.J1.4 → LRCK chân 7; xanh lá |
| J_ANA | 5 | GND_IO | — | Hồi tín hiệu | 0 V | A1.J1.5; xám |
| J_ANA | 6 | DIN_ANA | 21/23 | IN | Logic 3,3 V | A1.J1.6 ← R28 ← DOUT chân 9; xanh dương |
| J_ANA | 7 | MCLK | 8/12 | OUT | 3,3 V; 4,096 MHz | A1.J1.7 → SCKI chân 6; trắng |
| J_ANA | 8 | 5V_ANA | — | OUT nguồn | 5,00 V | A1.J1.8 → VCC PCM1808 / MCP6022; cam |

**J_ANA ↔ A1.J1 nối 1:1 cả tám chân. 5V_ANA chỉ ở pin 8; pin 3 là BCLK 3,3 V.** Đích VDD ICS-40730 và PCM1808 VDD giữ trên 3V3_CART. OUT− ICS-40730 NC, OUT+ → MCP6022 gain 10× → PCM1808 VINL theo A1; không đổi AFE. L/R và CHIPEN mic phải kiểm trên HS1271 V thật; không giả định có chân CHIPEN trên breakout.

## Connector, nhãn, mua tại VN

| Vị trí | Header main exact MPN | Housing harness | Terminal / dây |
|---|---|---|---|
| J_DIG (J2 mới) | JST B6B-XH-A(LF)(SN) | JST XHP-6 | JST SXH-001T-P0.6; AWG26, OD 0,9–1,9 mm |
| J_ANA (J7 giữ) | JST B8B-XH-A(LF)(SN) | JST XHP-8 | Cùng terminal và dây; 8 đường 1:1 |

[JST eXH tr. 1–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf): pitch **2,50 mm**, chiều cao ghép 9,8 mm, thân header 6P/8P rộng 17,4/22,4 mm, sâu 5,75 mm; housing rộng 17,3/22,3 mm, sâu 5,7 mm. Terminal SXH-001T-P0.6 loại thường chấp nhận AWG28–22; không nhầm biến thể **P0.6N** low insertion force (AWG26–22, OD 1,3–1,9 mm). Mức 3 A trong catalogue áp dụng AWG22, không dùng làm định mức của bó AWG26 chưa kiểm. Đây là `DATASHEET`, bao dây/bán kính uốn và lực rút còn `PENDING_HARDWARE`.

Hai vỏ khác số hốc, có định hướng và gờ giữ ma sát; không dùng bare/Dupont hoặc gọt vỏ/ép phích 6P vào 8P. XH không phải khóa an toàn tuyệt đối: kiểm thao tác cố cắm sai trên mẫu, bố trí đủ khoảng thao tác và strain relief riêng ngoài khoang âm. Dán `V3 J_DIG 6P / INMP441 / 3V3` màu xanh dương, `V3 J_ANA 8P / A1 / 5 V PIN8` màu cam, số hốc ở cả hai đầu; pin 1 có tam giác. Màu chỉ trợ giúp, continuity theo **No.1 circuit** bản vẽ JST quyết định; hai mặt ghép đối diện bị phản chiếu.

Rà ngày 29/11/2026: [IC Đây Rồi 6P](https://icdayroi.com/6p-xh2-54 mm-connector-plug-socket) và [8P](https://icdayroi.com/8p-xh2-54 mm-connector-plug-socket) có listing generic “XH2.54”, chưa xác nhận JST/MPN/pitch, tồn tại VN và lô giao thực tế: `PENDING_PROCUREMENT`; **không coi tương đương exact MPN**. [Hshop tìm XH](https://hshop.vn/search?q=xh) không truy cập được qua công cụ, không kết luận tồn kho. Exact header 6P có [Mouser Vietnam](https://www.mouser.vn/en/ProductDetail/JST-Commercial/B6B-XH-ALFSN?qs=cdbOS8ANM9AKmMmofXbwlw%3D%3D), 8P có [element14 Vietnam](https://vn.element14.com/jst-japan-solderless-terminals/b8b-xh-a-lf-sn/header-vertical-8way/dp/1516284); listing không chứng minh kho nội địa/lead time hay bộ housing/cos đã giao. Đề nghị hỏi nhà bán VN cung cấp đúng các mã trên; nếu phải nhập thì owner quyết chi phí. Không đặt hàng, không lấy JLC/TME/LCSC làm nguồn chính. Chi tiết truy cập ở [sources.json](sources.json).

## Clock topology phần điện

| Tín hiệu | Nguồn duy nhất | Các tải | R sẵn có / hướng xử lý |
|---|---|---|---|
| BCLK | ESP master GPIO4 | INMP441 SCK + PCM1808 BCK; RX slave qua matrix trong MCU | MAIN.R2 0 Ω sát nguồn; thử 22/33 Ω theo trace |
| WS | Cùng master GPIO5 | INMP441 WS + PCM1808 LRCK; RX slave qua matrix | MAIN.R3 0 Ω sát nguồn; thử 22/33 Ω |
| MCLK | Cùng master GPIO8 | Chỉ PCM1808 SCKI | MAIN.R27 0 Ω sát nguồn; thử 22/33 Ω |
| DIN_DIG | Chỉ INMP441 SD | GPIO6 input, R4 100 kΩ xuống GND | Giữ pull-down riêng digital; đo tải breakout |
| DIN_ANA | Chỉ PCM1808 DOUT | GPIO21 input | A1.R28 0 Ω sát PCM1808 để damping; MAIN.R28 0 Ω tại MCU để cách ly; TP10 phía GPIO21 |

`Fs=16000 Hz`, 2×32-bit slot → `BCLK=64Fs=1,024 MHz`; `MCLK=256Fs=4,096 MHz`, MCLK/BCLK=4. MD1/MD0/FMT=000 qua ba điện trở 10 kΩ A1, **PCM1808 slave**. INMP441 slave. Controller thứ hai của ESP chỉ RX slave; cấm bật output clock thứ hai lên cùng net. Fan-out thực hiện trên main, hai harness riêng, **không harness Y, không nối chung SD/DOUT**, kể cả chọn trái/phải. PCM1808 có dữ liệu cả hai slot nên không dùng tính tri-state của mic để ghép SD.

Reuse R2/R3 trước điểm phân nhánh là delta ít nhất, chưa chứng minh damping đủ khi thêm nhánh. Hai tải điện dung + hai dây tạo stub/ringing dù BCLK chỉ 1 MHz; cạnh xung mới là đại lượng quyết định. Dây mẫu mỗi nhánh 50 mm, thử đến 100 mm theo ICD V2, `DESIGN_ASSUMPTION`, không là chiều dài đã duyệt. Giữ clock sát GND, tránh mic/bias/anten, tránh nhánh cụt dài. Không thêm buffer/R phân nhánh khi chưa có trace; nếu ringing hoặc timing fail, kỹ sư xét R riêng từng nhánh/buffer sau review nguồn/sequencing.

Ước lượng tải `Iavg=C·V·f`, `tr≈2,2·(Rdriver+Rseries)·C`; C gồm input hai chip, dây, connector và probe. Chưa có Cinput/wire thực, không điền pF giả như số hãng. Sweep khảo sát 20/50/100 pF và Rseries 0/22/33 Ω trong checker; bỏ qua Rdriver cho **biên dưới tr**, không mô phỏng ringing/inductance. Với 100 pF, 33 Ω, tr phần Rseries=7,26 ns, không tự suy đạt giới hạn 20 ns. PCM1808 DOUT timing công bố với **20 pF tải**, INMP441 bảng thông số với **30 pF**, không phải điện dung input clock. Xem [TI tr. 4/7/16–18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) và [INMP441 tr. 4–5/10–12](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf).

Đo tại **cả hai đầu nhận clock**, SCKI ADC và hai DIN ở MCU: overshoot/undershoot theo abs max từng chip, VIH/VIL, rise/fall, duty, setup/hold, 64 BCLK/frame và pha MCLK. INMP441 SCK HIGH/LOW ≥50 ns, WS hold ≥20 ns; PCM1808 slave BCK HIGH/LOW ≥1,5×tSCKI =366,211 ns, LRCK setup/hold ≥50/10 ns, rise/fall ≤20 ns. BCK half-period lý tưởng 488,281 ns còn 122,070 ns so giới hạn width, chưa tính distortion/skew. DOUT delay PCM1808 tới 40 ns ở điều kiện hãng. Ngưỡng MCU phải đối chiếu GPIO timing tại build/board thật. `PENDING_HARDWARE` cho toàn bộ signal integrity và alignment/ADC delay.

Kiểm mức tĩnh ở rail danh định 3,3 V: WROOM v1.8 tr.27 Bảng6-3 có VIH≥0,75VDD=2,475 V, VIL≤0,25VDD=0,825 V; VOH≥0,8VDD=2,64 V và VOL≤0,1VDD=0,33 V theo điều kiện hãng. Clock đáp ứng ngưỡng input mic 0,7VDD/0,25VDD và PCM1808 2,0/0,8 V ở mức tĩnh. PCM1808 tr.5 DOUT VOH≥2,8 V, VOL≤0,5 V tại ±4 mA đáp ứng MCU. INMP441 tr.5 tại tải0,5 mA có VOH≥0,9VDD=2,97 V, VOL≤0,1VDD; R4 chỉ kéo33 µA khi SD cao, nhưng phải cộng tải breakout và tải động dây. Không dùng giới hạn VOH0,7VDD ở tải1,7 mA để suy đạt VIH MCU0,75VDD. Kiểm lại ở rail thực/min-max, cạnh xung và nhiệt; mức tĩnh không thay timing. INMP441 tr.6 giới hạn input −0,3 V…min(VDD+0,3 V;3,63 V), PCM1808 BCK/LRCK tr.4 −0,3 V…min(VDD+0,3 V;4 V); đó là giới hạn stress, không phải mục tiêu ringing cho phép.

## Chọn stream, cấp nguồn và lắp

| Lắp cơ khí | Cổng lắp | Stream phần mềm | Nguồn/clock |
|---|---|---|---|
| A-D | J_DIG, J_ANA rỗng | DIGITAL_ONLY | 3V3 mic; MCLK unused, CH2 tắt |
| A-A | J_ANA, J_DIG rỗng | ANALOG_ONLY V3/GPIO21 | 3V3 + 5V_ANA; cả ba clock đúng tỷ lệ |
| B | Cả hai, cùng 02 mic của bộ A | DIGITAL_ONLY / ANALOG_ONLY / DUAL_CAPTURE | **Cả hai nhánh vẫn có nguồn**; giữ master và clock chung khi đổi stream |
| Legacy V2 | J2 **hoặc** J7 cũ | Preset V2/GPIO6 | Giữ cấm cắm đồng thời J2+J7 |

Không đổi jumper/R4 hoặc rút mic để đổi mode trên main V3. Tắt RX/transport của stream không chọn nhưng không tắt clock master đang phục vụ stream còn lại. Mode digital trong B không làm A1 đang gắn thành tải mất nguồn. Dừng cả phiên thì dừng clock chung trước khi tắt rail.

**Không đề xuất power gating riêng.** INMP441 tr.10 cảnh báo WS/SCK hoạt động khi VDD tắt dẫn diode ESD; SD tri-state không chứng minh chân clock chịu được mất nguồn. CHIPEN có thể không expose và không thay việc cách ly rail. PCM1808 BCK/LRCK/DOUT có abs max VDD+0,3 V (<4 V); cắt VDD trong khi master chạy cũng chưa an toàn. Nếu sau này gating: phải có isolation/Ioff phù hợp trên **mọi** đường liên quan, đường hồi và rail split, chứng minh low/high-Z qua boot/reset/fault/ramp, đo backfeed cả hai chiều, rồi owner/kỹ sư duyệt. Chỉ thêm load switch là chưa đủ.

Lắp nguội theo FT-2R: tắt/rút AA, USB, lab và driver UART; xác nhận rail 0 V, continuity/cách ly đủ 6+8 đường, nhãn revision/pin 1. Khi phích cartridge còn rời, giữ EN thấp, đo từng hốc (5 V chỉ J_ANA.8); tắt/xả rồi mới gắn. Bật CH1 3,30 V trước, CH2 5,00 V/30 mA sau, kiểm rail tại IC rồi mới nhả EN/phát clock. Đây là trình tự fixture `DESIGN_ASSUMPTION`, không là yêu cầu thứ tự rail do TI công bố. Dừng capture, dừng clock/giữ EN, tắt CH2 rồi CH1, xác nhận xả; trước tháo J6 cần TP9 <0,5 V. Khác main V2, B chỉ được kiểm sau khi kỹ sư xác nhận DIN độc lập trên revision mới. Xem [nguồn dual](power_dual.md).
