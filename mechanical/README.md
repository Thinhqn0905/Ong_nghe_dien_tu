# Cơ khí FT-801

Bắt đầu tại [hồ sơ adapter](adapter/README.md) để mở CAD, dựng lại preview và xem trạng thái MG0–MG8. A-D lắp INMP441, A-A lắp ICS-40730/A1, B lắp cả hai trên manifold B2. Ba cấu hình dùng chung một main PCB và cùng bộ 02 mic. Giữ nguyên đầu nghe FT-801.

| Việc cần làm | Tài liệu |
|---|---|
| Dựng và kiểm hình học | [CAD, assembly và hình](adapter/README.md) · [Giao diện cơ khí](adapter/interface_control.md) · [Hướng dẫn lắp](adapter/assembly_guide.md) |
| Đo G0 trên mẫu | [Checklist M0-01…10](measurement_checklist.md) · [Hướng dẫn đo/chụp](adapter/measurement_guide.md) · [Phiếu CSV](adapter/measurements_template.csv) |
| Chuẩn bị in và mua vật tư | [Đặc tả và coupon](adapter/print_specification.md) · [Phiếu hỏi giá](adapter/print_shop_rfq.md) · [Nguồn mua](adapter/sourcing_mech.md) · [Dịch vụ địa phương](adapter/local_services.md) |
| Chuẩn bị phantom | [Kế hoạch gá và nguồn kích](phantom_adapter_plan.md) · [Danh sách vật tư](phantom_bom_vn.md) |
| Đo âm và đối chiếu mô hình | [Ma trận đo adapter](acoustic_test_protocol.md) · [Phương pháp T04–T07](phantom_protocol_t04_t07.md) · [Mô hình 1D](adapter/acoustic_model/README.md) |
| Tra nguồn và khảo sát CAD mẫu | [Nguồn FT-801 và CAD công khai](references/README.md) · [Phân tích tái sử dụng](cad_reuse_analysis.md) · [Công cụ khảo sát STEP/STL nguồn](tools/inspect_cad.py) |

G0 và phép đo phantom đang **PENDING_HARDWARE**. Coupon đang **PENDING_COUPON**. [Checklist phát hành](adapter/release_checklist.md)
