# Review chéo scaling firmware ↔ DSP — `w2-review-scaling`

**Trạng thái:** `SYNTHETIC_TEST` cho đường host; `PENDING_HARDWARE` cho timing I²S, DMA và hiệu chuẩn A/B. Chỉ báo cáo, không sửa firmware, parser hay bench tools của D.

## Nguồn và chuẩn đối chiếu

| Nguồn | Điều kiện, trang/bảng |
|---|---|
| INMP441, DS-INMP441-00 Rev. 1.1, SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` | Tr. 10: −26 dBFS tại 94 dB SPL theo **biên độ đỉnh**; tr. 11–12, Fig. 8–10: 24 bit two's complement, MSB trước, trễ 1 SCK, 64 SCK/frame, 32 SCK/slot. PDF local `references/datasheets/INMP441.pdf` ở repo chính. |
| PCM1808, SLES177B Rev. Aug. 2015, SHA256 `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` | Tr. 4 §6.3: full scale 3 Vpp @ VCC 5 V; tr. 16 Table 2–3: slave, I²S 24 bit khi FMT low, 64 BCK/frame; tr. 17 Fig. 24: MSB trước và trễ 1 BCK trong I²S. PDF local `references/datasheets/PCM1808_SLES177B.pdf` ở repo chính; URL hãng: https://www.ti.com/lit/ds/symlink/pcm1808.pdf; metadata tải ghi 2026-11-28 UTC. |
| Repo | D-V2-03 trong `decisions/DECISIONS.md`; `docs/02_output_contract.md` dòng 14–15; `dsp/stetho_dsp/pipeline.py`; `simulation/python/ab_dsp/`; firmware/parser ở HEAD `3b93c893d0c24335c369fb222916088cff3a9930`. |
| D bench tools đang làm | Worktree `w3-benchtools`, HEAD `043d5771bc28138251c138d6d08f8d2d439f1cc1`, `bench_v2.py` SHA256 `d12758627e8d56e006643052437f55bcca77dc039b95cf1b5c80efe18c511937`, `bench.py` SHA256 `864fdff27489af7955cfdad2e69c15d64fb33cae0b653797bf547cf07e705930`. Đây là snapshot chưa commit của D, số dòng có thể đổi. |

Đối với cả hai nguồn I²S, `I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(32BIT, STEREO)` đặt 32 bit/slot và trễ một clock theo chuẩn Philips; firmware chọn slot rồi giữ nguyên từ DMA 32 bit (`firmware/capture_i2s/main/capture_backend.c:37,62–76`; `capture_format.h:58–62`). Parser lưu từ little-endian, `unpack24` dịch 0–8 bit và sign extend bằng XOR/trừ `2^23` (`experiments/tools/bench.py:234–257`). **Shift 8 chỉ là giả định** cho đến khi so bit LA với từ DMA trên từng backend. Test tổng hợp không thể xác minh ánh xạ phần cứng ESP-IDF hoặc timing trên dây.

## Bảng finding

| ID / mức | Vị trí | Finding và tác động | Đề xuất |
|---|---|---|---|
| S01 · **blocker** cho A/B tuyệt đối | `firmware/capture_i2s/main/Kconfig.projbuild:27–40`; `capture_profile.c:32–33`; `experiments/tools/bench_wire.py:40–43`; `w3-benchtools/experiments/tools/bench_v2.py:315–328,398–423` | Backend analog mặc định `gain_mdb = unknown`, `calibration_id = 0`; parser đổi sentinel thành `null`. Gói G2 kiểm cấu hình ổn định trong từng nhánh nhưng vẫn có thể báo `absolute_*` với đơn vị dB(FS/Pa) khi gain/calibration chưa biết. Điều đó không đủ cho so độ nhạy tuyệt đối có thể tái lập theo D-V2-03. | Chặn verdict **absolute A/B** nếu thiếu profile hiệu chuẩn có hash, gain AFE thực, thang ADC và điều kiện mức áp suất; cho phép so đáp tuyến tương đối 100 Hz với nhãn `CONDITIONAL`. Handoff profile chung cho DSP và G2. |
| S02 · **major** | `w3-benchtools/experiments/tools/bench_v2.py:53–59,167–174,467–470`; INMP441 DS tr. 10, 12 | `tone_level` là RMS so 1 FS **đỉnh**. Một sine có mức −26 dBFS theo datasheet INMP441 sẽ cho khoảng −29,01 dBFS rms ở metric này. Nhãn `dBFS rms` và chú thích đúng nội bộ, nhưng so trực tiếp với sensitivity −26 dBFS hoặc `AB_DSP` theo peak sẽ lệch 3,01 dB. | Ghi rõ `tone_peak_dbfs = 20log10(√2 × tone_rms_fs)` khi đối chiếu độ nhạy sine; giữ RMS cho noise/SNR, ghi convention trong CSV/sidecar. |
| S03 · **major** cho đo noise bằng WAV | `experiments/tools/bench.py:308–339`; `dsp/stetho_dsp/pipeline.py:61–67`; `simulation/python/ab_dsp/run.py:55–56` | Bench WAV cắt 8 LSB 24-bit bằng `>> 8` và không dither; DSP `pcm16` làm tròn và bão hòa. Sai khác trên cùng raw tối đa 1 LSB PCM16 (test xác nhận), nhưng noise và dynamic range thấp hơn khoảng −96 dBFS có thể biến dạng nếu dùng WAV. `AB_DSP` còn dùng scale 32767 cho cả hai dấu, khác đường DSP canonical ở âm rail. | Tính noise/SNR và so tuyệt đối từ raw 24 bit/float trước lượng tử; ghi `quantization=floor`, `dither=none`, `full_scale_counts=8388608`, `packing_shift` trong sidecar của mọi WAV. Thống nhất một hàm xuất PCM16 nếu cần bit-exact. |
| S04 · **major** | `experiments/tools/bench.py:234–257,321–339`; `w3-benchtools/experiments/tools/bench_v2.py:126–143`; INMP441 DS tr. 11–12; PCM1808 DS tr. 16–17 | Host có cơ chế proof LA bắt buộc cho `BENCH_MEASURED`; đúng hướng. Shift, vị trí slot và trễ một bit vẫn chưa có trace từ từng chip; test synthetic chỉ chứng minh decoder với word đã đóng gói đúng. Nếu shift sai, biên độ và dấu có thể sai lớn dù CRC và WAV hợp lệ. | Trước G2/G3 bench, lưu trace WS/BCK/SD + từ DMA tương ứng, cả mẫu âm/dương, kiểm duy nhất shift, kênh và 1-bit delay riêng cho INMP441 và PCM1808. Giữ `PENDING_HARDWARE` tới lúc đó. |
| S05 · **minor**, finding trước sửa | `simulation/python/ab_dsp/config.json:4–7`; `simulation/python/ab_dsp/run.py:93–96`; PCM1808 DS tr. 4 §6.3 | Model A/B ban đầu giả định `adc_full_scale_vrms=1.0`. PCM1808 danh định 3 Vpp sine tương đương 1,06066 Vrms; khác 0,512 dB. Đây là tham số model, không phải hiệu chuẩn ADC đo được. | Ghi rõ full scale **peak** 1,5 V / RMS 1,06066 V và hệ số AFE đo được; giữ run model cũ là `DESIGN_ASSUMPTION`, không suy ra độ nhạy thực. Xem kết quả sửa ở dưới. |

## Test chéo và phạm vi

`simulation/python/tests_dsp/test_fw_scaling.py` tự sinh một frame `I2S2` CRC hợp lệ cho INMP441 trái, PCM1808 trái/phải, thử word 24 bit ở shift 0 và 8. Có cực âm/dương, ±1, quanh ranh giới 256, byte đệm `0xA5`, metadata gain/calibration và ca cố ý giải sai shift. Dòng đi qua `bench_wire.receive` → `bench.unpack24` → `dsp.native_to_mono` → `dsp.filter_mono` → PCM16 bench/DSP. Oracle độc lập lấy integer signed24 / `2^23` và `scipy.signal.sosfilt`. Kết quả: 8/8 test PASS, mẫu 24 bit và float khớp đúng; DSP filter sai số ≤ `1e−12` FS; PCM16 lệch ≤ 1 LSB, rail bão hòa đúng. Mức bằng chứng chỉ `SYNTHETIC_TEST`; không thử ADC analog, I²S vật lý, acoustic hay hiệu chuẩn.

## Đề xuất quyết định D-V2-03 (bổ sung, coordinator ghi)

Giữ native signed 24 bit trong raw và chuẩn DSP `float = signed24 / 8388608`, 1 FS là **biên độ đỉnh**. Dùng cùng gain/calibration profile đã đo và hash trước khi so A/B tuyệt đối; để trống profile thì chỉ báo kết quả tương đối `CONDITIONAL`. Ghi riêng metric RMS dBFS và peak dBFS. WAV PCM16 là bản xuất nghe/trao đổi, không thay raw cho phép đo noise. Chỉ chốt shift/slot I²S sau proof LA riêng cho từng backend.

## Sửa trong phạm vi DSP/AB — `w2-fix-s05`

- S05: `ab_dsp/config.json` dùng 3 Vpp = 1,5 Vpeak = 1,06066017 Vrms theo PCM1808 SLES177B tr. 4 §6.3 tại VCC 5 V. Model cũ 1,0 Vrms được giữ trong run cũ để đối chiếu; SNR analog giảm 0,511525 dB khi noise FS giả định giữ nguyên. Chưa có hiệu chuẩn điện áp/áp suất thực nên S01 vẫn `BLOCKED` cho kết luận absolute A/B.
- S01: sidecar AB gắn `absolute_calibration_status=BLOCKED`; không tạo verdict absolute. S02: AB không có metric `tone_level` RMS dBFS, nên không đổi thuật toán; khi so sine với sensitivity INMP441 −26 dBFS **peak** (tr. 10), đổi từ RMS bằng +3,0103 dB. S03: AB dùng chung PCM16 canonical, noise/SNR vẫn tính trước lượng tử; metadata ghi cách lượng tử. S04: không có trace LA của hai backend; giữ `PENDING_HARDWARE`.
- Tự kiểm bổ sung: tone 100 Hz nằm ngoài dải 20–60 Hz; `band_energy.csv` hiện ghi `nan` cho tỷ lệ phần trăm của hai nhánh ở dải này khi input power gần 0, tránh tỷ số giả rất lớn. Không đổi các dải có năng lượng đầu vào xác định.

## Đề xuất cho D

Các vị trí dưới đây theo baseline đã hợp nhất Gate C1 (`9a6272c`). Đối chiếu khi tích hợp với gói sửa bench của D.

| Finding | File:dòng | Thay đổi cụ thể |
|---|---|---|
| S01 | `experiments/tools/bench_v2.py:327,429`; `firmware/capture_i2s/main/capture_profile.c:32–33` | Trước khi ghi `absolute_chain_transfer` hoặc `absolute_*`, yêu cầu profile hiệu chuẩn có SHA256, gain AFE đo được, full scale ADC, áp suất tham chiếu và điều kiện đo. `gain_mdb=-100001`/`calibration_id=0` hoặc thiếu trường thì đánh dấu `BLOCKED`; chỉ cho relative 100 Hz `CONDITIONAL`. Firmware tiếp tục truyền sentinel tới khi nạp profile đo. |
| S02 | `experiments/tools/bench_v2.py:173–174` | Giữ `tone_rms` và `tone_level` RMS. Thêm `tone_peak_dbfs = 20log10(√2 × tone_rms_fs)` cho sine khi đối chiếu INMP441 −26 dBFS peak tr. 10. Ghi quy ước trong CSV/sidecar và dùng RMS cho noise/SNR. |
| S03 | `experiments/tools/bench.py:308–347` | Metadata WAV ghi `quantization=floor`, `dither=none`, `full_scale_counts=8388608`, `packing_shift` đã xác minh. Metric noise/SNR dùng `samples` raw 24 bit hoặc float trước xuất WAV. Nếu cần WAV bit-exact với DSP, dùng chung hàm PCM16 canonical và ghi quy ước lượng tử tương ứng. |
| S04 | `experiments/tools/bench.py:266–301,326–344`; `experiments/tools/bench_v2.py:126–143` | Giữ yêu cầu proof LA: lưu WS/BCK/SD cùng từ DMA, cặp mẫu âm/dương, kiểm shift duy nhất, slot và trễ 1 bit riêng cho INMP441 và PCM1808. Chỉ đóng `PENDING_HARDWARE` sau khi có trace có hash của từng backend. |
