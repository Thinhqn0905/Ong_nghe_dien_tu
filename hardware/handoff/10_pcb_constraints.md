# Ràng buộc giao kỹ sư PCB

**Phiên bản** V2 draft 3 · **Owner** Kỹ sư / C / E · **Đầu vào** D21/D33–D35, checklist V1, adapter V2, schematic A1 · **Điểm mở** review điện/cơ và xác nhận footprint analog trên mẫu · **Ngày** 2026-11-29

| Khối | Ràng buộc và điểm review |
|---|---|
| MCU/RF | Dùng footprint đúng N8R8. Review anten theo WROOM v1.8 §7.1 và hướng dẫn Espressif; so vùng clear với casing, pin và vật kim loại. Giữ EN/strap tránh nguồn nhiễu. |
| USB và nguồn | U5 sát J3, đường hồi ESD ngắn, shield GND, cặp USB 90 Ω theo stackup kỹ sư. Kiểm chân/footprint U5 và J3, DC rating selector, switching/backfeed, nhiệt AP2112 theo copper/vỏ và tụ hiệu dụng. |
| Digital mic | Xác nhận HS1271V G0, port trùng gioăng và đường âm. Tụ local sát nguồn mic; chừa footprint damping tại driver, đo cạnh tại đầu nhận, GND hồi liên tục dưới clock. |
| Analog mic/AFE/ADC | DS-000139 Rev.1.1 tr.11 H.8–9 đề xuất lỗ PCB Ø2 mm cho port package Ø1,5 mm. Kiểm đồng tâm, solder mask/paste, dấu pin 1 và vùng gioăng theo carrier thật. Footprint mic tham chiếu đã có trong source A1. Land pattern, lỗ và keep-out cuối chờ kỹ sư đối chiếu mẫu (`PENDING_HARDWARE`). Theo SLES177B tr.21, gắn AGND/DGND trở kháng thấp ngay dưới PCM1808 và đặt decoupling nguồn/VREF sát chân. Giữ đường mic/AFE ngắn, xa RF, clock và boost; giữ hồi dòng xung xa input/bias. [Source KiCad A1](../schematic/analog_v2/) · [Netlist](../../docs/v2/afe/reference_netlist.md) |
| Handoff | Kỹ sư review ERC/netlist, sample fit, test point truy cập được và cách cách ly bench. [Checklist V1](../REVIEW_CHECKLIST.md) · [G0 cơ khí](../../mechanical/measurement_checklist.md) |

Mức DESIGN_ASSUMPTION và PROVISIONAL cho footprint. CAD cơ khí và source schematic là đầu vào để kỹ sư thực hiện layout/routing/DFM sau review.
