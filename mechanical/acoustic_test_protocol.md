# A/B hai cartridge V2 trên phantom · G1–G4

Áp dụng [bench package](../hardware/breadboard/README.md) và [phiếu đo](../hardware/breadboard/phieu_do.md). Chờ G0, xác minh điện độc lập và reference dải thấp. Dùng FT-801 nguyên bản ở mode diaphragm, đánh dấu vị trí/góc, gá lực đo được, đỡ adapter và dây riêng. Ghi tiếng ồn nền, nhiệt độ, drive, reference (MPN, dải, calibration, vị trí và bất định), lịch sử mẫu, nguồn và revision phần mềm. Chỉ thử trên phantom khi đang nối USB hoặc thiết bị lab.

| Gate | Thao tác | Kết quả cần lưu |
|---|---|---|
| G1 | Chốt lực và vị trí trước khi A/B. Kiểm reference khả dụng tới 20 Hz và lặp lại ở L30. Kiểm lỗ/thử kín bằng nắp giả ngoài PCB, đo rò âm khi lắp và kiểm uốn/kéo dây. Dùng tee ngoài bịt hoặc lỗ hở chuẩn để kiểm độ nhạy phép phát hiện rò | Ảnh/vạch độ ngập, trace reference và đối chứng, số đo lực/hình học. Bản ghi từng lần tháo lắp. Reference không đủ dải → đánh dấu điểm thiếu. Chỉ báo relative repeatability có điều kiện |
| G2 | Kín: so hai cartridge với ống 15/30/60 mm cùng lô và mỗi điều kiện ≥3 lần tháo/lắp nếu khả thi. Luân phiên AB/BA trong từng block, tái kiểm lỗ/kín và reference mỗi lần, tắt nguồn khi đổi. Tone 20/30/40/60/100/500/1000/2000 Hz. Lưu 100 Hz cùng mỗi lượt. Đo nhiễu/overload với gain 1×/10×/20×/40× khi topology cho phép. Chốt gain và đo lại gain thực cho từng tần số | Raw độ phân giải gốc + PCM16, đáp tuyến relative tại 100 Hz, transfer tuyệt đối nếu reference đã hiệu chuẩn, năng lượng 20–60 Hz, độ phân tán và bất định. Ghi khác biệt cavity và độ dày PCB. Phân tích theo cả cụm |
| G3 | Phát S1/S2 và chu kỳ phổi từ nguồn tổng hợp hoặc recording có quyền dùng. Từng cartridge thu ON/OFF cùng khung thời lượng/gain. Đo thêm ca không chạm và ca cọ dây/đổi lực có thao tác lặp lại. Dùng chung cấu hình DSP tim 20–500 Hz/phổi 50–2000 Hz | Raw + PCM16 + DSP WAV, SNR từng band, độ lặp đặc trưng, clipping, số sample rơi, mức handling/noise input-referred nếu hiệu chuẩn được. Lưu file stimulus/hash và giấy phép |
| G4 | Cân nhắc đáp tuyến/độ lặp, headroom, noise, ease-of-use, công suất, khả năng mua ICS-40730 và dung sai lắp | Ghi cấu hình đề nghị, mẫu bằng chứng, trade-off và blocker. Thiếu đo → PENDING_HARDWARE, phần cần procurement → PENDING_PROCUREMENT |

Khi có reference RMS `R(f)` và gain điện tử `G(f)` đã hiệu chuẩn cùng thang tham chiếu, lấy `H(f) = RMS_output(f)/(G(f) × R(f))`, với thang output quy đổi theo đường thu từng nhánh. Với INMP441, raw FS dùng thang chung đã xác minh, đường gain nội mic thuộc đáp ứng cần đo. Nhánh analog quy đổi PCM sang volt tại ADC bằng điện áp kích đã đo, chia gain AFE đã kiểm. Muốn so tuyệt đối giữa hai nhánh cần thêm hiệu chuẩn acoustic về đơn vị chung (ví dụ đo từng nhánh bằng cùng coupler đã định chuẩn). Giữ đường cong `20 log10[H(f)/H(100 Hz)]` riêng cho mỗi nhánh để đọc roll-off và báo chênh theo cặp. Reference thiếu, drift, clipping, quá gần nền hoặc mất mẫu thì ghi nguyên nhân/tệp, bỏ khỏi phép suy luận tương ứng. Gộp bất định reference/gain/độ lặp và sai khác hình học khi báo chênh. Chênh trong bất định là chưa phân biệt được. Mốc digital −12 dB so với 100 Hz là checkpoint PROVISIONAL từ V1. Đích analog cải thiện 20–60 Hz sau hiệu chuẩn, chưa đặt mức thắng cố định.

Tính SNR band bằng `10 log10[(P_ON − P_OFF)/P_OFF]` với cùng filter, thời lượng, gain và `P_ON > P_OFF > 0`. Khi sai điều kiện, ghi BLOCKED cho phép ước lượng và giữ raw. So hình dạng và năng lượng qua các lượt, dùng cùng thang và cùng pipeline. Giữ lỗi và metadata calibration trong run, không ghi đè.

---

﻿# Thử âm adapter V1 trên phantom · T04–T07

Dùng [protocol r1](phantom_protocol_t04_t07.md) cho chuẩn nguồn, thao tác đo, phân tích, bất định và G2. T07 r1 mô tả cửa rò trên thân OpenSCAD. Với V1 FreeCAD, đặt cửa rò thử trên tee ngoài. Giữ đầu nghe, màng, shaft và mối nối PVC nguyên bản trong toàn bộ phép so. Tình trạng **BLOCKED** cho đến khi có mẫu, phantom, reference và T01–T03 hợp lệ.

## Ma trận so sánh

| Phép so | Cấu hình | Cách cô lập biến |
|---|---|---|
| Kín / rò có chủ đích | Cùng thân V1 tại L30, dùng cùng tee đặt trước barb. Ca K bịt nhánh phụ; ca R lắp nút có lỗ thông khí đo được bằng chốt. Ghi thể tích nhánh, chiều dài hữu hiệu và vị trí tee. | Giữ cả tee, độ ngập, thể tích nút phía trong đến miệng lỗ, tuyến PVC, đầu nghe, mic, mức kích, lực và gain như nhau. Lặp thứ tự K–R/R–K. |
| Có / không có thân V1 | Dùng cùng mic và cùng đoạn PVC L30. Ca A dùng thân V1 đã kiểm kín. Ca B dùng gá đối chứng tối giản, đưa đầu cắt PVC vào sát PCB qua vòng gioăng phẳng và giữ bằng gá độc lập; đo khe, độ nén, tỳ phẳng, độ kín, lòng thông và thể tích tương đương của đường ghép đối chứng. | Giữ tâm và hướng PCB, lực FT‑801, gain, đoạn ống hữu hiệu và reference. Báo chênh transfer của hai cách ghép theo cặp và ghi sai khác hình học. Nếu gá đối chứng chưa kín hoặc port che, phép so B là **BLOCKED**. Có thể thu một ca mic trần cạnh phantom để truy đường truyền qua không khí, báo riêng điều kiện và vị trí. |
| Ba chiều dài | L15, L30, L60 danh nghĩa, đoạn thẳng PVC cùng lô trước nhánh Y, cùng đầu nghe, barb và PCB. Đo chiều dài tự do thực sau khi ngập. Nếu L15 gập/kéo shaft, thay bằng mức thứ ba lắp được và ghi số đo. | Bỏ tee ở cả ba nhóm hoặc giữ cùng tee bịt ở cả ba. Chiều dài hữu hiệu và bán kính uốn được ghi cho từng lần gá. Có thể đo thêm ống Y‑05 nguyên chiều dài với nhánh/cửa cuối xác định, ghi rõ tải âm. |
| Lực | Pilot 1/2/3 N tại L30 kín theo r1. | Giữ vị trí tâm, góc, duct, hướng dây và điểm đo reference. Chốt lực trước khi so chính. |

## Thu, tính và quy điểm rò

1. Giữ Fs 16 kHz, raw I²S đã xác nhận packing, cùng gain và mic. Đánh dấu vị trí reference gia tốc, đồng bộ với DUT và thu drive loopback nếu có. Đo hai mức drive cách 6 dB và kiểm tuyến tính/nền/THD theo r1, đặc biệt 20–60 Hz. Nếu mức kích hợp lệ thiếu ở một checkpoint, ghi **BLOCKED** và lưu raw.
2. T04 chạy stepped sweep 20–2000 Hz với tối thiểu 20/30/40/60/100/200/500/1000/1600/2000 Hz, 100 Hz đầu/cuối. Mỗi lần tháo–gắn ≥3 lượt mỗi cấu hình, điều kiện và thứ tự ghi đầy đủ. Báo `K(f) = 20 log10(A_mic/A_ref)` theo đơn vị kênh đã hiệu chỉnh và `H_rel = K(f) − B100` theo dB. Báo `K(100)` và chênh `K_A−K_B` trước chuẩn hóa để thấy suy hao chung mà chuẩn hóa riêng có thể triệt. Giữ cùng nguồn, gain, điều kiện phân tích và so độ phân tán/cận bất định theo r1.
3. T07 thu source OFF (ampli bật) với loa ngoài OFF rồi ON, giữ vị trí, mức loa và mic reference của loa. Báo mức nhiễu lọt và chênh K/R trong hai băng 20–500 và 50–2000 Hz. Nếu ca K gần ca R trong giới hạn lặp, soi vết ép vòng, mối PVC, đáy lỗ, đường in và truyền rung qua gá/dây lần lượt. Ghi lại ca lỗi và cấu hình sửa.
4. T05/T06 ở các cấu hình ứng viên và cấu hình chốt, dùng nguồn có marker S1/S2 hoặc pha hô hấp, ≥3 lượt tháo–gắn và ON/OFF cùng gain, băng và thời lượng. Báo SNR với `10 log10((P_on−P_noise)/P_noise)` khi miền hợp lệ, so S1/S2 và chu kỳ/envelope theo r1. Mục tiêu nội bộ 10 dB mỗi lần gá. Theo r1, tại 20/30/40/60 Hz, cận trên dưới −12 dB so 100 Hz là cảnh báo suy hao. Trường hợp cắt ngưỡng cần xem lại bất định. Tập hợp T04–T06 đã đo cho G2.
5. Mỗi lần chạy dùng thư mục run mới. Lưu WAV kích, raw DUT, reference/hiệu chuẩn, ảnh gá, nguồn ON/OFF, lực, chiều dài, nhanh/chậm của lần lắp, cờ clip/drop, firmware, cấu hình, `manifest.json` và SHA256 theo [quy cách](../docs/02_output_contract.md). Lưu mọi ca FAIL và ghi lý do nếu chạy lại.

## Ước tính từ CAD

Với đường kính lỗ thân 1,6 mm, chiều dài lỗ tới đáy hốc 9,75 mm, vùng trong vòng gioăng Ø2,0 × 1,10 mm, thể tích trước PCB là khoảng **23,06 mm³**, gồm **19,60 mm³** lỗ thân và **3,46 mm³** trước miệng PCB. Lỗ breakout thêm khoảng **0,80 mm³** trong preview, báo riêng. Các giá trị là DERIVED từ hình học nominal. Khi đổi CAD, đọc số mới từ run.

- Helmholtz lý tưởng với cổ là đoạn lỗ thân, `A=πd²/4`, `L_eff=9,75+0,85d` mm (hiệu chỉnh tổng hai đầu theo mô hình gần đúng), `V=3,46 mm³`, `c=343 m/s`. Công thức `f_H=c/(2π)·sqrt(A/(L_eff·V))` dùng các đại lượng cùng hệ đơn vị. Ước tính khoảng **12,5 kHz**, ngoài dải 20–2000 Hz khi chỉ xét hốc nhỏ. Thể tích buồng màng, đường ống và trở kháng mic được bỏ khỏi xấp xỉ này.
- Dùng `f≈c/(4L)` để sàng lọc khả năng mode đường ống với một đầu lý tưởng kín, một đầu lý tưởng hở, `L≈L_tự_do+10,85 mm`. L15/L30/L60 cho khoảng **3317/2099/1210 Hz**. So với dải 20–2000 Hz, L60 có mode ước tính trong dải và L30 gần biên trên. Thay L bằng 600 mm danh nghĩa cộng đoạn adapter cho cỡ **140 Hz** như một mốc nhạy theo độ dài nếu đường ống là một nhánh thẳng lý tưởng. FT‑801 có nhánh Y, tải màng và đoạn ngập, nên mốc 140 Hz cần đối chiếu với bố trí thực nếu khảo sát ống dài. Độ mềm PVC, độ kín, thay đổi tiết diện, tổn hao nhớt–nhiệt và tải hai đầu có thể dịch hoặc làm tắt đỉnh. So sánh độ dài và mức rò bằng T04/T07 qua reference.
