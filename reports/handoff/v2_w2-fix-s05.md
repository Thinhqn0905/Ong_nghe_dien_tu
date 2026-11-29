# Bàn giao V2 — w2-fix-s05

## Task ID / Branch / Commit

- Gói `w2-fix-s05`, profile Codex-B, branch `v2w/w2-fix-s05`.
- `git merge v2/dual-path` fast-forward từ `787fe17d2ba37a70acd4459b875de3d498a31127` lên `9a6272c2f465ba56e376c896c58153cc71242c3c`. Lấy SHA của commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-fix-s05.md`.

## Goal

Sửa full scale PCM1808 và kiểm chênh lệch S05, xử lý S01–S04 trong phạm vi DSP/AB, nạp AFE Gate C1 vào ANA_DSP03 và kiểm regression V1.

## Inputs and source revisions

- Master prompt §1–3, 7, 15–16, output contract, handoff V1, D15–D36 và D-V2-03/08/09. [Review S01–S05](../../docs/design/dsp/review_scaling.md)
- Datasheet trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Đã kiểm header `%PDF` và SHA256 của các bản local.

  | Tệp | SHA256 | Phần dùng |
  |---|---|---|
  | `PCM1808_SLES177B.pdf` | `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` | Tr. 4 §6.3 full scale 3 Vpp tại VCC 5 V, tr. 6 HPF nội và điều kiện đo noise, tr. 16–17 format/timing. [TI](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
  | `INMP441.pdf` Rev 1.1 | `ddcc8ac55f9ff15e93760b5d01814bccbeF0cebbb3857e0fb3954b2b4973d150` | Tr. 10 và 12 độ nhạy sine dBFS peak, tr. 11 Figure 8–10 I²S. |
  | `ICS-40730_DS-000139_Rev1.1.pdf` | `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901` | Tr. 3 Table 1 độ nhạy SE −38 dBV tại 94 dB SPL/1 kHz, LF typical 20 Hz và SNR A-weighted, tr. 8 OUT− hở khi lấy SE, tr. 9 Figure 7 coupling. |
- Handoff C có tại `E:/PROJECTS/ong_nghe_wt/w1-afe/reports/handoff/v2_w1-afe.md`, giống bản đã merge. Bộ `transfer.csv`, `noise_budget.csv`, `budget_summary.json` và manifest của `20261128T173812Z_ANA_SIM_release2` được dùng từ gói evidence Git và có SHA256 trong profile. [Handoff C](v2_w1-afe.md) · [Profile AFE](../../simulation/python/ana_dsp/afe_profile.json)
- Replay dùng tone synthetic, PCG a0001 và tám WAV KAUH. Manifest của mỗi run ghi hash/cấu hình/dataset.

## Commands executed / tool versions

PowerShell, Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8. Hai run cuối của từng entry point đều exit 0.

```powershell
git merge v2/dual-path
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/ab_dsp/run.py
py -3.10 simulation/python/ana_dsp/integrate_afe.py
py -3.10 simulation/python/regress_all.py --afe-json simulation/python/ana_dsp/afe_profile.json
git diff --check
```

Dùng `pdftotext` đối chiếu trang datasheet, `pdftoppm -r 140 -png` render PDF đáp tuyến và Python kiểm SHA256, WAV, số liệu trước/sau và khả năng tái lập.

## Artifacts and evidence paths

Các tên run dưới đây nằm trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Mỗi run có `manifest.json`. Các run mới có thêm `run.log`.

| Hạng mục | Run và tệp cần xem |
|---|---|
| AB baseline 1,0 Vrms | `20261128T172718Z_AB_DSP01-04_replay` |
| AB sau sửa và tái lập | `20261128T175349Z_AB_DSP01-04_replay` và `20261128T175416Z_AB_DSP01-04_replay`. Xem `noise_snr.csv`, `band_energy.csv`, `pipeline.csv`, WAV, PNG/PDF và `review_checks.log` của run cuối. |
| ANA_DSP03 | `20261128T175143Z_ANA_DSP03_afe` và `20261128T175145Z_ANA_DSP03_afe`. Xem `checkpoints.csv` và `noise_band_average.csv`. |
| Regression | `20261128T175145Z_DSP_REGRESSION_smoke` và `20261128T175149Z_DSP_REGRESSION_smoke`. Xem `results.csv`. |

## Results

| Hạng mục | Kết quả |
|---|---|
| S05 / AB_DSP01–04 | **PASS · MODEL_SIM.** 3 Vpp = 1,5 Vpeak = 1,06066017 Vrms sine. SNR analog giảm **0,511525 dB** ở 29/29 dòng khi giữ nguyên noise FS. Tone 100 Hz dải 20–500 Hz giảm từ 69,098849 xuống 68,587324 dB. 10 nguồn replay, 60 WAV đúng header và số mẫu, 0 mẫu clip ADC hoặc overshoot DSP. Sai số checkpoint tone tối đa 0,000399 dB. |
| S01–S04 | S01 ghi `BLOCKED` hiệu chuẩn tuyệt đối ở sidecar. S02 đối chiếu đúng peak/RMS trong review và giao metric sine peak cho D. S03 dùng PCM16 canonical với SNR trước lượng tử. S04 giữ `PENDING_HARDWARE` cho proof I²S hai backend. Đề xuất file/dòng nằm trong [review scaling](../../docs/design/dsp/review_scaling.md#đề-xuất-cho-d). |
| ANA_DSP03 | **PASS · MODEL_SIM.** A1 gain danh định 10 V/V, Cin/Cout 2,2 µF, hai cực coupling xấp xỉ 0,72213/1,20371 Hz và ADC HPF 0,304 Hz. Nạp transfer phức từ C, suy hao điện tử 20/100 Hz −0,021467 dB. Tích hợp 8 điểm tần số và 3 dải nhiễu. PSD peak-FS tương đương 20–500 Hz là 9,99463×10⁻¹⁵ FS²/Hz trong kịch bản white/ADC ×1 của C. |
| Regression | **PASS · SYNTHETIC_TEST.** DSP01, DSP04/05, ANA_DSP02, AB_DSP04, ANA_DSP03_AFE, DSP_CONTRACT đều PASS. Pytest 24/24 mỗi run. |

## Scope of evidence

Replay và tích hợp AFE ở mức `MODEL_SIM`. Regression dùng `SYNTHETIC_TEST`. PSD tương đương và HPF mic thuộc `DESIGN_ASSUMPTION`. Đo phần cứng và phantom còn `PENDING_HARDWARE`.

## Limitations / assumptions

- Replay S05 dùng AFE/PSD giả định của baseline để cô lập tác động full scale. Biên độ analog trong replay chia theo mốc Vrms sine lịch sử, với áp suất nguồn WAV chỉ là surrogate. So sánh độ nhạy tuyệt đối còn `BLOCKED` đến khi có profile đo. a0001 có Nyquist nguồn 1 kHz và KAUH 2 kHz, WAV KAUH đã qua chain Littmann.
- ANA_DSP03 dùng kịch bản nhiễu **điện tử** tích phân theo dải của C. PSD phẳng tương đương bảo toàn công suất trong từng dải, còn phổ LF và nhiễu mic cần đo. Cột peak-FS dùng mốc 1,5 V. Khóa PSD của profile regression giữ mốc Vrms sine lịch sử để chạy hook xấp xỉ. ADC HPF là mô hình từ corner danh định, chưa có đặc tuyến số đo thật.

## Impact on V1 and shared interface

Hợp đồng chung raw signed24 chia 8388608, mono 16 kHz, raw trước DSP và PCM16 sau DSP vẫn áp dụng. Mọi SHA256 của 10 WAV raw digital khớp AB baseline. Phạm vi commit chỉ gồm DSP/AB, tài liệu và handoff. Run lịch sử được giữ.

## Open decisions / next step

Đề xuất bổ sung **D-V2-03** cho coordinator. Ghi rõ PCM 1 FS theo biên độ đỉnh, với 3 Vpp = 1,5 Vpeak và 1,06066017 Vrms dùng cho sine headroom. Yêu cầu profile có SHA256, gain AFE đo được, thang ADC, áp suất chuẩn và proof I²S từng backend để mở kết luận A/B tuyệt đối. D đối chiếu bảng S01–S04 trước G2/G3, áp dụng D-V2-09 cho MCLK GPIO8.

## Tự kiểm

| Checklist và rủi ro sai | Kiểm tra |
|---|---|
| §1–3, §16 và D-V2-03/08/09, lẫn phạm vi hoặc nhầm cấu hình | Diff chỉ trong phạm vi giao, hai cảm biến, raw mono 16 kHz. A1 và topology theo D-V2-08, timing thực chờ LA theo D-V2-09. |
| SLES177B tr. 4 §6.3, nhầm Vpp/Vpeak/Vrms | Tính độc lập `3/(2√2)`, kiểm config và toàn bộ 29 chênh lệch SNR analog đạt expected với sai số dưới 10⁻¹⁰ dB. Noise FS và 29 metric SNR digital khớp baseline. |
| S01–S04, INMP441 tr. 10/12 và Figure 8–10, PCM1808 tr. 16–17 | Kiểm 20 sidecar BLOCKED và ADC metadata chỉ ở nhánh analog. dBFS sine peak cao hơn mức RMS quy chiếu 1 FS peak 3,0103 dB. Kiểm WAV canonical và giữ proof LA ở mức PENDING_HARDWARE. |
| §7 ANA_DSP03, ICS-40730 tr. 3/8/9 và PCM1808 tr. 6, đếm hai lần HPF | So hash C, so từng ADC complex với HPF 0,304 Hz, kiểm gain điện tử phù hợp tải ở 100 Hz và so chênh lệch chuỗi/điện tử với đúng một HPF mic 20 Hz tại cả 8 điểm. |
| §7 AB_DSP02–03, sai band hoặc chuẩn hóa PSD | 58 dòng energy, hai tỷ lệ `nan` đúng ở tone 100 Hz trong dải 20–60 Hz. Tái tích phân PSD của ANA_DSP03 cho đúng µVrms trong cả 3 dải và kiểm tỷ số PSD chuẩn RMS/peak bằng 2. |
| §7 AB_DSP04, mất mẫu hoặc vượt Nyquist | Đọc lại 60 WAV đúng mono/Fs/số mẫu/dtype, đối chiếu xử lý block 257 với toàn chuỗi, giữ giới hạn native Nyquist trong metric. |
| §15–16, tái lập và trình bày | Đã render, xem 1/1 trang PDF và đủ 5 PNG cuối. Thêm thang màu STFT và đánh dấu Nyquist nguồn 1 kHz trên PSD a0001. AB có 91/92 output trùng byte giữa hai run, PDF khác metadata và raster trùng byte. ANA có 3/3, regression 4/4 output trùng byte. Hash từng output khớp manifest. |

Lần tích hợp đầu dừng ở sanity-check gain vì ngưỡng 0,1% chưa tính suy hao tải ở 100 Hz. Mức mô phỏng thực tại điểm này là 19,96814 dB so với 20 dB danh định. Đã dùng biên kiểm model 0,05 dB và chạy lại hai lần.
