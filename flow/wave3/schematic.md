# Gói `schematic` — profile default (thay Profile E)

Thực hiện mục 5 của `flow/wave3/WAVE3_BRIEF.md`. KiCad 10 đang được cài (`kicad-cli`); nếu chưa có, viết file `.kicad_sch`/`.kicad_pro` dạng text đúng định dạng KiCad và ghi ERC là BLOCKED. Khi có `kicad-cli`: chạy `kicad-cli sch erc` và xuất PDF schematic vào run.
- Sheet Reset & Supervisor và Battery Monitoring: bám ghi chú của Codex-C (`hardware/schematic/reset_power_notes/` trên branch `wave3/power-reset`, đọc qua `E:/PROJECTS/ong_nghe_wt/power-reset/` khi có); nếu chưa có thì dùng giá trị PROVISIONAL và ghi rõ.
- Pin map I²S/UART: đọc `firmware/capture_i2s/` (Kconfig) trên branch `wave1/bench-fw` (`E:/PROJECTS/ong_nghe_wt/bench-fw/`); lập bảng pin map chung ở `hardware/schematic/pinmap.md` và nêu mâu thuẫn nếu có.
- Datasheet: `references/datasheets/` (ESP32-S3-WROOM-1, AP2112, INMP441); tải thêm datasheet supervisor/USB/ESD nếu cần.

Phạm vi ghi: `hardware/schematic/` (trừ `reset_power_notes/`), `hardware/bom/`, `reports/handoff/`.
