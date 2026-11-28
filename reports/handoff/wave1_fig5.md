# Bàn giao Wave 1 · Fig. 5 INMP441

**DSP01 / fig5digitize — PASS** cho kiểm tra nguồn và số hóa. Đã xác minh SHA256 của DS-INMP441-00 Rev.1.1 theo mục R05 trong `references/downloads.json`. Trang 9 chứa Fig. 4 (mặt nạ đáp tuyến) và Fig. 5 (đáp tuyến typical đo). Đã trích tâm hai đường vector của Fig. 5, hiệu chỉnh log-Hz theo tick 100 Hz, 1 kHz và 10 kHz và hiệu chỉnh dB tuyến tính theo hai mép +10 và −20 dB. Đã kiểm mắt overlay trên ảnh PDF độc lập. [CSV](../../references/digitized/datasheet_fig5_points.csv) · [Metadata](../../references/digitized/datasheet_fig5_metadata.json) · [Ghi chú bộ lọc số](../../references/digitized/INMP441_digital_filter_notes.md)

## Tái lập và bằng chứng

Chạy từ thư mục gốc worktree bằng Python 3.10.11 với NumPy 2.0.2, pdfplumber 0.11.10, pypdfium2 5.15.2 và Pillow 12.3.0. Run dùng PDFium để render ở 288 dpi sau khi PyMuPDF có sẵn trên máy gặp lỗi DLL và pip không phân giải được máy chủ gói.

```powershell
python simulation/python/fig5/digitize.py --repo-main E:/PROJECTS/ong_nghe_dien_tu
```

Run `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T121758Z_DSP01_fig5digitize/` chứa `manifest.json`, `run.log`, ảnh nguồn trang 4, 9, 13, 14, `fig5_overlay.png`, CSV, metadata và `digital_filter_values.json`. Run `20261128T121747Z_DSP01_fig5digitize` ghi lượt đầu `FAIL` do API PDFium không hỗ trợ context manager cho trang. Run `PASS` dùng cách đóng trang và bitmap phù hợp.

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái | Nguồn và tiêu chí |
|---|---|---|---|---|---|
| FIG5-PDF | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` | SHA256 | TOOL_CHECK | PASS | Manifest, khớp R05. |
| FIG5-AXIS | 0,8151 theo x và 0,0000105 theo y | %, dB | DERIVED | PASS | Metadata, sai lệch tối đa tại các tick giữ lại để kiểm tra, ngưỡng lần lượt <1% và <0,05 dB. |
| FIG5-TRACE | 253 điểm, 20,080–17688,961 Hz, 100% điểm tâm trúng nét tối | điểm, Hz, % | DERIVED | PASS | CSV, metadata và overlay. Miền nằm trong nét nguồn, mục tiêu ≥99% điểm tâm trúng nét và bốn mốc đọc mắt lệch ≤0,5 dB. |
| FIG5-LF | −7,115 tại 30 Hz, −4,902 tại 40 Hz, −2,689 tại 60 Hz và −1,153 tại 100 Hz | dB | DERIVED | PASS | CSV và overlay trong kiểm tra FIG5-TRACE. Giá trị giữ nguyên mốc biên độ của đồ thị hãng. |
| FIG5-20HZ | — | dB | BLOCKED | BLOCKED | Mốc 20 Hz nằm bên trái biên số hóa theo hiệu chỉnh trục. Điểm đầu 20,080 Hz nằm gần mốc 20 Hz trong giới hạn sai số đọc. |
| FIG5-FS | — | Hz | BLOCKED | BLOCKED | Chú thích Fig. 5 thiếu Fs và điều kiện đo riêng. |
| FIG5-DIGITAL | LPF 6768 tại mép passband và 8000 tại −6 dB, HPF ≈1,2333 tại −3 dB | Hz | DERIVED | PASS | `digital_filter_values.json`, áp hệ số và tỷ lệ Fs từ trang 13 cho 16 kHz. |
| FIG5-DELAY | 359 tại 48 kHz và 1078 tại 16 kHz, giới hạn tối đa | µs | SOURCE_REPORTED | PASS | `digital_filter_values.json` đối chiếu Bảng 1, trang 4. |
| DSP01-MODEL | — | dB | NOT_RUN | NOT_RUN | Đối chiếu Python–MATLAB thuộc bài mô hình DSP01. |

Ước lượng sai số đọc ±0,2 dB và ±4,2% tần số từ độ rộng nét, độ phân giải ảnh và sai lệch các tick. Khung trái ghi 10 Hz lệch khỏi lưới log của các tick còn lại và nằm ngoài nét đo. Fig. 5 có đoạn phẳng gần 0 dB, còn tần số chuẩn hóa chưa được hãng nêu. Giữ nguyên dB nguồn trong CSV và giới hạn nội suy trong miền ghi ở metadata.

## Đề xuất cập nhật và Wave 2

- **STATUS, SESSION_STATE và checklist** ghi DSP01/fig5digitize hoàn tất, gắn đường dẫn manifest, kết quả xác minh R05, giới hạn dải số hóa và tình trạng Fs chưa biết.
- **DECISIONS** bổ sung cách áp dụng D14. Khi đưa hai đường về mốc 100 Hz, trừ giá trị tại 100 Hz riêng trên từng đường. Dùng phần giao giữa miền CSV và miền mô hình. Tránh ghép thêm roll-off MEMS 60 Hz lên Fig. 5.
- **Wave 2** dùng CSV kèm metadata để đối chiếu Python–MATLAB trong DSP01. Mốc 20 Hz trên bảng so sánh hãng để `BLOCKED`, mô hình vẫn tính mốc này. Đánh giá đáp tuyến ở 16 kHz và Gate G2 bằng T04–T06 trên phantom khi có fixture và capture.
