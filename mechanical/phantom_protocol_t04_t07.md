# Protocol phantom T04–T07 và G2 r1

Các mức kích, dung sai và tiêu chí thao tác bổ sung dưới đây là **PROVISIONAL**, dùng để duyệt trước đợt đo. Mức cảnh báo 12 dB và mục tiêu SNR 10 dB theo [Phase 1](../docs/01_phase1_sensor_simulation.md) và Wave 3 (`flow/wave3/WAVE3_BRIEF.md`, local). Thử trên phantom theo §1.2 [đề bài](../ong_nghe_dien_tu.md). Với INMP441, kiểm payload 24 bit ở slot trái của I²S Philips, Fs 16 kHz. Cấu hình và ma trận thu A-D, A-A, B2 theo [protocol adapter](acoustic_test_protocol.md). Phân tích G2 trên bản raw đã unpack và bỏ DC, giữ gain chung, tắt AGC và mọi bù EQ trên đường thu. Lọc băng khi tính metric T05/T06.

## Chuẩn bị bàn đo

1. Có G0, T01–T03 hợp lệ, FT-801, mic và adapter đã qua [checklist G0](measurement_checklist.md). Chọn cặp so theo protocol adapter. Chụp ảnh bộ gá với tọa độ và lực, ghi serial PCB, firmware, quy cách bit, và mã của từng phần cơ khí.
2. Gá r1 dùng mặt mềm khoảng 120 × 120 × 20 mm trên tấm kích cứng khoảng 100 × 100 × 3 mm, exciter bắt bên dưới, đế có đệm giảm truyền rung. Ghi kích thước đo, vật liệu/lô, độ cứng nếu có, bọt khí, nhiệt độ, ngày đúc, cách ghép và cao độ. Đánh dấu tâm FT-801, điểm reference sát vành, hướng dây và góc đầu nghe. Cân kiểm lực tổng lên bề mặt bằng cân/load cell, sau khi tì kẹp và đặt dây. Pilot 1/2/3 N, mặc định 2,0 ± 0,1 N ở ma trận chính nếu ổn định. Đặt dây có vòng chùng và cố định trên khung.
3. Drive WAV → interface → ampli cố định gain → exciter. Reference chính là gia tốc pháp tuyến ở cạnh vành bằng accelerometer nhẹ có đáp tuyến tương đối đã biết trong 20–2000 Hz, hoặc vibrometer quy đổi vận tốc tone sang gia tốc bằng `2πf·v_rms`. Đo pilot ở tâm và điểm cạnh vành, dùng cùng drive và vị trí đã đánh dấu, kiểm ảnh hưởng khi gá FT-801 (tâm trống chỉ dùng lập bản đồ khi không tải). Khi thay lực/nguồn hoặc đo lại, kiểm sai khác vị trí và tải. Nếu điểm cạnh vướng mode/nút dao động, đổi vị trí hoặc tấm kích và đo lại. Khi thiếu reference bề mặt có dải/độ bất định đã biết, G2 `BLOCKED`.
4. Thu đồng thời mic/raw, reference và loopback drive an toàn nếu có. Dùng trigger chung hoặc burst đánh dấu đầu/cuối ngoại cửa sổ phân tích. Với hai clock, fit offset và tỷ lệ thời gian từ hai marker, ghi phần dư khi đối chiếu các marker bổ sung; cần ≤10 ms cho đánh giá thời điểm T05/T06. Ghi gain, Fs, bộ lọc phía interface, hiệu chuẩn/serial và tình trạng clipping/dropout. Giữ gain ở đường thu và cấu hình ampli, ghi mức file phát từng tone.

## Xác minh nguồn 20–60 Hz trước T04

1. **Đường phát điện.** Bỏ AGC, EQ, loudness, crossover và HPF tùy chọn. Ở mức thấp, phát 20/30/40/60/100 Hz qua interface/ampli. Đọc loopback hoặc điện áp RMS/cơ bản trên tải phù hợp bằng đầu đo vi sai với ampli ngõ ra cầu. Ghi drive và sai khác ở mỗi tần số so với 100 Hz để khoanh vùng roll-off điện, clipping hoặc bão hòa. Nếu đường phát cố định có lọc, lưu cấu hình và tính giới hạn hành trình trước khi tăng drive.
2. **Loa hoặc subwoofer phát qua không khí.** Đặt reference mic có hiệu chỉnh và đặc tính đã biết tới 20 Hz, trên chân độc lập. Đo ở vị trí truyền kích đã đánh dấu, cùng hướng/góc và khoảng cách thực cho tất cả ca, gồm OFF (ampli bật), từng tone và thêm một vị trí dịch nhẹ để phát hiện nút phòng. Ghi amplitude đã hiệu chỉnh và THD từng tone. Ví dụ UMIK-1 cần file hiệu chỉnh đúng serial/góc. Nếu loa kích phía dưới phantom, đo thêm rung bề mặt trong cấu hình lắp thật theo bước 3. Nếu dùng exciter tiếp xúc, reference mic ngoài gá dùng để định lượng đường âm thoát ra không khí và nhiễu môi trường. [miniDSP UMIK-1](https://www.minidsp.com/products/acoustic-measurement/umik-1?lang=en)
3. **Bề mặt ở điều kiện đo.** Ghi OFF và tone ON tại reference pháp tuyến, gá ở lực đã chọn. Tại từng tần số, chạy hai mức drive cách 6 dB, lặp 100 Hz đầu/cuối. Với cả hai mức cần reference tone ≥15 dB trên nền OFF ở cùng bin/giải điều chế, THD bậc 2–5 ≤10%, không clip/drop, tăng cơ bản ở reference 6 ± 1 dB và drift 100 Hz ≤1 dB. Đo hài bằng fit sine với cùng cửa sổ; `THD = sqrt(sum(A_h²))/A_1`. Nếu mức thấp không đủ SNR hoặc mức cao quá hành trình, đổi dải mức/nguồn, đo lại và lưu ca cũ. Giữ 20–100 Hz cùng nguồn, tấm và phương pháp reference trong ca dùng cho G2.
4. Chọn một **mức danh định chung** `A0` bằng pilot. Với mỗi tần số, tìm khoảng reference RMS đạt kiểm tra ở bước 3, còn headroom cho cả hai kênh. Ghi `A0` trong phần giao của các khoảng, theo m/s² RMS hoặc đơn vị đầu ra đã hiệu chỉnh, cố định trước khi thu chính. Chỉnh amplitude file riêng mỗi tone để reference đạt `A0 ± 1 dB` (tỷ số biên độ), giữ gain chung. Ghi cả `A0`, giá trị thực và drive. Cố gắng dùng một mức chung cho toàn T04. Nếu dải trên không giao với dải 20–100 Hz, có thể báo riêng nhóm trên ở mức khác trong vùng tuyến tính đã đo, kèm mốc 100 Hz hợp lệ cùng nguồn và cùng mức. So cả hai mức tại tần số giao để kiểm tính tuyến tính. Với nguồn thứ hai, chỉ so nhóm có mốc tham chiếu cùng nguồn và ghi rõ bố trí. Khi 20–100 Hz không có mức chung hợp lệ, T04 vùng thấp và G2 `BLOCKED`.

## Ca đo và cách tính

### T04 · Đáp tuyến của cụm đã ghép

- Chạy stepped-sine sweep 20–2000 Hz với ít nhất 20/30/40/60/100/200/500/1000/1600/2000 Hz. Có thể thêm điểm xấp xỉ 1/6 octave để quan sát cộng hưởng. Đo đúng các checkpoint. Mỗi tone giữ tối thiểu 6 s, bỏ ít nhất 2 s đầu và dùng 4 s ổn định. Ghi OFF 4 s trở lên cùng gain, ampli bật và drive bằng 0. Đo 100 Hz trước/sau mỗi lượt. Lặp ≥3 lần tháo–gắn gồm đặt lại ống và đầu nghe, cùng lực, mic, fixture và nút kín. Ghi thứ tự ca, đổi thứ tự sweep giữa các lượt nếu có trôi.
- Fit sin/cos + DC tại tần số drive đo được trên cùng đoạn ổn định của hai kênh. Tính RMS cơ bản từ hai hệ số chia `sqrt(2)`. Bỏ drift dài hạn bằng cửa sổ ổn định, ghi đủ dBFS RMS, THD, SNR tone và giá trị reference. So nền OFF bằng phép fit cùng tần số và độ dài. Với kênh DUT, yêu cầu tone ≥10 dB trên nền ở cùng phép trích cho báo cáo điểm có giá trị. Điểm DUT dưới mức phân giải ghi `BLOCKED` và giữ raw cho chẩn đoán. Khi, ví dụ, nhiều điểm liên tục dưới nền, đo lại ở mức sạch cao hơn và kiểm dấu hiệu trong T05 trước khi ra quyết định.
- Với mỗi lần gá, đặt `K(f)=20log10(A_mic(f)/A_ref(f))` dùng cùng quy ước đơn vị cho mọi tone và reference đã hiệu chỉnh. Đặt `B100` là trung bình dB của hai `K(100)` kẹp lượt. Báo `H_rel(f)=K(f)−B100` dB, quy chiếu danh nghĩa 100 Hz. Mốc 100 không hợp lệ hoặc trôi `K(100)` >1 dB thì cả lượt không đủ điều kiện G2, đo lại và giữ bản gốc. Báo đáp ứng tương đối của **cụm FT-801–ống–adapter–mic theo gia tốc tại điểm reference**, kèm đồ thị chi tiết 20–60 Hz.

### T05 · Đặc trưng S1/S2

- Chọn PCG có quyền sử dụng và annotation S1/S2 hoặc cặp burst tổng hợp có marker. `a0001.wav` đã có metadata nguồn ở [handoff DSP02–03](../reports/handoff/wave2_dsp02-03.md); cần đánh dấu S1/S2 trước khi chọn đoạn. Nếu dùng burst tổng hợp, có thể bắt đầu với hai burst Hann 100 ms, cách tâm 300 ms, lặp chu kỳ 1 s, tần số 40/60 Hz tương ứng. Lưu WAV gốc và file thực phát, Fs gốc/đã đổi, hash, provenance và thời điểm dự kiến. Pilot xác nhận hai cụm tách được trên reference 20–500 Hz. Chốt mức kích broadband RMS của reference trong băng ở cửa sổ ON, ghi giá trị và duy trì trong ±1 dB khi lặp. Báo nguồn tổng hợp là kịch bản phantom.
- Đo ON và OFF cùng độ dài, tối thiểu 15 s hữu ích mỗi trạng thái và ít nhất ba cặp S1/S2 hữu ích mỗi lần gá. Dùng ba lần tháo–gắn. Kiểm marker trên reference sau khi phát, so DUT sau căn đồng bộ và bù trễ đo được. Tối thiểu ba cặp/lần gá có hai đỉnh envelope phân biệt đúng thứ tự, nằm trong cửa sổ ±50 ms quanh marker reference. Dùng RMS trượt 25 ms với cùng thông số cho tất cả ca.
- Tính SNR in-band theo mục dưới. Mục tiêu từng lần gá ≥10 dB và đạt tiêu chí cụm xung. Khi hợp lệ mà thiếu cụm xung hoặc SNR dưới mục tiêu, giữ ca FAIL.

### T06 · Đặc trưng hít/thở

- Chọn WAV hô hấp có marker pha hoặc noise band-pass điều biến biên độ 50–2000 Hz với seed, băng gốc và envelope được lưu. Ví dụ nguồn tổng hợp dùng nhiễu Gaussian seed 441, chu kỳ 4 s gồm nửa sóng sin dương dài 1,5 s cho hít (đỉnh 1), nửa sóng sin dương 2 s cho thở (đỉnh 0,6) và nghỉ 0,5 s. Với mẫu thật dùng native Fs và băng nguồn đủ cho nội dung cần khảo sát tới 2 kHz. Đo khả năng kích 50–2000 Hz bằng reference. Pilot xác nhận dấu mốc chu kỳ trên reference, chốt mức reference RMS in-band và giữ ±1 dB khi lặp. Khi đổi exciter/ampli cho T06, kiểm lại tấm, lực, nền và gain.
- Đo ON/OFF cùng độ dài, tối thiểu 15 s hữu ích và ≥3 chu kỳ hữu ích mỗi lần gá, ba lần tháo–gắn. Dùng envelope RMS trượt 100 ms. Ghi trước marker pha, ngưỡng hoặc cách đọc envelope, so vị trí hai pha và thời lượng trên DUT và reference. Mục tiêu ≥3 chu kỳ/lần gá, đúng thứ tự hít/thở và sai thời điểm chuyển pha ≤10% thời lượng chu kỳ sau căn marker. Lưu WAV và waveform/envelope, nghe đối chiếu cùng scale và ghi nền/lỗi nhiễu, méo, mất pha. Mục tiêu mỗi lần gá SNR ≥10 dB và đạt lặp chu kỳ.

### SNR cho T05/T06

Cắt ổn định ON/OFF cùng độ dài, loại cửa sổ chuyển trạng thái, giữ ampli bật ở OFF. Lọc offline hai đoạn bằng cùng bộ lọc SOS Butterworth bậc prototype 2, zero-phase, cutoff 20–500 Hz cho tim hoặc 50–2000 Hz cho phổi. Lọc trên đoạn có đệm và chỉ đo trong đoạn hữu ích, ghi Fs, SOS, cách lọc, độ dài đệm và cửa sổ. Với `P_on` và `P_noise` là trung bình bình phương, dùng `10log10((P_on−P_noise)/P_noise)` khi `P_on>P_noise>0`. Với ON ≤ OFF trên capture hợp lệ và có tín hiệu hữu ích đã xác nhận trên reference, lưu ca không đạt khả năng tách khỏi nền và ô SNR để trống. Nền bằng 0 hoặc dữ liệu thu hỏng cần xác minh pipeline, trạng thái `BLOCKED`. Lưu cả P_on, P_noise, SNR, đặc trưng đã đánh dấu và từng lần gá.

### T07 · Độ kín, chiều dài và lực

| Phép so | Ca và đối chứng | Giữ cố định |
|---|---|---|
| Kín/rò | L30, nút đặc ↔ nút có lỗ đo được trên tee ngoài. Với B2, thử rò từng port theo protocol adapter. OFF nguồn phantom, loa ngoài OFF rồi ON để định lượng đường nhiễu lọt. Có thể đo thêm OFF với line/amp bypass khi truy nền kỹ thuật. | Hình học nút và mối lắp, lực chọn, mức/phổ và vị trí loa. Đo reference mic tại phantom, cất khỏi tấm, ghi mức và điều kiện khi loa ngoài ON. |
| Chiều dài | L15/L30/L60 với nút đặc. Kiểm ảnh vết lắp, đoạn tự do thật và gập ống. | Cùng vật liệu, ID, barb, mic và lực. |
| Lực tiếp xúc | 1/2/3 N với L30 kín, tối thiểu ghi lực đầu/cuối. Lặp lại ở cấu hình dự kiến chọn nếu khác L30. | Cùng điểm, góc, ống, reference, vị trí dây. |

Luân phiên thứ tự và thu ≥3 lần gá mỗi ca. Mỗi ca thu tối thiểu 20/30/40/60/100 Hz và các checkpoint báo ở T04, ON/OFF tim và phổi theo T05/T06 ở cấu hình cuối hoặc ứng viên. Báo từng `H_rel`, `K(100)` trước chuẩn hóa, mức nhiễu ngoài theo băng 20–500/50–2000 Hz, SNR in-band, lực và sai khác theo cặp lặp. Kiểm nút đặc/nhánh kín bằng đối chứng đáp ứng và nhiễu lọt trên cùng gá. Sàng lọc cấu hình bằng ổn định khi tháo/gắn, nền và khả năng đáp ứng T05/T06. Chạy lại đầy đủ T04–T06 ở cấu hình được chọn và ghi lý do lựa chọn trước G2.

## G2 · Cách ghi độ bất định và đi đến quyết định

Tại mỗi checkpoint 20, 30, 40, 60 Hz, báo từng lần gá và trung bình `mean(H_rel)`. Để mô tả độ ổn định của một lần lắp, dùng SD mẫu `s_gá` của tối thiểu ba lượt làm thành phần lặp. Báo riêng sai số tương đối của hiệu chuẩn reference so với 100 Hz, thay đổi vị trí/tải và phần trôi/cửa sổ/fit còn dư nếu chưa được phản ánh trong SD gá. Chuyển mỗi bound đối xứng `±b` sang `u=b/√3` khi có căn cứ dùng phân bố đều. Hiệu chuẩn chung triệt tiêu khi lấy tỷ số, giữ thành phần sai số phụ thuộc tần số, và ghi covariance nếu biết. Với thành phần độc lập dùng `U = 2·sqrt(s_gá² + sum(u_i²))`; nếu tương quan chưa biết và có thể ảnh hưởng đáng kể, gộp thành phần liên quan theo biên bảo thủ hoặc ghi PROVISIONAL. Báo `mean ± U` theo dB, hệ số phủ 2, từng đầu vào và giới hạn do số lượt ít. Khoảng này mô tả bất định bench sơ bộ. Thành phần quan trọng chưa định lượng được để `BLOCKED` cho quyết định G2.

| Điều kiện | Hành động |
|---|---|
| Thiếu source/reference, mốc 100 Hz lỗi, dữ liệu mất/clip hoặc độ bất định thiếu | `BLOCKED` theo nguyên nhân. Khắc phục rồi đo lại. |
| Có checkpoint với cận trên `mean + U < −12 dB` | Cảnh báo suy hao rõ. Kiểm nguồn, lực, rò/lỗ âm, I²S, rồi đo lại T04–T06. |
| Khoảng chạm/cắt −12 dB | `PROVISIONAL`, thử tăng số lượt gá, giảm bất định hoặc đo lại nguồn trước khi đóng gate. |
| Cả bốn điểm có cận dưới `mean − U > −12 dB`, T05/T06 đạt lặp và SNR | Đề xuất đóng G2 cho cấu hình đã đo, kèm độ bất định và giới hạn áp dụng. |
| Cảnh báo T04 hoặc T05/T06 không đạt lặp lại sau kiểm tra và retest hợp lệ | Báo G2 mở, trình coordinator kết quả theo từng ID và giữ đúng bộ INMP441 + ICS-40730. |

Ghi mức kích danh định và thực của mọi ca, khác biệt giữa nguồn/phần cứng, và cách xác định cận. Dùng kết quả bench trên phantom để ra quyết định kỹ thuật nội bộ.

## Lưu dữ liệu

Tạo thư mục mới `E:/PROJECTS/ong_nghe_dien_tu/runs/<yyyymmddThhmmssZ>_<test_id>_<case>/`. Lưu WAV kích gốc/thực phát, raw DUT, WAV DUT/reference, nguồn OFF, marker, hiệu chuẩn theo serial, ảnh và bảng số đo fixture. Giữ capture gốc theo [quy cách đầu ra](../docs/02_output_contract.md). Lưu mã phiên bản, lệnh, inputs/outputs SHA256, cửa sổ/fit, gain, cấu hình và `manifest.json`. Xuất `metrics.csv` có `metric,case,value,unit,limit,status,source_file` và CSV checkpoint theo tần số/lần gá có drive, A_ref, A_mic, SNR/THD, `K`, `H_rel`, lý do cờ và thành phần bất định. Báo bằng chứng đo phantom là `BENCH_MEASURED` (HARDWARE_TEST theo cách gọi Wave 3) khi có dữ liệu thật.
