# Thiết kế theo khối

Thiết kế hiện hành: main dual (J2 INMP441 → GPIO6, J7 cartridge A1 → GPIO21), adapter A/B2. Tổng quan ở [README gốc](../../README.md); quyết định ở [DECISIONS](../../decisions/DECISIONS.md).

| Khối | Tài liệu |
|---|---|
| Điện dual: ICD hai cổng, tài nguyên GPIO, nguồn, delta cho kỹ sư | [electrical/](electrical/dual_icd.md) · [tài nguyên GPIO](electrical/pin_resource.md) · [nguồn dual](electrical/power_dual.md) · [delta main](electrical/main_delta_for_engineer.md) |
| Firmware: hợp đồng capture, clock dual, USB raw | [fw/](fw/README.md) · [GPIO và clock](fw/dual_gpio_clock.md) · [USB CDC](fw/dual_usb_capture.md) |
| AFE cartridge A1 (ICS-40730 → MCP6022 → PCM1808), netlist, tụ | [afe/](afe/README.md) |
| Nguồn: cây nguồn, F1, 5V_ANA | [power/](power/README.md) |
| DSP và hồi quy A/B | [dsp/](dsp/README.md) |
| Datasheet, nguồn mua, G0, kiểm đầu vào | [sourcing/](sourcing/README.md) |
| Kiểm độc lập (AFE, F1, 5V_ANA) | [xcheck/](xcheck/) |
| Cơ khí, âm học, in | [mechanical/](../../mechanical/README.md) |
| Việc chủ dự án cần quyết | [OWNER_DECISIONS](OWNER_DECISIONS.md) |
| Spec gốc giao cho nhóm | [Master prompt V2](MASTER_PROMPT_V2.md) · [Master prompt cơ khí V3](MASTER_PROMPT_MECH_V3.md) |

Chạy lệnh từ gốc repo với Python 3.10 và `PYTHONIOENCODING=utf-8`. [Quy cách đầu ra](../02_output_contract.md)
