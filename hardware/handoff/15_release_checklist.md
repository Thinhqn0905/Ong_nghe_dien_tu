# Checklist phát hành bàn giao

**HANDOFF_DRAFT.** Đánh giá trên SHA tích hợp cuối theo spec §13. Ghi bằng chứng, kết quả và người review cho từng gate. [Spec §13](../../docs/design/MASTER_PROMPT_MECH_V3.md#13-gate-và-tiêu-chí-dừng) · [Điểm mở](14_OPEN_ISSUES.md)

| Gate | Điều kiện | Trạng thái và bằng chứng |
|---|---|---|
| MG0 | Audit, kiểm lặp và giữ các ca lỗi | TOOL_CHECK. Main có ERC 0/0, 33 net, 27 NC và sáu lỗi cố ý. [Audit](../../mechanical/adapter/audit_baseline.md) · [Run main](../../reports/handoff/v3_m2-sch-dual.md) |
| MG1 | Một main, đúng 01 INMP441 và 01 ICS-40730, hai DIN và hai bó dây | CONDITIONAL_ELECTRICAL. GPIO21/pad 23 cho analog đã chốt ở D-V3M-10. Kỹ sư review ICD, nguồn và clock trên SHA cuối. [ICD](08_pin_map_icd.md) · [BOM](07_bom.csv) · [Kiểm điện](../../reports/handoff/v3_m1-dual-icd.md) |
| MG2 | CAD preview đủ ba cấu hình, kiểm geometry và ca lỗi | CAD_PREVIEW_READY theo phạm vi kiểm CAD. [Kiểm CAD](../../mechanical/adapter/release_checklist.md) · [Run CAD](../../reports/handoff/v3_m3-cad-fix.md) |
| MG3 | Model âm học A/B và điều kiện chọn B2 | MODEL_SIM. D-V3M-11 chọn B2 (555 mm³ khí so với 606 mm³ ở B1). Đỉnh cộng hưởng mô hình của B2 cao hơn khoảng 150 Hz. [Run âm học](../../reports/handoff/v3_m2-acoustic.md) |
| MG4 | G0 xác nhận FT-801/PVC, mic/carrier, gioăng và hai bó dây | PENDING_HARDWARE, mẫu mic/carrier PENDING_PROCUREMENT. [G0](../../mechanical/adapter/measurement_guide.md) |
| MG5 | Coupon thật kiểm fit, thành/lỗ, gioăng và kín từng port | PENDING_COUPON. [Kiểm chế thử](../../mechanical/adapter/release_checklist.md) |
| MG6 | Cập nhật CAD sau G0/coupon, xác nhận slicer và xưởng | BLOCKED do thiếu số đo G0 và coupon. [Quy cách in](../../mechanical/adapter/print_specification.md) |
| MG7 | Thử nguồn, clock, USB raw, lắp/rò và phantom | PENDING_HARDWARE. Giữ raw/LA cùng lượt thu, hai stream riêng, kiểm marker và sai lệch thời gian. [Firmware](12_firmware_handoff.md) · [Bench](../breadboard/README.md) · [Phantom](../../mechanical/acoustic_test_protocol.md) |
| MG8 | Kỹ sư tiếp nhận theo phạm vi và ký trên SHA tích hợp cuối | HANDOFF_DRAFT. [Phiếu 16](16_engineer_acceptance.md) |

## Bằng chứng cần đối chiếu khi tiếp nhận

- **Nguồn và AFE.** PWR_SIM05V_01–04 giữ đáy mô hình 4,628 V cho F1 hiện hành ở góc nóng/xung 1 ms, F1 cũ 4,430 V FAIL và cắm ngược J6 khi tụ còn điện FAIL. Giữ ca ramp RC 50 ms, ca boost ripple và clipping gain 20×/40× trong hồ sơ. Đo với giới hạn CH2 và rail đã kiểm. Nguồn pin analog còn BLOCKED. [Run 5V_ANA](../../reports/handoff/v2_w2-pwr-5v-sim.md) · [Mô phỏng và các ca FAIL](06_simulation_summary.md) · [FT-2R](../breadboard/fixture_two_rail.md)
- **Firmware và DSP.** Run `20261128T192848Z_V2_W4_FW_BYPASS_gate_d_a` là FIRMWARE_BUILD/SYNTHETIC_TEST cho ba preset một nhánh. Run `20261128T175416Z_AB_DSP01-04_replay` và `20261128T175145Z_ANA_DSP03_afe` là MODEL_SIM cho transfer/noise và thang ADC đã khai báo. Run `20261128T175000Z_W3_SYNTH_scalingrelease2` là SYNTHETIC_TEST. Main dùng USB I2S5; đo thật và ca backpressure được theo dõi riêng ở mục 12. [Build và replay fixture](../../reports/handoff/v2_w4-fw-bench-bypass.md) · [Kết quả scaling](../../reports/handoff/v2_w3-fix-bench.md) · [Run USB](../../reports/handoff/v3_m2-fw-sink.md)
- **Kiểm lắp.** Đối chiếu đủ tám circuit J7/A1.J1, strap 000 và MAIN.R4 chỉ trên DIN_DIG. Xác minh cách ly VOUT LDO nếu cấp TP2 và đảm bảo preset tương ứng với board thực tế. Ghi hai bó dây, mẫu, phép đo G0 và trạng thái cơ khí. [Wiring](../breadboard/wiring.md) · [ICD](08_pin_map_icd.md)

Coordinator xét HANDOFF_READY khi tiêu chí phát hành hồ sơ đã đủ và kỹ sư ký phiếu 16 với người nhận, thời điểm, phạm vi và SHA khớp commit tích hợp cuối. G0, coupon và các phép đo vật lý giữ mức bằng chứng của từng gate.
