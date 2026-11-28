# HISTORY — không dùng

D35 áp dụng RC R14/C6 + SW2 và brownout nội. Hồ sơ dưới đây ghi phương án cũ theo revision đã thử. [Phương án hiện hành](reference_circuits.md)

**Lịch sử.** D30 chọn [supervisor rời TL431 + LM393](reset_alt_model_params.md). Các số liệu dưới đây giữ cho đối chứng SIM02.

Đích của phương án cũ là **MAX809TEUR+T** của Analog Devices/Maxim, package SOT-23-3, dải vận hành −40…+105 °C. Trang dưới đây là số in trong tài liệu ADI 19-0344 Rev.11. Dữ liệu hãng thuộc `SOURCE_REPORTED`, phép tính mạch và giả thiết sweep thuộc `DERIVED/PROVISIONAL`. Mô hình đối chứng dùng ngõ ra behavioral push-pull. [Datasheet ADI](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [Trang MAX809T](https://www.analog.com/en/products/max809t.html)

| Tham số | Giá trị hoặc điều kiện | Trang |
|---|---|---|
| Package, pad, ngõ ra | SOT-23-3 (EUR). 1 GND, 2 RESET_N active-low push-pull, 3 VCC. T là mã ngưỡng, EUR là package và +T là mã đặt hàng dạng reel không chì. | 1, 5, 7 |
| VTH SOT-23 suffix T ở 25 °C | 3,04 / 3,08 / 3,11 V (min/typ/max). | 2 |
| VTH SOT-23, −40…+85 °C | 3,00–3,15 V. Dùng 3,08 V làm tâm danh định. | 2 |
| Bao VTH cho phần nóng của mã EUR | 2,92–3,23 V là dòng SOT-23 ghi −40…+125 °C. Dùng bao này khảo sát tới +105 °C theo rating vận hành của package đã chọn. | 1–2 |
| tRP, −40…+85 °C | 140 / 240 / 560 ms (min/typ/max), bắt đầu khi VCC vượt ngưỡng. | 3, 5 |
| tRP, +85…+105 °C | 100–840 ms. Tại +85 °C dùng hai góc bao nếu cần xét giao ranh. | 3 |
| tPD khi nguồn rơi | 20 µs typ tại bước từ VTH xuống VTH−100 mV. Bảng chỉ nêu typ. Figure 1 là đường điển hình ở 25 °C, thay đổi theo overdrive. | 3, 5–6 |
| VOL, hoạt động ở gần ngưỡng | ≤0,30 V tại VCC=VTH(min), ISINK=1,2 mA, dòng MAX809R/S/T/Z. | 3 |
| VOL, vùng điện áp thấp | ≤0,30 V ở VCC >1,0 V, ISINK=50 µA (điều kiện hàng VOL). Dải VCC bảng chung là 1,0–5,5 V ở 0…+70 °C, 1,2–5,5 V cho mã EUR trên −40…+105 °C. Tách vùng >1,0 V và vùng bảo đảm toàn nhiệt khi đặt corner. Dưới 1 V ngõ ra có thể Hi-Z khi hết khả năng sink, dùng 100 kΩ xuống GND tại RESET_N theo Fig. 2 để xả rò. | 2–3, 5–6 |
| VOH | ≥0,8×VCC tại VCC>VTH(max), ISOURCE=500 µA, dòng MAX809R/S/T/Z. | 3 |
| ICC (SOT-23 T) | 17 µA typ / 50 µA max ở VCC<3,6 V, −40…+85 °C. 100 µA max ở +85…+105 °C, VCC<3,6 V. | 2 |
| Giới hạn stress | IOUT tuyệt đối 20 mA. Điện áp RESET push-pull −0,3 V đến VCC+0,3 V. Model/screening và R1 dùng điều kiện VOH/VOL ở trên. | 2 |

## Cấu hình và tiêu chí sweep

- Theo schematic `02_Reset_Supervisor.kicad_sch`, đặt bypass 100 nF giữa VCC và GND, R1=8,2 kΩ ±1% từ RESET_N đến EN, R13=100 kΩ ±1% từ RESET_N xuống GND. C6 DNP dùng ký sinh khai báo, thêm corner C6 1 nF với sai số khai báo. Thử EN hở tải, ±10 µA rò EN + fixture theo ngân sách sơ bộ, nút kéo xuống thực (khảo sát từ 0 tới 100 Ω) và nút giữ khi U3 lái HIGH. Quét chênh VCC U3 và VDD tại WROOM nếu dây/mass tạo sụt.
- Model có trạng thái sink LOW, source HIGH và nhánh mất drive khi VCC thấp. Ràng buộc HIGH/LOW bằng các điểm bảng, khảo sát finite output resistance và slew. Giữ nhãn giả định cho trở kháng tuyến tính, hysteresis, rise/fall, độ trễ ngoài điểm overdrive, glitch, leakage ngõ ra và quá trình chuyển sang Hi-Z. Có thể dùng hysteresis 0 làm đối chứng mô hình. Đường Fig. 1 dùng để định hướng độ nhạy xung chứ chưa cho biên nghiệm thu.
- Khởi tạo timer khi qua ngưỡng, xét hủy/khởi động lại nếu sụt đủ điều kiện assert trong khi timeout. Giữ dải ramp 0,1/1/10/50/100/500 ms, ramp phi tuyến, cold start, brownout, hot restart, power cycle, xung tải và nhiễu gần VTH. Quét từ rail dưới 1 V qua vùng POR/lên bình thường và theo chiều rơi. Quét rail giữ ở 3,135 V theo PWR-02 để giữ trường hợp không nhả ở VTH=3,15 V, thêm corner VTH=2,92 V ở nhiệt độ cao để kiểm có nhả trước rail hợp lệ 3,0 V hoặc bỏ lỡ brownout hay không.
- Lưu đồng thời VCC U3, VDD module, RESET_N, EN, dòng U3 và dòng nút. Đối chiếu EN ≤0,25×VDD khi reset, ≥0,75×VDD khi nhả trong vùng thích hợp, rail hợp lệ ổn định ≥50 µs trước nhả, reset low ≥50 µs, rail/timeout và khả năng boot sau khi giữ nút. Với C6, kiểm xung sạc/xả và ngõ ra ở VCC thấp. Ghi ra các trường hợp EN không nhả hoặc nhả sớm và giới hạn theo giả định. [RST-02](requirements.md) · [Mạch tham khảo](reference_circuits.md#reset-và-nạp--rst-0103-mcu-01)
