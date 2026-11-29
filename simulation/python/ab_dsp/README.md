# Replay A/B hai nhánh cảm biến

[`run.py`](run.py) dùng chung tone, PhysioNet a0001 và tám bản KAUH Diaphragm cho hai nhánh. [Cấu hình](config.json) ghi các giả định coupling, noise và số hóa. Chuẩn bị WAV local theo handoff trước khi chạy. [Nguồn đầu vào và manifest mẫu](../../../reports/handoff/v2_w1-dsp.md)

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/ab_dsp/run.py
```

Run giữ metric năng lượng, phổ, WAV float và PCM16 cùng metadata. S05 dùng PCM1808 full scale 3 Vpp với mốc sine 1,06066 Vrms trong replay. Coupling và PSD trong replay là giả định mô hình; dùng ANA_DSP03 để đọc kết quả profile Gate C1. A/B thực còn `PENDING_HARDWARE`. [Cách đọc metric](../../../docs/design/dsp/README.md#replay-và-metric) · [Handoff S05](../../../reports/handoff/v2_w2-fix-s05.md) · [ANA_DSP03](../ana_dsp/README.md)
