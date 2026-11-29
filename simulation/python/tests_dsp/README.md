# Kiểm hợp đồng DSP và scaling capture

- [`test_contract.py`](test_contract.py) kiểm chuẩn hóa, resample, stereo → mono, band DSP, WAV, clipping và lỗi đầu vào.
- [`test_fw_scaling.py`](test_fw_scaling.py) kiểm scale signed 24 bit, peak/RMS, proof packing và lượng tử PCM16.

Từ gốc worktree với Python 3.10 và pytest, chạy smoke tổng hợp hoặc chỉ kiểm scaling. Smoke dùng profile AFE mặc định khi [JSON](../ana_dsp/afe_profile.json) có sẵn, ghi WAV tổng hợp, `results.csv`, log và manifest vào run mới. Mức bằng chứng là `SYNTHETIC_TEST`.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/regress_all.py
py -3.10 -m pytest simulation/python/tests_dsp/test_fw_scaling.py -q
```

[Hợp đồng regression](../../../docs/design/dsp/regression_contract.md) · [Review scaling](../../../reports/handoff/v2_w2-review-scaling.md)
