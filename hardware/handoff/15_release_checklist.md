# Checklist phát hành bàn giao

**Phiên bản** V2 draft 2 · **Owner** Coordinator / E / kỹ sư · **Đầu vào** master §13/15/16, D15–D36 · **Điểm mở** mục 14 và review chéo · **Ngày** 2026-11-29

**Trạng thái hiện tại HANDOFF_DRAFT.** Coordinator chuyển sang HANDOFF_READY sau khi đối chiếu checklist, nhận review và xác định hồ sơ đủ để kỹ sư tiếp tục. Nếu analog kẹt procurement, có thể tiếp nhận digital và hồ sơ analog CONDITIONAL khi thiết kế, điều kiện và blocker đã có tài liệu review. Gate đo giữ trạng thái chờ khi thiếu dữ liệu.

| §16 | Điều kiện và trạng thái |
|---|---|
| Hai nhánh | Có INMP441 và ICS-40730 trong [kiến trúc](02_architecture.md). |
| V1 baseline và regression | SHA, SIM01–05, FAIL và build V1 đã dẫn. DSP smoke sau merge PASS ở mức SYNTHETIC_TEST. [Run đối chiếu](../../reports/handoff/v2_w5-handoff-fill.md) |
| Sourcing và vòng đời | PCN EOL và snapshot đã truy xuất. PENDING_PROCUREMENT cho mic/carrier, ngoại lệ do owner chấp thuận. [Sourcing](sourcing_vn.md) · [BOM](07_bom.csv) |
| Thiết kế analog | Cartridge A1 CONDITIONAL theo D-V2-08/09/10, có schematic KiCad (ERC 0, đối chiếu 17 net), ICD, review D, tính toán và SIM. Schematic main V2 đang làm (F04). Nguồn pin, noise, PSRR và headroom `PENDING_HARDWARE`. [Schematic](reference_circuits.md) · [Mô phỏng](06_simulation_summary.md) |
| Capture hai backend | FIRMWARE_BUILD hai preset, S01–S04 SYNTHETIC_TEST. Flash, clock, slot/packing và capture thật PENDING_HARDWARE. [Firmware](12_firmware_handoff.md) |
| DSP A/B | MODEL_SIM S05 và ANA_DSP03 PASS, regression smoke có profile Gate C1. G2/G3 PENDING_HARDWARE. [Bằng chứng DSP](06_simulation_summary.md) |
| CAD, reuse và G0 | Source/preview, provenance và hướng dẫn đã dẫn ở mục 11. Fit ống/port/carrier và seal chờ G0 trước khi chốt hình học. |
| Bench/phantom | Wiring, BOM thử, phiếu và protocol đã dẫn. Ca analog chờ mẫu/carrier, fixture đã review và trace đúng capture. |
| Phép đo owner | T01–T07 và G0–G4 PENDING_HARDWARE. Gate có phép đo cần raw/metadata và review đúng tiêu chí. |
| Review và giao kỹ sư | Coordinator kiểm diffs, source/revision, lệnh, manifests/FAIL và issue. Kỹ sư review schematic, pinout, footprints, rail 5 V nếu cần, thermal/ESD, test points và chấp nhận phạm vi bàn giao. Hiện chưa có chữ ký review V2. |
| Phạm vi | Layout/DFM/Gerber thuộc kỹ sư, APP/BLE ở phase cuối, mua hàng thuộc owner. |

Khi nghiệm thu ghi người review, ngày, commit và link kết quả hoặc blocker trong [handoff worker](../../reports/handoff/v2_w5-handoff-fill.md) và [mục 14](14_OPEN_ISSUES.md). [Checklist kỹ sư V1](../REVIEW_CHECKLIST.md)
