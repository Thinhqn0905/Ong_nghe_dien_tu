# Review chéo Wave 1 — Codex B

Ngày review: 2026-11-28 UTC. Branch làm việc: `wave2/review-b`. Phạm vi: `wave1/dsp01`, `wave1/fig5`, `wave1/bench-fw`; chỉ đọc mã và artifact của các branch này. Đối chiếu `docs/01_phase1_sensor_simulation.md`, `docs/02_output_contract.md`, `Instruction/Evidence_Integrity.md`, `configs/phase1.json` và các mục 1.2, 6.2, 7.3, 10 của đề bài.

## Cách kiểm và bằng chứng

- Đọc diff `main..<branch>`, mã nguồn và handoff. Tự tính lại SHA256 cho mọi `inputs`/`outputs` trong manifest run chính đã công bố và ba run tái lập. Kết quả: DSP01 14/14, Fig.5 13/13, bench-fw 101/101 mục mỗi run, không sai hash. Với 11 run con của bench-fw tái lập, 198/198 mục khớp. SHA256 của CSV và metadata Fig.5 trong branch khớp run gốc.
- Kiểm header CSV: DSP01 `frequency_hz,cutoff_hz,gain_db,relative_to_100hz_db,implementation` (7.332 dòng); `checkpoints.csv` có expected, bốn actual và sai số; Fig.5 `frequency_hz,source_gain_db` (253 dòng); bench `metrics.csv` đúng 7 cột contract. Manifest đều có ID, lệnh, phiên bản công cụ, baseline/source hash, inputs/outputs SHA256, tham số, giả định, giới hạn, evidence level và outcome.
- DSP01: `dsp01.m` tự đọc JSON, tạo lưới và tính công thức cùng `freqs`; Python làm riêng bằng NumPy/SciPy rồi đọc hai CSV để so. Tự tính thêm `−10 log10(1+(fc/f)²)` trên 12 đường và 10 checkpoint: khớp trong 1e−11 dB; 611 tần số tăng trên từng đường, gain tăng đơn điệu. Sai lệch Python–MATLAB lớn nhất trong metric 3,55e−15 dB, dưới 0,01 dB.
- Fig.5: xem `fig5_overlay.png` cạnh ảnh trang 9. Các điểm 30, 100, 1000 và 10000 Hz nằm trên nét nguồn; CSV cho lần lượt −7,115; −1,153; −0,096; −1,405 dB. Dải số hóa 20,080–17688,961 Hz. 20 Hz nằm ngoài dải và được đánh `BLOCKED`, không ngoại suy thành dữ liệu hãng. Đối chiếu DSP01 dùng từng đường trừ gain tại 100 Hz, chỉ lấy giao dải 20,08–5000 Hz. Thông số HPF/LPF số để riêng, không cộng roll-off 60 Hz hai lần.
- Firmware: cấu hình tĩnh là master Philips, 16 kHz, stereo slot 32 bit, lấy slot trái từ `stereo[i][0]`; BCLK danh định theo cấu hình là 16.000×2×32 = 1,024 MHz. Chưa có trace để xác nhận clock và pha thực. `esp_rom_crc32_le` tính nối 16 byte header với payload; phía Python kiểm CRC-32 bằng `zlib.crc32` cùng thứ tự. 1 packet 1.044 byte/16 ms, cần 65.250 byte/s trên UART; 921600 baud 8N1 có 92.160 byte/s danh định. DMA có 8 descriptor × 256 frame, bộ đếm overflow; vẫn cần đo tải và vị trí mẫu mất trên thiết bị. Giải mã 24-bit có sign extension, WAV PCM24. SNR dùng PSD cùng băng và `10log10((P_on−P_noise)/P_noise)` chỉ khi `P_on>P_noise>0`; trường hợp bằng nhau để trống/BLOCKED.

## Tái chạy entry point

| Branch | Lệnh từ gốc worktree | Run mới | Kết quả |
|---|---|---|---|
| `wave1/dsp01` | `python simulation/python/dsp01/dsp01.py --case review_b` | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122916Z_DSP01_review_b/` | PASS `MODEL_SIM`; 35 metric giống run `20261128T122023Z_DSP01_default`, CSV số giống byte; PDF khác metadata thời gian. Fig.5 tùy chọn là `NOT_RUN`. |
| `wave1/fig5` | `python simulation/python/fig5/digitize.py --repo-main E:/PROJECTS/ong_nghe_dien_tu` | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122914Z_DSP01_fig5digitize/` | PASS `DERIVED`/`TOOL_CHECK`; CSV 253 điểm và overlay giống byte run `20261128T121758Z_DSP01_fig5digitize`. |
| `wave1/bench-fw` | `python experiments/tools/check_bench.py` | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T122915Z_TOOL_CHECK_bench_fw/` | PASS `TOOL_CHECK` cho Python; 15 giá trị/trạng thái metric giống run `20261128T122441Z_TOOL_CHECK_bench_fw`. Firmware build `BLOCKED`; T01–T06 bench `NOT_RUN`. |

## Finding

| ID | Branch, file:line | Mức độ | Mô tả và bằng chứng | Đề xuất sửa |
|---|---|---|---|---|
| B1 | `wave1/bench-fw`, `experiments/tools/bench.py:253–270` | **major** | `verify_packing` so cặp `dma_word_hex`/`la_signed24` trong JSON proof và cùng `firmware_commit`, nhưng không kiểm bất kỳ `dma_word_hex` nào nằm trong raw capture đang được giải mã. Một proof hợp lệ từ capture khác cùng firmware vẫn có thể đặt `packing_verified=true` tại dòng 300–303. Vì vậy shift 24-bit của raw cụ thể chưa được chứng minh. | Ghi offset/sequence và hash raw trong proof; đọc đúng word tại offset từ raw capture, so với `dma_word_hex` rồi đối chiếu LA độc lập. Test proof của capture khác phải bị bác bỏ. |
| B2 | `wave1/bench-fw`, `experiments/tools/check_bench.py:225–260`, `firmware/capture_i2s/main/capture.c:75–115` | **blocker** | Run tự ghi `firmware_build=BLOCKED`: chưa có ESP-IDF v5.4.2 hoạt động, nên firmware chưa compile, chưa chạy trên ESP32-S3; các packet/CRC/overflow được test bằng wire do Python tạo tại `check_bench.py:27–38`. Không có trace BCLK/WS/SD hoặc phép đo thông lượng UART/DMA thật. `TOOL_CHECK PASS` chỉ chứng minh host pipeline. | Thiết lập đúng ESP-IDF, build và lưu log/hash binary; chạy T02/T03 với trace LA, raw và manifest trước khi kết luận firmware sẵn sàng. Giữ T01–T06 ở `NOT_RUN` cho đến khi có fixture G0. |
| B3 | `wave1/dsp01`, `simulation/python/dsp01/dsp01.py:66–70` | **minor** | `response.csv` có 12 hàng cho cùng một tần số vì 3 cutoff × 4 implementation. Tần số tăng nghiêm ngặt trên từng đường, nhưng toàn cột chỉ không giảm; câu “thứ tự tăng dần” trong contract có thể bị trình đọc hiểu là tăng nghiêm ngặt toàn file. | Ghi rõ khóa sắp xếp là `(frequency_hz, cutoff_hz, implementation)` và kiểm tăng nghiêm ngặt theo từng đường trong contract hoặc tách CSV theo đường nếu downstream yêu cầu. |

Không phát hiện finding đối với `wave1/fig5`. Expected trực quan tại bốn mốc có sai số 0,5 dB, overlay được kiểm riêng và không dùng Fig.5 để tuyên bố PASS cho model ở 20 Hz. Các số T05/T06 trong run bench-fw là **tổng hợp TOOL_CHECK**, ví dụ SNR lần chạy mới 12,04123/12,04124 dB; không phải `BENCH_MEASURED` hoặc bằng chứng G2.

## Kết luận merge và việc tiếp

| Branch | Kết luận |
|---|---|
| `wave1/dsp01` | **Merge được** cho DSP01 `MODEL_SIM`; ghi chú B3 là minor, không chặn. |
| `wave1/fig5` | **Merge được** cho bảng số hóa và ghi chú bộ lọc số, với giới hạn nguồn đã khai báo. |
| `wave1/bench-fw` | **Chưa merge như firmware/bench sẵn sàng**. Sửa B1 và cung cấp build/trace theo B2. Có thể tái dùng riêng host pipeline ở mức `TOOL_CHECK`. |

Đề xuất STATUS/SESSION_STATE sau merge: DSP01 hiện thực và Fig.5 hoàn tất ở `MODEL_SIM`/`DERIVED`; host bench đạt `TOOL_CHECK`; firmware build `BLOCKED`, phép đo phantom và G2 vẫn `NOT_RUN`. DECISIONS chỉ cần ghi rõ phạm vi số hóa Fig.5 và mốc 100 Hz khi nhóm chốt; chưa có dữ liệu để đổi cảm biến. Wave 2 ưu tiên sửa proof packing, build đúng IDF, rồi T01–T06 theo thứ tự rail → clock/packing → phantom.
