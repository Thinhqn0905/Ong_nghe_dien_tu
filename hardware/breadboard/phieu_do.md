# Phiếu đo V2

Mẫu phiếu trống cho mỗi ca. Điền actual từ file gốc và thực hiện trong thứ tự [README](README.md). Dùng PASS/FAIL cho ca có tiêu chí và file đo, PENDING_HARDWARE khi chưa chạy, PENDING_PROCUREMENT khi thiếu mẫu, BLOCKED khi thiếu đầu vào cụ thể.

| Trường chung | Điền trên mỗi run |
|---|---|
| ID ca/số lần/giờ UTC/người đo | ___ |
| MPN/lô, fixture rev, sơ đồ/harness và cấu hình/commit firmware | ___ |
| Dụng cụ, SW/phiên bản, giới hạn dòng/điện áp, probe/BW, đơn vị, calibration/uncertainty | ___ |
| Điều kiện, các tag nguồn/mic/ống/gioăng/kẹp, ảnh nối, short/continuity/ESD | ___ |
| Fs danh nghĩa/thực, channel/slot, format/packing/scale, overflow/drop/CRC/clip, cửa sổ | ___ |
| Tiêu chí trước đo, actual, sai khác/bất định, lý do và outcome | ___ |
| Vị trí manifest/run, các raw xuất và SHA256 | ___ |

| ID | Giá trị phải điền | File tối thiểu | Trạng thái trước đo |
|---|---|---|---|
| G0 | MPN/lô, pin map thật, port, kích thước, mode và fit, thông tin nguồn mẫu | Phiếu G0, ảnh hai mặt/ảnh thước, phiếu nguồn | PENDING_HARDWARE / PENDING_PROCUREMENT |
| D-B01 | I/V mic, jitter/ring, BCLK/WS, clock/frame, slot, bit delay, tone đọc và tolerance | Trace LA/scope, console, WAV + metadata | PENDING_HARDWARE |
| D-B02 | Thời lượng, frame/sample/CRC/overflow/gap, shift đối chiếu LA, peak FFT/sai số, clip | Trace, packing proof, wire/DMA raw, PCM16 WAV và metadata | PENDING_HARDWARE |
| A-B01 | VCC/VDD/VREF, clock/mode, VINL/R Vpp/DC, terminator và BW, noise theo band, full-scale/clipping, Fs/tone | Scope/LA, bảng sweep f/level, raw khi backend sẵn | PENDING_HARDWARE |
| A-B02 | Revision topology, tải, trở nguồn, DC, gain/pha theo f, input offset/noise, settle và clipping | Sơ đồ duyệt, sweep/noise và trace step | BLOCKED Codex-C |
| A-B03 | Carrier/lỗ, bias/offset, rail/dòng, gain và nhãn ADC, WAV 30 s, tone LF và 1 kHz, drops/clip | Ảnh/trace, noise/reference, raw và WAV | BLOCKED carrier/Codex-C/backend |
| P-B01 | CIN/COUT hiệu dụng, VIN/VOUT, tải, dropout/ripple, nhiệt ambient/thân theo thời gian, tải peak nếu đã duyệt | Bảng VIN × tải, scope, fixture/ảnh và log nhiệt | PENDING_HARDWARE |
| P-B02 | Ramp/dip đo thực, VIN/3V3/EN, thời điểm boot/reset và reset reason. GPIO1/VBAT lúc đọc, sai số, WARN/STOP/recovery | Trace đồng thời, DMM/calibration và console log | PENDING_HARDWARE |
| G1 | FT-801/mode, điểm/tải/góc, drive, reference/dải, nhìn lỗ, độ kín đối chứng, số lần gá và độ lặp | Ảnh, trace, log kiểm kín và dữ liệu reference | PENDING_HARDWARE |
| G2 | Nhánh/chiều dài/cavity, thứ tự AB/BA và lượt, từng f/gain/RMS reference/PCM, relative tại 100 Hz, delta/bất định, loại điểm | Raw+WAV, sweep/calibration, ghi tình trạng nguồn/kín từng điểm | PENDING_HARDWARE |
| G3 | Nguồn playback/quyền dùng, gain, file ON/OFF, SNR tim/phổi, handling/clipping/drop, đặc trưng lặp lại | Stimulus/hash, raw/PCM16/DSP WAV và metadata | PENDING_HARDWARE |
| G4 | Chênh đo và bất định, fit, procurement, tiêu thụ/độ ổn định, lựa chọn và người quyết định | Liên kết run thật của hai nhánh, quyết định coordinator | PENDING_HARDWARE |

**P-B01** · VIN ___ V. Tải ___ mA. VOUT ___ V. Ripple ___ mVpp ở BW ___. TA ___ °C. T case ___ °C tại ___ s. Trạng thái ___.

**P-B02** · Ca ramp/dip ___. Kênh/tần số mẫu ___. VIN/3V3/EN min/max ___. Độ dốc/thời gian ___. Settle trước đọc ___ ms. VBAT DMM/firmware ___ V. Lý do reset và thời điểm ___. WARN/STOP/recovery ___.

**G2 mỗi tone** · Lượt ___. Thứ tự ___. Nhánh ___. L tự do/cắt, ID, độ ngập ___ mm. F ___ Hz. Reference RMS/đơn vị ___. Output RMS/đơn vị ___. G(f) ___. Transfer/relative ___. Bất định ___. Quality ___. Ref/raw SHA256 ___.

**G3 mỗi cặp** · Playback/hash ___. Band ___ Hz. P_ON ___. P_OFF ___. SNR/bất định ___ dB. Xử lý DSP rev ___. Đặc trưng lặp và điều kiện loại ___.
