# C01–C02 — supervisor → EN, draft đưa vào KiCad

Chọn khảo sát **TLV803EA30DBZR**. PROVISIONAL tới khi mua đúng mã, kiểm footprint và đo T01; không thay MCU, cảm biến hoặc topology nguồn. Model tự xây ở `simulation/ltspice/models/tlv803e_behavioral.lib`, không phải model TI.

| Ứng viên | Đánh giá |
|---|---|
| TLV803EA30DBZR | Open-drain active-low; SOT-23-3; ngưỡng rơi 3.08 V ±2%; hysteresis 0.9–1.5%; timeout 130/200/270 ms; propagation 30 typical/50 µs max với overdrive quy định. Chọn vì dòng thấp, package và bảng dung sai rõ. |
| MAX803TEXR+ | Open-drain; SC70, không phải SOT-23. Ngưỡng 3.00–3.15 V ở −40…85°C; timeout 140–460 ms. 20 µs propagation typical; hysteresis không có min/max bảo đảm trong bảng. Không chọn, không coi tên MAX803T là BOM đầy đủ. |
| MCP130T-315I/TT | Open-drain có pull-up nội 5 kΩ; ngưỡng 3.000/3.075/3.150 V, không phải 3.15 V nominal. Hysteresis 50 mV và propagation 10 µs chỉ typical; timeout 150–700 ms; reset hợp lệ tới 1.0 V theo điều kiện bảng. Có thể dự phòng nhưng phải tính lại pull-up/song song, pinout và model. |

Nguồn: [TI SLVSES2J](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), tr.4, 8–9, 17–19, 24, 26 và addendum tr.29; [ADI Rev.11](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf), tr.1–5,7; [Microchip DS11184D](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf), tr.1–2,6. PDF ADI xem được qua web nhưng tải local timeout; không dùng để tạo model. Không dùng footprint thay thế cho hai ứng viên chưa chọn.

Nguồn mua đã tìm ngày 2026-11-28: [Mouser Việt Nam, đúng TLV803EA30DBZR](https://www.mouser.vn/vi/ProductDetail/Texas-Instruments/TLV803EA30DBZR?qs=t7xnP681wgXmujPB%252B9RDpg%3D%3D), có lựa chọn cut tape, MOQ 1 trên trang được lập chỉ mục. Đây là kênh nhập giao Việt Nam; **chưa xác nhận kho nội địa/chi phí giao/thời gian giao**. Trang TI trực tiếp báo không có hàng. Không coi listing là linh kiện đã mua hay mặc định dùng APX803/MAX809 thay thế.

Kết nối cần giữ đúng theo mã **không có ký tự R/V trước DBZ**:

```text
3V3 ──┬── U_RESET pin 3 VDD
      ├── R_EN 10k ±1% ──┬── ESP32-S3 EN / TP_EN
      │                 ├── U_RESET pin 2 RESET_N (open-drain)
      │                 ├── SW_RESET normally open → GND
      │                 ├── AUTO_EN open-collector/open-drain → GND (nếu có)
      │                 └── C_EN footprint → GND (DNP mặc định; khảo sát 1nF)
      └── C_SUP 100nF → GND, sát chân 3/1
GND ───── U_RESET pin 1 GND / TP_GND
```

Ví dụ mã có ký tự pinout R là `TLV803EA29RDBZR`: RESET=1/GND=2/VDD=3, đồng thời ngưỡng mã29 khác mã30; không thay thế tự động. Ký tự **R cuối DBZR là đóng cuộn**, không phải pinout R. Mã chọn marking `330A` theo addendum; nhận hàng vẫn kiểm nhãn/lô, không xác minh chỉ bằng marking. Footprint đề xuất `Package_TO_SOT_SMD:SOT-23`, kiểm kích thước DBZ của PDF trước release. Symbol phải có chân 1=GND, 2=RESET, 3=VDD; không dùng symbol MAX809 có ngõ ra push-pull như tương đương điện.

R_EN 10 kΩ: dòng kéo xuống khoảng 0.33 mA ở 3.3 V; R min 9.9 kΩ → 0.333 mA, nhỏ hơn điều kiện sink 0.5 mA tại VDD=1.7 V và 2 mA tại 3.3 V. Leakage max 350 nA tạo sụt pull-up ≤3.535 mV, chưa tính leakage MCU/transistor/PCB. C_SUP 100 nF theo khuyến cáo layout TI tr.24. Không dùng RC để tạo reset delay chính; timeout do supervisor.

C_EN DNP giúp tránh phải xả tụ lớn. Khảo sát 1 nF: tau pull-up ≤12.12 µs ở R/C max, đạt 0.75VDD sau khoảng 16.8 µs với rail bước lý tưởng. Giới hạn sơ bộ xả tụ `C·ΔV/I_sink` phải xét thêm dòng pull-up; 1 µF có thể thêm nhiều ms, nên giữ như stress case, không lắp mặc định. Điện dung ký sinh thực tế vẫn phải đo. 600 Ω và giới hạn dòng trong model chỉ là xấp xỉ bảo thủ tại vùng nguồn hoạt động, không chứng nhận SOA dòng xả tụ.

Vùng nguồn thấp: datasheet cho RESET điều khiển tới 0.7 V **với sink 15 µA, VOL≤0.3 V**; điều kiện này không bảo đảm trực tiếp tải pull-up 10 kΩ ở mọi VDD thấp. Mô hình giả định giữ reset từ 0.7–1.7 V; không dùng kết quả vùng đó để chốt phần cứng. Dưới 0.7 V output undefined. Chỉ nghiệm thu logic/boot ở vùng nguồn MCU hợp lệ và kiểm waveform từ 0 V trên bench.

Nút tay và auto-programming kéo EN thấp bằng open collector/drain, chung GND; không có xung đột với RESET_N. Bấm tay không kích timer 200 ms của supervisor 3 chân: sau khi thả, EN lên theo pull-up và C_EN. Giữ low ≥50 µs; khi supervisor đang timeout, lệnh auto-program không thể nhả EN sớm. BOOT/GPIO0 và DTR/RTS phải dùng mạch liên động của Espressif, không nối trực tiếp tín hiệu push-pull vào EN; chờ rail/reset sẵn sàng rồi thực hiện trình tự download. Chưa có transistor/USB-UART cụ thể nên xác minh tự nạp là BLOCKED, không phải PASS từ mô phỏng nút tay.

Theo [Espressif power-up/reset](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing), cần stabilization và reset low ≥50 µs; ngưỡng EN bảo đảm theo ESP32-S3-WROOM-1 tr.28. Suite dùng mốc rail 3.0 V bảo thủ cho startup; không bảo đảm MCU không chạy ngoài spec trong propagation của sụt nguồn nhanh. Supervisor reset MCU, không cấp thêm năng lượng và không ngắt pin.

Checklist tích hợp: đúng MPN/pinout; C_SUP sát IC; reset/auto kéo xuống chung; TP_EN/TP_3V3/GND; đo ramp/power-cycle/brownout/glitch/nút/auto nạp với C_EN DNP rồi 1 nF; đối chiếu threshold và thời gian thực. Không release PCB trước design review.
