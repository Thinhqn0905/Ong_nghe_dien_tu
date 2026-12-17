# Phần cứng

**HANDOFF_DRAFT · CONDITIONAL_ELECTRICAL · PENDING_HARDWARE.** Một main ESP32-S3-WROOM-1-N8R8 hỗ trợ A-D (ICS-43434, thay INMP441 theo D-V4-01), A-A (ICS-40730/A1) và B (hai mic dùng chung manifold B2 của adapter FT-801). Cả ba cấu hình dùng chung bộ đúng 01 ICS-43434 và 01 ICS-40730. Board hiện hành là [PCB v1](pcb_v1/review/SUMMARY.md); `schematic/main` và `schematic/cartridge_a1` là thiết kế trước PCB v1, giữ làm lịch sử.

| Cần tra | Tài liệu |
|---|---|
| Thứ tự đọc, điều kiện tiếp nhận và việc giao kỹ sư | [Bàn giao phần cứng](HANDOFF.md) |
| Kiến trúc, yêu cầu, pin map, nguồn và bằng chứng | [Chỉ mục hồ sơ](handoff/README.md) |
| Schematic, PDF và kiểm ERC/netlist | [Main](schematic/main/README.md), [cartridge A1](schematic/cartridge_a1/README.md) |
| PCB v1 của kỹ sư (KiCad 10, Main_board + Cartridge_board, Gerber) và báo cáo kiểm chứng 2026-12-16 | [Tổng hợp review](pcb_v1/review/SUMMARY.md) |
| Đấu dây thử từng khối | [Bench](breadboard/README.md) |
| Manifold B2, gá, hai bó dây và G0 | [Adapter FT-801](../mechanical/adapter/README.md) |

Hồ sơ trước V3 có tại [tag v2-handoff](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/README.md).

## Thư mục

| Thư mục | Nội dung |
|---|---|
| [`pcb_v1/`](pcb_v1/README.md) | **Board hiện hành**: KiCad Main_board + Cartridge_board, Gerber, thông số cơ khí, báo cáo kiểm chứng |
| [`schematic/`](schematic) | Schematic trước PCB v1 (`main` V3, `cartridge_a1`), giữ làm lịch sử. `reset_power_notes/` là tính toán reset, nhiệt AP2112 và sai số ADC pin |
| [`handoff/`](handoff/README.md) | Hồ sơ bàn giao: yêu cầu, kiến trúc, ICD, BOM, ngân sách nguồn |
| [`breadboard/`](breadboard/README.md) | Đấu dây và phiếu đo bench |
