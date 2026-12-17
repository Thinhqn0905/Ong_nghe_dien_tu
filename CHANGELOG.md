# Changelog

Phiên bản cũ đọc nguyên trạng qua tag: [`v1-handoff`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/tree/v1-handoff) (`cbcb494`) · [`v2-handoff`](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/tree/v2-handoff) (`263ed2e`). Bản hiện hành chỉ giữ thiết kế V3. [Quyết định](decisions/DECISIONS.md) · [Bàn giao phần cứng](hardware/HANDOFF.md)

## Tag `v1` · PCB v1 (2026-12-17)

Tag `v1` là bản phát hành gắn với board **PCB v1**. Nó khác tag `v1-handoff` cũ.

| Nhóm | Thay đổi và trạng thái | Quyết định |
|---|---|---|
| Phần cứng | Snapshot KiCad 10 Main_board + Cartridge_board kèm Gerber ([hardware/pcb_v1](hardware/pcb_v1/README.md)). Mic số ICS-43434 trên U3; cartridge ICS-40730 + MCP6022 + PCM1808 qua CN3. **R1 cartridge = 10k** (file KiCad gốc còn ghi 100k) | D-V4-01, owner 2026-12-16 |
| Kiểm chứng | ERC/DRC, netlist ↔ BOM, ngspice/LTspice/Simscape/Simulink/Stateflow. Có 1 BUG (đã chốt sửa R1) và các RISK chưa sửa trên board (J1, cắm nóng USB, quá áp 5 V lab, ngưỡng STOP pin). Mức bằng chứng CIRCUIT_SIM/MODEL_SIM, chưa đo bench ([SUMMARY](hardware/pcb_v1/review/SUMMARY.md)) | — |
| Cơ khí | Thông số in 3D theo PCB ([PCB_v1_co_khi_in3D.txt](hardware/pcb_v1/mech/PCB_v1_co_khi_in3D.txt)) | — |
| Firmware | Stream qua USB Serial-JTAG, PCM1808 đọc ở GPIO21, bỏ 5 s đầu kênh analog, BLE GATT, DSP SOS. Gate D build PASS, chưa chạy trên board | nhánh `firmware` |
| Tài liệu | INMP441 chuyển thành legacy; schematic `main`/`cartridge_a1` ghi là đã thay thế; mỗi thư mục có README hoặc mục mô tả | — |

## V2 → V3 · main dual, adapter A/B

| Nhóm | Thay đổi và trạng thái | Quyết định | Merge |
|---|---|---|---|
| Cấu hình lắp | Một main, ba cấu hình cơ khí loại trừ nhau: A-D (INMP441), A-A (ICS-40730/A1), B (cả hai mic trên manifold B2). Thiết bị đúng 01 INMP441 + 01 ICS-40730. Không hot-swap | D-V3M-01/02/05 | `0e0b388`, `e95a61d` |
| Main schematic | Sửa chính project main: J2 = J_DIG JST B6B-XH-A (pitch 2,50 mm) → DIN_DIG GPIO6; J7 = J_ANA B8B-XH-A, J7.6 → MAIN.R28 0 Ω → **GPIO21/pad23** + TP10. BCLK/WS GPIO4/5 fan-out tới J2 và J7, MCLK GPIO8 chỉ tới J7. ERC 0/0, 33 net / 27 NC. `CONDITIONAL_ELECTRICAL` | D-V3M-06/07/10 | `7f08f8e`, `0e54e60` |
| Firmware dual | Ba chế độ DIGITAL_ONLY / ANALOG_ONLY / DUAL_CAPTURE. I²S0 RX master phát BCLK/WS/MCLK, I²S1 RX slave đọc lại qua GPIO matrix. Raw hai luồng riêng qua USB CDC-ACM (I2S5) có sequence/CRC/drop counter; UART giữ cho single. Gate D 4/4 preset, host 13/13. Timing/alignment `PENDING_HARDWARE` | D-V3M-08/10 | `1acc26e`, `cc03e13` |
| Adapter cơ khí | CAD tham số mới (`mechanical/adapter/`): đế chung, top A một cổng, manifold **B2** (rãnh 2,15 × 1,45 mm), hai gá dùng chung, gioăng, coupon. 18 cặp STEP/STL, 512/512 kiểm độc lập, 11 ca lỗi chủ đích bị bắt. MG2 `CAD_PREVIEW_READY`; G0/coupon chờ | D-V3M-03/04/05/11 | `4df7ccb`, `79fdee6` |
| Âm học | Mô hình 1D Zwikker–Kosten + MATLAB đối chiếu: B2 ít khí hơn B1 (555/606 mm³), suy hao chung −0,22…−1,65 dB, đỉnh cộng hưởng 1,52 kHz (PVC 30 mm). Đề xuất PVC tự do ≤ 30 mm; rò Ø0,2 mm mất ~10 dB ở 20 Hz → test rò từng port. `MODEL_SIM` | D-V3M-11 | `791e3c3`, `5bd7cc5` |
| G0, in, mua | Phiếu G0 107 dòng, RFQ xưởng (chỉ hỏi giá), 6 xưởng FDM, nguồn gioăng và hàn LGA. Dự toán cơ khí 363–588 nghìn đ | D-V3M-09 | `4dec50b`, `993c9e7`, `91dfd5c` |
| Cấu trúc repo | Thư mục theo chức năng: `hardware/schematic/main`, `hardware/schematic/cartridge_a1`, `docs/design`, `mechanical/adapter`. CAD/OpenSCAD V1/V2 và tài liệu legacy bỏ khỏi bản hiện hành, link cũ trỏ về tag `v2-handoff`. Hồi quy `scripts/regress.ps1` | D-V3M-12 | `eccbdf5` |

## V1 → V2 · dual-path

**Mốc đối chiếu** V1 `42378ba` → V2 tại `2d0d721`, 29/11/2026. Các SHA trong cột cuối dẫn về thay đổi trên nhánh tích hợp. [Quyết định hiện hành](decisions/DECISIONS.md) · [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Trang vào V2 cho kỹ sư](hardware/HANDOFF.md)

| Nhóm | Thay đổi và trạng thái | Quyết định | Merge |
|---|---|---|---|
| Kiến trúc dual-path | Từ capture INMP441 sang hai đường thử trên ESP32-S3-WROOM-1-N8R8 và đầu nghe FT-801. Thay cartridge khi tắt mọi nguồn, thu một nhánh mỗi lần. [Kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md) | D-V2-01/02 | `1faa7dc`, `a1b8ef8` |
| AFE/ADC A1 | Thêm ICS-40730 OUT+ → MCP6022-I/SN gain 10× → PCM1808PWR. ADC dùng VCC 5 V, VDD 3,3 V, slave Philips I²S 000. A1 `CONDITIONAL` theo mô hình và KiCad. Mic và carrier `PENDING_PROCUREMENT` do EOL và chờ xác nhận lô/lắp. [Tính toán AFE](hardware/handoff/05_calculations.md) · [Sourcing](docs/design/sourcing/procurement_decision.md) | D-V2-04/08/09/12 | `3f546ba`, `46da3c8`, `5e93dab`, `72f3a93` |
| Main V2 | Thêm J7/J_CART JST XH 8 chân, MCLK trên GPIO8/TP8, 5V_ANA trên TP9. J6 nhận 5 V lab qua F1 và Q2 AO3401A chống đảo cực. CAD/PDF/BOM dùng F1 Bourns MF-NSMF020X-2. J1 và J6 cùng MPN B2B-XH-A(LF)(SN), phân biệt theo nhãn và màu dây. J2 dành cho fixture V1, chỉ dùng khi J_CART rời. [ICD](hardware/handoff/08_pin_map_icd.md) · [F1](docs/design/power/f1_selection.md) | D-V2-09/12/15/16/18 (`f209fee` ghi D-V2-16, `2c08dc0` ghi D-V2-18) | `72f3a93`, `392632d`, `1020ff4`, `91c84ac` |
| Điện trở nối tiếp | MAIN.R27 trên MCLK từ GPIO8, A1.R28 trên DOUT từ PCM1808 chân 9. Mặc định lắp 0 Ω, 0603. Thử 22–33 Ω khi có trace, DNP để cách ly. [ICD](hardware/handoff/08_pin_map_icd.md) · [Kiểm netlist](reports/handoff/v2_w4-series-r.md) | D-V2-20 | `467696a` |
| Firmware | Hai backend chung hợp đồng capture. Preset PCM1808 dùng VINL/slot 0, bật MCLK trước RX và bỏ mặc định 3,5 s từ RX, làm tròn 56.064 mẫu, ghi số mẫu bỏ trong header I2S3. Có build và host-test. [Hợp đồng capture](docs/design/fw/capture_contract.md) · [Review sau sửa](reports/handoff/v2_w4-review-fix-d.md) | D-V2-03/09/11 (`e31995a` ghi D-V2-11) | `043d577`, `a153f2b`, `e643e6e` |
| Firmware bench bypass | Preset `bench_ft2r` cho CH1 3,30 V cấp thẳng TP2 sau khi cách ly pin/VOUT U2. Luồng I2S4 mang `vbat_bypass=1` và `vbat_mv`. Có build/replay, thu trên mẫu `PENDING_HARDWARE`. [Build và bằng chứng](reports/handoff/v2_w4-fw-bench-bypass.md) | D-V2-10/15/17 (`2481a92` ghi D-V2-17) | `9438fde` (fixture), `0058493` (firmware) |
| Điểm vào tài liệu | Năm README cấp thư mục và trang vào bàn giao phần cứng cho kỹ sư. [Trang vào V2](hardware/HANDOFF.md) | D-V2-19 (`2a35771`) | `9ea169b` |
| Tụ A1 | MPN TDK cho C2/C7 và Nichicon cho C10/C12/C14 đã áp vào schematic và BOM. Nguồn mua LCSC và duyệt land/stencil 0805 còn mở. [Lựa chọn tụ](docs/design/afe/cap_selection.md) · [Kiểm sau áp](reports/handoff/v2_w4-cap-apply.md) | D-V2-21 (`7421132`), D-V2-22 (`2a35771`) | `2e58084` |
| Tụ thay thế A1 | Giữ TDK C2012X7R1E225K125AB là mã chính C2/C7. BOM ghi Samsung CL21B225KAFNNNE (Ceff ước tính 1,515 µF) hoặc Yageo CC0805KKX7R8BB225 (1,599 µF) khi thiếu TDK. Hai mã cùng 0805, X7R, 25 V. Nguồn mua, land và Ceff trên mẫu còn `CONDITIONAL`. [Quyết định](decisions/DECISIONS.md) · [Lựa chọn tụ](docs/design/afe/cap_selection.md) | D-V2-23 (`2d0d721`) | `84a26f8` |
| Xác nhận F1 | Kiểm độc lập datasheet và LTspice giữ MF-NSMF020X-2. VCC PCM1808 thấp nhất 4,628 V ở ca nóng/xung 1 ms. F1 cũ 4,430 V `FAIL`. Phép đo trên mẫu còn chờ. [Kiểm F1](docs/design/xcheck/f1_verify.md) · [Mô phỏng](reports/handoff/v2_w2-pwr-5v-sim.md) | D-V2-24 | `248ce00`, `86d2d58` |
| Cắm ngược J6 khi tụ còn điện | Mô hình nguồn lý tưởng cho Q2 dẫn ngược khoảng 1,67 A ở ca F1 5 Ω. FT-2R dùng CC 30 mA và dây XH có khóa, nhãn/màu. Tắt nguồn và đo TP9 < 0,5 V sau khi chờ xả, trước khi rút/cắm J6. Giải pháp cuối chờ kỹ sư. [FT-2R](hardware/breadboard/fixture_two_rail.md#bật-thu-và-tắt) | D-V2-25 | `86d2d58` |
| DSP A/B | Raw native có metadata → mono 16 kHz → DSP tim/phổi → PCM16. Dùng cùng chuẩn hiệu chuẩn, sửa full scale PCM1808 và nạp profile A1 cho ANA_DSP03. Kết quả `MODEL_SIM`, kiểm hợp đồng `SYNTHETIC_TEST`. [Hợp đồng hồi quy](docs/design/dsp/regression_contract.md) · [S05](reports/handoff/v2_w2-fix-s05.md) | D-V2-03/08/11 | `6e89bce`, `3b93c89`, `ac8e8b5`, `5624e21` |
| Cơ khí | Từ adapter V1 sang đế chung và hai cartridge, cập nhật concept cho JST XH 8 chân. Fit, tâm lỗ âm và độ kín chờ G0 trên mẫu. [Cơ khí và đầu nối](hardware/handoff/11_connector_mechanical.md) · [Phiếu G0](mechanical/measurement_checklist.md) | D-V2-02/07/12 | `c93f479`, `9a6272c` |
| Nguồn và reset | Kế thừa AP2112 và D31–D36 cho digital. Analog tách 3,30 V và 5,00 V khi thử lab. 5 V standalone còn chặn phát hành chế tạo. Boost và ngưỡng pin analog `CONDITIONAL`, chờ trace. Giữ FAIL SIM02 ramp chậm và ca ripple boost trong hồ sơ. [Ngân sách nguồn](hardware/handoff/09_power_budget.md) · [Mô phỏng](hardware/handoff/06_simulation_summary.md) | D-V2-06/10/16 | `83eb733`, `3448329`, `527cd42` |
| Bench và phantom | Bổ sung A-B01 ADC → A-B02 AFE → A-B03 chuỗi mic, công cụ thu và fixture FT-2R. J7 ↔ J1 nối 1:1, continuity/cách ly và đo từng hốc trước khi lắp, 5 V chỉ hốc 8. G0–G4 và phép đo phần cứng `PENDING_HARDWARE`. [Bench/phantom](hardware/handoff/13_bench_phantom_test.md) · [FT-2R](hardware/breadboard/fixture_two_rail.md) | D-V2-03/10/11/12/15 | `1c17ced`, `a456b0e`, `9438fde` |
| Handoff | Hồ sơ V2 có hai project, PDF, BOM, ICD, checklist 11 mục và phiếu 16. Review PR01–PR07 đã được xử lý. Hồ sơ giữ `HANDOFF_DRAFT`, chờ kỹ sư điền phiếu 16 theo SHA tích hợp cuối. [Checklist](hardware/handoff/15_release_checklist.md) · [Phiếu 16](hardware/handoff/16_engineer_acceptance.md) | D21, D-V2-12/15/16 | `d14d22b`, `6beab20`, `e643e6e`, `8ad5c9e`, `28704ff` |

## Superseded

| Mốc cũ | Áp dụng hiện hành | Quyết định | Merge liên quan |
|---|---|---|---|
| Đề xuất MCLK GPIO7 | GPIO8 (WROOM pad 12), 256 × Fs = 4,096 MHz ở 16 kHz. GPIO7 dành cho LED tùy chọn. | D-V2-09 (`40abf84`) | `46da3c8`, `a153f2b`, `72f3a93` |
| VBAT 120 kΩ/47 kΩ, chờ 20 ms | 160 kΩ/51 kΩ (1%) + 100 nF, chờ 30 ms. Đây là baseline V1 đã cập nhật, V2 kế thừa. | D32/D36, D-V2-06 (baseline `42378ba`) | `1faa7dc`, `83eb733` |
| Digital dừng dưới 3,9 V, cảnh báo đến 4,0 V | Dừng dưới 4,0 V, cảnh báo 4,0–4,1 V. Ngưỡng pin analog chờ đo theo D-V2-10. | D31, D-V2-06/10 | `1faa7dc`, `83eb733` |
| Supervisor rời MAX809T rồi TL431 + LM393 | RC EN 10 kΩ/1 µF + brownout nội danh định 2,98 V. Hồ sơ supervisor rời là HISTORY, giữ các ca FAIL. | D35, D-V2-06 | `1277b30`, `1faa7dc` |
| F1 PTC 100 mA (~15 Ω) | Bourns MF-NSMF020X-2, 1206, hold 200 mA. Giới hạn R thiết kế ≤3,5 Ω ở 25 °C và ≤5 Ω ở 60 °C. CAD/PDF/BOM đã đồng bộ, chờ đo trên mẫu. [Lựa chọn F1](docs/design/power/f1_selection.md) | D-V2-16 (`f209fee`) | `3448329`, `527cd42`, `91c84ac` |
| Discard PCM1808 1,12 s trong preset đầu | Mặc định 3,5 s từ RX, 219 block = 56.064 mẫu. Settling AFE còn chờ trace trên mẫu. | D-V2-11 (`e31995a`) | `043d577`, `a153f2b`, `e643e6e` |
| Reference KiCad `J_CART` | Reference `J7`, Value `J_CART`. Tên giao diện J_CART và pinout ICD giữ nguyên, J1 ở phía A1. | D-V2-12/15 | `1020ff4` |
| Strap A1 từng nối cứng xuống GND | MD0/MD1/FMT qua R7/R8/R9, mỗi chân 10 kΩ xuống DGND, mode 000. | D-V2-09/12 | `5e93dab`, `72f3a93`, `9438fde` |
