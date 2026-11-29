# Mô hình âm học 1D adapter V3 · MODEL_SIM

Sàng lọc hình học A-D / A-A / B1 / B2 (spec §8). Không phải đo âm, không phải resonance thật của FT-801. Giả định và giới hạn: [assumptions.md](assumptions.md).

![Tổng quan](plots/acoustic_overview.png)

## Lệnh

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$geo = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261129T014101Z_M1_CONCEPT_committed'   # run CAD có results.json
$out = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')) + '_M2_ACOUSTIC_<nhan>'
py -3.10 mechanical/adapter/acoustic_model/run.py    --geometry $geo --out $out   # sweep 344 ca, summary, tự kiểm, manifest
py -3.10 mechanical/adapter/acoustic_model/plots.py  --geometry $geo --out $out   # acoustic_overview.png
py -3.10 mechanical/adapter/acoustic_model/xcheck.py --geometry $geo --out $out   # MATLAB R2025a đối chiếu độc lập
```

Đổi `$geo` sang run CAD M-W2 (B2 đầy đủ) để chạy lại với L/A/V mới; code đọc `acoustic_geometry` và `parameters` trong `results.json`.

| Tệp | Vai trò |
|---|---|
| `model.py` | Ống Zwikker–Kosten (Bessel), ABCD, nhánh song song, cavity, rò |
| `run.py` | Dựng mạng từ CAD, sweep, tóm tắt, tự kiểm, manifest |
| `plots.py` | Đồ thị dense 20–2000 Hz |
| `xcheck.py`, `xcheck_tl.m` | Viết lại vật lý trong MATLAB, so số phức từng tone |

## Kết quả trên hình học CAD M-W2 (B2 đầy đủ) · run `20261129T022800Z_M2_ACOUSTIC_m2geom`

Geometry `runs/20261129T022008Z_M2_CAD_nominal` (schema `ft801.v3.cad/2`). Lặp `20261129T023240Z_M2_ACOUSTIC_m2geom_repeat` cho `sweep.csv` trùng SHA256.

| Câu hỏi | Kết quả mô hình |
|---|---|
| Tự kiểm | PASS. MATLAB 80/80 điểm, sai lệch tối đa 9,4e-16 |
| Thể tích khí (PVC 30 mm) | A-D 446,8 · A-A 451,7 · **B1 606,4 · B2 555,1 mm³**. B2 ít hơn B1 ~51 mm³ |
| Suy hao chung B so A tại 100 Hz (nguồn thể tích) | **B2 −0,22 đến −1,65 dB**; B1 −0,33 đến −2,30 dB. PVC 30 mm, V_cp 1 cm³: B2 −0,65 / B1 −0,93 dB |
| Cộng hưởng ống đầu tiên (nguồn áp suất) | PVC 15/30/60 mm: A ≈ 3,1–3,2 / 2,2–2,3 / 1,27 kHz; **B2 ≈ 1,77 / 1,52 / 1,07 kHz**; B1 ≈ 1,59 / 1,37 / 1,00 kHz |
| Lệch nhánh D/A trong B (≤ 2 kHz) | B2 ≤ 0,31 dB, ≤ 0,8°; B1 ≤ 0,19 dB, ≤ 0,9° |
| B1 so B2 | ≤ 0,67 dB đến 500 Hz; khác biệt lớn quanh 1–2 kHz do đỉnh B2 cao hơn ~150 Hz |
| Rò ở gioăng | Ø0,2 mm: −5,5 dB (A-D) / −9,8 dB (B2) tại 20 Hz. Ø0,3 mm: −18,2 / −23,4 dB |

**Kết luận:** B2 tốt hơn B1 về âm học (ít khí hơn, suy hao chung nhỏ hơn, đỉnh cộng hưởng cao hơn) → khớp D-V3M-04, **giữ B2**. PVC tự do ≤ 30 mm, mục tiêu ~15 mm (PROPOSED). Test rò từng port bắt buộc.

## Lần chạy trước trên hình học M-W1 · run `20261129T021046Z_M2_ACOUSTIC_w1geom`

| Câu hỏi | Kết quả mô hình |
|---|---|
| Tự kiểm | 11/11 PASS. MATLAB 100/100 điểm, sai lệch tương đối tối đa 1,7e-15. Chạy lại cho `sweep.csv` trùng SHA256 |
| Thể tích khí (PVC 30 mm) | A-D 446,8 · A-A 451,4 · B1 603,6 · B2 603,8 mm³. B thêm ~157 mm³ |
| Suy hao chung B so A tại 100 Hz (nguồn thể tích) | −0,3 đến −2,3 dB tùy thể tích khoang chestpiece V_cp 3 → 0,3 cm³ và PVC 60 → 15 mm. PVC 30 mm, V_cp 1 cm³: −0,9 dB |
| Cộng hưởng ống đầu tiên (nguồn áp suất lý tưởng) | PVC 15/30/60 mm: A ≈ 3,1–3,2 / 2,2–2,3 / 1,27 kHz; B ≈ 1,6 / 1,38–1,39 / 1,0 kHz. B kéo đỉnh xuống trong dải phổi |
| Lệch nhánh D/A trong B (≤ 2 kHz) | ≤ 0,2 dB, ≤ 0,9°, trễ cỡ µs. Hai nhánh gần đối xứng |
| B1 so B2 | ≤ 0,04 dB đến 500 Hz, ≤ 0,35 dB đến 1 kHz; tới 2,2 dB quanh đỉnh 1,4–1,6 kHz do đỉnh dịch ~1–2 %. Không có khác biệt âm học rõ |
| Rò ở gioăng (Ø lỗ rò, dài 1 mm) | Ø0,1 mm: < 0,3 dB. Ø0,2 mm: −5 dB (A) / −9 dB (B) tại 20 Hz. Ø0,3 mm: −18 / −23 dB tại 20 Hz |
| B có blank thay một mic | Suy hao chung gần như B đầy đủ (−0,3 đến −2,1 dB) → cho A dùng top một cổng, không dùng B + blank |
