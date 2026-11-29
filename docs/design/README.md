# Tài liệu V2 dual-path

Hai đường thu gồm INMP441 I²S và ICS-40730 qua AFE MCP6022, ADC PCM1808. Xem trạng thái từng gate ở [README gốc](../../README.md#v2-dual-path).

| Cần tra cứu | Tài liệu |
|---|---|
| Phạm vi, baseline V1, kiến trúc và phân công | [Master Prompt](MASTER_PROMPT_V2.md) · [Baseline](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/00_baseline_and_scope.md) · [Kiến trúc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md) · [Sơ đồ công việc](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/03_task_graph.md) |
| Quyết định thiết kế | [Đề xuất Wave 0](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/02_decision_register.md) · [Quyết định đã ghi](../../decisions/DECISIONS.md) |
| Datasheet, nguồn mua, kiểm đầu vào và G0 | [Sourcing](sourcing/README.md) |
| AFE A1, các topology đối chiếu, netlist và mô phỏng | [AFE](afe/README.md) · [Phép tính độc lập](xcheck/tinh_doi_chung_afe.md) · [So với Gate C1](xcheck/doi_chieu_C.md) |
| Nguồn V2, pin, rail 5 V và reset | [Power](power/README.md) |
| Firmware, hợp đồng capture và kiểu dữ liệu | [Firmware V2](fw/README.md) |
| DSP, số hóa đáp tuyến, kiểm scale và A/B | [DSP](dsp/README.md) |
| Adapter, ICD, bench và các điểm mở | [Cơ khí](../../mechanical/README.md) · [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Bench](../../hardware/breadboard/README.md) · [Hồ sơ bàn giao](../../hardware/handoff/README.md) |

Chạy lệnh từ gốc worktree với Python 3.10 và `PYTHONIOENCODING=utf-8` nếu lệnh in tiếng Việt. Run và nguồn cục bộ nằm dưới repo chính. [Quy cách đầu ra](../02_output_contract.md)

Sau khi đưa README mới vào Git index, dùng `py -3.10 reports/handoff/check_v2_readme_links.py` với gói `markdown-it-py` để kiểm đích tương đối và liên kết đến đề mục trong toàn bộ README của repo. [Script kiểm link](../../reports/handoff/check_v2_readme_links.py)
