# Bàn giao M-W1 · m1-source

**Task ID** `M-W1/m1-source` · **Branch** `m3w/m1-source` · **Commit đầu vào** `0e0b38885014eda4f5ddf7645ef532002120318b` · **Commit gói** `git log -1 --format=%H -- reports/handoff/v3_m1-source.md`.

## Mục tiêu và đầu vào

Đối chiếu nguồn §3, chuẩn bị đo G0 §9 và BOM cơ khí VN cho cùng một bộ FT-801, một main và hai mic dùng qua ba cấu hình. Đầu vào gồm [spec](../../docs/design/MASTER_PROMPT_MECH_V3.md), [audit](../../mechanical/adapter/audit_baseline.md), [task graph](../../mechanical/adapter/task_graph.md), [D-V3M-01…03](../../mechanical/adapter/design_decisions.md), D15–D36 và D-V2-01…26, hồ sơ V2 và tài liệu đã lưu ở repo chính.

## Lệnh và artifact

Các run ở `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Run nguồn `20261129T014416Z_M-W1_final`, run lặp `20261129T014417Z_M-W1_final-repeat`. Mỗi run lưu manifest, log và script kiểm. Chạy từ worktree với `PYTHONIOENCODING=utf-8`:

```powershell
python <run>/audit_sources.py
python <run>/prepare_csv.py
python <run>/verify_source_package.py
git diff --check
```

| Artifact | Mở để |
|---|---|
| [Nguồn V3](../../mechanical/adapter/source_references.md) và [phân tích CAD reuse](../../mechanical/cad_reuse_analysis.md) | Tra revision, trang/hình, SHA256, giới hạn license, cập nhật M04 từ gói owner |
| [Checklist G0](../../mechanical/measurement_checklist.md), [CSV](../../mechanical/adapter/measurements_template.csv), [hướng dẫn một trang](../../mechanical/adapter/measurement_guide.md) | Điền M0-01…M0-10 theo mẫu, cấu hình và lượt đo |
| [Sourcing và dự toán](../../mechanical/adapter/sourcing_mech.md), [BOM nháp](../../mechanical/adapter/mechanical_bom.csv) | So giá, kho, ETA, chọn vật tư và đếm số lượng theo cấu hình |

## Kết quả, phạm vi bằng chứng và giới hạn

- TOOL_CHECK cho 107 dòng CSV G0, tra nguồn và tổng BOM mic bằng ma trận A-D (1,0), A-A (0,1), B (1,1). Kho linh kiện dùng chung có đúng 01 INMP441 và 01 ICS-40730. Dự phòng mic bằng 0 trong bản nháp.
- MG4 **PENDING_HARDWARE**. M0-05/07/09/10 cần carrier sau hàn, A1 và main/cổng do kỹ sư xác nhận cùng hai harness. M0-06 cần mẫu gioăng và ≥3 lượt ép/nhả. MG5 **PENDING_COUPON**.
- Robotbit **MANUAL_CHECK**. Có URL sản phẩm, giá và ETA cấp listing. Tồn, lô, giá riêng biến thể và kho xuất cần kiểm thủ công. M04 live BLOCKED, dùng ZIP và license owner lưu. R02 toàn văn online BLOCKED, dùng PDF owner lưu. Các lỗi HTTP và truy xuất ghi theo kênh trong run nguồn.
- Cơ khí **363.000–588.000 đ PROVISIONAL** trong kịch bản 30–100 g in và mua 1 m tấm silicone 1,5 mm để khảo sát. Tấm này cần cữ coupon riêng. Giá cắt lẻ, khối lượng slicer, VAT/ship và phần điện còn mở. Nháp giả định 2 bộ vít A và 4 bộ B mỗi cấu hình, chờ CAD/G0.
- Phạm vi bằng chứng là số liệu công bố theo nguồn, kiểm tệp và tính kịch bản ngân sách. Kích thước fit, độ kín, khả năng in, chức năng điện B và nguồn mua thực tế cần bằng chứng riêng.

## Ảnh hưởng V2 và cách xử lý mâu thuẫn

D-V3M-01 áp dụng B trên main revision mới với hai cổng/hai DIN riêng. D-V2-02/14 vẫn điều khiển main V2 có một DIN dùng chung J2/J7 và thay khi tắt nguồn. D21 giao layout và xác nhận envelope cho kỹ sư. D-V2-25/26 vẫn là ca FAIL và vấn đề nguồn analog mở. Checklist V2/V1 còn trong cùng tệp để tra hồi quy. V2 A1 có U1 ICS-40730, nên M0-05 có thể là vùng carrier trên A1 thật, dùng chung mã mẫu và đối trừ chi phí nếu cùng board.

## Câu hỏi cho owner

| Việc cần quyết | Lựa chọn và đánh đổi | Khuyến nghị PROVISIONAL |
|---|---|---|
| ICS-40730 EOL, nguồn robotbit và dự phòng hàn | Xác minh đúng phân loại/lô/kho/ETA rồi mua: có cơ hội giảm chi phí và sớm làm G0 analog, vẫn có rủi ro nguồn lô. Chờ nguồn truy xuất được: dễ quy trách nhiệm lô hơn, có thể tăng giá và chậm. Mic dự phòng giảm rủi ro hàn lại và tăng chi phí mua. | Đề nghị owner xác minh/cung cấp ảnh theo biến thể, rồi duyệt mức dự phòng tách BOM. Giữ A-D và B preview, analog chờ. |
| Gioăng và giới hạn chi cho lô cơ khí | Hỏi cắt lẻ gần 1,25 mm: ít hao phí, giá và dung sai chưa rõ. Dùng tấm 1,0/1,5 mm làm coupon: sẵn quy cách tham khảo, cần cữ riêng và đo độ hồi phục. | Ưu tiên cắt lẻ, đo trước, dùng một lô có trace. Giá tấm lớn chỉ dùng dự toán. |
| Bao A1/main chính thức và hai cổng | Chờ bản vẽ/board kỹ sư: giảm làm lại gá. Tiếp tục theo envelope giả định: có preview sớm, chưa freeze. | Kỹ sư xác nhận carrier tích hợp hay tách, mounting, keep-out và hai cổng. Giữ PROVISIONAL cho gá và harness. |

## Đề xuất quyết định D-V3M-xx

Coordinator cấp số nếu duyệt. Dùng phiếu G0 theo mẫu/cấu hình để freeze interface khi có dữ liệu M0-03/05/06/07/09/10 và hồ sơ kỹ sư. Dùng CAD bên ngoài theo quyền ghi trong bảng nguồn. Chỉ đưa giá/kho theo phân loại đã xác nhận vào BOM mua.

## Tự kiểm

| Kiểm | Tiêu chí và kết quả |
|---|---|
| §3 nguồn | So từng URL với bản local, revision và trang. Kiểm hình IFU, INMP441 Hình 14–16, ICS-40730 Hình 2/8–11, JST tr. 1–5 và PCM1808 tr. 3/14/16–17. Kiểm phạm vi giấy phép cả bốn CAD và hash tệp. |
| §9 từng dòng G0 | 01 shaft theo IFU, 02 Y-05 và hai độ ngập, 03 HS1271V theo TDK tr. 17/19, 04–05 ICS-40730 theo DS-000139 tr. 6/11–13, 06 ba chu kỳ gioăng, 07 A1 thật, 08 lắp khô, 09 main/hai cổng và XH tr. 1–5, 10 hai harness và XH tr. 3. CSV có đủ nhóm và ô measured trống. |
| Có thể nhầm gọng tai với shaft | Đối chiếu IFU tr. 1 và tách Ø5 mm gọng tai khỏi kích thước shaft. |
| Có thể đảo mặt nhìn lỗ ICS-40730 | Đối chiếu Hình 2 nhìn từ trên với terminal ở đáy, Hình 10 có hình bao phía đáy và Hình 11 marking mặt trên, ghi chiều trục trên ảnh. |
| Có thể cộng mic khi chuyển cấu hình | Kiểm theo hai dòng mic vật lý, ma trận A-D/A-A/B và dự phòng tách riêng. |
| Có thể đọc giá listing thành giá biến thể | So giá cấp trang với ảnh owner, đánh dấu MANUAL_CHECK và tách kho VN khỏi nhãn quốc tế. |
| Có thể lấp ô đo bằng nominal | Kiểm toàn bộ cột measured và chạy ca âm tính điền thử nominal bằng dữ liệu trong bộ nhớ. |
| Có thể dồn nhầm chi phí | Kiểm tổng từng khoản, MOQ, vật tư tái dùng và khoản carrier/A1 có thể trùng. |
| Render và chạy lặp | Xem preview từng trang tài liệu và bảng CSV. PDF hướng dẫn A4 đúng 1 trang. Chạy lại entry point ở run mới, so hash nguồn local, CSV và kết quả kiểm cấu trúc. Log web có các trạng thái truy cập riêng. |
