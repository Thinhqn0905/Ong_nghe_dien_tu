# Gói `sup-discrete-sim` — profile codex-C — SIM02 Rev.D: supervisor rời TL431 + LM393 (D30)

Mạch: `hardware/handoff/reset_alt_model_params.md` và `reset_alt_selection.md` (đã merge). Baseline giữ nguyên: RC-only và Rev.B open-drain behavioral (`reports/handoff/wave3_power-reset.md`).
1. **Model hãng trước:** tải PSpice model chính hãng TI cho TL431 (TL431A) và LM393 (và LM385B-1.2 cho nhánh dự phòng) từ trang sản phẩm ti.com; BAT54S model Diodes/Nexperia nếu tải được. Lưu vào `E:/PROJECTS/ong_nghe_dien_tu/references/vendor_models/` (kiểm ZIP/text, SHA256). Chuyển sang LTspice (chỉnh cú pháp PSpice tối thiểu, ghi mọi chỉnh sửa). Chỉ dùng behavioral khi model hãng không tải/chạy được — ghi rõ từng linh kiện. Không gắn nhãn vendor cho model tự dựng.
2. **Mô phỏng** với stimulus C03: ramp 0.1/1/10/50/100/500 ms, ramp phi tuyến, power cycling, brownout + recovery, load dip, noise quanh ngưỡng; corner: dung sai R ±1%, TL431 Vref min/max, offset LM393, nhiệt độ (nếu model hỗ trợ), trimmer ở hai đầu dải và giá trị chỉnh danh định. Kiểm đặc biệt: hành vi khi VCC thấp (LM393/TL431 chưa đủ áp — EN có bị nhả sớm không), glitch EN lúc power-up, sụt ngắn có kích reset đủ ≥ 50 µs không, thời gian trễ nhả EN, dòng tĩnh.
3. **Tiêu chí C04** (giữ nguyên) + so sánh bảng: RC-only / Rev.B open-drain / TL431+LM393. Nếu thấy giá trị R/C cần đổi, đề xuất trong `hardware/schematic/reset_power_notes/C02_discrete_supervisor.md` (không sửa schematic — Codex-A đang làm).
Run `<ts>_SIM02_revd_discrete` có manifest. Mức: CIRCUIT_SIM.

Phạm vi ghi: `simulation/ltspice/`, `hardware/schematic/reset_power_notes/`, `references/vendor_models/` (repo chính), `reports/handoff/`. Handoff: `reports/handoff/wave3_sup-discrete-sim.md`.
