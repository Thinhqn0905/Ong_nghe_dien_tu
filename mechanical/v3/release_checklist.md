# Checklist phát hành cơ khí V3 · M-W2 chuẩn bị in

Các bằng chứng run nằm tại `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Trạng thái dựa vào M-W1 và lượt nominal M-W2 kiểm trong gói này. Cột reviewer ghi vai trò cần xác nhận trước khi chuyển gate. [Spec §13](../../docs/v3m/MASTER_PROMPT_MECH_V3.md#13-gate-và-tiêu-chí-dừng)

| Gate | Điều kiện / bằng chứng | Trạng thái và phạm vi | Reviewer |
|---|---|---|---|
| MG0 | Audit baseline, regression V2 184/184. `20261129T012925Z_M0_V2_recheck/results.json`. [Audit](audit_baseline.md) | **TOOL_CHECK** · CAD V2 đối chiếu hình học. | Coordinator M-W0 |
| MG1 | ADR một main, A/B hai harness, dual ICD review. [Quyết định](design_decisions.md) · [ICD](../../docs/v3m/electrical/dual_icd.md) · [FW](../../docs/v3m/fw/dual_capture_feasibility.md) | **CONDITIONAL_ELECTRICAL** · Review codex-C/D, GPIO DIN2, main revision và clock/nguồn còn mở. | Codex-C/D và kỹ sư |
| MG2 | Ba assembly A-D/A-A/B2, geometry/collision, guard và FAIL, STEP/STL và hình. `20261129T021623Z_M2_CAD_render_trial/`. [Kiểm độc lập](../../reports/handoff/v3_m2-print-prep.md) | **CONDITIONAL** · 512 phép kiểm độc lập trên export nominal M-W2 đạt. Cần review assembly, sweep, negative controls và gói CAD tích hợp. | Codex-E, reviewer độc lập |
| MG3 | L/A/V từ CAD, model A/B có uncertainty, sensitivity, review. [Spec §8](../../docs/v3m/MASTER_PROMPT_MECH_V3.md#8-m4--mô-hình-âm-học-dùng-kết-quả-để-chọn-geometry) · [Số liệu B2 nominal](../../reports/handoff/v3_m2-print-prep.md) | **BLOCKED** · Đã có L/A/V nominal kiểm độc lập. Gate chờ model theo revision tích hợp và review. | Codex-B, reviewer số liệu |
| MG4 | G0 M0-01…10, ảnh/thước/độ phân giải, carrier/A1/main và hai harness. [Phiếu đo](measurements_template.csv) · [Hướng dẫn](measurement_guide.md) | **PENDING_HARDWARE** · Cột đo thật còn trống. | Owner và kỹ sư |
| MG5 | Coupon thật đạt fit PVC/lỗ/thành/gioăng/kẹp và kiểm đường đùn. [Đặc tả](print_specification.md) · [RFQ](print_shop_rfq.md) | **PENDING_COUPON** · Chờ số đo G0, owner duyệt chi phí, coupon thực và biên bản. | Owner, xưởng và reviewer cơ khí |
| MG6 | CAD cập nhật G0/coupon, STEP/STL/source đúng revision, preview slicer và xưởng xác nhận. [Đặc tả](print_specification.md) · [Điểm mở](OPEN_ISSUES.md) | **BLOCKED** · Cần MG4–MG5 và xác nhận khả năng in của xưởng trên revision đã cập nhật. | Codex-E, reviewer cơ khí, xưởng |
| MG7 | Lắp/rò/phantom theo T04–T07, B qua gate điện, raw dual USB và marker. [Protocol](../acoustic_test_protocol.md) · [FW](../../docs/v3m/fw/dual_capture_feasibility.md) | **PENDING_HARDWARE** · Chờ mẫu thật, wiring, nguồn/clock và bench. | Owner, kỹ sư và người đo |
| MG8 | Kỹ sư tiếp nhận hồ sơ đúng SHA, ký phiếu 16 đúng phạm vi. [Phiếu 16 V2](../../hardware/handoff/16_engineer_acceptance.md) | **HANDOFF_DRAFT** theo §13 · Cần áp dụng phiếu tiếp nhận cho SHA/phạm vi V3. | Kỹ sư nhận hồ sơ |

§13 mô tả nhãn phát hành MG6 khi đủ điều kiện. D-V3M-09 điều khiển trạng thái hiện tại: giữ G0 và các gate mẫu thật đang mở. Mỗi lần chuyển gate ghi revision, ngày, reviewer, evidence path và các ca FAIL còn hiệu lực.
