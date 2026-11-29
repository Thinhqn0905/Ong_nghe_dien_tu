# Nguồn DUAL — main V3 / A1 giữ nguyên

**CONDITIONAL_ELECTRICAL · PENDING_HARDWARE.** B có hai mic được cấp nguồn ngay cả khi chỉ lấy một stream. Budget dưới là `DERIVED` từ [power tree V2 §2](../../v2/power/power_tree.md), [D25/D-V2-24…26](../../../decisions/DECISIONS.md), chưa có measured. GPIO9 DIN_ANA còn `PROVISIONAL`. Không chốt nguồn pin, ngưỡng pin analog/dual hoặc power gating khi còn FAIL.

## 1. DC, đỉnh và AP2112

| Thành phần | 3V3 typ / stress, mA | 5V_ANA typ / stress, mA | Mức và điều kiện |
|---|---:|---:|---|
| WROOM | 100 / 100 | — | DESIGN_ASSUMPTION DC, không bao boot/RF peak |
| Phụ tải main | 2 / 2 | — | DESIGN_ASSUMPTION, gồm phần dự trù chung |
| INMP441 | 2,2 / 2,5 | — | DATASHEET tr.4 Bảng 1, normal 3,3 V; breakout phải đo |
| ICS-40730 | 0,375 / 0,6 | — | Typ DATASHEET tr.3 ở 3,3 V; 0,6 mA là phân bổ thiết kế, **không phải max hãng** |
| PCM1808 VDD | 5,9 / 11 | — | Typ hãng ở Fs48k; 11 mA là phân bổ V2; max 8 mA công bố ở điều kiện bảng, không coi max ở slave16k |
| PCM1808 VCC | — | 8,6 / 11 | DATASHEET tr.6 §6.5, điều kiện Fs48/96k, chưa đo slave16k |
| MCP6022 hai kênh | — | 2,0 / 2,7 | DATASHEET tr.3, Iout=0; chưa bao tín hiệu/tải thực |
| Bias/tải A1 | — | 0,25 / 0,5 | DERIVED 5 V/(10k+10k); stress DESIGN_ASSUMPTION |
| **DUAL tổng** | **110,475 / 116,1** | **10,85 / 14,2** | DERIVED, không cộng lại main lần hai |

So A-A: DUAL thêm đúng dòng INMP441 2,2/2,5 mA; 5 V giữ nguyên vì không nhân đôi A1. So A-D: thêm 6,275/11,6 mA ở 3V3 và toàn bộ nhánh 5 V. A-D hoặc A-A lắp riêng vẫn dùng budget riêng V2. B chọn một stream vẫn dùng **budget DUAL**.

Đỉnh kịch bản lấy dòng WROOM BLE TX 0/+20 dBm 187/344 mA (WROOM v1.8 tr.28 Bảng 6-5, 25 °C/3,3 V) +16,1 mA stress phụ tải → **203,1 / 360,1 mA** trên 3V3. Đây là điểm thử, không bound startup/max toàn hệ; duty radio và boot chưa đo. Thiết kế cấp module ≥500 mA cộng16,1 → **516,1 mA** dự trù khả năng nguồn. Wi-Fi giữ tắt theo D25. Chưa có firmware dual đo Iavg/Ipeak; không cộng thêm đỉnh vào DC để tạo số trung bình giả.

AP2112: `P=(VIN−VOUT)·Iavg+VIN·IQ`; `Tj=TA+θJA·P`. C06 dùng VIN4,95 V tại LDO, VOUT3,135 V, TA45 °C, θJA184 °C/W, IQ80 µA (max no-load, giả định ở tải), Tj mục tiêu125 °C, hệ số công suất0,8. Giới hạn tính **191,42 mA**, dùng **D25 ≤191 mA liên tục**. DUAL DC stress116,1 mA → P≈0,21112 W, Tj≈83,85 °C, còn74,9 mA so191. Typ → Tj≈81,97 °C. Các con số là tính DC theo giả định tản nhiệt, không xác nhận board an toàn.

Ở VIN5,00/5,25 V cùng góc cho giới hạn≈186,27/164,24 mA. Đỉnh203,1/360,1 vượt191 nếu kéo liên tục; không kết luận hỏng chỉ từ peak ngắn nhưng phải đo duty/thermal transient/droop. Bảo đảm `Iavg` theo VIN/TA thực và nguồn có transient margin; chưa có trace thì `CONDITIONAL`. Giữ bảy FAIL nhiệt SIM05 V2 và FAIL EN ramp50 ms, không dùng budget DC để đóng chúng. AP2112 dropout max200 mV@300 mA, 400 mV@600 mA theo tr.8; nhãn600 mA không thay giới hạn nhiệt. [C06](../../../hardware/schematic/reset_power_notes/C06_ap2112_thermal_limits.md) · [AP2112](https://www.diodes.com/datasheet/download/AP2112.pdf).

## 2. Inrush: cần đo, chưa có bound max

`Q=Ceff·ΔV`, `Icap=Ceff·ΔV/Δt`, `E=½CeffV²`. Kiểm từ netlist: main tụ trực tiếp3V3 tổng37,0 µF (C3/C4/C7/C8/C9/C11); A1 trực tiếp3V3 thêm10,2 µF (C1/C11/C12). **47,2 µF nominal** chưa bao HS1271 V, CEN/cầu chia và nút nội chip; không phải Ceff đã đo. A1 trực tiếp5V_ANA C4/C5/C9/C10 tổng11,2 µF; C3 bias47 µF, C13/C14 VREF10,1 µF và coupling còn được nạp qua mạch, không được bỏ khỏi startup thực.

Ví dụ `DESIGN_ASSUMPTION` ramp1 ms: 47,2 µF×3,3 V/1 ms=155,76 mA chỉ nạp tụ trực tiếp3V3; cộng DC stress thành271,86 mA khảo sát, chưa bao boot/HS1271 V. 5 V:11,2 µF×5 V/1 ms=56 mA, cộng14,2 thành70,2 mA, vượt CC30 mA. Với headroom dòng30−14,2=15,8 mA, thời gian tối thiểu lý tưởng nạp **chỉ tụ trực tiếp** là3,544 ms; chưa cộng bias/VREF, CC response hoặc tải biến thiên. Không tăng CC để ép khởi động; nếu rail vào CC hoặc POR lặp thì dừng, đo Ceff/inrush rồi review ramp. Không thêm tụ lớn theo trực giác.

Sweep checker dùng C/timing giả định và ghi `DERIVED`; tuyệt đối không đưa các số này vào cột measured. Dòng điện dung clock tính riêng `C·V·f` chỉ khảo sát và có thể đã nằm trong phụ tải2 mA, không tự cộng hai lần. C actual, DMM/scope bandwidth, probe và source output capacitance đều ghi trong run bench.

## 3. FT-2R và đường5V_ANA

Giữ [FT-2R r2](../../../hardware/breadboard/fixture_two_rail.md): CH1 3,30 V vào TP2, cô lập AP2112 VOUT và mọi AA/USB cấp điện; CH2 **5,00 V/30 mA** → J6 → **F1 MF-NSMF020X-2** → **Q2 AO3401A** → J_ANA.8 → A1. Không cấp thẳng5V_ANA để bỏ bảo vệ. DUAL516,1 mA vẫn dưới mức cài CH1550 mA V2, nhưng đây chỉ là dự trù, chưa chứng minh boot không CC. Không đưa CH2 lên550 mA.

Với CH2 tối thiểu4,75 V, dây vòng1 Ω, F1 nóng5 Ω và Q2 0,12 Ω, DC stress14,2 mA cho4,66310 V; bước khảo sát20 mA cho4,6276 V (xấp xỉ đáy mô hình V2 4,628 V). Biên so PCM1808 VCCmin4,50 V còn127,6 mV. F1 cũ15 Ω ở20 mA cho4,4276 V **FAIL** bằng phép tính DC; đáy transient LTspice lịch sử4,430 V **FAIL** là kết quả khác, không thay số. F1 ≤3,5 Ω@25 °C / ≤5 Ω@60 °C; đo tại cọc nguồn và chân ADC dưới tải, không chỉ đo không tải. 20 mA là bước tải thiết kế, không max đã chứng minh. CH2 còn10 mA so bước20 mA cho startup, chưa bảo đảm inrush.

**D-V2-25/26 giữ FAIL:** Q2 không chặn reverse current khi tụ còn điện. D-V2-25 mô hình nguồn lý tưởng≈1,67A; D-V2-26 thêm tụ ra lab100 µF vẫn≈1,59A dù CC30 mA. Năng lượng tụ100 µF@5 V=1,25 mJ có thể xả ngoài vòng CC. Schottky thử còn4,373 V<4,50 V **FAIL**; Zener/bleeder không sửa được. TI LM66100 chỉ là ứng viên `CONDITIONAL`, chưa chọn BOM hoặc chứng minh dual. Giữ tắt nguồn/chờ xả và **TP9<0,5 V trước rút/cắm J6**, kiểm rail cartridge về0 V trước thay bó. J1 AA và J6 lab cùng2P vẫn cần kỹ sư chốt khóa tránh nhầm, nhãn/màu không chữa reverse-current.

## 4. Ripple, hồi dòng, pin và gate

Hai harness có hồi nguồn/tín hiệu riêng về cùng GND main; hai cực âm lab chung tại main theo FT-2R. A1 nối AGND/DGND trở kháng thấp dưới PCM1808 (TI §10.1.2); giữ hồi clock/SD khỏi mic/AFE/VBIAS, đường analog ngắn tại A1. Không tạo khe mass buộc dòng clock vòng qua mic, không dùng shield làm đường hồi duy nhất. Kiểm loop USB/UART/scope trước thu, probe mass ngắn hoặc vi sai thích hợp.

Thêm INMP441 vào B làm thêm dòng chung3V3 và ground-bounce; phải đo rail tại cả mic, VDD/VCC ADC, VBIAS/VREF và PSD raw hai nhánh khi cả hai chạy và khi chỉ chọn một stream. Tắt stream phần mềm không bảo đảm giảm nhiễu nguồn. Dùng chuẩn lab trước thử boost; mục tiêu khảo sát ripple≤1 mVpp cần ghi bandwidth/điểm đo, **không phải PSRR/bound SNR do TI bảo đảm**. PCM1808 SLES177B không cho đường PSRR để suy ripple→noise.

Pin analog/dual `BLOCKED`: giữ MT3608+lọc ở ca2kHz18,786 mVpp so mục tiêu1 mVpp **FAIL**, LC cộng hưởng+7,35dB **FAIL**, ngưỡng4,00 V thiếu biên22/24 ca. Mốc4,05/4,25 V V2 chỉ thử, không tự tăng/chốt cho B. Ước lượng nhánh boost ở VBAT3,8 V/η60–90%:14,2mA5 V cần20,76–31,14 mA vào;20 mA cần29,24–43,86 mA. Cộng với3V3 stress116,1 mA (bỏ qua IQ LDO)≈136,9–147,2 mA DC tại pin; kịch bản TX+20 dBm +20mA5 V≈389,3–404,0 mA, chưa inrush. Đây là `DERIVED`, không là thời lượng pin hoặc ngưỡng dừng mới.

Để đóng gate: scope DC/peak/inrush/CV–CC và nhiệt boot/thu/RF trên cả hai rail; slow-ramp/short-sag/brownout; từng rail mất nguồn/backfeed hai chiều; ringing/timing các đầu nhận; ripple20–2000 Hz và switching; raw/PSD khi B đổi stream; kỹ sư ký GPIO/connector/protection trên SHA main mới. Các mục đó còn `PENDING_HARDWARE`, nguồn mua `PENDING_PROCUREMENT`.
