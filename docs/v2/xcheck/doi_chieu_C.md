# Đối chiếu với kết quả worker C

Kết quả cập nhật sau khi Gate C1 merge nằm ở [đối chiếu Wave 2](compare_c1.md). Bảng dưới lưu trạng thái lúc kết thúc Wave 1.

`PENDING`. Tại thời điểm chốt gói, chưa có bản kết quả cuối `reports/handoff/v2_w1-afe.md` trong worktree của C hoặc commit ở `v2w/w1-afe`. Các giá trị dưới đây lấy từ phép tính độc lập. Cột `—` biểu thị dữ liệu đang chờ. Phép đối chiếu Python–MATLAB đã hoàn thành trong `checkpoints.csv`.

| Đại lượng | Default | C | Sai lệch | Kết luận |
|---|---|---|---|---|
| Áp suất RMS ở 30 / 94 / 110 / 120 dB SPL | 0,000632456 / 1,002374 / 6,324555 / 20 Pa | — | — | Không so được |
| Độ nhạy vi sai / SE ở 1 kHz, quy chiếu 1 Pa | 25,1189 / 12,5893 mV/Pa | — | — | Không so được |
| Điện áp mic vi sai tại 30 / 94 / 110 / 120 dB SPL | 0,015887 / 25,1785 / 158,866 / 502,377 mVrms | — | — | Không so được |
| Điện áp mic SE tại 30 / 94 / 110 / 120 dB SPL | 0,007962 / 12,6191 / 79,6214 / 251,785 mVrms | — | — | Không so được |
| Full scale PCM1808 tại VCC = 5 V | 3 Vpp = 1,060660 Vrms với sin | — | — | Không so được |
| Điện áp yêu cầu vào ADC ở 110 dB SPL, SE 1/10/20/40× | 0,079621 / 0,796214 / 1,592429 / 3,184857 Vrms | — | — | Không so được |
| Điện áp yêu cầu vào ADC ở 110 dB SPL, vi sai sang SE 1/10/20/40× | 0,158866 / 1,588656 / 3,177313 / 6,354626 Vrms | — | — | Không so được |
| Headroom ở 110 dB SPL, SE 1/10/20/40× | +22,491 / +2,491 / −3,530 / −9,550 dB | — | — | Không so được |
| Headroom ở 110 dB SPL, vi sai sang SE 1/10/20/40× | +16,491 / −3,509 / −9,530 / −15,550 dB | — | — | Không so được |
| Ngưỡng clip ADC SE, 1/10/20/40× | 132,491 / 112,491 / 106,470 / 100,450 dB SPL danh định, giảm 2 dB tại +2 dB độ nhạy | — | — | Không so được |
| Ngưỡng clip ADC vi sai sang SE, 1/10/20/40× | 126,491 / 106,491 / 100,470 / 94,450 dB SPL danh định, giảm 2 dB tại +2 dB độ nhạy | — | — | Không so được |
| Tần số cắt RC Hình 26 | 2,652582 Hz với 1 µF và 60 kΩ | — | — | Không so được |
| Chuỗi nhiều cực, C danh định, 16 kHz | Cực vào / hồi tiếp / ra / nội là 3,3734 / 3,3863 / 2,6526 / 0,304 Hz, zero hồi tiếp 0,1693 Hz | — | — | Không so được |
| Đáp tuyến 20 Hz theo 100 Hz, RC Hình 26 / có HPF nội 16 kHz | −0,07268 / −0,07364 dB | — | — | Không so được |
| Đáp tuyến 20 Hz theo 100 Hz, nhiều cực 16 kHz / 16 kHz C ×0,5 / 48 kHz | −0,30800 / −1,18278 / −0,31570 dB | — | — | Không so được |
| Mật độ nhiễu nhiệt 180 Ω / 1 / 10 / 19 / 47 / 60 kΩ, 25 °C | 1,722 / 4,058 / 12,832 / 17,687 / 27,819 / 31,431 nV/√Hz | — | — | Không so được |
| MCP6022, 20–60 Hz, `f_k` 0/10/100/1000 Hz | 0,05502 / 0,06212 / 0,10650 / 0,29357 µVrms | — | — | Không so được |
| MCP6022, 20–500 Hz, `f_k` 0/10/100/1000 Hz | 0,19061 / 0,19689 / 0,24636 / 0,52912 µVrms | — | — | Không so được |
| MCP6022, 50–2000 Hz, `f_k` 0/10/100/1000 Hz | 0,38418 / 0,38780 / 0,41895 / 0,65330 µVrms | — | — | Không so được |
| LRCK / BCLK / MCLK ở Fs 16 kHz | 16 kHz / 1,024 MHz / 4,096 MHz | — | — | Không so được |
| LRCK / BCLK / MCLK ở Fs 48 kHz | 48 kHz / 3,072 MHz / 12,288 MHz | — | — | Không so được |

Khi có kết quả C, lấy giá trị và điều kiện từ bản báo cáo cuối hoặc bảng kết quả đi kèm. Kiểm cùng quy chiếu RMS, gain, độ nhạy, SPL, R/C, Fs, dải tích phân và điểm quy chiếu noise. Với giá trị tuyến tính, sai lệch là `100 × |C/default − 1|`. Với headroom/đáp tuyến, ghi cả chênh lệch dB và sai lệch tỷ số biên độ `100 × |10^((C−default)/20) − 1|`. Chênh lệch trên 1% ở cùng điều kiện là **không khớp** và cần giải thích. Khi điều kiện khác và thiếu dữ liệu quy đổi, ghi **không so được** kèm điều kiện cụ thể. Các đại lượng đủ điều kiện và nằm trong 1% được ghi **khớp**.
