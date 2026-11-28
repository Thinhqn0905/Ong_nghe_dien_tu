# Tự xem hình — V2-W1C

Bản trình bày hiện hành của tám hình AFE được kê trong trường `presentation` của [manifest đóng gói](../../../simulation/ltspice/analog/evidence/package_manifest.json). Handoff QA06–QA14 ghi kết quả xem ảnh và đối chiếu dữ liệu khi render lại. Preview footprint ICS-40730 dùng trong tài liệu có hướng nhìn từ mặt đặt linh kiện, số pad và dấu chân 1. [Handoff QA06–QA14](../../../reports/handoff/v2_w5-fig-fix.md) · [Preview footprint](mic-footprint.png)

## Lịch sử render Gate C1

2026-11-29, w1-afe. Đã mở và xem từng PNG dưới đây bằng image viewer của worker. Bản được xem thuộc `20261128T173642Z_ANA_SIM_release1`; bản bàn giao `20261128T173812Z_ANA_SIM_release2` có cùng byte cho toàn bộ 11 PNG, xác nhận trong `simulation/ltspice/analog/evidence/reproduction.json`. Bản sao review ở thư mục evidence đó.

| Hình | Nội dung đã kiểm | Kết quả trình bày |
|---|---|---|
| budget.png | Bốn gain, LF relative100Hz, target−1dB | Trục log/đơn vị/legend rõ, điện tử không gộp mic LF |
| ANA_SIM01.png | DC output/bias theo ba rail | Điểm và trụcV rõ, không cắt tiêu đề |
| ANA_SIM02.png | Bode gain/phase bốn gain | Legend đủ, sweep1Hz–100kHz, phase là độ |
| ANA_SIM03.png | Noise output/input ba gain | Log axis, nV/√Hz, nhãn MODEL_SIM rõ |
| ANA_SIM04.png | Overlay gain/tone/handling và peak theof | Là hình tổng quan; map case ở cases.json, không dùng màu overlay để định danh từng case |
| ANA_SIM04_047.png | Burst và recovery | Trục giây, ngưỡng±10mV, giữ đỉnh vượt ADC |
| ANA_SIM04_048.png | Startup charging | Trục giây, outputsettle so2,5V±10mV; không gọi là actual startup chip |
| ANA_SIM05.png | Offset±2,5mV/nhiệt/C sweep | Bias axis giữ thang vật lý2,45–2,55V, tránh phóng đại sai sốnV numerical |
| ANA_SIM06.png | Tải/ripple/reference injection | Legend cóC và amplitude nguồn, đơn vịms/V |
| ANA_SIM06_step.png | Tải10/100/1000nF | Tách microsecond khỏi sine3ms; legendC rõ |
| ANA_SIM07.png | 8tone có micHPF và ADCload | Legendfrequency, gain10, trục cycles/Hz đúng |

Lượt trước gộp startup/burst với trục cycles làm che waveform tone; đã tách hình và chạy lại entry point. Không tạo PDF/schematic/CAD mới trong gói này, nên không có trang đầu ra loại đó cần nghiệm thu. Đã xem trang nguồn ICS tr.3, PCM1808 tr.3, MCP6022 tr.4, AN-1165 tr.4 để kiểm bảng/điều kiện; các trang còn lại liên quan được đọc text từ PDF có hash.

Không coi việc plot đẹp là bằng chứng phần cứng. Các kết quả clipping, vendor không hội tụ và sai công thức cũ vẫn ở run/history; không xóa hình/raw lỗi cũ.
