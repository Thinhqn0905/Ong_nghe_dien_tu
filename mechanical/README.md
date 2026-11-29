# Adapter FT-801 và phantom

## FreeCAD V1 · PROVISIONAL

Adapter nối qua đầu cắt PVC Y‑05, giữ đầu nghe và mối ghép gốc tại shaft. Mở [adapter_v1.FCStd](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v1.FCStd) và bảng **Tham số adapter V1**. [Hình tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/exploded_view.png) · [Mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/cross_section.png).

- [Đo mẫu](measurement_checklist.md) và [lắp ráp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md).
- [Thông số chế thử](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/print_specification.md) và [protocol T04–T07 cho FreeCAD V1](acoustic_test_protocol.md).
- [Lệnh tái lập, run kiểm và bàn giao](../reports/handoff/wave3_adapter-v1.md).

## FreeCAD V2 · adapter hai cartridge

[`adapter_v2.FCStd`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2.FCStd) dùng chung đế nối FT-801 và hai cartridge lắp từng chiếc khi tắt nguồn. J_CART JST XH 8 chân nằm ngoài gá, bó dây đi ra phía +Y qua khe rộng 7 mm. Gate E `CONDITIONAL` theo hình học danh nghĩa. Kích thước ống, breakout, carrier và độ kín còn `PENDING_HARDWARE` ở G0. [Checklist đo mẫu](measurement_checklist.md) · [ICD cơ khí](../hardware/handoff/11_connector_mechanical.md)

| Chi tiết | STEP/STL xem trước | Hình |
|---|---|---|
| Đế chung | [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.step) · [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.stl) | |
| Cartridge INMP441 | [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.step) · [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_inmp441_PROVISIONAL_PREVIEW.stl) | [Tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_exploded.png) · [Mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_section.png) |
| Cartridge ICS-40730 | [STEP](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.step) · [STL](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/mount_ics40730_PROVISIONAL_PREVIEW.stl) | [Tách lớp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_exploded.png) · [Mặt cắt](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_section.png) |

Từ gốc worktree, dùng Python đi kèm FreeCAD 1.1 để dựng vào run mới và Python 3.10 để render. [Handoff CAD và cách đối chiếu](../reports/handoff/v2_w2-cad-connector.md)

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')+'_W2-CAD_nominal')
& $fc mechanical/adapter_v2_build.py --run $run
py -3.10 mechanical/adapter_v2_build.py --render $run
```

## OpenSCAD và tài liệu phantom r1

| Tệp | Vai trò |
|---|---|
| [`phantom_adapter_plan.md`](phantom_adapter_plan.md) | Kế hoạch đồ gá và phép đo |
| [`ft801_inmp441.scad`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.scad), [`ft801_inmp441.md`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.md) | CAD OpenSCAD, thông số, checklist đo mẫu và lắp |
| [`check_ft801_cad.py`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/check_ft801_cad.py) | Render và kiểm hình học của CAD |
| [`phantom_protocol_t04_t07.md`](phantom_protocol_t04_t07.md), [`phantom_bom_vn.md`](phantom_bom_vn.md) | Pilot nguồn kích, protocol T04–T07 và danh sách linh kiện/thiết bị |

Từ gốc worktree, dùng Python 3.10 và OpenSCAD 2021.01. Ví dụ dùng đường dẫn bản portable của gói bàn giao. Đặt `$cad` theo máy nếu khác.

```powershell
$cad = Join-Path $env:TEMP 'wave3-mech-openscad/openscad-2021.01/openscad.com'
python mechanical/check_ft801_cad.py --openscad $cad --runs E:/PROJECTS/ong_nghe_dien_tu/runs
```

Runner đọc CAD và tham số, lưu OFF/CSG, log và manifest. Handoff ghi CAD 11/11 case ở mức `TOOL_CHECK`. Kích thước lắp còn `PROVISIONAL`, cần đo FT-801 và breakout thật trước khi chốt. T04–T07 cần phantom, nguồn kích đã kiểm vùng 20–60 Hz, capture và dữ liệu tham chiếu. [Handoff cơ khí](../reports/handoff/wave3_mech-phantom.md) · [Thu bench](../experiments/README.md)
