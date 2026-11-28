# Gói `sch-supervisor` — profile codex-A — Đưa supervisor rời TL431 + LM393 vào schematic + cập nhật D31

Bạn đã vẽ lại schematic (đã merge). Giờ:
1. Trang 02_Reset_Supervisor: thay U3 TBD bằng mạch nhánh chính theo `hardware/handoff/reset_alt_model_params.md` (TL431ACDR SOIC-8, LM393DR SOIC-8, BAT54S, trimmer 5 kΩ rheostat, Rbias, RA/RB, RT/Rbot, Rg, Rh, 47 kΩ/1 µF timer, 1.2 kΩ xả, pull-up EN 10 kΩ, nút RESET, R13 DNP, C_EN DNP). Đúng số chân theo datasheet TI (TL431 tr.4, LM393 tr.3), decoupling 100 nF sát LM393. Có test point/probe cho K, VREF, S, GOOD, TD. Ghi chú: giá trị PROVISIONAL chờ SIM02 Rev.D (Codex-C đang mô phỏng song song, kết quả ở `E:/PROJECTS/ong_nghe_wt/sup-discrete-sim/hardware/schematic/reset_power_notes/C02_discrete_supervisor.md` nếu có); hướng dẫn chỉnh trimmer.
2. Trang 06_Battery_Monitor: sửa ghi chú ngưỡng theo D31 (dừng < 4.0 V, cảnh báo 4.0–4.1 V, bình thường > 4.1 V).
3. Trang 08 (test points): kiểm lại, thêm TP cho mạch reset nếu cần.
4. Tự kiểm bắt buộc (COMMON.md): render **mọi trang** ≥ 150 dpi và tự xem; không chữ chồng chữ, label đè chân, linh kiện lơ lửng; ERC 0; netlist so với bảng net mong đợi (viết trước). Cập nhật `hardware/schematic/stethoscope_v1/stethoscope_v1.pdf`. Run `<ts>_HW_SCH_supervisor`.

Phạm vi ghi: `hardware/schematic/` (trừ `reset_power_notes/`), `reports/handoff/`. Handoff: `reports/handoff/wave3_sch-supervisor.md`.
