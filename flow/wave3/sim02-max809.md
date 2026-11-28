# Gói `sim02-max809` — profile codex-C — SIM02 Rev.C: MAX809T push-pull

Người dùng đổi supervisor sang **MAX809T** (D22 trong `decisions/DECISIONS.md`). Kết quả Rev.B của bạn (behavioral open-drain họ TLV803, `reports/handoff/wave3_power-reset.md`) giữ nguyên làm baseline, không xóa.
- Lấy tham số MAX809T từ datasheet chính hãng Analog Devices/Maxim MAX803/MAX809/MAX810 (tải vào `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/` nếu chưa có; Codex default đang làm gói `bom-vn` song song và có thể đã lưu, xem `E:/PROJECTS/ong_nghe_wt/bom-vn/hardware/handoff/max809t_model_params.md`). Cần: ngưỡng min/typ/max, hysteresis (nếu có), reset timeout min/typ, VCC→RESET delay, VCC tối thiểu RESET hợp lệ, dòng ngõ ra sink/source, ngõ ra **push-pull active-low**.
- Behavioral model push-pull (không gắn nhãn vendor). Topology đề xuất: RESET → R_series → EN, pull-up EN 10 kΩ, C_EN (DNP/1 nF/khảo sát), nút reset kéo EN xuống GND phía sau R_series. Quét R_series (ví dụ 0/1k/4.7k/10k): kiểm (a) dòng ngõ ra khi nút nhấn trong lúc MAX809 lái HIGH không vượt giới hạn datasheet, (b) EN < VIL khi nhấn nút, (c) EN đạt mức HIGH hợp lệ khi nhả, (d) thời gian xả/nạp với C_EN.
- Lặp lại các stimulus C03 (ramp 0.1–500 ms, phi tuyến, power cycling, brownout, load dip, noise quanh ngưỡng, dung sai) cho MAX809T, so sánh bảng RC-only / Rev.B open-drain / MAX809T.
- Ghi đề xuất giá trị R_series, C_EN cho schematic + kết luận cho gói bàn giao. Không sửa `hardware/handoff/` hay `hardware/schematic/stethoscope_v1/` (default đang sửa); ghi đề xuất vào `hardware/schematic/reset_power_notes/C02_max809t.md`.

Phạm vi ghi: `simulation/ltspice/`, `hardware/schematic/reset_power_notes/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_sim02-max809.md`.
