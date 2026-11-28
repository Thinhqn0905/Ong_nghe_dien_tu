# V2 · Quyết định dành cho owner

**Chốt trước** · Khởi động G0 digital, hỏi giảng viên để chọn host và chọn **C** cho ICS-40730. Lấy chuẩn analog từ nguồn lab. Snapshot `v2/dual-path` tại `a456b0e`, 29/11/2026. Xác nhận giá khi đặt.

## Việc cần chốt để bắt đầu

**1. Mua ICS-40730 đợt này?** Chi phí dưới đây cho đường mic và gá/lắp.

| Chọn | Chi phí, thời gian và rủi ro |
|---|---|
| A · JLC VN, IC lẻ | 612–732 nghìn đ trước VAT/chênh báo giá. Giao niêm yết 2–3 tuần rồi lắp. Cần truy lô, điều khoản hàng lỗi và xác nhận hàn bottom-port. |
| B · WIN SOURCE | 1,606–1,726 triệu đ + cước và thuế/phí. MOQ 7, ETA VN chưa rõ, tổng dự án có thể vượt trần 3 triệu đ. |
| **C · Hoãn mua** | **0 đ thêm** cho mic/carrier/lắp. Digital và mô hình analog tiếp tục. Bench A/B analog chưa có ETA, tồn EOL có thể giảm. |
| D · Flex DigiKey | 899–969 nghìn đ + cước và thuế/phí. Mic hàn sẵn, cần gá riêng. ETA và khả năng giao đúng SKU về VN chưa xác nhận. |

**Khuyến nghị C** vì chưa xác minh lô, giá giao đủ và cách lắp. Mở lại khi có cả ba và có nhu cầu bench. [Tờ trình:13–20](sourcing/procurement_decision.md#L13-L20)

**2. Khởi động G0 digital ngay?** A · Gom phần thiếu, dự toán **0,67–1,32 triệu đ** cho một setup tùy host, mượn dụng cụ và mở D-B01/02. B · Chờ gom trọn giỏ, dời lịch chạy đến lúc đủ hàng. **Chọn A**, kiểm tồn, giá giao và đồ mượn trước khi đặt. Rủi ro là giá thực tế và dụng cụ còn thiếu. [Giỏ G0:7–15](sourcing/g0_shopping_list.md#L7-L15) · [Dự toán:57–63](sourcing/g0_shopping_list.md#L57-L63)

**3. Chọn host lab nào?** A · Mượn DevKit N8R8 được phép, host **0 đ**. B · Mua board ProE **400 nghìn đ** theo hồ sơ, chờ duyệt nguồn ngoài CSV và xác minh biến thể/giá giao. C · Fixture WROOM N8R8 hàn, toàn setup **0,98–1,32 triệu đ**, thêm công hàn và kiểm nguồn/nạp. **Chọn A nếu được phép, C nếu DevKit bị cấm.** [Host:17–31](sourcing/g0_shopping_list.md#L17-L31) · [Tổng:59–61](sourcing/g0_shopping_list.md#L59-L61)

**4. Học phần cho thử từng nhánh hay đòi thêm/thu đồng thời?** A · Xác nhận hai nhánh thử lần lượt, giữ kế hoạch hiện tại. B · Nếu đòi số lượng khác hoặc đồng thời, đánh giá lại phạm vi, ngân sách và lịch. **Hỏi giảng viên ngay** về số mic, đồng thời, DevKit và module/carrier ADC, op-amp, ICS để tránh mua sai quy định. `PENDING_INSTRUCTOR_CONFIRMATION`. [Master:31–35](MASTER_PROMPT_V2.md#L31-L35) · [V2-07:15](../../hardware/handoff/14_OPEN_ISSUES.md#L15)

## Việc chỉ chốt khi có thêm bằng chứng

**5. Cấp 5 V analog thế nào?** A · Nguồn lab **3,30 V + 5,00 V** khi có fixture đã kiểm. B · Thử MT3608 + LC damping trên pin, còn công đo và chi phí chưa chốt. **Chọn A để lấy chuẩn.** MT3608 `CONDITIONAL`, ripple mô hình 18,8 mVpp vượt mục tiêu 1 mVpp. [D-V2-10:54](../../decisions/DECISIONS.md#L54) · [Review fixture:14](../../reports/review/v2_hw_review_by_D.md#L14)

**Nguồn mua F1 theo D-V2-16.** Main dùng Bourns MF-NSMF020X-2 1206. Owner xét ngoại lệ LCSC C210358 và báo giá giao VN. RXEF050 THT từ IC Đây Rồi là dự phòng cho fixture rời sau xác minh hãng/lô. CH2 giữ 5,00 V / 30 mA. `PENDING_PROCUREMENT` và `PENDING_HARDWARE`. [Hồ sơ F1](power/f1_selection.md)

**6. Đặt ngưỡng pin analog bao nhiêu?** A · Chờ trace, thử **4,05 V** ở bước 150 mA và **4,25 V** ở góc TX +20 dBm. B · Áp sớm một mốc, có thể dừng sớm hoặc thiếu biên, rồi phải sửa firmware. **Chọn A**, chốt ngưỡng/hysteresis sau đo. Digital giữ D31 dừng dưới **4,0 V**. [Ngân sách nguồn:17–18](../../hardware/handoff/09_power_budget.md#L17-L18)

**7. Giữ ADC nào?** A · Giữ A1 (MCP6022 + PCM1808) `CONDITIONAL`, chờ A-B01–03. B · Nếu PCM1808 thất bại có hồ sơ, owner xác nhận carrier và cân nhắc PCM1861DBT, dự trù **217–307 nghìn đ** + cước/thuế, thêm thời gian làm fixture và kiểm clock/rail. **Chọn A**, kích hoạt B theo kết quả đo và báo giá. [Điều khoản ADC:29–35](sourcing/procurement_decision.md#L29-L35)

**8. Duyệt seed MCP6002 đối chứng?** A · Giữ `PENDING_PROCUREMENT`, kiểm SKU/giá/giao khi cần so. B · Duyệt nguồn khi có báo giá đúng MCP6002T-E/SN. **Chọn A**, vì listing nhiều biến thể và A1 dùng MCP6022. Chi phí, ETA chờ báo giá. [Audit:79](sourcing/citation_audit.md#L79) · [Cập nhật:7](MASTER_PROMPT_V2.md#L7)

**9. Duyệt tiêu chí bench analog?** A · Duyệt trước đo các mốc đề xuất 2,00 Vpp, tuyến tính 0,25 dB và DC tuyệt đối 0,05 FS. B · Điều chỉnh sau khi rà fixture, ghi tiêu chí trước khi lấy dữ liệu. **Chọn A nếu fixture hỗ trợ**, để có tiêu chí thống nhất. Có thể chạy A-B01/02 khi có phần điện, A-B03 chờ mic/carrier. [Bench A1:42–55](../../reports/handoff/v2_w3-bench-analog.md#L42-L55)

**10. Chọn gá và cấu hình demo/PCB lúc nào?** A · Chốt theo G0 fit/kín và G1–G3, rồi review G4 với kỹ sư. B · Demo digital nếu analog còn kẹt và digital đã qua phép đo. **Chọn A để chốt thiết kế, dùng B nếu cần demo sớm.** Chi phí/lịch làm lại gá còn phụ thuộc mẫu và phép đo. [Master:318–320](MASTER_PROMPT_V2.md#L318-L320) · [Bench:13–14](../../hardware/handoff/13_bench_phantom_test.md#L13-L14)

## Trạng thái gate

| Gate | Trạng thái và mức bằng chứng |
|---|---|
| A | `HANDOFF_READY` cho tra cứu datasheet/EOL. Analog `PENDING_PROCUREMENT`. [Sourcing:37–40](../../reports/handoff/v2_w1-sourcing.md#L37-L40) |
| B | `MODEL_SIM` A/B và `SYNTHETIC_TEST` hồi quy, chờ đo. [DSP:55–58](../../reports/handoff/v2_w2-fix-s05.md#L55-L58) |
| C1 | `CONDITIONAL` A1. `MODEL_SIM`, KiCad/netlist đã kiểm, main/fixture và bench còn mở. [Đối chiếu:3](xcheck/compare_c1.md#L3) · [KiCad:62–66](../../reports/handoff/v2_w2-sch-analog-fix.md#L62-L66) · [Review:14](../../reports/review/v2_hw_review_by_D.md#L14) |
| D | `FIRMWARE_BUILD` hai preset, `SYNTHETIC_TEST` trên host, chờ rail/LA/raw thật. [Điểm mở:14](../../hardware/handoff/14_OPEN_ISSUES.md#L14) |
| E | `CONDITIONAL`, `DESIGN_ASSUMPTION` và kiểm CAD danh nghĩa. Fit/kín chờ mẫu. [CAD:53](../../reports/handoff/v2_w2-cad-connector.md#L53) |
| G0 | `PENDING_HARDWARE`, chờ ảnh/đo mẫu. Analog còn `PENDING_PROCUREMENT`. [Bench:7](../../hardware/handoff/13_bench_phantom_test.md#L7) |
| G1 | `PENDING_HARDWARE`, chờ gá kín, nguồn kích và độ lặp. [Master:296](MASTER_PROMPT_V2.md#L296) |
| G2 | `PENDING_HARDWARE`, chờ đáp tuyến A/B hiệu chuẩn và độ bất định. [Master:297](MASTER_PROMPT_V2.md#L297) |
| G3 | `PENDING_HARDWARE`, chờ raw/DSP tim phổi, SNR, clip/drop và độ lặp. [Master:298](MASTER_PROMPT_V2.md#L298) |
| G4 | `PENDING_HARDWARE`, chờ dữ liệu đo để chọn cấu hình. [Master:299](MASTER_PROMPT_V2.md#L299) |
