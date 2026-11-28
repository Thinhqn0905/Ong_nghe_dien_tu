# Gói `hw-handoff` — profile default (thay Profile E)

Thực hiện mục 5 (bản cập nhật: Hardware Handoff Package) của `flow/wave3/WAVE3_BRIEF.md`. KHÔNG vẽ schematic (Codex-B dựng source schematic KiCad song song ở `E:/PROJECTS/ong_nghe_wt/schematic-src/hardware/schematic/`; gói bàn giao tham chiếu tới đó). KHÔNG layout PCB.
- Nguồn đầu vào: STATUS.md, decisions D15–D20, `reports/handoff/wave1_ltspice.md`, run SIM01–05, datasheet trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, firmware Kconfig ở `E:/PROJECTS/ong_nghe_wt/bench-fw/firmware/capture_i2s/`.
- Codex-C đang làm SIM02/SIM05 Rev.B song song (worktree `E:/PROJECTS/ong_nghe_wt/power-reset/`, ghi chú ở `hardware/schematic/reset_power_notes/` và handoff `reports/handoff/wave3_power-reset.md` khi xong). Nếu chưa có, dùng giá trị PROVISIONAL và đánh dấu 'chờ SIM02/SIM05 Rev.B'; coordinator sẽ đồng bộ sau.
- Datasheet supervisor/ESD/USB mới tải thì lưu vào `references/datasheets/` của repo chính kèm SHA256.

Phạm vi ghi: `hardware/handoff/`, `reports/handoff/`. Handoff: `reports/handoff/wave3_hw-handoff.md`.
