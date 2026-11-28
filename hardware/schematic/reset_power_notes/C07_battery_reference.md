# C05–C08 — nguồn pin và ADC pin yếu, draft tích hợp

**Lưu vết Rev.B:** các ngưỡng STOP 3.8 V, GPIO chưa chọn và chờ 30 ms trong phần dưới là contract khảo sát cũ. D23/D24/D28 hiện hành chốt GPIO1 ADC1_CH0, atten 6 dB, chờ ≥20 ms; STOP <3.9 V, cảnh báo 3.9–4.0 V, bình thường >4.0 V. Dùng [ngân sách ADC mới](C07_adc_error_budget.md) và [giới hạn nhiệt mới](C06_ap2112_thermal_limits.md) khi bàn giao. Giữ nguyên kết quả/FAIL Rev.B; C07 vẫn PENDING_HARDWARE, không coi ngưỡng hiện hành đã bảo đảm VIN ≥3.8 V.

Giữ **3×AA alkaline + AP2112K-3.3TRG1** theo D17. Selector break-before-make chỉ nối một nguồn; không ghép USB song song pin. Ghi chú này không thay topology và không thêm charger/buck-boost.

```text
3×AA OCV ─ Ri pack ─ switch/connector/wire ─ selector ─┬─ TP_VBAT_LOAD / VIN AP2112
USB bench 5V ───────────── selector ngõ kia ─────────┘
VIN ─ C_IN 10µF + bypass ─ GND
AP2112: 1 VIN, 2 GND, 3 EN (tied VIN V1), 4 NC, 5 OUT
OUT ─ TP_3V3 ─ ESP32-S3 + INMP441 + supervisor C02
OUT ─ C_OUT 10µF, C_module 22µF + 100nF ─ GND
VIN ─ R_TOP 120k ±1% ─┬─ ADC1 spare GPIO / TP_ADC_BAT
                      ├─ R_BOT 47k ±1% ─ GND
                      └─ C_ADC 100nF ±20% ─ GND
```

ADC sense lấy **tại VIN chân LDO sau selector**, tên net `VBAT_LOAD_SENSE`; khi USB được chọn, số đo là nguồn USB, firmware phải biết nguồn đang dùng hoặc không gọi số này là OCV pin. Tách TP_PACK trước switch và TP_VBAT_LOAD để đo sụt đường. Không nối cầu chia vào pack trước công tắc khiến GPIO còn điện khi MCU tắt; với nguồn đột ngột tắt, C_ADC còn giữ điện ngắn, dòng qua đường clamp và sequencing vẫn cần kiểm bench. Chưa chốt GPIO vì phải đối chiếu pin map coordinator/firmware; chọn ADC1 không phải strapping/USB/PSRAM, không tự giành pin.

Nguồn tham số: [AP2112 DS39724 Rev.2-2](https://www.diodes.com/datasheet/download/AP2112.pdf), tr.2/3/8/12; [Energizer E91NA0426](https://data.energizer.com/pdfs/E91NA0426.pdf), tr.1; [ESP32-S3 v2.2](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf), tr.65–66; [Espressif ADC layout](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc). Bản PDF và hash nằm trong handoff. Không dùng đường NiMH; không có profile OCV–SOC đo thực.

E91: alkaline Zn/MnO2, 1.5 V nominal, Ri fresh 150–300 mΩ/cell. Pack fresh tương ứng 0.45–0.9 Ω; 3 Ω, OCV3.3–4.95 V và đường 0.05–0.2 Ω là sensitivity chưa đo. Phương trình DC `VIN≈OCV−Iin·(Ri+Rđường)` phải cộng cả IQ và dòng cầu chia. Ri phụ thuộc độ cũ/nhiệt; model Thevenin không cho thời lượng pin, SOC hay hồi áp hóa học. Bound OCV max 4.95 V (1.65 V/cell) là giả định thiết kế cần kiểm nhãn/đo pack mới.

AP2112 dropout max tại các mốc 10/300/600 mA là 8/200/400 mV, không có bảo đảm mọi tải/VIN/nhiệt từ một đường nội suy. Suite dùng đường bao bảo thủ đã khai báo trong REVB.md. VIN 3.8 V tạo 0.5 V headroom so 3.3 V, đủ cho khảo sát dropout 400 mV ở 600 mA nhưng chưa bảo đảm đáp ứng vòng điều khiển. Cout 32 µF nominal có thể còn 12.8 µF khi bias/tolerance khảo sát; phải thay bằng MPN và DC-bias thật trước PCB sign-off. Tụ thật, đường nguồn và dòng boot thực chưa có nên yêu cầu không reset do load transient còn PROVISIONAL.

Giới hạn C08: target rail 3.135–3.465 V nằm trong vùng module ESP32-S3-WROOM 3.0–3.6 V (v1.8 tr.27) và supply INMP441 1.62–3.63 V (DS-INMP441-00 Rev.1.1 tr.4). Không lấy absolute maximum thay dải vận hành. Suite chỉ xét cửa sổ có nguồn 5–40 ms; power-up/dropout/control-loop/overshoot thật cần scope. Không cấp clock cho mic khi rail chưa hợp lệ.

Nhiệt: `P=(VIN−VOUT)·IOUT`, cộng IQ khi tính chip loss; `Tj≈Ta+θJA·Pavg`. Datasheet θJA SOT25 184°C/W, SO-8 114°C/W, SOT89-5 120°C/W là điều kiện tham khảo không chứng minh copper PCB hiện tại. Với Ta40°C, target Tj125°C, θJA184 thì budget≈0.462 W; VIN5V/Vout3.23V cho DC khoảng **261 mA** trước phần dự phòng/IQ. 500 mA DC ở 5 V mất khoảng 0.85–0.89 W: không cho phép mặc định. Xung phải dùng duty/average và transient thermal thực; average không tự chứng minh peak junction. Suite ghi cả θJA300 và Ta60 để thấy độ nhạy.

**BLOCKED nghiệm thu nhiệt:** chưa có PCB/copper area/thermal test. Đề xuất copper ground rộng tới chân GND, vias nếu có, rồi đo case/junction estimate và ambient trong vỏ. Nếu không đạt, khảo sát **AP2112M-3.3TRG1 SO-8** trước khi đổi topology: [Mouser Việt Nam](https://www.mouser.vn/vi/ProductDetail/Diodes-Incorporated/AP2112M-3.3TRG1?qs=5V6w%252Be2aIqa1YM8VADFBsQ%3D%3D) có listing; chưa xác nhận kho nội địa. SO-8 có θJA tham khảo thấp hơn nhưng vẫn không đủ để mặc định 500/600 mA liên tục ở mọi VIN; pin map khác, không thay tự động. Chỉ đề xuất coordinator xem xét, V1 vẫn AP2112K.

Cầu chia: `k=47/(120+47)=0.281437`, `Rth=33.772 kΩ`, dòng tại 4.95 V≈29.64 µA. Với R±1%, `k=0.277410…0.285499`; ADC max≈1.4133 V ở pack4.95 V và 1.4989 V ở bench5.25 V. Dùng **ADC_ATTEN_DB_6 / ATTEN2**, effective range tới 1.6 V theo datasheet v2.2; không lấy full-scale lý thuyết làm dải đã hiệu chuẩn. Absolute pin limit khác dải ADC; đo khi 3V3 hợp lệ, không để ADC cao hơn nguồn pin của MCU khi nguồn tắt.

Rth·100nF≈3.377 ms, 7τ≈23.64 ms nominal; với C+20% khoảng 28.4 ms. Đợi ≥30 ms sau cấp nguồn/thay kênh trước chuỗi đọc ổn định; lấy 100 sample/s là contract khảo sát. 30 ms là thời gian settle cầu chia/tụ, **không phải acquisition time SAR**. Datasheet không cho đủ sampling-cap/leakage/acquisition để chứng minh chính xác với Rth này: BLOCKED, phải đo DC + step và đọc discard/average với ADC calibrated. Ví dụ giả định Csample20 pF: `Rth·Csample·ln(8192)≈6.1 µs`; đó là phép tính sensitivity, không phải thông số ESP32. C100nF là reservoir theo khuyến cáo, không thay xác minh SAR. ADC1/calibration theo ESP-IDF hiện hành, không cần đổi I²S 16 kHz.

Sai số DC **chưa hiệu chuẩn divider**: ATTEN2 ±10 mV tại ADC (điều kiện datasheet Wi-Fi tắt, 25°C), quy về VIN≈±35.5 mV; R±1% cộng khoảng ±54.8 mV tại VIN3.8 V. Worst overread≈90.4 mV → threshold đo3.8 V có thể chỉ còn VIN thật≈3.711 V. Chênh WARN3.9/STOP3.8 V nhỏ; đây là ngưỡng sơ bộ, **không thể chốt bảo vệ VIN≥3.8 V**. Hai điểm hiệu chuẩn với DMM và tải thật, cộng độ trễ lọc, sag xung, temperature/noise; chọn stop-measured ≥3.8V + sai số overread + dự phòng sụt trước flush. Ví dụ riêng sai số DC này đã cần ~3.90 V; chưa cộng sag/delay. Tăng lên 3.90 V chỉ là đề xuất, không tự sửa D17 hay firmware.

Contract khảo sát: WARN sau 3 mẫu liên tiếp <3.9 V (~20–30 ms tùy pha), chỉ clear WARN khi ≥4.0 V; STOP sau 2 mẫu <3.8 V (~10–20 ms), **chốt STOP**, dừng I²S/ghi, finalize WAV/raw/metadata và báo thay pin/tắt công tắc. Không tự thu lại khi voltage rebound. Sau reset boot vào IDLE; chỉ bắt đầu bằng thao tác người dùng và kiểm pack dưới tải đại diện. Firmware chưa thực hiện contract này trong gói C. Debounce/RC trễ không bắt được xung 1–2 ms: envelope phải chịu được toàn bộ xung bằng thiết kế điện, không dựa ADC để cứu rail.

Giữ raw và cập nhật header theo block; phải đo thời gian finalize/flush và rail fall thật. Không bảo đảm cứu dữ liệu khi tháo pin/công tắc đột ngột: `C≥I·t/ΔV`; 50 mA×20 ms/0.3 V≈3.33 mF, lớn hơn xa 32 µF nominal (hold-up khoảng0.192 ms lý tưởng). Không tự thêm tụ lớn. Dừng sớm theo ngưỡng có dự phòng có thể cung cấp cửa sổ lưu khi pin giảm chậm; brownout/xung/đứt nguồn cần kiểm riêng.

**Rebound/reset loop:** supervisor trên3V3 không ngắt pin. Hai điểm làm việc OCV3.9V/Rtổng3.1Ω: boot400mA gây rail thấp, sau reset5mA rail phục hồi → supervisor chờ timeout rồi MCU boot lại, có thể lặp trước khi firmware kịp chốt STOP. Minh họa model không dự báo tần số. Latch phần mềm ngăn tự ghi lại trong một phiên nhưng chưa bảo đảm chặn vòng boot phần cứng. Nếu boot preflight và stop sớm không chứng minh xử lý được, **đề xuất UVLO có hysteresis hoặc shutdown latch điều khiển EN LDO**, chỉ clear khi thao tác công tắc/thay pin; chưa đưa mạch này vào schematic V1. Điểm này cần coordinator quyết định sau review/bench, không đóng C07 như đã PASS.

Checklist tích hợp: sense sau selector; MPN LDO/pinout/tụ thật; chọn GPIO cùng firmware; calibration ADC/DC+sag; đo Ri pack/holder/switch; profile boot/thu/BLE tách biệt; Pavg/nhiệt trong vỏ; thử pin yếu và phục hồi không tự thu lại; flush/reboot/raw integrity. T01 NOT_RUN, không nâng bằng chứng lên HARDWARE_TEST.
