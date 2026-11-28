# Gói `lung-replay` — profile codex-A — DSP02/03 với âm phổi thật (KAUH)

Người dùng đã tải dataset KAUH (Mendeley `jwyy9np4gv` v3, CC BY 4.0, ghi attribution): `E:/PROJECTS/ong_nghe_dien_tu/references/samples/kauh_lung_v3/` — zip gốc SHA256 `346e852fc3c3ba14e1083d150866f82ec1c0023fe26202b4b6df5951fb9613cb`, `Audio_Files/` 336 WAV mono 4 kHz 16-bit (5–30 s, nhãn trong tên file: chẩn đoán, loại âm, vị trí, tuổi, giới), `Data annotation.xlsx`, `Stethoscope_Files/` (.zsa, không cần dùng).
- Tái sử dụng code DSP02/03 đã merge (`simulation/python/dsp02_03/`, handoff `reports/handoff/wave2_dsp02-03.md`) và thư viện `dsp/`; không viết lại, chỉ mở rộng input.
- Chọn tập con có lý do (ví dụ 3–5 Normal + 3–5 bệnh lý, ưu tiên ≥ 15 s), ghi tên file + SHA256. Ghi rõ Fs gốc 4 kHz → Nyquist 2 kHz nên dải phổi 50–2000 Hz bị giới hạn tại biên; resample 4 → 16 kHz có chống alias.
- Kết quả: % năng lượng 20–60 Hz và 50–2000 Hz mất qua model fc 40/60/80 Hz, RMS theo dải, so với kết quả SYNTHETIC cũ; thay trạng thái "âm phổi thật BLOCKED" bằng kết quả MODEL_SIM. Đọc `Data annotation.xlsx` để ghi metadata (openpyxl/pandas nếu có).
- Ghi trích dẫn dataset trong `references/notes/` (nguồn, giấy phép, tác giả từ trang Mendeley/annotation).
- Mỗi run có manifest. Không phải bằng chứng INMP441 thật.

Phạm vi ghi: `simulation/python/dsp02_03/` (mở rộng tối thiểu), `references/notes/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_lung-replay.md`.
