# SIM02 Rev.D — supervisor rời D30

Entry: `python simulation/ltspice/tools/revd.py self-check`, rồi `python simulation/ltspice/tools/revd.py run`. Mỗi lần tạo run mới tại `E:/PROJECTS/ong_nghe_dien_tu/runs/<ts>_SIM02_revd_discrete/`. Cần Python 3.10, numpy, matplotlib, pymupdf, LTspice 24.0.12 và các input local ghi bên dưới. Không đổi schematic, baseline Rev.B hoặc file trạng thái dùng chung.

## Model và nguồn

| Linh kiện | Model thực dùng | Giới hạn |
|---|---|---|
| TL431ACDR | TI `TL431.lib`, SLVM071B, 29NOV2017, Final2.10. Pin subckt K/A/FDBK; gọi `Xref k 0 feedback TL431` | Model họ TL431 điển hình, không tự mang grade A. Dịch chân feedback bằng nguồn DELTA để khảo sát sai số chuẩn. Không có hàm trôi chuẩn áp theo nhiệt độ. |
| LM393DR | `models/lm393_revd_behavioral.lib`, **behavioral tự dựng** | Gói TI mang tên LM393 hiện chỉ có `.SUBCKT LM2903B`; không dùng model dòng B cho LM393DR. Thời gian 1,3 µs typ tại 5 V không là bảo đảm ở 3,3 V. |
| BAT54S | Model diode hãng Diodes `DI_BAT54S`, một junction | Nối TD → R1,2k → anode, cathode → GOOD. Không phải subckt cả package; pin vật lý theo handoff. Model không là bao Vf/rò worst-case. |
| LM385B-1.2 | Shunt behavioral `I=max(0,(V(k)-1.235-DELTA)/1)` | Trang TI không cung cấp model. Hai case dự phòng chỉ khảo sát danh định, không nghiệm thu grade/nhiệt/thời gian khởi động. |
| Rev.B | Giữ nguyên `tlv803e_behavioral.lib` | So cùng rail với RC-only; không thay kết quả run cũ. Có giới hạn mô hình lúc qua 0,7 V và điện tích C_EN. |

Tệp hãng chỉ lưu local trong `references/vendor_models/` của repo chính, cùng notices nguyên gốc; không commit/relicense model hãng. URL chính hãng: [TL431 product](https://www.ti.com/product/TL431), [SLVM071](https://www.ti.com/lit/zip/slvm071), [LM393 product](https://www.ti.com/product/LM393), [SLCJ016](https://www.ti.com/lit/zip/slcj016), [LM385B product](https://www.ti.com/product/LM385B-1.2), [Diodes model](https://www.diodes.com/spice/download/431/BAT54S.spice.txt). Handoff ghi SHA256; `SIM02_RevD_provenance_20261128.json` local giữ thông tin tải/ZIP CRC và thử URL không thành công.

Chuyển TL431 sang LTspice, ghi từng thay đổi trong `model_port.json` của run:

1. Đọc/ghi CP1252, chuẩn hóa CR trong chuỗi Python; bản `.lib` lưu trên Windows vẫn dùng CRLF. Giữ nội dung copyright/disclaimer và bản byte gốc.
2. E_E23/E_E24/E_E25 dạng `VALUE {{I(Vsense)*gain}}` → H_E23/H_E24/H_E25 với hệ số tương ứng 15,6/10/100 Ω. Đây là phép đổi tương đương nguồn áp phụ thuộc dòng, tránh cảnh báo undefined I(V) của LTspice.
3. DCLAMP `n=0.001` → `n=0.1`. LTspice tự giới hạn về 0,1 ngay cả nếu để nguyên file; ghi rõ đây là **giới hạn port**, chưa xác minh tương đương PSpice. Kết luận không dựa vào việc coi hai model giống hệt nhau. Hai cảnh báo node nội bộ IKA/N16985445 ít kết nối có sẵn trong model TI được giữ và khai báo.

Không đổi VSWITCH/model LM2903B thành LM393 bằng cách đặt lại tên. Model TI TL431 cũ SLOJ174 cũng tải để đối chiếu nguồn; chưa dùng trong suite.

Corner70°C có thể kẹt ở bước thời gian rất nhỏ khi DELTA âm. Đã giữ run thăm dò Normal90s và Gear30s. Bộ chính giới hạn mỗi case70°C ở15s, các case khác90s; timeout ghi một hàng `simulation_completed/BLOCKED`, giữ raw chưa hoàn chỉnh và tiếp tục các case độc lập. Không lấy metric mạch từ raw bị cắt. Hậu kiểm chỉ parse transient đã hoàn tất và vẫn kiểm hash mọi tệp, kể cả raw BLOCKED.

## Mạch và 95 case

Netlist [revd.cir](sim02_en/revd.cir) bám `hardware/handoff/reset_alt_model_params.md`: Rbias220 Ω, RA2k/RB1k, RT8,87k/Rbot3,3k/Rh1M, Rg4,7k, RD47k/CD1µF, Rdis1,2k/BAT54S, R_EN10k, bypass100nF. C_EN DNP được thay bằng ký sinh giả định20pF; hai đối chứng dùng1nF. Không có R13 kéo xuống. RT7,5k và12,5k là hai đầu dải danh định trimmer, chưa cộng dung sai cơ khí/tiếp xúc trimmer. RT8,87k là điểm chỉnh danh định, không mô phỏng quy trình hiệu chuẩn từng mẫu.

- 12 ramp: 0,1/1/10/50/100/500 ms × hai trạng thái OUT khi không kiểm soát.
- Một ramp phi tuyến, tám plateau2,2/2,5/2,8/2,99 V × hai trạng thái OUT; plateau giữ200ms rồi phục hồi.
- 15 dip: rail2,2/2,9/3,02 V ×5/50/200/2000/20000µs, cạnh1µs. Ba power cycle về0V với20µs/1ms/20ms; một load dip200µs và một sụt WROOM so với comparator100mV.
- Bốn nhiễu tam giác quanh3,045/3,073V, biên5/50mV, chu kỳ1ms; đáy rail3,135V và hai đầu trimmer.
- 32 corner phối hợp: RA/RB đối dấu±1%, RT/Rbot đối dấu±1%, Vref±25mV, VOS_A/VOS_B đối dấu±5mV, Ceff±20%; RD/RG/RH/RPU/Rbias/Rdis±1% ghép với dấu C, IB0/250nA. Đây là tập nhạy, **không** là tích Descartes mọi điện trở độc lập.
- Tám stress nhiệt0/70°C: `.temp` tác động phần bán dẫn có hỗ trợ; DELTA±55mV là budget bên ngoài (25mV sai số đầu +5mV dòng +25mV nhiệt), VOS±9mV, IB400nA. Không gọi đây là bao nhiệt vendor. Bộ offset/dòng của datasheet đo ở5V trở lên, chỉ dùng nhạy ở3V3.
- Đối chứng VOL0,7V, ngắt diode xả, C_EN1nF, hai case LM385 danh định và sweep ngưỡng tăng/rơi chậm.

Nguồn `vdd` là rail tại WROOM, nguồn comparator `vcc` tách bằng Vtrace. Case trace_drop đặt comparator cao hơn rail WROOM100mV. Load dip là điện áp áp đặt, không là mô hình AP2112/tải MCU hoặc bằng chứng load regulation. Vrail chỉ đo dòng nhánh rời; hai baseline lấy dòng từ phía trước ampe kế. Dòng bias LM393 đi ra ngõ vào theo dấu bảng TI. Dòng Iq điển hình toàn IC450µA, không nhân đôi lần nữa.

Các dip/noise bắt đầu400ms, STOP750ms. Trước sự kiện, assert kiểm cả ba EN đã≥0,75×VDD tại399ms; không đo khả năng tái reset khi Rev.B còn trong timeout200ms ban đầu. Run thăm dò dùng80ms không được dùng làm bảng so sánh cuối.

LM393 dùng common-mode bảo thủ VCC−2V, chỉ cần **một** ngõ vào hợp lệ theo TI SLCS005AH tr.8 note2. Khi VCC<2V hoặc cả hai input vượt vùng này, LOW=0 cho OUT Hi-Z; LOW=1 cho OUT kéo thấp. Đây là hai giả định để phát hiện phụ thuộc trạng thái không được bảo đảm. Chưa mô tả input TD vượt VCC trong sụt nhanh, hồi phục quá tải hoặc giới hạn sink phụ thuộc VCC. VOL0,13/0,7V là tham số khảo sát, không suy thành bảo đảm tải ở3V3.

## Cách đo và nghiệm thu

Mức **CIRCUIT_SIM**. EN phải giữ dưới0,25×VDD trước khi rail đạt3,0V; dùng0,25×VDD là ranh giới sớm bảo thủ và0,75×VDD cho mức nhả bảo đảm, theo WROOM v1.8 tr.27–28. Margin tính từ lần rail đi lên qua3,0V gần nhất tới cạnh EN đi qua0,25×VDD, yêu cầu≥50µs. Giá trị startup lấy mẫu đầu tiên EN không còn low, độ phân giải tối đa20µs; không dựa vào margin sát biên để đóng thiết kế. Mốc0,7V là miền khảo sát nguồn thấp, không phải bảo đảm LM393 hoạt động từ0,7V.

Margin từ3,0V không tự chứng minh nguồn đã ổn định ở plateau cuối. Handoff kiểm riêng ramp500ms: nếu EN nhả trước khi ramp kết thúc thì điều kiện settling của C04 vẫn chưa đạt, dù thời gian tính từ3,0V dương. Rail áp đặt và comparator behavioral không chứng minh settling AP2112/PDN thật.

`unsafe_en_max` chỉ chấm đoạn startup trước lần rail hợp lệ đầu tiên. Sau một dip, thời gian EN còn high là latency phát hiện/xả, không bị gộp nhầm thành lỗi startup. Reset low chỉ đo **khoảng hoàn chỉnh** dưới0,25×VDD có cả cạnh đầu và cuối; thiếu reset để trống giá trị và FAIL, không dựng số0/PASS. Dip dưới3V dài≥50µs phải tạo low≥50µs trong suite này. Case5µs chỉ ghi nhận vì propagation/overdrive chưa có cận bảo đảm. Không đổi tiêu chí C04; đây là ánh xạ stimulus cụ thể cho reset ngắn. Một ms cuối sau timeout kiểm EN≥0,75×VDD trên rail≥3,135V; sweep chậm kéo dài tới0,8s để Rev.B có đủ200ms phục hồi.

Lệnh `run --boundary` chạy thêm10case: chọn hai biên min/max theo KCL của nhóm32corner R/Vref/offset và nhóm8stress nhiệt, chạy cả sweep chậm2,6–3,3V lẫn plateau3,135V; thêm trim đầu thấp ở sweep chậm và đầu cao tại3,135V. Việc chọn này tìm phản ví dụ cho điều kiện nhả ở đáy rail, không thay thế bao đảm bảo mọi corner. Chạy lại lệnh này vào run mới; bộ này không xuất thêm figure, giữ raw/CSV như bộ chính.

**Giới hạn diode hãng:** IS34,9µA tại TNOM27°C khiến rò ngược mô phỏng xấp xỉ30,49µA ở25°C, trong khi DS11005 Rev.35-2 tr.2 cho IR,max2µA tại VR25V. Không sửa model hãng để làm đẹp kết quả. Thời gian nạp/xả TD và ảnh hưởng nhiệt vì vậy PROVISIONAL; đối chứng bỏ diode cho thấy độ nhạy nhưng cũng bỏ mất đường xả nhanh.

Rev.B còn mang trạng thái undefined dưới0,7V. Bộ kiểm mới nhìn cả điện tích C_EN khi vừa đi vào miền0,7V, có thể thấy spike không được bộ Rev.B cũ đếm. Giữ riêng kết quả72/72 cũ; không suy spike của behavioral thành lỗi đã đo trên TLV803E thật.

Run giữ `.cir/.raw/.log/.csv`, snapshot input/model, `.meas` EN/Iq đối chiếu nội suy raw trong50µV/50µA, metrics có đơn vị và6 PDF một trang +PNG300dpi +PNG render từng PDF. `.tran` max20µs; PWL ramp có21 điểm đồng tuyến, cạnh dip được ghi rõ. Hậu kiểm đọc lại mọi raw, tính lại metric và kiểm hash, rồi so hai run sạch:

Solver cuối dùng **Gear**, reltol1e-4: ở probe, Trapezoidal với EN20pF và nhánh sink chuyển mạch lý tưởng tạo undershoot số tới khoảng−0,93V; Gear trên cold-start/dip/sweep đại diện loại bỏ undershoot đó. Giữ raw probe, không thêm diode kẹp giả để sửa đồ thị. Mỗi topology kiểm ENmin≥−0,3V và EN−VDD≤0,3V; thiếu model pad/clamp ESP32 nên spike lúc rail sụt vẫn là hạn chế mô hình cần đo, không suy thành silicon hỏng. Layout figure dùng lề cố định sau khi phát hiện ylabel sát mép PDF ở run thăm dò; file cuối phải mở lại từng trang.

```powershell
python simulation/ltspice/tools/verify_revd.py <run1> <run2> --output reports/handoff/wave3_sup-discrete-sim_verification.json
```

Self-check bắt thiếu cạnh cuối reset và early-release bằng dữ liệu độc lập. Không dùng assert như bằng chứng mạch đạt; đó là TOOL_CHECK của bộ đo. Chưa có fixture/bench, không HW_PASS, không chốt BOM/reset nguồn thấp hoặc thay schematic.
