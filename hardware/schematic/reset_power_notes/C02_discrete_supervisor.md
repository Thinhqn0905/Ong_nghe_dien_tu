> **HISTORY — không dùng.** Phương án này bị loại theo D35 (2026-11-28); giữ làm bằng chứng FAIL.

# C02 Rev.D — điều kiện dùng TL431ACDR + LM393DR

**PROVISIONAL, chưa chốt BOM/PCB.** Giữ đấu nối trong `hardware/handoff/reset_alt_model_params.md` và D30. Gói này chỉ mô phỏng, không sửa schematic. Kết quả và run ở [handoff](../../../reports/handoff/wave3_sup-discrete-sim.md); quy tắc model ở [REVD](../../../simulation/ltspice/REVD.md).

Hai điểm độc lập phải được xử lý trước khi coi mạch là supervisor: trạng thái EN không được bảo đảm khi comparator/chuẩn áp thiếu nguồn; và năng lượng trên tụ TD1µF làm nhánh phát hiện sụt ngắn chậm. Một mẫu chỉnh đúng ngưỡng tại25°C chưa giải quyết hai điểm này.

## Giá trị giữ làm mẫu thử

Rbias220Ω; TL431 REF nối K; RA2k/RB1k; RT7,5k +trimmer5k, điểm danh định8,87k; Rbot3,3k/Rh1M; Rg4,7k; RD47k/CD1µF; Rdis1,2k và một junction BAT54S theo chiều TD→GOOD; R_EN10k; bypass LM393100nF; R13 DNP, C_EN DNP. Các R cố định khảo sát±1%, CD hiệu dụng0,8–1,2µF. Ký sinh EN20pF là giả định; thêm1nF chỉ là đối chứng.

Pin LM393 SOIC8: 8VCC/4GND, A:3IN+/2IN−/1OUT, B:5IN+/6IN−/7OUT. Pin TL431 SOIC8:1K/8REF,2/3/6/7A,4/5NC. Model dùng thứ tự chân K/A/FDBK, không lấy thứ tự chân subckt làm số pad. BAT54S: một diode pin1 anode→pin3 cathode, pin2NC theo handoff; phải đo cực trên mẫu. Nút RESET tay kéo EN trực tiếp, không khởi động lại timer nếu rail không tụt.

## Không giảm Rdis hoặc tăng C_EN để chốt nhanh

Ước lượng độc lập với TD ban đầu3,3V, đích0,832V, CD1µF: cần lấy đi `Q=C×ΔV≈2,47µC`. Nếu dành trọn4mA sink của budget LM393 cho tụ, đã cần ít nhất617µs; thực tế còn dòng Rg và trễ comparator. Đây là giới hạn điện tích đơn giản, chưa là bao động được bảo đảm. Nó dài hơn nhiều so với sụt50/200µs trong C03.

Với VOL_A≈0,13V và Vf≈0,2V, Rdis1,2k cho `t≈Rdis×CD×ln[(3,3−0,33)/(0,832−0,33)]≈2,13ms`. Muốn≤50µs chỉ bằng giảm Rdis, công thức đòi Rdis khoảng28Ω hoặc thấp hơn sau khi trừ propagation. Dòng đỉnh khi đó khoảng106mA; vượt xa budget4mA và không có bảo đảm LM393 phù hợp. Vì vậy **không đề xuất lắp Rdis≈28Ω**.

Giảm CD xuống vài chục nF có thể tăng tốc xả, nhưng muốn giữ thời gian nhả vài ms phải tăng RD tương ứng. Bias LM393 và rò diode khi đó chi phối TD; không được giữ nguyên kết luận delay từ RC lý tưởng. Riêng model Diodes BAT54S đang cho dòng rò ngược lớn hơn số datasheet, nên không dùng nó để chốt một bộ R/C mới.

C_EN1nF không tự tạo bảo đảm giữ EN với ramp500ms và OUT Hi-Z. Tăng lên1µF lại làm cạnh assert chậm, đúng rủi ro đã thấy ở Rev.B. Không đổi C_EN để che thiếu bảo đảm low-VCC.

## Đề xuất cho review phần cứng

1. Giữ trạng thái thử nghiệm; đo đồng thời rail WROOM/K/VREF/GOOD/TD/EN, đặc biệt khi giữ rail2,2–2,99V, ramp chậm và power cycle nhanh. Không coi LOW=1 của behavioral là thuộc tính đã xác minh của LM393DR.
2. Review đường assert nhanh đi thẳng từ detector tới EN, tách khỏi phần tích trữ thời gian nhả; đánh giá cơ chế giữ reset đủ50µs và POR nguồn thấp. Đây là **đề xuất**, chưa thay topology/mua IC hay sửa schematic trong gói này. Chỉ chỉnh R/C sau khi cơ chế đã đáp ứng ngưỡng, low-VCC và khả năng sink.
3. Đối chiếu model BAT54S với phép đo rò/Vf của đúng lô; tìm hoặc xin TI model đúng LM393DR. File tải từ trang LM393 hiện mang LM2903B, không đổi tên để dùng.
4. Chỉnh mỗi mẫu Vfall≈3,045V ở25°C rồi đo Vrise, nhiệt0–70°C, timeout và độ rộng reset với sụt5/50/200µs/2/20ms. Giữ chuẩn hóa±50µs và VIL/VIH từ WROOM; nguồn thực tại module mới là rail quyết định.

Không có căn cứ trong mô phỏng này để đổi nguồn3×AA/AP2112, MCU, cảm biến hoặc mở BLE. STATUS/DECISIONS do coordinator cập nhật theo handoff.
