# Bàn giao literature cho Wave 2

Đã đối chiếu bốn bài với nội dung cần cho Phase 1, kiểm tra tải PDF và lập [phương án phantom/adapter FT-801 cho T04–T07](../../mechanical/phantom_adapter_plan.md). Worktree được giao đang ở nhánh `wave2/literature`. Nhật ký tải có URL gốc/cuối, thời điểm, HTTP, byte, SHA256 của phản hồi nếu có, lỗi và tệp đã lưu. [Nhật ký tải](../../references/papers_download_log.json)

## Kết quả và trạng thái

| ID | Giá trị | Đơn vị | Evidence level | Trạng thái và nguồn |
|---|---:|---|---|---|
| LIT01/R01 | 10 983 299 | byte | TOOL_CHECK | PASS kiểm PDF có sẵn. [Ghi chú OMES](../../references/notes/R01_OMES.md) |
| LIT01/R02 | — | byte PDF | TOOL_CHECK | BLOCKED. RUJA timeout, Elsevier 403/406. Đã đọc nội dung web nhà xuất bản. [Ghi chú R02](../../references/notes/R02_Torre_Cruz_wireless.md) |
| LIT01/R03 | — | byte PDF | TOOL_CHECK | BLOCKED. PDF BMJ 403, OpenAlex chưa chỉ bản OA. Đã đọc bản xem trước BMJ và đối chiếu văn bản bài trên trang tác giả đăng. [Ghi chú R03](../../references/notes/R03_Jain_DIY.md) |
| LIT01/R04 | 1 149 754 | byte | TOOL_CHECK | PASS. PMC Open Data, manuscript PMC12363398.1, chữ ký và nhan đề hợp lệ. [Ghi chú R04](../../references/notes/R04_Gaudio_diaphragm.md) |
| T04 | — | dB so với 100 Hz | NOT_RUN | Chưa có fixture và reference kiểm chứng đáp tuyến |
| T05–T06 | — | dB SNR trong băng | NOT_RUN | Chưa có dữ liệu ON/OFF từ phantom |
| T07 | — | dB và độ phân tán giữa lần gá | NOT_RUN | Chưa có mẫu adapter và ca đối chứng |

Hai PDF kiểm được ở `E:/PROJECTS/ong_nghe_dien_tu/references/papers/`. Tệp mới là `R04_diaphragm_design.pdf` với SHA256 `9e71a0c038496f5c5d6ad0b88979966be58a87f4a90df41938a8056a15f505a8`. Tiêu chí tải là HTTP 2xx, chữ ký `%PDF-` và xác minh danh tính trang đầu. Các giá trị kỹ thuật công bố cùng điều kiện nằm trong bốn ghi chú ở bảng trên.

## Run và tái lập

- Lượt nguồn chính `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122427Z_LIT01_paper_retrieval/`. Dùng mảng `attempts[].command` trong log để tái chạy từng URL, thay `<response.bin>` bằng đường dẫn tạm riêng. Manifest có thông số timeout và phiên bản công cụ.
- Lượt bổ sung `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122554Z_LIT01_paper_retrieval/`. Thư mục chứa `manifest.json`, `retrieve.py` và bản log tổng hợp khớp bản trong worktree. Từ thư mục gốc worktree, dùng lệnh bên dưới để thử lại lượt bổ sung. Script tạo run mới, cập nhật log làm việc và xác minh hash tệp PDF nếu đã tồn tại.

```powershell
python E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122554Z_LIT01_paper_retrieval/retrieve.py
pdftotext -layout E:/PROJECTS/ong_nghe_dien_tu/references/papers/OMES_2025.pdf "$env:TEMP/omes-lit.txt"
pdftotext -layout E:/PROJECTS/ong_nghe_dien_tu/references/papers/R04_diaphragm_design.pdf "$env:TEMP/gaudio-lit.txt"
Get-FileHash -Algorithm SHA256 E:/PROJECTS/ong_nghe_dien_tu/references/papers/R04_diaphragm_design.pdf
```

## Đề xuất cập nhật tài liệu điều phối

- `references/README.md`. Liên kết nhật ký tải mới và bốn ghi chú ở bảng trên. Ghi R04 đã có manuscript cục bộ từ PMC Open Data, CC BY 4.0, ngày tải trong log và hash nêu trên. Ghi R02/R03 đang có nguồn đọc trực tuyến, PDF cục bộ BLOCKED. Với R02 ghi số 129(A) năm 2026, công bố online năm 2025, thông số Fs 4.5 kHz là giá trị nguồn công bố và clock mic chưa xác minh.
- `STATUS.md` và checklist phiên. Ghi đã đọc R01–R04, lưu thêm R04 và có thiết kế chế thử T04–T07. Giữ T04–T07 ở NOT_RUN và G2 mở vì cần fixture, reference và dữ liệu bench.
- `decisions/DECISIONS.md`. Chưa có dữ liệu để chốt quyết định thiết kế mới. Đề nghị ghi revision phantom, lựa chọn adapter và lý do chọn mic khi có run T04–T07 theo D04/G2.

## Việc cho Wave 2

1. Đo FT-801 và breakout thực tế, chụp port/pin, xác nhận phần cứng thu theo G0. In coupon, xác minh fit rồi chốt CAD r0.
2. Mượn và kiểm dải bộ rung/reference tới 20 Hz và 2 kHz, chọn miếng phantom, vị trí và lực bằng pilot. Chuẩn bị WAV tim/phổi và provenance. Dùng kích thích tổng hợp có seed nếu thiếu WAV hô hấp phù hợp.
3. Chạy T04 với reference và tối thiểu ba lần gắn, sau đó T05/T06 và A/B T07. Rà lại nguồn, độ kín và packing I²S khi nhận tín hiệu yếu, rồi cung cấp raw/manifest cho G2.
4. Có thể tải lại R02 từ RUJA trên mạng truy cập được kho và tìm R03 qua thư viện được cấp quyền. Phần nội dung web đã đủ để triển khai pilot fixture.
