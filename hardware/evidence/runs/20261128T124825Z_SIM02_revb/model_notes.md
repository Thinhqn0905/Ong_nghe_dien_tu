# SIM02/SIM05 Rev.B — tham số cố định trước chạy

Mô hình engineering behavioral tự xây, **không phải model hãng**. Kết luận PROVISIONAL ở mức CIRCUIT_SIM; không HW_PASS. Tái sử dụng parser `tools/run.py` Wave 1; giữ nguyên netlist và run FAIL cũ.

SIM02: `python simulation/ltspice/tools/revb.py SIM02`. TLV803EA30DBZR: SLVSES2J, tr.4/8/9/17–19/26, ngưỡng rơi 3.08 V ±2%, hysteresis 0.9–1.5% của ngưỡng rơi, timeout A 130–270 ms, propagation 30 µs typical/50 µs max tại điều kiện overdrive của bảng. 30 µs **không phải minimum bảo đảm**. Model dùng Schmitt, timer reset khi rail không hợp lệ, latch nhả sau timeout; glitch ngắn hơn propagation không assert (giả định khảo sát). Dưới 0.7 V chọn đầu ra high-Z như một khả năng của vùng undefined. Khi 0.7–1.7 V giữ reset. Sink giới hạn 0.5/2 mA, Ron 600 Ω bảo thủ; leakage 350 nA. Không mô hình hóa đường cong glitch theo overdrive, điện dung ngõ ra hay temperature correlation.

75 case: 6 ramp 0.1/1/10/50/100/500 ms × 8 corner ghép VT/TD/R/C (không full factorial mọi tham số); nonlinear, power cycle, brownout 20 ms, load dip 200 µs, glitch 5 µs, noise trong hysteresis, noise vượt hysteresis, reset tay 5 ms, stress tụ EN 1 µF; mỗi nhóm 3 corner. R 10 kΩ ±1%, C_EN 1 nF ±20%, C_RC 1 µF ±20%. Bypass 100 nF lý tưởng trên rail kích lý tưởng. C_EN 1 nF là giá trị khảo sát/DNP trên PCB, không mặc định 1 µF.

Tiêu chí cố định: lần EN vượt 0.25×VDD đầu tiên phải sau rail 3.0 V ít nhất 50 µs (bảo thủ hơn mốc timing 2.8 V); reset low dưới VIL=0.25×VDD ≥50 µs; VOL ổn định dưới VIL; số lần nhả/assert theo stimulus; đối chứng timeout ramp với công thức `t(VIT+)+TD`, sai số ≤2 timestep. Glitch 5 µs chỉ là kiểm logic model, không bảo đảm immunty IC ở mọi overdrive. Tụ lớn phải báo latency, không bỏ FAIL. Rail đã nhả rồi sụt thấp hơn giới hạn có thể ngoài spec trong thời gian propagation; supervisor không giữ rail.

SIM05: bổ sung sau khi hoàn thành SIM02, cùng quy cách raw/log/CSV/PNG/PDF/manifest. Đơn vị netlist SI (V, A, Ω, F, s), hệ số không đơn vị. Mọi giá trị nhiệt là DERIVED, thiếu copper area và bench → BLOCKED nghiệm thu nhiệt thật.
