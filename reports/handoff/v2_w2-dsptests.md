# Handoff V2 — w2-dsptests

**Task ID / Branch / Commit:** W2-DSPTESTS, DSP01/04/05, ANA_DSP02/03, AB_DSP04 / `v2w/w2-dsptests` / baseline `6e89bced5b6013dda6d336ea030d153a7502d31e`; commit gói: `git log -1` tại branch này sau bàn giao.

**Goal:** kiểm hợp đồng `native → scale/offset → resample → mono → heart/lung → WAV`, thêm regression một lệnh, giữ checkpoint DSP V1 và V2, chuẩn bị cổng tham số AFE của C.

**Inputs and source revisions:** `decisions/DECISIONS.md` D15–D36 và D-V2-03; `docs/design/MASTER_PROMPT_V2.md` mục 2.7, 2.8, 7, 15, 16; `reports/handoff/v2_w1-dsp.md` từ baseline. ICS-40730 DS-000139 Rev 1.1 bản local SHA256 `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901`, `%PDF`, 15 trang: trang 3 Table 1 LF −3 dB 20 Hz typical; trang 7 Figure 3 đáp tuyến typical; trang 9 Figure 7 công thức coupling `fc=1/(2πCR)`. `configs/phase1.json` dùng DSP01 fc60 và Fs 16 kHz. Handoff C `E:/PROJECTS/ong_nghe_wt/w1-afe/reports/handoff/v2_w1-afe.md` chưa tồn tại lúc chạy.

**Commands executed / tool versions:** Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, pytest 9.1.1. Từ gốc worktree:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/regress_all.py
git diff --check
```

**Artifacts and evidence paths:** [`pipeline.py`](../../dsp/stetho_dsp/pipeline.py), [`test_contract.py`](../../simulation/python/tests_dsp/test_contract.py), [`regress_all.py`](../../simulation/python/regress_all.py), [hợp đồng và cách chạy](../../docs/design/dsp/regression_contract.md). Run kiểm cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173421Z_DSP_REGRESSION_smoke/`; run so sánh `20261128T173355Z_DSP_REGRESSION_smoke/`. Mỗi run có `results.csv`, `run.log`, hai WAV, `manifest.json` với SHA256.

**Results:**

| Kiểm | Kết quả | Mức bằng chứng |
|---|---|---|
| DSP01 | PASS: fc60 tại 20/40/60 Hz khớp −10,000/−5,119/−3,010 dB | SYNTHETIC_TEST / MODEL_SIM |
| DSP04/05 | PASS: cutoff heart/lung −3,01 dB, block 257 khớp one-shot <1e−12, FFT/PSD/STFT tone | SYNTHETIC_TEST |
| ANA_DSP02 | PASS: fc20@20 −3,0103 dB; fc60@20 −10,0000 dB | MODEL_SIM |
| AB_DSP04 | PASS: 48→16 kHz; 16000 mẫu/mode, clip 0, WAV mono PCM16 | SYNTHETIC_TEST |
| DSP_CONTRACT | PASS: 16 ca pytest gồm DC, impulse, tone, block, scale/offset, resample, mono, clip, gap, NaN/Inf, Fs, header/scale PCM16, native Nyquist | SYNTHETIC_TEST |
| ANA_DSP03_AFE | BLOCKED: thiếu JSON đã review từ C; `--afe-json` nhận gain/cực coupling/noise PSD và hash nguồn khi có | DESIGN_ASSUMPTION |

**Scope of evidence:** runner là smoke `SYNTHETIC_TEST`/`MODEL_SIM`, không chạy replay a0001/KAUH nặng và không tạo `BENCH_MEASURED`/`PHANTOM_MEASURED`. Outcome tổng `CONDITIONAL` vì AFE chưa có. Test API mới không thay đổi mô hình hoặc file kết quả DSP01–07/AB cũ.

**Limitations / assumptions:** `full_scale`, `gain`, `offset` do caller khai báo; chưa có calibration điện áp/áp suất thực. `gap_mask` phải đến từ metadata capture, nếu không pipeline không tự phát hiện mất mẫu. API bảo thủ từ chối mode lung khi native Fs ≤4 kHz vì biên 2 kHz bằng/vượt Nyquist; script replay A/B cũ báo dải hợp lệ riêng. JSON AFE chỉ kiểm kiểu/giá trị/transfer hữu hạn, chưa kiểm nguồn đơn vị, ADC HPF và noise thực. Không có đồ thị/PDF/CAD mới; WAV đã đọc lại header và mẫu.

**Impact on V1 and shared interface:** giữ Fs 16 kHz, mono, heart 20–500 Hz, lung 50–2000 Hz và raw float trước PCM16. Thêm module pipeline độc lập, không sửa filter/spectra hoặc dữ liệu/FAIL cũ. `dsp/README.md` và `docs/design/dsp/README.md` dẫn tới hợp đồng mới.

**Open decisions / next step:** đề xuất **D-V2-DSP-TEST-01**: dùng `simulation/python/regress_all.py` làm gate smoke bắt buộc trước merge; PASS checkpoint với `ANA_DSP03_AFE` BLOCKED chỉ cho phép outcome `CONDITIONAL`. Khi C bàn giao, review đơn vị gain, cực coupling, noise PSD, ADC HPF rồi cắm `--afe-json` và chạy lại; chưa chốt ưu thế sensor từ mô hình.

## Tự kiểm

1. **Checklist spec/datasheet từng dòng:** mục 2.7 yêu cầu regression tối thiểu → runner một lệnh có DSP01, DSP04/05, ANA_DSP02, AB_DSP04, contract; mục 7 yêu cầu DC/impulse/tone/block/saturation/gap → 16 ca pytest; NaN/Inf/Fs/WAV/native Nyquist theo task → cùng suite. ANA_DSP02 đối chiếu công thức mục 7 và DS trang 3 Table 1; coupling hook đối chiếu DS trang 9 Figure 7. DS trang 7 Figure 3 chỉ là nguồn tham khảo, không cascade trong smoke. Mục 15 đủ trường báo cáo; mục 16 chỉ mức synthetic/model. `docs/02_output_contract.md`: run UTC, log, CSV, WAV, manifest hash.
2. **Đầu ra trực quan:** run này không phát sinh PDF/PNG/schematic/CAD. Đã đọc lại cả hai WAV bằng SciPy và kiểm byte RIFF/fmt/data, PCM16 mono 16 kHz, số mẫu/scale; không có trang cần render.
3. **Chạy lại:** run `173342` và `173355` trùng SHA256 của 4 output; run `173421` sau bổ sung kiểm Fs sai vẫn trùng 4 output với `173355`. Manifest cuối: 7/7 input và 4/4 output khớp SHA256; 16/16 ca PASS; `git diff --check` sạch.
4. **Cách có thể sai đã kiểm:** (a) state lọc bị reset ở biên block → so block 1/17/257/toàn chuỗi với `sosfilt`; (b) PCM16 lệch full scale hoặc header → kiểm các giá trị ±1, clip ±2 và byte header/readback; (c) gap/NaN/Inf bị lặng lẽ truyền qua → ca lỗi bắt `ValueError`; (d) nội suy tạo “nội dung” trên native Nyquist → từ chối mode lung ở Fs 2/4 kHz; (e) lấy nhầm PDF/typical thành tolerance → kiểm `%PDF`, hash, rev/trang và gắn `MODEL_SIM`; (f) run không tái lập → hash 4 output khớp hai lần.
