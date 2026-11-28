# Quy cách xuất mô phỏng, đo và báo cáo

Mỗi lần chạy tạo `runs/<yyyymmddThhmmssZ>_<test_id>_<case>/`. Lưu command, log và tool version cùng dữ liệu. Bảng tổng hợp dẫn về đường dẫn raw. Capture gốc đặt ở `experiments/raw/` khi có bench, giữ tên và hash khi đưa vào phân tích.

| Đầu ra | Nội dung |
|---|---|
| `manifest.json` | run_id, test_id, evidence_level, started_utc, command, tool+version, baseline/source hash, inputs với SHA256, parameters/units, assumptions, outputs với SHA256, outcome và limitations |
| `response.csv` | DSP01 với Hz và dB, thứ tự tăng dần, cột `frequency_hz,cutoff_hz,gain_db,relative_to_100hz_db,implementation`; CSV UTF-8, dấu chấm thập phân. |
| `checkpoints.csv` | Tần số key, expected độc lập, Python, MATLAB và delta/tolerance. Giá trị ở marker phải lấy từ điểm chạy đúng tần số. |
| `datasheet_fig5_points.csv` | Khi số hóa: `frequency_hz,source_gain_db`, đi cùng metadata PDF/hash, trang, phương pháp, phạm vi/uncertainty. |
| `frequency_response.png`, `frequency_response.pdf` | PNG 300 dpi và PDF vector, legend/thang đo/rõ đơn vị. Có panel 20–60 Hz hoặc vùng đánh dấu. Ghi chú đường mô hình, đường hãng nếu có và chuẩn hóa. |
| `metrics.csv` | `metric,case,value,unit,limit,status,source_file` theo run. Thêm rows min/max/ripple, SNR, clipping, spectral/clock metrics theo test. |
| LTspice | `.asc`/input `.cir`, model/schematic version, `.raw`, `.log`, extracted CSV dùng `.meas` hoặc raw parser. Chụp đồ thị cho báo cáo sau khi giữ raw. |
| Replay | Input WAV, waveform/PSD/STFT, output WAV trước/sau có Fs và PCM scale; ghi input dataset/phantom/synthetic. Metadata riêng cho từng output nếu có resample. |
| Bench | Trace LA/scope, raw little-endian signed 24-bit trong int32 hoặc DMA raw chưa unpack, WAV và metadata. Ghi rõ representation, channel, bit shift đã xác minh, LSB scale, #frames, dropped frames, firmware revision, fixture và lô mic. |

Tên mẫu theo §13, ví dụ `YYYYMMDD_T04_micA_adapterL30_run01.wav` kèm JSON. Giữ cùng điều kiện gain khi so sánh. Dùng `NOT_RUN` hoặc `BLOCKED` cho trường hợp thiếu nguồn thay vì tạo số 0. Ngưỡng G2 đặt trong context bench, bảng mô phỏng ghi cutoff và mô hình.
