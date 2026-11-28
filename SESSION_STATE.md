# Bàn giao phiên

## 2026-11-28 — Điều phối Codex wave 1–2

- Repo git: `origin` = https://github.com/Thinhqn0905/Ong_nghe_dien_tu.git, branch `main`. Worker Codex chạy trong worktree `E:/PROJECTS/ong_nghe_wt/<gói>` qua `flow/wave1/launch.ps1 -Profile .codex[-A..D] -Pkg <gói>` (không dùng `.codex-E`). Brief ở `flow/wave1/`, log ở `runs/_wave1_logs/`.
- Đã merge: dsp01, dsp02-03, fig5, dsp04-05, dsp06-07, ltspice, literature, review-b. Chưa merge: `wave1/bench-fw` (review B: B1 major proof packing chưa gắn raw; B2 blocker build).
- `scripts/check_workspace.py` tìm LTspice qua `LTSPICE_EXE` hoặc đường dẫn `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`.
- ESP-IDF v6.1.1 cài bằng `flow/install_esp_idf.ps1` (`IDF_TOOLS_PATH=E:/Espressif/tools`). Firmware viết theo API i2s_std (có ghi v5.4.2 trong handoff, cần build lại với v6.1.1).

## Điểm mở cần người dùng quyết

1. SIM02: EN RC 10 kΩ/1 µF không đủ biên với nguồn ramp chậm 50 ms → cân nhắc supervisor/reset IC hoặc ràng buộc slew nguồn.
2. SIM05: 3×AA qua AP2112 không giữ 3.3 V khi pin yếu → đổi nguồn (4×AA/Li-ion + LDO, hoặc buck-boost) hoặc giới hạn vùng dùng pin.
3. G0: board, breakout, fixture; mẫu WAV âm phổi thật; PDF R02/R03 tải thủ công.

## Bước kế tiếp

- Codex-D: sửa B1, build `firmware/capture_i2s` với ESP-IDF v6.1.1, lưu log/hash binary; rồi merge `wave1/bench-fw`.
- Khi có phần cứng: T01 → T02/T03 (trace LA + raw) → T04–T06 phantom → G2.
