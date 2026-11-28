# WAVE 3 — HARDWARE CORRECTION & SYSTEM DESIGN

Spec do người dùng chốt ngày 2026-11-28. Phân công: Profile E trong bản gốc được giao cho **profile default** (không dùng `.codex-E`).

## 0. Project decisions

Giữ nguyên kiến trúc: INMP441; ESP32-S3-WROOM; Fs 16 kHz; chestpiece ALPK2 FT-801; PCB tự thiết kế; Heart 20–500 Hz; Lung 50–2000 Hz; BLE + APP ở phase cuối.
Ưu tiên: đơn giản, linh kiện dễ mua tại Việt Nam, nhanh ra prototype. Không overengineering. Không chạy lại Wave 1–2 nếu không có lý do kỹ thuật; tái sử dụng artifact và code đã merge.
Đọc trước: STATUS.md, SESSION_STATE.md, decisions/DECISIONS.md, handoff và run manifest liên quan.

## 1. Profile C — SIM02 Rev.B: Voltage Supervisor

Không chỉ tăng tụ RC hay giới hạn slew nguồn; bổ sung IC voltage supervisor.

**C01 — Chọn linh kiện.** Ứng viên: TLV803EA30DBZR, MAX803T, MCP130-315, IC tương đương dễ mua tại Việt Nam. Yêu cầu: active-low reset, ưu tiên open-drain, ngưỡng danh định ~3.0–3.15 V; kiểm threshold min/max, hysteresis, reset timeout, propagation delay, vùng VDD mà RESET còn được bảo đảm; tương thích nút reset và auto-programming; ưu tiên SOT-23; có datasheet chính hãng và nguồn mua thực tế. Xác minh đúng suffix và pinout, không chọn theo tên họ IC.

**C02 — Reference schematic.** Supervisor giám sát rail 3.3 V; RESET → EN ESP32-S3; pull-up EN 10 kΩ khởi đầu; tụ bypass supervisor; nút reset tay; footprint tụ EN để khảo sát (không mặc định 1 µF nếu vượt khả năng kéo của supervisor). Giải thích cách chọn từng R/C.

**C03 — LTspice.** Giữ RC-only cũ làm baseline. Phương án supervisor: ramp 0.1/1/10/50/100/500 ms; ramp không tuyến tính; power cycling; brownout + recovery; sụt áp do load transient; nhiễu quanh threshold; dung sai threshold, delay, R, C. Thiếu model hãng thì dùng behavioral model (threshold, hysteresis, reset delay, propagation delay, điều kiện power-on, open-drain), ghi nguồn và giới hạn từng tham số.

**C04 — Tiêu chí.** EN không lên trước khi rail hợp lệ và ổn định; stabilization margin ≥ 50 µs theo Espressif; reset low ≥ 50 µs; EN low thỏa VIL_nRST; sụt nguồn ngắn/dài có xét propagation delay và chống glitch; không dao động reset trong vùng vận hành. Không báo HW_PASS khi chưa đo trên PCB. Xuất bảng so sánh RC-only và supervisor.

## 2. Profile C — SIM05 Rev.B: Battery & Power

Quyết định V1: giữ 3×AA alkaline + AP2112K-3.3. Không thêm charger Li-ion hay buck-boost nếu chưa có bằng chứng cần.

**C05 — Mô hình pin.** OCV, nội trở, sụt áp khi tải xung, điện trở công tắc/đầu nối/dây. Phân biệt OCV và VIN thực tại chân LDO. Hóa học alkaline, không dùng profile NiMH.

**C06 — Design envelope.** VIN ≥ 3.8 V tại chân LDO khi có tải (sơ bộ). Khảo sát cảnh báo pin yếu ~3.9 V, dừng thu 3.8 V; tải DC và xung 50–500 mA; stress 600 mA; dung sai R/C; dropout worst-case từ datasheet; nhiệt và tổn hao. P_LDO = (VIN − VOUT) × IOUT; kiểm tản nhiệt SOT-23-5 với copper area thực tế; không giả định 600 mA liên tục ở mọi VIN. Nếu không đạt, khảo sát package tốt hơn hoặc regulator tương đương dễ mua trước khi đổi topology.

**C07 — Pin yếu.** Đo VBAT bằng ADC + cầu chia: tính R theo VBAT max; giới hạn ADC, trở kháng vào, acquisition time; tụ lọc nếu cần; threshold, debounce, hysteresis; dừng ghi, lưu dữ liệu và báo pin yếu trước khi mất nguồn; yêu cầu tắt công tắc/thay pin. Supervisor trên rail 3.3 V không phải cơ chế ngắt pin. Kiểm voltage rebound gây restart lặp; nếu không xử lý đơn giản được, đề xuất UVLO phần cứng có hysteresis hoặc shutdown latch.

**C08 — Tiêu chí.** Rail 3.3 V, ưu tiên ±5% trong vùng vận hành công bố; không vượt giới hạn áp ESP32/INMP441; không brownout/reset với tải xung trong envelope; không vượt giới hạn nhiệt. Giữ nguyên case FAIL cũ. Phân loại mới: PASS_IN_ENVELOPE / FAIL_IN_ENVELOPE / OUT_OF_ENVELOPE. Không xóa case FAIL hoặc đổi test suite để đạt 100% PASS.

## 3. Profile B — DSP verification

Không mở rộng thuật toán. Review độc lập DSP06/07: công thức SNR, dải tính SNR, reference, delay alignment, transient lọc, seed, WAV scaling/clipping. Kiểm lại kết quả mất 77% năng lượng 20–60 Hz; phân biệt năng lượng trong dải 20–60 Hz, tổng năng lượng âm tim, biên độ, mô phỏng và đo vật lý. Không kết luận INMP441 không phù hợp chỉ từ a0001. Không dùng inverse filter bù suy hao mặc định. Thử thêm 3–5 mẫu âm tim và âm phổi thật nếu có sẵn; không để thiếu dataset làm chậm PCB. Electret chỉ là dự phòng, kích hoạt khi phantom cho thấy INMP441 không đạt.

## 4. Profile D — Firmware I²S

Xác minh ESP-IDF thực sự: `idf.py --version`, toolchain, Python env, target esp32s3, clean build. Làm `flow/wave1/bench-fw-fix.md` (sửa B1). Giữ: Fs 16000 Hz, Philips, 24-bit valid trong slot 32-bit, 64 BCLK/frame, BCLK 1.024 MHz, DMA, raw signed int32, export WAV PCM16. Kiểm sign extension, bit alignment. Test: số mẫu, block mất, gián đoạn sequence, clipping, sample rate, WAV integrity. Build xong chỉ là BUILD_PASS; thu âm thật chờ HARDWARE_TEST. Không làm APP/BLE ở wave này.

## 5. Profile default (thay E) — Hardware Handoff Package

Cập nhật người dùng 2026-11-28: schematic/PCB do kỹ sư phần cứng có kinh nghiệm thực hiện. Nhóm này dừng ở **gói bàn giao**, KHÔNG vẽ schematic KiCad, KHÔNG layout PCB.
Gói `hardware/handoff/` gồm:
1. `README.md` — tóm tắt hệ thống, phạm vi V1, mức bằng chứng hiện có, những gì phần cứng được tự quyết và những gì đã chốt (D15–D20).
2. `requirements.md` — yêu cầu điện theo khối: nguồn 3×AA + AP2112 (envelope VIN, tải, nhiệt), reset/supervisor, ESP32-S3-WROOM (strapping, EN, BOOT, USB, antenna keep-out), INMP441 (I²S, L/R, VDD, decoupling), đo VBAT (ADC), USB/nạp, chống backfeed USB ↔ pin; mỗi yêu cầu có ID, giá trị, nguồn (datasheet trang/bảng hoặc run), mức bằng chứng, PROVISIONAL nếu chưa xác minh.
3. `pinmap.md` — pin map đề xuất thống nhất với firmware (`firmware/capture_i2s/` Kconfig trên branch `wave1/bench-fw`, đọc ở `E:/PROJECTS/ong_nghe_wt/bench-fw/`), ghi rõ chân strapping cần tránh; nêu mâu thuẫn nếu có.
4. `reference_circuits.md` — mạch tham khảo dạng mô tả/ASCII cho từng khối với công thức chọn R/C (không phải schematic cuối); dẫn kết quả SIM01–05 và SIM02/SIM05 Rev.B.
5. `bom_candidates.csv` — linh kiện ứng viên: MPN đúng suffix, package, chức năng, datasheet URL, nơi mua tại Việt Nam nếu tìm được, trạng thái (VERIFIED/PROVISIONAL).
6. `test_points_bringup.md` — test point TP_VBAT, TP_3V3, TP_EN, TP_GND, TP_BCLK, TP_WS, TP_SD và trình tự bring-up/đo T01–T03 mà phía phần cứng cần hỗ trợ.
7. `open_questions.md` — câu hỏi cho kỹ sư phần cứng, rủi ro đã biết (SIM02/SIM05 FAIL cũ, giới hạn model AP2112 behavioral, nhiệt).
Không release Gerber; không đặt PCB.

## 6. Profile A — Mechanical & Acoustic Prototype

Ưu tiên việc thực tế, không tiếp tục tải PDF. Adapter ALPK2 FT-801 ↔ INMP441: đúng vị trí bottom port, không che lỗ mic, gioăng kín khí, dễ tháo/thay cảm biến; đo kích thước thật trước khi xuất STL chính thức. Khảo sát ≥ 3 chiều dài ống dẫn âm. Phantom: stimulus tham chiếu đã biết; sweep 20–2000 Hz; tone 20/30/40/60/100/500/1000/2000 Hz; noise floor; độ lặp; ảnh hưởng lực tiếp xúc; độ kín adapter. Kiểm đặc tính nguồn kích ở tần số thấp, không giả định loa thường tái tạo tốt 20 Hz. G2: giữ ngưỡng suy hao 12 dB so 100 Hz làm sàng lọc sơ bộ; định nghĩa rõ tần số, mức kích, chuẩn hóa, độ bất định. Đánh giá thêm SNR, S1/S2, chất lượng âm phổi. Không tuyên bố sensor đạt nếu chỉ có mô phỏng.

## 7. Deliverables & integration

Cập nhật: `flow/wave3/`, `reports/handoff/`, `hardware/handoff/`, `mechanical/`, `runs/`. STATUS/SESSION_STATE/DECISIONS do coordinator (Claude) cập nhật. Mỗi run: source, input, output, tool version, tham số, reference, giới hạn mô hình. LTspice: .cir/.asc, .raw, .log, CSV, đồ thị. Worker tự kiểm trước handoff; coordinator kiểm độc lập các chỉ số ảnh hưởng quyết định phần cứng.
Mức bằng chứng: MODEL_SIM, CIRCUIT_SIM, BUILD_PASS, HARDWARE_TEST, SYSTEM_VALIDATED. Không tự nâng mức.

## 8. Ưu tiên và điều kiện dừng

P0: firmware build, mua linh kiện, adapter, chuẩn bị phantom. P1: SIM02 Rev.B, SIM05 Rev.B, gói bàn giao phần cứng (schematic/PCB do kỹ sư phần cứng). P2: DSP review, bổ sung dữ liệu. P3: PCB layout sau hardware review và acoustic feasibility. P4: BLE/APP.
Thiếu model SPICE hãng hoặc linh kiện chưa mua được → BLOCKED/PROVISIONAL; không tự tạo model rồi mô tả như model hãng. Thay đổi cảm biến chính, MCU, topology nguồn hoặc phạm vi nghiên cứu phải báo cáo trước. Không thử trên người khi thiết bị nối nguồn lưới, USB hoặc dụng cụ đo chưa có cách ly an toàn được kiểm chứng.

## References

- Espressif ESP32-S3 schematic checklist (Power-up and Reset Timing): https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html
- AP2112: https://www.diodes.com/datasheet/download/AP2112.pdf (bản local `references/datasheets/AP2112.pdf`)
- TLV803E: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- MAX803T: https://www.analog.com/en/products/max803t.html
- MCP130: https://www.microchip.com/en-us/product/MCP130
- INMP441: `references/datasheets/INMP441.pdf`
- TPS63070 buck-boost: chỉ tham khảo cho V2
