# Checklist phát hành bàn giao

**Phiên bản** V2 draft 1 · **Owner** Coordinator / E / kỹ sư · **Đầu vào** master §13/15/16, D15–D36 · **Điểm mở** mục 14 và review chéo · **Ngày** 2026-11-29

**Trạng thái hiện tại HANDOFF_DRAFT.** Coordinator chuyển sang HANDOFF_READY sau khi đối chiếu checklist, nhận review và xác định hồ sơ đủ để kỹ sư tiếp tục. Nếu analog kẹt procurement, có thể tiếp nhận digital và hồ sơ analog CONDITIONAL khi thiết kế, điều kiện và blocker đã có tài liệu review. Gate đo giữ trạng thái chờ khi thiếu dữ liệu.

| §16 | Điều kiện và trạng thái |
|---|---|
| Hai nhánh | Có INMP441 và ICS-40730 trong [kiến trúc](02_architecture.md). |
| V1 baseline và regression | SHA, SIM01–05, FAIL và build V1 đã dẫn. Regression V2 ở worktree D cần đối chiếu sau merge. |
| Sourcing và vòng đời | Có PCN EOL và snapshot ứng viên từ Codex-A; `PENDING_SOURCING` cho nguồn hàng và lắp carrier. Ngoại lệ do owner chấp thuận. [Sourcing](sourcing_vn.md) |
| Thiết kế analog | `PENDING_C1` topology, exact MPN, schematic/netlist/ERC, ICD, gain/noise/headroom, timing, power và SIM có thể chạy lại. |
| Capture hai backend | Bằng chứng FIRMWARE_BUILD/SYNTHETIC_TEST tại revision D, `PENDING_FW` đối chiếu revision sau merge và cấu hình C1. |
| DSP A/B | MODEL_SIM V1, chờ báo cáo V2 nêu assumptions, inputs và uncertainty; G2/G3 PENDING_HARDWARE. |
| CAD, reuse và G0 | Source/preview, provenance và hướng dẫn đã dẫn ở mục 11. Fit ống/port/carrier và seal chờ G0 trước khi chốt hình học. |
| Bench/phantom | Wiring, BOM thử, phiếu và protocol đã dẫn. Ca analog phụ thuộc C1, procurement và firmware. |
| Phép đo owner | T01–T07 và G0–G4 PENDING_HARDWARE. Gate có phép đo cần raw/metadata và review đúng tiêu chí. |
| Review và giao kỹ sư | Coordinator kiểm diffs, source/revision, lệnh, manifests/FAIL và issue. Kỹ sư review schematic, pinout, footprints, rail 5 V nếu cần, thermal/ESD, test points và chấp nhận phạm vi bàn giao. Hiện chưa có chữ ký review V2. |
| Phạm vi | Layout/DFM/Gerber thuộc kỹ sư, APP/BLE ở phase cuối, mua hàng thuộc owner. |

Khi nghiệm thu ghi người review, ngày, commit và link kết quả hoặc blocker trong [handoff worker](../../reports/handoff/v2_w5-handoff.md) và [mục 14](14_OPEN_ISSUES.md). [Checklist kỹ sư V1](../REVIEW_CHECKLIST.md)
