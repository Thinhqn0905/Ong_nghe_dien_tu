# Sổ đề xuất quyết định V2 · Wave 0

Coordinator duyệt D-V2-01…07 trước khi ghi vào `decisions/DECISIONS.md`. Các giá trị nguồn và reset hiện hành lấy theo D25–D26, D31–D36. [Master §3–4, §15](MASTER_PROMPT_V2.md) · [Quyết định hiện hành](../../decisions/DECISIONS.md).

| ID | Đề xuất | Trạng thái, điều kiện và đầu mối |
|---|---|---|
| D-V2-01 | Giữ hai nhánh INMP441 I²S và ICS-40730 analog, ESP32-S3-WROOM-1-N8R8 và đầu FT-801. | `DESIGN_ASSUMPTION` theo phạm vi owner. Nếu học phần yêu cầu thu đồng thời, thêm cảm biến hoặc giới hạn module, owner xác nhận quy định (`PENDING_INSTRUCTOR_CONFIRMATION`). |
| D-V2-02 | Thay cartridge khi tắt mọi nguồn, mỗi lần thu một nhánh. Cùng đế chuyển âm và main board nếu thiết kế đạt. Không hot-swap, không nối hai SD đồng thời. | `DESIGN_ASSUMPTION`. C/D/E rà connector, rail, dây và cơ cấu khóa tại gate ICD. |
| D-V2-03 | Giữ raw native có metadata, chuẩn hóa mono 16 kHz trước DSP tim/phổi, xuất PCM16 sau DSP. Giữ cùng chuẩn hiệu chuẩn và log gain cho A/B. | `DESIGN_ASSUMPTION`. B/D đối chiếu bit packing, sample count, drop/clip, thang và calibration bằng host và bench. |
| D-V2-04 | Ưu tiên Hshop → Linh Kiện Đây Rồi → Shopee Việt Nam. A xác minh nguồn đặt được theo exact MPN/variant/package, MOQ, giá, giao hàng, truy xuất và khả năng lắp carrier bottom-port. | `PENDING_PROCUREMENT`. TDK đánh dấu ICS-40730 EOL. Owner quyết định nếu cần ngoài thứ tự ưu tiên. Chỉ cho analog bench đi tiếp khi có mic, carrier và linh kiện thực tế. [TDK InvenSense](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730). |
| D-V2-05 | A/C so A1 single-ended, A2 vi sai sang single-ended, A3 ADC differential/PGA. MCLK thử GPIO8 hoặc GPIO18 theo thiết kế ứng viên. | `CONDITIONAL`. Chờ exact AFE/ADC và carrier qua sourcing cùng review gain/noise, clock, swing, rail/đường hồi. C/D chốt ICD sau review và đối chiếu clock thực. [Kiến trúc](01_architecture.md). |
| D-V2-06 | Giữ baseline V1 AP2112K-3.3 và reset RC 10 kΩ/1 µF + brownout 2,98 V. Giữ D31–D36. Lập power tree riêng cho analog, kể cả 5 V khi ADC yêu cầu. | `CONDITIONAL`. C/owner cần T01/P-B01/P-B02 về ramp chậm, nhiệt, load transient và C07. Duyệt kiến trúc rail nếu vượt giới hạn. |
| D-V2-07 | Kế thừa nguyên lý adapter V1, dùng chung đế và thiết kế cartridge riêng cho từng mic. Barb V1 Ø5 mm và hình học theo tài liệu chỉ dùng làm tham chiếu. | `DESIGN_ASSUMPTION`, `PENDING_HARDWARE` cho fit. E/owner đo FT-801, ống, port và board thật ở G0 trước khi chốt kích thước, sau đó kiểm kín/lặp lại ở G1. [Adapter V1](../../reports/handoff/wave3_adapter-v1.md). |

## Lịch sử đã được thay thế

| Quyết định lịch sử | Áp dụng hiện hành |
|---|---|
| D22 · MAX809T | D30 đã thay bằng TL431 + LM393, sau đó D35 bỏ supervisor rời. Phần sourcing V2 áp dụng thứ tự của Master §5.1 khi coordinator duyệt D-V2-04. |
| D30 · TL431 + LM393 | D35 dùng RC EN + brownout nội. Giữ SIM02 Rev.D với các ca FAIL khi ramp chậm và dip ngắn. [Handoff Rev.D](../../reports/handoff/wave3_sup-discrete-sim.md). |
| D23 · 120 kΩ/47 kΩ, chờ ≥20 ms | D32 dùng 160 kΩ/51 kΩ (1%) + 100 nF, D36 tăng chờ lên 30 ms. Bound 117,1 mV tại 4,0 V là kết quả tính. |
| D24 · ngưỡng dừng 3,9 V, cảnh báo đến 4,0 V | D31 dừng dưới 4,0 V, cảnh báo 4,0–4,1 V và bình thường trên 4,1 V. Firmware giữ debounce/hysteresis. |

D16 và phần supervisor của D29 là lịch sử sau D35. Điều khoản electret dự phòng của D18 có giá trị lịch sử V1, còn V2 áp dụng hai cảm biến của D-V2-01 khi nghiên cứu G2. [Master §1, §4, §11](MASTER_PROMPT_V2.md) · [Quyết định V1](../../decisions/DECISIONS.md).
