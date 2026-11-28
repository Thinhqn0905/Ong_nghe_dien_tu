# Hợp đồng DSP và regression nhanh

Chạy từ gốc worktree với Python 3.10, NumPy, SciPy và pytest:

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/regress_all.py --afe-json simulation/python/ana_dsp/afe_profile.json
```

Runner tạo run UTC mới trong repo chính `runs/<timestamp>_DSP_REGRESSION_smoke/`, gồm `results.csv`, `run.log`, WAV tổng hợp và `manifest.json` có hash đầu vào/đầu ra. Chỉ dùng tone/noise tổng hợp seed `20261129`; không tải hay replay toàn bộ a0001/KAUH. `CONDITIONAL` khi checkpoint bắt buộc PASS nhưng tham số AFE từ C chưa sẵn. Exit code khác 0 nếu checkpoint hoặc test hợp đồng FAIL.

## Interface xử lý

`dsp.stetho_dsp.pipeline` nhận native mono hoặc `(frames, channels)`, với `full_scale` tính theo đơn vị native. Công thức `scaled = (sample - offset) × gain / full_scale`; `offset` dùng chung các kênh. Resample đa pha tới 16 kHz trước khi trung bình kênh. `process_native` trả mono float và tín hiệu sau Butterworth SOS heart 20–500 Hz hoặc lung 50–2000 Hz, giữ state qua block. `write_wav` lượng tử PCM16, clip đối xứng `-1 → -32768`, `+1 → +32767`. Dữ liệu float trước lượng tử dùng cho metric noise/độ nhạy; WAV không có tự cân mức.

Nếu capture có gap, caller phải truyền `gap_mask` bool theo frame; pipeline báo lỗi thay vì lặng lẽ nối mẫu. NaN/Inf, Fs sai, native Nyquist không bao phủ toàn dải mode, scale sai đều báo lỗi. Chọn mode phù hợp với Fs nguồn: a0001 native 2 kHz chỉ có Nyquist 1 kHz; không suy luận nội dung lung đến 2 kHz sau nội suy. Trường hợp KAUH native 4 kHz có 2 kHz đúng biên Nyquist, vì vậy API bảo thủ yêu cầu Fs native lớn hơn 4 kHz cho mode lung toàn dải. Việc này không sửa kết quả replay V1/V2 đã công bố; script A/B cũ dùng quy tắc giới hạn band riêng.

`tests_dsp/test_contract.py` kiểm DC, impulse, tone, block size 1/17/257/toàn chuỗi, scale/offset/resample/mono, clip, header WAV, gián đoạn mẫu, NaN/Inf, Fs sai và native Nyquist. `regress_all.py` kiểm thêm DSP01 fc60, DSP04 cutoff/giữ state, DSP05 FFT/Welch/STFT, ANA_DSP02 hai checkpoint công thức và AB_DSP04 pipeline 48→16 kHz với hai mode. Đây là `SYNTHETIC_TEST`, không chứng minh acoustic/AFE thực.

## Cổng nhận tham số ANA_DSP03

Profile Gate C1 ở `simulation/python/ana_dsp/afe_profile.json` có `gain_v_per_v`, `coupling_poles_hz` và `noise_psd_fs2_per_hz`. Runner hash JSON và kiểm giá trị hữu hạn của mô hình xấp xỉ. Chạy thêm `py -3.10 simulation/python/ana_dsp/integrate_afe.py` để kiểm provenance, đáp tuyến phức có ADC HPF và quy đổi noise budget từng dải. Khi bỏ `--afe-json`, riêng mục ANA_DSP03_AFE báo `BLOCKED` và manifest tổng là `CONDITIONAL`. Xem quy ước chuẩn hóa PSD ở [mục ANA_DSP03](README.md#ana_dsp03).
