# Ràng buộc giao kỹ sư PCB

**Phiên bản** V2 draft 1 · **Owner** Kỹ sư / C / E · **Đầu vào** D21/D33–D35, checklist V1, adapter V2 · **Điểm mở** review điện/cơ và footprint analog `PENDING_C1` · **Ngày** 2026-11-29

| Khối | Ràng buộc và điểm review |
|---|---|
| MCU/RF | Dùng footprint đúng N8R8. Review anten theo WROOM v1.8 §7.1 và hướng dẫn Espressif; so vùng clear với casing, pin và vật kim loại. Giữ EN/strap tránh nguồn nhiễu. |
| USB và nguồn | U5 sát J3, đường hồi ESD ngắn, shield GND, cặp USB 90 Ω theo stackup kỹ sư. Kiểm chân/footprint U5 và J3, DC rating selector, switching/backfeed, nhiệt AP2112 theo copper/vỏ và tụ hiệu dụng. |
| Digital mic | Xác nhận HS1271V G0, port trùng gioăng và đường âm. Tụ local sát nguồn mic; chừa footprint damping tại driver, đo cạnh tại đầu nhận, GND hồi liên tục dưới clock. |
| Analog mic/AFE/ADC | DS-000139 Rev.1.1 tr.11 H.8–9 đề xuất lỗ PCB Ø2 mm cho port package Ø1,5 mm. Kiểm đồng tâm, solder mask/paste, dấu pin 1 và vùng gioăng theo carrier thật. `PENDING_C1` xác định land pattern/lỗ/keep-out cuối, return, decoupling, đặt AFE/ADC gần mic và cách RF/clock/boost; kiểm AGND/DGND theo ADC đã chọn. |
| Handoff | Kỹ sư review ERC/netlist, sample fit, test point truy cập được và cách cách ly bench. [Checklist V1](../REVIEW_CHECKLIST.md) · [G0 cơ khí](../../mechanical/measurement_checklist.md) |

Mức DESIGN_ASSUMPTION và PROVISIONAL cho footprint. CAD cơ khí và source schematic là đầu vào để kỹ sư thực hiện layout/routing/DFM sau review.
