# SIM2-S: mô phỏng end-to-end prototype PCB v1 (tim/phổi → mic → AFE/ADC → DSP firmware → PCM16)

Ngày 2026-12-16. Mức bằng chứng: **MODEL_SIM** (không có BENCH_MEASURED). Câu hỏi owner: "v1 có thu được tín hiệu tim/phổi tốt không, xác suất cao không?"
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T121417Z_HWV1_SIM2-S/` (`manifest.json` có sha256 input, phiên bản, lệnh; `results.json`; `run.log`; `sim2s_overview.png`; WAV PCM16 8 kHz nominal có/không nhiễu; kết quả đối chứng MATLAB `xcheck_matlab_result.txt`).
Script: `hardware/pcb_v1/review/sim2/SIM2-S/sim2s.py` (Python 3.10, numpy 2.0.2, scipy 1.15.3, seed 20261216, N = 20 000 mẫu/ô), `xcheck_sim2s.m` (MATLAB R2025a).
Lệnh: `python -I hardware/pcb_v1/review/sim2/SIM2-S/sim2s.py --out <RUN> --n 20000`.
Owner đổi IC (ICS-43434 số trên Main; ICS-40730 + MCP6022 + PCM1808 trên Cartridge) không tính là bug.

## 1. Kết luận ngắn

| | Tim (SNR 20–200 Hz) | Phổi (SNR 100–1000 Hz) |
|---|---|---|
| Điều kiện trung tâm | S1 đỉnh 90 ± 10 dB SPL tại khoang chestpiece | 34,6 ± 10 dB SPL (dải 400–800 Hz) |
| ICS-43434 (số), trung vị [p5; p95] | **31,2 dB** [18,4; 43,8] | **4,7 dB** [−9,4; 19,4] |
| ICS-40730 (analog), trung vị [p5; p95] | **31,1 dB** [18,4; 44,1] | **5,0 dB** [−9,6; 19,6] |
| P(SNR > 20 dB) số / analog | 0,92 / 0,92 | 0,04 / 0,05 |
| P(SNR > 10 dB) (ngưỡng nội bộ T05–T06) | 1,00 / 1,00 | 0,29 / 0,30 |
| Mức tối thiểu để SNR = 20 dB (nhiễu danh định) | S1 đỉnh ≥ **77,7 dB SPL** (số) / 77,9 (analog) | **48,3 dB** (số) / 48,2 (analog) ở 400–800 Hz |

- **Tim: nhiều khả năng thu được tốt, nhưng xác suất phụ thuộc vào một mức âm chưa được đo.** Nếu S1 tại khoang chestpiece ≥ ~78 dB SPL đỉnh thì SNR > 20 dB. Nếu mức chỉ 70 ± 10 dB (giả định cũ của repo) thì P(SNR > 20) = 0,14 và P(SNR > 10) = 0,56. Dù vậy tỉ số đỉnh/nhiễu (PNR) của S1 vẫn trung vị 27–28 dB, P(PNR > 10 dB) ≥ 0,997. Vì vậy S1/S2 **thấy được** trên dạng sóng gần như chắc chắn, còn SNR trung bình theo thời gian thì phụ thuộc mức.
- **Phổi: không thể hứa "tốt" chỉ từ phần cứng.** Với mức 34,6 dB (nguồn literature) SNR trung vị chỉ ~5 dB. Giới hạn là nhiễu âm (tiếp xúc, phòng), không phải mạch: nếu chỉ tính nhiễu điện tử thì SNR phổi là 23 dB (số) và 31 dB (analog).
- **Số và analog tương đương** trong mọi kịch bản có nhiễu tiếp xúc/phòng, vì nhiễu âm chiếm 84–99 % công suất nhiễu. Analog chỉ hơn 8–11 dB về nhiễu điện tử (EIN 21,9 so với 30 dBA SPL), và lợi thế này chỉ hiện ra khi nhiễu âm giảm xuống kịch bản "yên tĩnh" (phổi: 15,6 dB số, 16,8 dB analog).
- Gain BLE: xem §5. Mức âm tim thường không đặt ADC vào clip; gain +12 dB mặc định an toàn tới S1 ~ 100 dB đỉnh.
- Hai điểm bất định lớn nhất (mức âm tại khoang và mức nhiễu tiếp xúc) đều **chưa có số đo** trong repo. Kết quả là xác suất có điều kiện, không phải dự báo đã kiểm chứng.

## 2. Mức âm và nhiễu đầu vào (nguồn hoặc giả định)

| Đại lượng | Giá trị dùng | Nguồn / mức | Ghi chú |
|---|---|---|---|
| S1 đỉnh tại khoang chestpiece (áp suất "bị chặn", V_cp = 1 cm³) | 3 mức trung tâm 70 / 90 / 112 dB SPL đỉnh, mỗi mức ±10 dB đều | Cận trên 112 dB (8–9 Pa đỉnh): Zimmermann 2011, khoang kín ~300 mm³ dán ngực, sau HPF 25 Hz (`flow/hs/hs-system2.md`, SOURCE_REPORTED, repo chưa có file nguồn để kiểm trang). Cận dưới 40–65 dB: giả định cũ trong `simulation/python/system/` (không có nguồn). **90 dB là điểm giữa tôi chọn: ASSUMPTION** | `literature_mems_stethoscope.md` không có trong repo, chỉ có trích dẫn gián tiếp |
| Âm phổi hít vào, thở yên | 34,6 dB SPL trong dải 400–800 Hz (và 50 dB cho thở sâu: ASSUMPTION), ±10 dB | Nguồn: Intern Med 2015, doi:10.2169/internalmedicine.54.3161, qua `flow/hs/hs-system2.md` (SOURCE_REPORTED) | Hình dạng phổ lấy từ 4 file KAUH v3 (CC BY 4.0) |
| Nhiễu phòng khám | 40–60 dBA đều, phổ hồng 1/f | Giả định theo brief (không có nguồn trong repo) | Giảm 10–30 dB (đều) khi vào khoang chestpiece: **ASSUMPTION, không có số đo** |
| Nhiễu tiếp xúc/ma sát/sinh lý (trạng thái ổn định) | 30–50 dB SPL (rms 20–200 Hz), phổ f^−1,5 | **ASSUMPTION thuần, repo không có số**. Cọ xát đột ngột không nằm trong thống kê này | Chiếm 84–93 % công suất nhiễu danh định |
| ICS-43434 | −26 dBFS ở 94 dB SPL (±1 dB), SNR 64 dBA (low-power mode 16 kHz) → EIN 30 dBA SPL, PSD trắng, đáp ứng HP bậc 2 −3 dB tại 60 Hz | DECISIONS D-V4-01 (trích DS-000069; datasheet **không có trong repo**, tôi không kiểm lại trang) + brief | Dạng HP bậc 2 là ASSUMPTION; −19 dB tại 20 Hz, −6 dB tại 45 Hz |
| ICS-40730 + AFE + PCM1808 | −38 dBV/Pa (SE, ±1 dB), gain 9,97×, FS ±1,5 V, EIN hệ thống 21,9 dBA SPL (SNR 72,1 dBA), HP mic 20 Hz bậc 2 giả định, HP AFE 1,18 Hz | HV-C F7, F8, F9 (CIRCUIT_SIM + DS-000139) | PSD trắng (HV-C cũng giả định) |
| Tín hiệu | Tim: S1/S2 tổng hợp 72 bpm (S1 45/80 Hz, S2 70/130 Hz, τ 30 ms, tham số tôi đặt: ASSUMPTION) và bản ghi thật PhysioNet 2016 a0001 (Meditron, ODC-By 1.0, sha256 `54af4b3b…8aa0`). Phổi: 4 file Normal KAUH v3 chế độ Diaphragm (DP100/102/103/109) | `references/notes/kauh_lung_v3.md`, `simulation/python/dsp02_03` | a0001 và KAUH là bản ghi qua ống nghe điện tử nên đã chứa nhiễu riêng; số trên a0001 vì thế hơi bi quan cho nhiễu thật nhưng không "sạch" |

Chuyển đơn vị: 0 dB SPL = 20 µPa. Tim dùng **đỉnh** S1. Phổi dùng **rms dải 400–800 Hz**.

## 3. Chuỗi mô hình

1. Khoang chestpiece (áp suất bị chặn, V_cp = 1 cm³) → **adapter B2** (acoustic_model: ống PVC 30 mm, ID 4 mm, đoạn inlet, junction, nhánh D hoặc A) → áp suất tại cổng mic. Hàm truyền chuẩn hóa theo áp suất bị chặn. Gần phẳng ~ −4 dB trong 30–500 Hz (do khí thêm ~555 mm³), đỉnh cộng hưởng +24 dB gần 1,7 kHz (ngoài dải tim, ở rìa trên dải phổi).
2. Đáp ứng LF của mic và độ nhạy → mã 24-bit (làm tròn 24-bit).
3. **DSP firmware** (hệ số SOS đọc trực tiếp từ `dsp_sos.c`, đã assert khớp `scipy.signal.butter` ≤ 1e-9): AA Butterworth bậc 4, 3,4 kHz ở 16 kHz → lấy mẫu 1/2 → SOS tim 20–500 Hz hoặc phổi 50–2000 Hz ở 8 kHz → gain BLE [−12, +24] dB → làm tròn và bão hòa PCM16. Đây là bản dựng lại Python của C (không biên dịch C).
4. SNR (như T05–T06): `10·log10(P_tín_hiệu / P_nhiễu)` trong dải sau DSP, công suất trung bình theo thời gian (toàn bản ghi, kể cả khoảng lặng giữa S1/S2). Cách tính: giải tích theo PSD cho nhiễu và mô phỏng miền thời gian cho tín hiệu; Monte Carlo 20 000 mẫu mỗi ô (mức, nhiễu phòng, giảm phòng, nhiễu tiếp xúc, độ nhạy ±1 dB, nhiễu điện tử ±2 dB, nhiễu LF thừa 0–6 dB dưới 200 Hz, file nguồn).

Phạm vi mô hình truyền âm theo từng đường:
- **Analog (ICS-40730 trên Cartridge)**: có mô hình, nhánh A của B2 (lỗ carrier Ø2,05 mm).
- **Số (ICS-43434 trên Main)**: **chỉ gần đúng**. Nhánh D trong CAD là hình học cổng INMP441 (lỗ carrier Ø0,8 mm). Cổng của ICS-43434 và cách mic trên Main nối với FT-801 qua U3 chưa có trong CAD. Phần này ảnh hưởng ít tới kết luận (hàm truyền hai nhánh gần trùng nhau dưới 1 kHz), nhưng chưa được kiểm.

## 4. Kết quả Monte Carlo (SNR sau DSP, gain tối ưu, trung vị [p5; p95])

| Nguồn / mức trung tâm | Số (ICS-43434) | Analog (ICS-40730) | P(>20 dB) số / analog | P(>10 dB) số / analog |
|---|---|---|---|---|
| Tim tổng hợp, S1 70 ± 10 dB | 11,2 [−1,6; 24,0] | 11,2 [−1,7; 24,1] | 0,14 / 0,14 | 0,56 / 0,56 |
| Tim tổng hợp, S1 90 ± 10 dB | 31,2 [18,4; 43,8] | 31,1 [18,4; 44,1] | 0,92 / 0,92 | 1,00 / 1,00 |
| Tim tổng hợp, S1 112 ± 10 dB | 53,1 [40,5; 65,9] | 53,1 [40,3; 66,1] | 1,00 / 1,00 | 1,00 / 1,00 |
| Tim thật a0001, 90 ± 10 dB | 24,8 [12,3; 37,6] | 27,9 [15,0; 40,8] | 0,72 / 0,83 | 0,98 / 1,00 |
| Phổi KAUH, 34,6 ± 10 dB | 4,7 [−9,4; 19,4] | 5,0 [−9,6; 19,6] | 0,04 / 0,05 | 0,29 / 0,30 |
| Phổi KAUH, 50 ± 10 dB (thở sâu, ASSUMPTION) | 20,1 [5,8; 34,8] | 20,3 [6,0; 34,8] | 0,51 / 0,51 | 0,88 / 0,88 |

Tỉ số đỉnh S1 trên nhiễu rms trong 20–200 Hz (PNR, tim tổng hợp): trung vị 27,9 / 27,3 dB (70 dB), 48,0 / 47,3 dB (90 dB) cho số / analog. P(PNR > 10 dB) ≥ 0,997 ở cả ba mức. Ngưỡng "thấy được S1/S2" PNR > 10 dB là **ngưỡng tôi chọn** (repo chỉ có mục tiêu nội bộ SNR ≥ 10 dB ở T05–T06; ngưỡng 20 dB "nghe rõ" là của owner, repo không có nguồn).

Ngân sách nhiễu danh định (tim 90 dB, phổi 34,6 dB; phòng 50 dBA giảm 20 dB, tiếp xúc 40 dB):

| | Tiếp xúc | Phòng | Điện tử | SNR nếu chỉ có nhiễu điện tử |
|---|---|---|---|---|
| Tim số / analog | 91 % / 93 % | 7,7 % / 6,5 % | 1,6 % / 0,1 % | 50 dB / 61 dB |
| Phổi số / analog | 84 % / 86 % | 13 % / 14 % | 3,2 % / 0,5 % | 23 dB / 31 dB |

Độ nhạy (đổi một biến, SNR danh định tim 32,3 dB, phổi 6,3 dB): mức tín hiệu ±10 dB → ±10 dB 1:1. Nhiễu tiếp xúc 30↔50 dB → tim 39,6↔22,6 dB, phổi 12,4↔−3,0 dB. Nhiễu phòng 40↔60 dBA → tim 32,6↔30,0 dB, phổi 6,9↔2,9 dB. Độ nhạy mic ±1 dB và nhiễu điện tử ±2 dB: dưới 0,2 dB. Kịch bản tốt nhất (phòng 40 dBA, giảm 30 dB, tiếp xúc 30 dB): tim 41,9/42,3 dB, phổi 15,6/16,8 dB (số/analog). Kịch bản xấu nhất (60 dBA, giảm 10 dB, tiếp xúc 50 dB): tim 20,0/20,1 dB, phổi −7,0 dB.
**Rò khí / phòng lọt thẳng vào khoang**: nếu giảm phòng = 0 dB (kín khí kém, nhiễu phòng đi thẳng): tim 22,9/23,4 dB (50 dBA), 13,4/13,9 dB (60 dBA); phổi −5,2 dB (50 dBA), −14,9 dB (60 dBA). Đây là chặn dưới thô cho rò, vì mô hình rò trong acoustic_model làm tín hiệu giảm 5–23 dB ở 20 Hz nhưng không đưa nhiễu phòng vào đường rò, nên SNR "có rò" trong `results.json` (`leak`) thay đổi ít và **không nên dùng** thay cho con số này.

## 5. Gain BLE tối ưu, PCM16 và clip

- Gain tối ưu = lớn nhất sao cho đỉnh (tín hiệu + 4σ nhiễu) không vượt −3 dBFS PCM16, kẹp [−12, +24] dB, bước 1 dB.
- Tim S1 70–90 dB, phổi 34,6–50 dB: tối ưu **+24 dB** (đã tới giới hạn). Với S1 112 ± 10 dB: số trung vị +16 dB (p5–p95 +7…+24), analog +9 dB (0…+18). Analog nhạy hơn số 7,5 dB (đỉnh trên ADC 0,0837 so với 0,0354 FS/Pa) nên cần gain thấp hơn tương ứng.
- Xác suất clip PCM16 nếu cố định gain (đã tính cả nhiễu): S1 90 ± 10 dB: 0 ở +0, +12 và +24 dB (analog +24 dB: 5e-5). S1 112 ± 10 dB: số 0 / 12 % / 72 %, analog 0 / 45 % / 100 % ở +0 / +12 / +24 dB. Phổi 50 ± 10 dB ở +24 dB: số 3 %, analog 24 %.
- Clip ADC trước DSP: xác suất 0 trong mọi kịch bản (≤ 122 dB đỉnh, đỉnh trước DSP cho analog ~0,031 FS/Pa, clip ở ~32 Pa).
- Lượng tử PCM16 không làm giảm SNR khi gain ≥ 0 dB trong kịch bản có nhiễu tiếp xúc (SNR ở +0 và +24 dB chênh < 0,1 dB), vì nhiễu tổng ≈ 1–2 LSB rms ở +0 dB. Nếu sau này nhiễu âm thấp hơn nhiều thì nhiễu điện tử chỉ ~0,1 LSB rms ở +0 dB, khi đó lượng tử PCM16 sẽ chiếm ưu thế. Khuyến nghị: **mặc định +12 dB** (không clip cho tim ≤ ~100 dB đỉnh, đủ nâng nhiễu lên trên 1 LSB). Phổi thở yên nên dùng +24 dB. Tim mạnh hoặc dùng analog ở S1 ≥ 105 dB đỉnh thì hạ xuống 0 đến +6 dB (hoặc AGC theo bộ đếm clip của firmware).
- Dạng sóng tim đường số ở +24 dB, S1 90 dB: đỉnh ~ 4 300 LSB (khoảng −17,6 dBFS PCM16), còn dư ~17 dB (analog cao gấp ~2,1 lần).

## 6. Kiểm chứng mô hình

| Kiểm tra | Kết quả |
|---|---|
| Giải tích so với mô phỏng miền thời gian (DSP firmware + làm tròn 24-bit + PCM16), 4 ca | chênh ≤ 0,08 dB (tim số 32,27 vs 32,29; tim analog 32,11 vs 32,11; phổi số 11,07 vs 11,14; phổi analog 11,17 vs 11,25) |
| MATLAB R2025a đối chứng độc lập (SOS + decimate + pwelch, cùng dữ liệu trước DSP), tim số danh định | 32,2889 dB so với Python 32,2890 dB, chênh 0,0000 dB |
| Hệ số SOS 8 kHz tim/phổi trích từ `dsp_sos.c` | khớp scipy.butter ≤ 1e-9 |

Hai phép đầu chỉ chứng minh mã tính đúng cho **mô hình này**, không chứng minh các giả định về âm học.

## 7. Điều mô hình KHÔNG bao được

1. **Mức âm thật tại da qua chestpiece FT-801/B2** (xem bảng §2). Mỗi 1 dB sai mức làm SNR sai 1 dB.
2. **Nhiễu tiếp xúc, ma sát, hơi thở, cử động, nhịp tim lẫn vào phổi**: giả định thuần; cọ xát đột ngột (xung) không có trong thống kê ổn định.
3. **Kín khí chestpiece, độ rò, áp lực tay, độ cứng màng**, và nhiễu phòng lọt qua đường rò (mới có chặn dưới thô ở §4). Mô hình rò của adapter chưa có số đo (FT-801 chờ mẫu thật).
4. **Chất lượng hàn / cổng âm ICS-40730 (lỗ 1,5 mm so với 2,0 mm khuyến nghị, HV-C F4)**, che một phần cổng, pin 1 lật gương.
5. **EMI/RF ESP32, gợn rail 3V3_SYS và 5V_ANA vào mic/AFE**: HV-C F2/F3 cho PSRR analog −30 dB @ 100 Hz và buzz tương đương 49 dB SPL khi gợn 3V3 100 mVpp. Gợn thực chưa đo; số này đủ lớn để làm hỏng phổi (34,6 dB) và đáng kể với tim 70 dB.
6. **Settling AFE analog R1·C2 = 2,2 s**: firmware đã bỏ 14 s đầu; mô hình giả định trạng thái đã ổn định.
7. Đáp ứng LF thật của ICS-43434 (tôi giả định HP bậc 2 ở 60 Hz; datasheet không có trong repo), đáp ứng ICS-40730 dưới 40 Hz, 1/f của mic, jitter MCLK, PSRR PCM1808.
8. Nhịp tim biến thiên, tạp âm tim bệnh lý, phổi bệnh (rale, wheeze) và thuật toán phát hiện/AI phía sau. Nguồn thật a0001 và KAUH chỉ dùng như dạng tín hiệu.
9. Ngưỡng 20 dB cho "nghe rõ" chưa có nguồn thính học trong repo; chỉ có mục tiêu nội bộ ≥ 10 dB (T05–T06).

## 8. Bench tối thiểu để chốt

1. **Hộp kín tĩnh âm hoặc ghép bơm áp (pistonphone/loa 94 dB @ 250 Hz, quét 20–1000 Hz) vào chestpiece + B2 cho từng mic**: đo độ nhạy, hàm truyền B2 thật, sàn nhiễu trong dải 20–200 và 100–1000 Hz (nhiễu điện tử thật, thay giả định EIN trắng). Lặp lại với BLE bật/tắt, USB cắm/rút, TX Wi-Fi/BLE, để định lượng EMI và gợn rail (HV-B #3, HV-C F2/F3).
2. **Thử rò**: bịt chestpiece lên cao su/phantom, đo suy giảm tại 20–60 Hz với rò cố ý (lỗ Ø0,1–0,3 mm).
3. **T05/T06 trên phantom tim S1/S2 và phantom phổi** (nguồn ON/OFF cùng gain, cùng dải, cùng môi trường 40–60 dBA), tính SNR bằng định nghĩa của repo. Chạy cả hai đường số và analog cùng lúc (`dual`).
4. **Thử người (khi được phép)**: ghi 30 s thở bình thường và 15 s nín thở tại ổ van tim và đáy phổi, phòng thật. Nín thở cho nhiễu nền tiếp xúc + phòng ở dải tim, đo luôn mức S1 đỉnh thực tế (quy ra Pa bằng hiệu chuẩn bước 1). Hai số này thay thế hai giả định lớn nhất.
5. Ghi bộ đếm `clip_hits` của firmware ở gain +12 / +24 dB với cùng thử nghiệm để chọn mặc định.
6. Đo thực gợn 3V3_SYS và 5V_ANA (scope) để chốt F2/F3.

## 9. Truy xuất

- Mô hình tái dùng: `mechanical/adapter/acoustic_model/` (`model.py`, `run.py`), hình học `mechanical/adapter/results.json` (sha256 trong manifest), hệ số `ong_nghe_wt/.../capture_i2s/main/dsp_sos.c`, nguồn tim `references/samples/physionet_2016/a0001.wav`, nguồn phổi `references/samples/kauh_lung_v3/` (4 file Normal DP100/102/103/109).
- Số HV-C dùng: gain 19,97 dB, SNR 72,1 dBA (EIN 21,9 dBA SPL), clip ADC 112,5 dB SPL (rms, sine), −38 dBV/Pa SE.
- Không sửa code/firmware/KiCad, không commit. Thư mục mới `hardware/pcb_v1/review/sim2/SIM2-S/` (script) và run ngoài git.
