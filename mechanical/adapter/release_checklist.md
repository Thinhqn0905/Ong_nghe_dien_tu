# Checklist phát hành cơ khí V3 · M-W2 chuẩn bị in

Các bằng chứng run nằm tại `E:/PROJECTS/ong_nghe_dien_tu/runs/`. MG2 và MG3 cập nhật theo gói CAD M-W3 và mô hình M-W2. Cột reviewer ghi vai trò cần xác nhận trước khi chuyển gate. [Spec §13](../../docs/design/MASTER_PROMPT_MECH_V3.md#13-gate-và-tiêu-chí-dừng)

| Gate | Điều kiện / bằng chứng | Trạng thái và phạm vi | Reviewer |
|---|---|---|---|
| MG0 | Audit baseline, regression V2 184/184. `20261129T012925Z_M0_V2_recheck/results.json`. [Audit](audit_baseline.md) | **TOOL_CHECK** · CAD V2 đối chiếu hình học. | Coordinator M-W0 |
| MG1 | ADR một main, A/B hai harness, dual ICD review. [Quyết định](design_decisions.md) · [ICD](../../docs/design/electrical/dual_icd.md) · [FW](../../docs/design/fw/dual_capture_feasibility.md) | **CONDITIONAL_ELECTRICAL** · Review codex-C/D, GPIO DIN2, main revision và clock/nguồn còn mở. | Codex-C/D và kỹ sư |
| MG2 | Ba assembly A-D/A-A/B2, sweep, đối chứng lỗi, STEP/STL và hình. [Bàn giao M-W3](../../reports/handoff/v3_m3-cad-fix.md) · [Manifest](manifest.json) | **CAD_PREVIEW_READY** · 512 phép kiểm độc lập đạt trên mỗi lượt export nominal. G0 và coupon theo MG4–MG5. | Codex-E, checker của codex-A |
| MG3 | L/A/V A/B kiểm độc lập, mô hình theo CAD nominal M-W2 và đối chiếu MATLAB. [Bàn giao âm học](../../reports/handoff/v3_m2-acoustic.md) · [Đối chiếu L/A/V M-W3](manifest.json) | **MODEL_SIM** · B2 mặc định. Kết quả dùng sàng lọc trong dải giả định về PVC, tải và rò. | Coordinator, reviewer số liệu |
| MG4 | G0 M0-01…10, ảnh/thước/độ phân giải, carrier/A1/main và hai harness. [Phiếu đo](measurements_template.csv) · [Hướng dẫn](measurement_guide.md) | **PENDING_HARDWARE** · Cột đo thật còn trống. | Owner và kỹ sư |
| MG5 | Coupon thật đạt fit PVC/lỗ/thành/gioăng/kẹp và kiểm đường đùn. [Đặc tả](print_specification.md) · [RFQ](print_shop_rfq.md) | **PENDING_COUPON** · Chờ số đo G0, owner duyệt chi phí, coupon thực và biên bản. | Owner, xưởng và reviewer cơ khí |
| MG6 | CAD cập nhật G0/coupon, STEP/STL/source đúng revision, preview slicer và xưởng xác nhận. [Đặc tả](print_specification.md) · [Điểm mở](OPEN_ISSUES.md) | **BLOCKED** · Cần MG4–MG5 và xác nhận khả năng in của xưởng trên revision đã cập nhật. | Codex-E, reviewer cơ khí, xưởng |
| MG7 | Lắp/rò/phantom theo T04–T07, B qua gate điện, raw dual USB và marker. [Protocol](../acoustic_test_protocol.md) · [FW](../../docs/design/fw/dual_capture_feasibility.md) | **PENDING_HARDWARE** · Chờ mẫu thật, wiring, nguồn/clock và bench. | Owner, kỹ sư và người đo |
| MG8 | Kỹ sư tiếp nhận hồ sơ đúng SHA, ký phiếu 16 đúng phạm vi. [Phiếu 16 V2](../../hardware/handoff/16_engineer_acceptance.md) | **HANDOFF_DRAFT** theo §13 · Cần áp dụng phiếu tiếp nhận cho SHA/phạm vi V3. | Kỹ sư nhận hồ sơ |

§13 mô tả nhãn phát hành MG6 khi đủ điều kiện. D-V3M-09 điều khiển trạng thái hiện tại: giữ G0 và các gate mẫu thật đang mở. Mỗi lần chuyển gate ghi revision, ngày, reviewer, evidence path và các ca FAIL còn hiệu lực.
