# SIM3-SIG: mô hình cấp hệ thống chuỗi tín hiệu PCB v1 (Simulink, theo khung như firmware)

Ngày 2026-12-17. Mức bằng chứng: **MODEL_SIM** (không có BENCH_MEASURED). Owner đổi IC (ICS-43434 số trên Main; ICS-40730 + MCP6022 + PCM1808 trên Cartridge) không tính là bug.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T125013Z_HWV1_SIM3-SIG/` (`manifest.json`: sha256 đầu vào/script/đầu ra, phiên bản, lệnh, seed). Phiên bản: MATLAB R2025a Update 1 (25.1.0.2973910), Simulink, DSP System Toolbox, Parallel Computing (parsim 4 worker); Python 3.10.11 (numpy 2.0.2, scipy 1.15.3); gcc MinGW `-O0 -ffp-contract=off`.
Script: `hardware/pcb_v1/review/sim3/SIM3-SIG/` (`sim3_export.py`, `sim3sig_build.m`, `sim3sig_fw_step.m`, `sim3sig_front.m`, `sim3sig_adc_dsp.m`, `sim3sig_src.m`, `sim3sig_par.m`, `sim3sig_lib.m`, `sim3sig_bitexact.m`, `sim3sig_ble.m`, `sim3sig_ble_table.m`, `sim3sig_run.m`, `sim3sig_mc.m`, `sim3sig_post.m`, `fw_ref.c`, `readf64.m`). Mô hình `.slx` nằm ở thư mục run.

## 1. Kết luận ngắn

| Câu hỏi | Kết quả (điều kiện) |
|---|---|
| DSP firmware trong Simulink có khớp C? | **Bit-exact: sai lệch tối đa 0 LSB**, 0 / 2 304 000 mẫu PCM16 khác, đếm clip khớp (206 661 clip tổng, 0 ca lệch). 48 ca (4 vector × 3 mode RAW/HEART/LUNG × 16/8 kHz × 2 gain trong {−12…+24}) |
| SNR tim sau DSP so với SIM2-S | Khớp: ICS-43434 **32,57 dB** (SIM2-S miền thời gian 32,29; giải tích 32,27), ICS-40730 32,34 (32,11); phổi 11,30 / 11,39 (11,14 / 11,25). Lệch +0,15…+0,28 dB (xem §5). Monte Carlo S1 90 ± 10 dB: **P(SNR>20) = 0,921** so với 0,92 của SIM2-S |
| BLE liên tục không mất mẫu? | Phụ thuộc connection interval (CI) và số gói/sự kiện (ppe) mà **phone cấp**, không phải firmware. 8 kHz: không mất với CI ≤ 15 ms và ppe ≥ 2, hoặc CI 30 ms và ppe ≥ 4. 16 kHz: không mất với CI 7,5 ms (ppe ≥ 2) hoặc CI 15 ms (ppe ≥ 3); CI 30 ms cần ppe = 6; CI 50 ms luôn mất (§4) |
| Xác suất "tim SNR>20 dB VÀ không mất gói" | MC 480 ca (S1 90 ± 10): **0,556** [0,512; 0,600]; P(không mất gói) = 0,594. Con số này phụ thuộc phân bố (CI, ppe) tôi chọn đều, không phải phân bố thực. Có điều kiện CI ≤ 15 ms: xem §6 |
| Mức 70 ± 10 dB (giả định cũ) | MC 200 ca: P(SNR>20) = 0,145, P(đồng thời) = 0,075 |
| Settling 14 s kênh analog | Xem §7. Điểm mới: BLE chỉ hỗ trợ ICS-43434; kênh analog không đi qua DSP trên chip |

## 2. Mô hình đã dựng

Chuỗi (khung 256 mẫu, 16 ms, `FixedStepDiscrete`): `Signal From Workspace` (tim/phổi, nhiễu phòng, nhiễu tiếp xúc, nhiễu điện tử, quá độ khởi động) → khối `Front` (FIR adapter B2 2048 tap + HP mic 2 bậc 60 Hz số / 20 Hz analog + HP AFE 1,18 Hz cho analog, nhân độ nhạy → FS) → cộng nhiễu điện tử → ADC 24-bit (làm tròn, bão hòa) → từ I2S 32-bit (<<8) → `sim3sig_fw_step` (dsp_sos.c) → `To Workspace`. Ba nhánh DSP song song: S (tín hiệu), N (nhiễu), T (tổng, đúng thứ tự phép xử lý của SIM2-S). SNR = công suất băng S / N sau DSP (20–200 Hz tim, 100–1000 Hz phổi; Welch hann, bỏ 1 s đầu đầu ra).

Tái dùng từ SIM2-S (import `sim2s.py`, không viết lại): hiệu chuẩn mức, PSD nhiễu phòng/tiếp xúc, hàm truyền `Hac` adapter (nhánh D cho số, A cho analog), tim tổng hợp (60/72/90/105/120 bpm) và a0001, phổi KAUH, tham số mic. `Hac` đổi thành FIR 2048 tap (trễ nhân quả 512 mẫu = 32 ms): sai số biên độ so với `Hac` gốc 0,016 dB trong 20–500 Hz (0,019 dB trong 5–2000 Hz), năng lượng bị cắt 1,3e-4.
Quá độ khởi động analog: lấy dạng sóng điện áp chân ADC của SIM2-A (`wave_nom_R1=100k.npz`, R1 100k / C2 22µ danh định), quy về FS ±1,5 V.

**Chưa làm / phạm vi trung thực**
- PCM1808: chỉ có bão hòa FS ±1,5 V, lượng tử 24-bit và nhiễu quy đổi (EIN 21,9 dBA SPL của HV-C). **Không** mô hình bộ lọc decimation (HV-C F9: băng thông 7,26 kHz, ngoài dải quan tâm) và không mô hình HPF nội của PCM1808 (datasheet không có trong repo).
- AFE là hàm truyền (gain 9,97× gộp vào độ nhạy, HP 1,18 Hz), **không** nhúng mạch Simscape Electrical.
- BLE/USB là mô hình sự kiện rời rạc bằng script MATLAB (`sim3sig_ble.m`), chạy trên số mẫu/khung do khối DSP trong Simulink trả về, **không** nằm trong sơ đồ khối. Chưa dùng Stateflow/SimEvents.
- Firmware dùng `double` (dsp_sos.h: hệ số, trạng thái, `gain_linear` là double; PCM16 là đầu ra duy nhất kiểu nguyên). Không có phần fixed-point để mô hình hóa; Fixed-Point Designer không dùng.
- HP mic (Butterworth 2 bậc) dựng bằng bilinear có prewarp ở 16 kHz, không phải prototype analog như SIM2-S; khác biệt dưới 500 Hz không đáng kể nhưng không kiểm riêng.

## 3. Bit-exact với dsp_sos.c

Cách kiểm: harness `fw_ref.c` biên dịch cùng `dsp_sos.c` (sha256 `6148e348…478d`, trùng SIM2-S), gọi theo khối 256 từ như `capture_ble_app.c`; cùng đầu vào int32 (byte thấp ngẫu nhiên để kiểm `>>8`) chạy qua `sim3sig_fwtest.slx`.
Vector: tim giả lập có nhiễu, nhiễu ngẫu nhiên int32 toàn thang (kích clip), chirp 10 Hz–7 kHz, bậc DC. Kết quả `bitexact_results.csv`: max |Δ| = **0 LSB**, 0 mẫu khác trong 2 304 000, bộ đếm clip khớp mọi ca. Kể cả `pow(10, g/20)` của libm khớp MATLAB `10^(g/20)` ở các gain đã thử (−12, −5, 0, 7, 12, 24 dB); chưa thử đủ 37 giá trị gain nguyên.
Ghi chú: bit-exact đúng với biên dịch host `-ffp-contract=off`. Trên ESP32-S3 (Xtensa) double chạy bằng thư viện mềm; không kiểm khả năng khác ở bước làm tròn.

## 4. Đóng gói BLE và USB

Từ mã: `capture_ble_app.c` đọc khối DMA 256 mẫu/16 ms, DSP, rồi `ble_stetho_send_audio` chia mảnh ≤ floor((247−3−8)/2) = **118 mẫu/gói** (236 B PCM + 8 B header). **Không có hàng đợi riêng trong firmware**: `ble_gatts_notify_custom` thất bại thì `drops++` và các mẫu đó mất (số thứ tự `seq`/`sample_index` vẫn tăng, app thấy khoảng trống). Hàng đợi thực là buffer mbuf/ACL của NimBLE (tôi **không đọc được cấu hình thật**; không có `sdkconfig` đã build trong worktree), nên Q là tham số.
Lưu lượng: 16 kHz: 3 gói mỗi khối (118+118+20 mẫu), 187,5 gói/s, tải PCM 256 kbit/s + header; 8 kHz: 2 gói (118+10), 125 gói/s, 128 kbit/s. Gói đuôi 20/10 mẫu làm tốn thêm ~28 % số gói ở 16 kHz so với gom đủ 118 mẫu (đề xuất, chưa thử).
Firmware xin CI 7,5–15 ms, latency 0 (`ble_gap_update_params` 6–12 đơn vị); **phone quyết định** (không kiểm quy tắc iOS/Android trong repo).
Thời gian 1 gói 251 B + ACK trên PHY 1M ≈ 2,47 ms (tính từ cấu trúc gói): tối đa 3 gói/7,5 ms, 6 gói/15 ms. Hàng ppe > 3 ở CI 7,5 ms trong bảng dưới là lý thuyết (cần PHY 2M hoặc không khả thi).

P(không mất gói) trong 29 s, Q = 12, 50 pha sự kiện ngẫu nhiên mỗi ô, PER = 0 (`ble_table.csv`):

| fs | CI (ms) | ppe 2 | 3 | 4 | 5 | 6 | p95 trễ (ms) ppe 3 |
|---|---|---|---|---|---|---|---|
| 16 kHz | 7,5 | 1 | 1 | 1 | 1 | 1 | 11 |
| 16 kHz | 15 | **0** | 1 | 1 | 1 | 1 | 18 |
| 16 kHz | 30 | 0 | 0 | 0 | 0 | 1 | 122 (ppe 6: 32) |
| 16 kHz | 50 | 0 | 0 | 0 | 0 | 0 | ≥ 100 |
| 8 kHz | 7,5 | 1 | 1 | 1 | 1 | 1 | 9 |
| 8 kHz | 15 | 1 | 1 | 1 | 1 | 1 | 16 |
| 8 kHz | 30 | 0 | 0 | 1 | 1 | 1 | 119 (ppe 4: 31) |
| 8 kHz | 50 | 0 | 0 | 0 | 0 | 0 | ≥ 99 |

Tỉ lệ mẫu mất khi mất gói (16 kHz): CI 15/ppe 2: 6,9 %; CI 30/ppe 2–5: 50 % → 3 %; CI 50: 36–70 %. Q = 6, 12, 24 gần như không đổi kết quả (giới hạn là công suất sự kiện kết nối, hàng đợi chỉ hấp thụ cụm 3 gói): **hàng đợi lớn hơn không cứu được khi thông lượng không đủ**. Cô lập: PER lớp liên kết = 0 trong mô hình; thực tế mất sự kiện/retransmit làm ranh giới này xấu hơn.
**Kết luận**: truyền liên tục không mất mẫu cần CI ≤ 15 ms, ppe ≥ 3 (16 kHz) hoặc CI ≤ 15 ms (8 kHz). **8 kHz có biên rộng hơn** (chịu được CI 30 ms với ppe ≥ 4). Mặc định firmware lại là **16 kHz** (`decimate_8k = false` nếu app không yêu cầu 8 kHz) và gain khởi tạo 0 dB; app nên gửi 8 kHz và +12 dB (§5).
Không mô hình được (rủi ro chưa kiểm): Data Length Extension (nếu không có, gói 247 B bị chia ~10 mảnh LL 27 B và thông lượng sụp), thời gian chặn của `notify` trên task I2S (nguy cơ DMA overflow), CPU double mềm trên S3 (~16 000 mẫu/s × ~40 phép double/mẫu; **không đo**, cần đo thời gian xử lý khối 16 ms).

**USB (dual, I²S5 frame)**: mỗi khung `capture_dual_frame_t` = 128 B header + 256 × 4 B = 1152 B/256 mẫu/luồng; dual = 2 × 62,5 khung/s = **144 kB/s = 1,15 Mbit/s** (~12 % của trần lý thuyết USB FS 12 Mbit/s; trần bulk thực của USB-Serial/JTAG chưa đo). Bộ đệm TX 8192 B và ghi không chờ (`timeout 0`): nếu host ngừng đọc quá 8192/144 000 ≈ **57 ms** (dual; 114 ms một luồng) thì khung bị bỏ (`usb_dropped_packets` tăng). Đây là ước lượng số học, không mô phỏng USB.

## 5. Dạng sóng, SNR, gain và clip (8 kHz trừ ghi chú; nhiễu danh định LA 50 dBA, giảm 20 dB, tiếp xúc 40 dB, lfx 3 dB)

Hình: `fig_waveforms.png` (4 s tim/phổi, số/analog, PCM16 ra app).

| Ca (cùng điều kiện SIM2-S, G = +24 dB) | Simulink | SIM2-S miền thời gian |
|---|---|---|
| Tim tổng hợp, ICS-43434 | 32,566 | 32,289 |
| Tim tổng hợp, ICS-40730 | 32,342 | 32,114 |
| Phổi KAUH (file 1), ICS-43434, 34,6 dB | 11,298 | 11,140 |
| Phổi KAUH, ICS-40730 | 11,386 | 11,247 |

Lệch +0,15…+0,28 dB: nguyên nhân tôi **không tách** (khác thực hiện nhiễu và bỏ 1 s đầu; phổi SIM2-S có thể dùng file/độ dài khác). Phép so với SIM2-S giải tích (32,27/32,11) cho cùng bậc 0,2–0,3 dB. Coi là khớp trong ±0,3 dB, không phải đồng nhất bit. 16 kHz không decimate: tim 32,57 dB, phổi 11,31 dB (cùng SNR; `dec = 0` dùng hệ số 16 kHz). Tim thật a0001, 90 dB, G +12: 26,08 dB (SIM2-S số: 24,8 trung vị MC; không so trực tiếp).

Gain và clip (tim tổng hợp, S1 đỉnh dB SPL; clip = số mẫu PCM16 bão hòa trong 24 s):

| Đường | S1 | G = 0 | +12 | +24 |
|---|---|---|---|---|
| Số | 90 | SNR 32,54, đỉnh 276 LSB | 32,57, 1098 | 32,57, 4371 |
| Số | 112 | 54,54, đỉnh 3447 | 54,57, 13 724 | **53,57, clip 3845**, đỉnh 32 768 |
| Analog | 90 | 32,34, đỉnh 587 | 32,34, 2338 | 32,34, 9307 |
| Analog | 112 | 54,34, đỉnh 7338 | 54,34, 29 215 | **49,07, clip 11 943** |

Gain +24 dB cho S1 90 dB còn dư ~17 dB (số) / ~11 dB (analog); khớp SIM2-S §5. SNR không phụ thuộc gain trong khoảng 0…+24 khi nhiễu âm chiếm ưu thế; clip làm SNR giảm 1 dB (số) đến 5 dB (analog) ở S1 112 dB, +24 dB. Khuyến nghị giữ **+12 dB mặc định** (như SIM2-S).

## 6. Monte Carlo (parsim 4 worker, mô hình Simulink đầy đủ mỗi ca)

Biến (đều): S1 đỉnh L ∈ [80, 100] (trung tâm 90) hoặc [60, 80] (trung tâm 70); nhiễu phòng 40–60 dBA; giảm 10–30 dB; tiếp xúc 30–50 dB; độ nhạy ±1 dB; nhiễu điện tử ±2 dB; nhiễu LF thừa 0–6 dB; nhịp {60, 72, 90, 105, 120} bpm; fs {16, 8} kHz; CI {7,5; 15; 30; 50} ms; ppe 2–6; pha CI ngẫu nhiên; Q = 12; PER 0; gain +12 dB; ICS-43434, 24 s/ca. "Không mất gói" = `drops == 0` trong cả bản ghi.

| Batch | N | P(SNR>20) [95 % Wilson] | P(không mất gói) | P(đồng thời) | P(clip) |
|---|---|---|---|---|---|
| S1 90 ± 10 | 480 | 0,921 [0,893; 0,942] | 0,594 [0,549; 0,637] | **0,556** [0,512; 0,600] | 0 |
| S1 70 ± 10 | 200 | 0,145 [0,103; 0,200] | 0,570 [0,501; 0,637] | 0,075 [0,046; 0,120] | 0 |

SNR tim (90 ± 10): p5/p50/p95 = 18,2 / 31,7 / 45,9 dB. Theo CI (batch 90): P(đồng thời) 16 kHz: CI 7,5 → 0,93; 15 → 0,72; 30 → 0,23; 50 → 0; 8 kHz: 0,96 / 0,92 / 0,57 / 0. Nếu app ép CI ≤ 15 ms và ppe ≥ 3 thì P(không mất gói) = 1 và P(đồng thời) ≈ P(SNR>20) ≈ 0,92. Hình `fig_mc_L90.png`, `fig_mc_L70.png`; dữ liệu `mc_L90.csv`, `mc_L70.csv`.
Thời gian chạy: tổng thời gian mô phỏng từng ca 1799 s (trung vị 3,6 s/ca, tối đa 10,1 s) cho 480 ca, 1373 s tường (gồm khởi động pool); 200 ca L70: 808 s tổng, 467 s tường. Kịch bản tuần tự ~4–7 s/ca; kiểm bit-exact 144 s (48 ca); bảng BLE 621 s (6000 mô phỏng).
Tính độc lập: các ca dùng chung một bộ nhiễu đơn vị (seed 20261216, 40 s), chỉ khác hệ số và nhịp tim, nên 480 ca không phải 480 thực hiện nhiễu độc lập.

## 7. Settling kênh analog (14 s) và trải nghiệm

Phát hiện về phạm vi firmware: `capture_ble_app.c` chỉ phục vụ ICS-43434 (yêu cầu sensor khác bị bỏ qua, cảnh báo log); DSP trên chip chỉ có ở đường BLE. Kênh analog (PCM1808) chỉ có ở app `dual`/USB, gửi khung thô 24-bit, **không qua `dsp_sos.c`**. Vì vậy DSP trên kênh analog ở dưới là DSP chạy phía host (giả định).
Cấu hình: số bỏ 16 khối = 256 ms; analog `CAPTURE_PCM1808_SETTLING_MS = 14000` (875 khối) → người dùng chờ ~14 s ở đường analog (so 0,26 s).

Mô phỏng (tim 90 dB, ICS-40730, gain +12, DSP host khởi động sau thời gian bỏ Td; `fig_startup.png`):
- Điện áp ADC: bão hòa FS đến 0,18 s; > 0,1 FS đến 4,49 s; > 0,01 FS đến 7,21 s (dạng sóng danh định SIM2-A).
- Phần dư ở đầu ra bandpass 20–500 Hz so với chạy không có quá độ: Td = 0: rms 6325 LSB giây đầu, 65 clip PCM16 (hỏng); Td = 3,5 s (giá trị mặc định cũ): rms 68 LSB giây đầu (−14,7 dB so với tín hiệu), đỉnh 719 LSB, 0 clip, các cửa sổ 1 s sau < −40 dB; Td = 14 s: 0,5 LSB (−56,7 dB), đỉnh 10 LSB.
- Nghĩa là với **DSP có bandpass 20 Hz**, quá độ khởi động (tần số rất thấp) bị chặn mạnh; 14 s thừa so với nhu cầu của băng tim ở ca danh định, và ~4,5–5 s có vẻ đủ. **Không nên rút ngắn dựa trên một ca danh định**: SIM2-A (MC 300 ca) cho thời điểm |ADC| < 5 mV có p99 12,3 s, max 12,8 s; dữ liệu thô 24-bit và chế độ RAW (DC-blocker r = 0,996) nhạy hơn bandpass. Giữ 14 s đến khi bench xác nhận.

## 8. Rủi ro mới

1. BLE mất mẫu im lặng nếu phone cấp CI ≥ 30 ms hoặc ppe thấp; firmware mặc định 16 kHz là chế độ khó nhất và không có bộ đệm/ retry riêng ngoài buffer NimBLE.
2. Không biết Data Length Extension và cấu hình mbuf thật; không có `sdkconfig` build trong worktree.
3. DSP `double` trên ESP32-S3 (mềm): tải CPU chưa đo, có thể gây DMA overflow ở 16 kHz.
4. Analog không có đường BLE + DSP: nếu sản phẩm kỳ vọng ICS-40730 qua BLE thì chưa có firmware cho nó.
5. Gói đuôi nhỏ (20/10 mẫu) tăng ~28 % số gói ở 16 kHz.
6. Mô hình chưa có: PER BLE, quá độ nhiễu cọ xát, rò khí, EMI/gợn nguồn (SIM2-S §7 còn nguyên), tải USB host thực.

## 9. Truy xuất

Đầu vào: `dsp_sos.c/.h`, `ble_stetho.c`, `capture_ble_app.c` (worktree firmware), `sim2s.py`, `mechanical/adapter/results.json`, a0001.wav, 4 file KAUH, `SIM2-A/wave_nom_R1=100k.npz` (sha256 trong `manifest.json`). Đầu ra lớn ở thư mục run: `sim3sig_chain.slx`, `sim3sig_fwtest.slx`, `bitexact_results.csv`, `ble_table.csv`, `scenarios.csv`, `scenario_waves.mat`, `mc_L90.csv`, `mc_L70.csv`, `post_summary.txt`, `fig_*.png`, `*.f64` (nguồn/nhiễu xuất từ SIM2-S, 56 MB). Không sửa firmware/KiCad, không commit.
