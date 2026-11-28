# AFE và ADC V2

A1 là phương án `CONDITIONAL` theo D-V2-08. ICS-40730 OUT+ qua ghép AC, MCP6022 gain 10× rồi tới VINL của PCM1808. Cin/Cout danh định 2,2 µF, điện dung hiệu dụng tối thiểu 1,1 µF trong ngân sách mô hình. Rail 5 V, nhiễu thực và phần cứng còn mở. [Quyết định](../../../decisions/DECISIONS.md) · [Gate C1](../../../reports/handoff/v2_w1-afe.md)

- [Thiết kế và ngân sách](design.md), [netlist tham chiếu và điểm đo](reference_netlist.md), [checklist](checklist.md).
- [Nguồn, revision và SHA256](sources.json), [review đồ thị](visual_review.md), [đối chiếu độc lập](../xcheck/doi_chieu_C.md).
- [Lệnh ANA_SIM01–07 và bằng chứng](../../../simulation/ltspice/analog/README.md), [runner và chế độ chỉ tính budget](../../../simulation/python/afe/README.md).

Schematic KiCad analog chờ tích hợp. Theo dõi review, rail, noise và bring-up ở [danh sách điểm mở](../../../hardware/handoff/14_OPEN_ISSUES.md).
