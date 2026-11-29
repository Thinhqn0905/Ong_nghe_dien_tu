# Bàn giao Wave 3 · mech-phantom

- CAD OpenSCAD r1 cho FT-801 ↔ INMP441 có đường âm thẳng, gioăng quanh lỗ PCB, kẹp tháo rời và cặp nút thử kín/rò. Dùng chung thân cho ống L15/L30/L60. [CAD](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.scad), [checklist đo mẫu và lắp](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/ft801_inmp441.md)
- Protocol T04–T07 quy định pilot nguồn 20–60 Hz bằng mic reference và phép đo rung trên bề mặt phantom, stepped-sine, SNR/đặc trưng tim và phổi, thử chiều dài/lực/độ kín. G2 dùng bốn checkpoint 20/30/40/60 Hz quy chiếu 100 Hz, mức kích chung xác định bằng pilot và biên bất định quanh ngưỡng −12 dB. [Protocol](../../mechanical/phantom_protocol_t04_t07.md), [danh sách mua hoặc mượn tại Việt Nam](../../mechanical/phantom_bom_vn.md)
- Đối chiếu chữ ký `%PDF`, nguồn và các trang kỹ thuật của hai PDF người dùng cung cấp trong repo chính. R02 cập nhật kết quả nghe mù Table 2 tr. 5, R04 thêm định vị trên bản IEEE cho cấu hình phantom và tải giữ kín. [R02](../../references/notes/R02_Torre_Cruz_wireless.md), [R04](../../references/notes/R04_Gaudio_diaphragm.md)

## Kết quả tự kiểm

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| CAD · render và ràng buộc | 11/11 | ca | TOOL_CHECK | PASS · OpenSCAD 2021.01, gồm 9 OFF kiểm mỗi cạnh có đúng hai mặt, 1 CSG cụm và 1 ca lỗ ngoài vùng gioăng bị từ chối. |
| CAD · L15/L30/L60 | 15/30/60 tự do, 29/44/74 cắt | mm | DERIVED | PROVISIONAL · Chiều dài cắt cộng độ ngập dự kiến 7 + 7 mm. Bắt buộc tính lại theo ống và hai đầu nối thật. |
| R02/R04 IEEE · PDF cục bộ | 3.725.561 / 2.033.954 | byte | TOOL_CHECK | PASS · Chữ ký PDF, tựa bài, nguồn và SHA256 đối chiếu trong ghi chú. |
| T04 · đáp tuyến tương đối | — | dB so 100 Hz | NOT_RUN | Thiếu gá hoàn chỉnh, reference và dữ liệu capture. |
| T05 · tim | — | dB SNR, cụm S1/S2 | NOT_RUN | Cần replay có marker và capture ON/OFF. |
| T06 · phổi | — | dB SNR, chu kỳ | NOT_RUN | Cần replay có marker và xác minh nguồn tới 2 kHz. |
| T07 · adapter/fixture | — | dB, mm, N | NOT_RUN | Cần mẫu lắp, ca kín/rò, chiều dài và lực có đối chứng. |
| G2 · chọn cảm biến | — | dB có U, đặc trưng tim/phổi | BLOCKED | Gate mở đến khi T04–T06 hợp lệ trên cấu hình được chọn. |

## Run và lệnh tái lập

Run đạt `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T125021Z_TOOL_CHECK_ft801_cad/` có `manifest.json`, log/lệnh từng ca, CAD/script snapshot và SHA256 của đầu vào/đầu ra. OFF/CSG dùng cho kiểm công cụ. Run trước `20261128T124916Z_TOOL_CHECK_ft801_cad` được giữ, với FAIL do parser kỳ vọng header OFF hai dòng còn OpenSCAD 2021.01 xuất một dòng. Parser đã nhận cả hai định dạng và run mới xuất lại toàn bộ ca.

Chạy từ gốc worktree bằng PowerShell, đặt `$cad` theo thư mục portable hoặc cài đặt thực. Máy chạy dùng Python 3.10.11 với [OpenSCAD 2021.01 portable chính thức](https://github.com/openscad/openscad/releases/tag/openscad-2021.01).

```powershell
$cad = Join-Path $env:TEMP 'wave3-mech-openscad/openscad-2021.01/openscad.com'
python mechanical/check_ft801_cad.py --openscad $cad --runs E:/PROJECTS/ong_nghe_dien_tu/runs
$papers = 'E:/PROJECTS/ong_nghe_dien_tu/references/papers'
Get-FileHash "$papers/R02.pdf", "$papers/ieeesensors2025_gaudio.pdf"
pdftotext -f 4 -l 5 -layout "$papers/R02.pdf" -
pdftotext -f 4 -l 6 -layout "$papers/ieeesensors2025_gaudio.pdf" -
```

## Điểm mở và đề xuất cho coordinator

- **STATUS/SESSION_STATE/checklist** ghi CAD r1 đã qua TOOL_CHECK và bổ sung BOM, protocol, hai PDF. Ghi kích thước, lực và mức kích còn PROVISIONAL, T04–T07 NOT_RUN và G2 mở. Mục R03 có thể cập nhật theo D20.
- **DECISIONS** ghi đề xuất duyệt quy trình G2 theo bốn checkpoint, mức kích chung được xác minh, biên bất định và T05/T06 đạt lặp ở ≥10 dB. Chốt phiên bản phụ kiện, lực và mức kích sau pilot. Giữ D15/D18, đợi dữ liệu trước khi xét electret + AFE.
- **Bước tiếp theo** nhận FT-801 và 2–3 breakout, đo và thử coupon. Mượn exciter, ampli và reference, xác minh ở 20–100 Hz trước khi đặt nguồn riêng. Chốt phương án gá sau pilot và xác minh T01–T03 với trace/packing gắn đúng raw capture. Chạy T04–T07, lưu mọi case và trình bằng chứng G2.
