# Gói `fw-thresh` — profile codex-D — Cập nhật ngưỡng pin theo D31

Đọc `decisions/DECISIONS.md` D31 và handoff `reports/handoff/wave3_fw-power.md` (code của bạn đã merge).
- Đổi ngưỡng mặc định: STOP < 4000 mV, WARN 4000–4100 mV, NORMAL > 4100 mV. Ngưỡng hồi WARN → NORMAL phải > 4100 mV (hiện 4050 sẽ sai — chọn và ghi lý do, ví dụ 4150). Kiểm mọi chỗ hardcode 3900/4000/4050 trong code, test, Kconfig, tools, README, handoff.
- Cập nhật test host theo ngưỡng mới (biên 4.0/4.1 V, dao động quanh biên, sụt rồi hồi áp không tự thu lại, lỗi ADC). Biên dịch lại bằng gcc, chạy test, clean build ESP-IDF v6.1.1 (`$env:IDF_TOOLS_PATH='E:\Espressif\tools'; $env:PIP_CONFIG_FILE='nul'; . E:\Espressif\esp-idf-v6.1.1\export.ps1`), run `<ts>_TOOL_CHECK_fw_thresh` có manifest + SHA256.
Phạm vi ghi: `firmware/`, `experiments/tools/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_fw-thresh.md`.
