# Phiếu đo bench

Ghi board và preset cho mỗi ca. Fixture DevKit một nhánh nhận DIN GPIO6. Main V3 dùng GPIO6 digital và GPIO21 analog, thu bằng preset dual/USB I2S5. [Firmware](../handoff/12_firmware_handoff.md)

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
| A-B01 | VCC/VDD/VREF, strap và clock, VINL/R Vpp/DC, điểm SHORT/TERMINATED, Fs/tone, ADC scale từ hồi quy, headroom/clip | Scope/LA, bảng sweep f/level, ADC calibration, raw và proof | PENDING_HARDWARE · cần PCM1808/fixture |
| A-B02 | Trở ra pad, ratio đo dưới tải, gain/pha theo f, C hiệu dụng, bias, input-referred noise, BW và settle/clipping | Sơ đồ thực, calibration pad và ADC, sweep/noise, trace step, raw và proof | PENDING_HARDWARE · cần MCP6022 và ADC đã kiểm |
| A-B03 | Lô mic, lỗ carrier, bias/offset, rail/dòng, tone 20/30/40/60/1000 Hz, mean PCM, drops/clip, WAV 30 s | Ảnh/trace, reference, raw, proof, PCM24 và PCM16 | BLOCKED · BLOCKING_ANALOG_BENCH / PENDING_PROCUREMENT |
| P-B01 | CIN/COUT hiệu dụng, VIN/VOUT, tải, dropout/ripple, nhiệt ambient/thân theo thời gian, tải peak nếu đã duyệt | Bảng VIN × tải, scope, fixture/ảnh và log nhiệt | PENDING_HARDWARE |
| P-B02 | Ramp/dip đo thực, VIN/3V3/EN, thời điểm boot/reset và reset reason. GPIO1/VBAT lúc đọc, sai số, WARN/STOP/recovery | Trace đồng thời, DMM/calibration và console log | PENDING_HARDWARE |
| G1 | FT-801/mode, điểm/tải/góc, drive, reference/dải, nhìn lỗ, độ kín đối chứng, số lần gá và độ lặp | Ảnh, trace, log kiểm kín và dữ liệu reference | PENDING_HARDWARE |
| G2 | Nhánh/chiều dài/cavity, thứ tự AB/BA và lượt, từng f/gain/RMS reference/PCM, relative tại 100 Hz, delta/bất định, loại điểm | Raw+WAV, sweep/calibration, ghi tình trạng nguồn/kín từng điểm | PENDING_HARDWARE |
| G3 | Nguồn playback/quyền dùng, gain, file ON/OFF, SNR tim/phổi, handling/clipping/drop, đặc trưng lặp lại | Stimulus/hash, raw/PCM16/DSP WAV và metadata | PENDING_HARDWARE |
| G4 | Chênh đo và bất định, fit, procurement, tiêu thụ/độ ổn định, lựa chọn và người quyết định | Liên kết run thật của hai nhánh, quyết định coordinator | PENDING_HARDWARE |

## Chi tiết ca analog

| Mục cần điền | Actual và file gốc |
|---|---|
| Ảnh nhãn module/carrier, pin 1, bảng nhãn → chân IC, hai GND, rail–rail/rail–GND, strap/cách ly clock, giới hạn dòng | ___ |
| FT-2R theo [D-V2-16](fixture_two_rail.md): MPN/lô F1, R F1 ở 25/60 °C, R vòng, CH2 CV/CC, trace I_CH2 và điện áp tại CH2/MAIN.J6/MAIN.TP9/VCC của PCM1808 khi bật nguồn và thử bước tải | ___ |
| Rail dưới tải và ripple tại chân IC, VBAT sense tại MAIN.TP1 (VIN sau SW1 khi dùng nguồn qua LDO), dòng startup/ổn định, thời điểm EN/RX/clock | ___ |
| MCLK/BCK/WS mức V và Hz, BCK/frame, slot/trễ MSB, raw/proof LA mẫu âm và dương | ___ |
| A-B01 theo mức: Hz, generator Hi-Z/50 Ω, VINL DC và Vrms/Vpp sau tụ, PCM rms/peak, THD+N, fit/biên, clip/drop | ___ |
| A-B01 nền: SHORT/TERMINATED ở phía nguồn, giá trị termination, Fs, BW, RMS và phổ, ADC scale peak V/FS và uncertainty | ___ |
| A-B02 theo tone: Hz, Vrms trước pad, ratio Vout/Vin dưới tải, trở ra Ω, A1.TP11/MIC_P Vrms, A1.TP2/AMP_OUT và VINL Vrms, gain/pha và tương đối 100 Hz | ___ |
| A-B02 bias/step: VMID/VBIAS/AFE_IN/AMP_OUT/VINL, mốc rail/clock, thời gian vào cửa sổ ±10 mV, cỡ bước và điều kiện clipping | ___ |
| A-B02 nền: termination, nguồn/probe floor, RMS quy về MIC_P theo gain đo, các dải 20–60/20–500/50–2000 Hz và phương pháp tích phân | ___ |
| A-B03: lô/port, DC MIC_P/AFE/ADC, mức kích và tham chiếu ở mỗi tone, DC PCM/FS, bộ đếm transport, 480.000 mẫu ở 1 kHz và SHA256 WAV | ___ |

Đặt tiêu chí và giới hạn trước lượt thu, rồi ghi actual và sai số theo [mốc đối chiếu Gate C1](README.md#mốc-đối-chiếu-gate-c1). Đính kèm plan JSON, manifest phân tích và `metrics.csv`. Ghi cả các ca FAIL và liên kết run lặp.

## Các ca nguồn và phantom

**P-B01** · VIN ___ V. Tải ___ mA. VOUT ___ V. Ripple ___ mVpp ở BW ___. TA ___ °C. T case ___ °C tại ___ s. Trạng thái ___.

**P-B02** · Ca ramp/dip ___. Kênh/tần số mẫu ___. VIN/3V3/EN min/max ___. Độ dốc/thời gian ___. Settle trước đọc ___ ms. VBAT DMM/firmware ___ V. Lý do reset và thời điểm ___. WARN/STOP/recovery ___.

**G2 mỗi tone** · Lượt ___. Thứ tự ___. Nhánh ___. L tự do/cắt, ID, độ ngập ___ mm. F ___ Hz. Reference RMS/đơn vị ___. Output RMS/đơn vị ___. G(f) ___. Transfer/relative ___. Bất định ___. Quality ___. Ref/raw SHA256 ___.

**G3 mỗi cặp** · Playback/hash ___. Band ___ Hz. P_ON ___. P_OFF ___. SNR/bất định ___ dB. Xử lý DSP rev ___. Đặc trưng lặp và điều kiện loại ___.
