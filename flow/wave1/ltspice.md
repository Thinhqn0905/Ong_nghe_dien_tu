# Gói `ltspice` — profile codex-C — SIM01–SIM05 LTspice

Theo bảng mục 4 `docs/01_phase1_sensor_simulation.md`, mục 6.4/7.2 của `ong_nghe_dien_tu.md`, datasheet AP2112 và ESP32-S3-WROOM-1 (references/datasheets, đọc đúng trang).
- LTspice 24.x: `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`. Trước hết chạy smoke test RC batch (`-b`), xác nhận tạo .raw/.log; ghi version. Ghi trong handoff đường dẫn đúng (registry cũ trỏ `D:/AnalogDesign/LTspice.exe` sai).
- Netlist `.cir` (text) trong `simulation/ltspice/simXX_*/`, dùng `.meas` để trích số; parser Python ở `simulation/ltspice/tools/` đọc .log/.raw → CSV. Mỗi SIM một run có `.cir`, `.raw`, `.log`, CSV, PNG, manifest (CIRCUIT_SIM).
- SIM01 AP2112K-3.3: chưa có model hãng → behavioral LDO (dropout, giới hạn dòng, tụ ra + ESR), mỗi tham số trích datasheet (trang/bảng). VIN 3.8–5.0 V, bước tải 50→400 mA (500 mA có điều kiện).
- SIM02 EN RC 10 kΩ/1 µF, corner R ±1%, C ±20% + DC bias, ramp nguồn; ngưỡng EN theo tài liệu Espressif (trích dẫn). Đối chiếu nghiệm RC giải tích (DERIVED) bằng Python.
- SIM03 PDN Z(f): AC 1 A, tụ 100 nF/4.7/10/22 µF với ESR/ESL giả định ghi rõ, có/không tụ.
- SIM04 clock 1.024 MHz qua R damping 0/22/33 Ω, dây ngắn/dài (T-line hoặc LC lumped, ghi giả định), tải C.
- SIM05 3×AA vs USB: sweep Ri pin, VIN, tải; headroom dropout, brownout.
- Ưu tiên SIM02 và SIM01 hoàn chỉnh trước; nếu thiếu thời gian, SIM03–05 tối thiểu có netlist + trạng thái NOT_RUN rõ.

Phạm vi ghi: `simulation/ltspice/`, `reports/handoff/`.
