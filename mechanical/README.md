# Adapter FT-801 và phantom

## FreeCAD V1 · PROVISIONAL

Adapter nối qua đầu cắt PVC Y‑05, giữ đầu nghe và mối ghép gốc tại shaft. Mở [adapter_v1.FCStd](adapter_v1.FCStd) và bảng **Tham số adapter V1**. [Hình tách lớp](exploded_view.png) · [Mặt cắt](cross_section.png).

- [Đo mẫu](measurement_checklist.md) và [lắp ráp](assembly_guide.md).
- [Thông số chế thử](print_specification.md) và [protocol T04–T07 cho FreeCAD V1](acoustic_test_protocol.md).
- [Lệnh tái lập, run kiểm và bàn giao](../reports/handoff/wave3_adapter-v1.md).

## OpenSCAD và tài liệu phantom r1

| Tệp | Vai trò |
|---|---|
| [`phantom_adapter_plan.md`](phantom_adapter_plan.md) | Kế hoạch đồ gá và phép đo |
| [`ft801_inmp441.scad`](ft801_inmp441.scad), [`ft801_inmp441.md`](ft801_inmp441.md) | CAD OpenSCAD, thông số, checklist đo mẫu và lắp |
| [`check_ft801_cad.py`](check_ft801_cad.py) | Render và kiểm hình học của CAD |
| [`phantom_protocol_t04_t07.md`](phantom_protocol_t04_t07.md), [`phantom_bom_vn.md`](phantom_bom_vn.md) | Pilot nguồn kích, protocol T04–T07 và danh sách linh kiện/thiết bị |

Từ gốc worktree, dùng Python 3.10 và OpenSCAD 2021.01. Ví dụ dùng đường dẫn bản portable của gói bàn giao. Đặt `$cad` theo máy nếu khác.

```powershell
$cad = Join-Path $env:TEMP 'wave3-mech-openscad/openscad-2021.01/openscad.com'
python mechanical/check_ft801_cad.py --openscad $cad --runs E:/PROJECTS/ong_nghe_dien_tu/runs
```

Runner đọc CAD và tham số, lưu OFF/CSG, log và manifest. Handoff ghi CAD 11/11 case ở mức `TOOL_CHECK`. Kích thước lắp còn `PROVISIONAL`, cần đo FT-801 và breakout thật trước khi chốt. T04–T07 cần phantom, nguồn kích đã kiểm vùng 20–60 Hz, capture và dữ liệu tham chiếu. [Handoff cơ khí](../reports/handoff/wave3_mech-phantom.md) · [Thu bench](../experiments/README.md)
