# Checklist C1 theo spec và datasheet

Ngày 2026-11-29 · kiểm trong phạm vi w1-afe. PASS bên dưới chỉ là kiểm tài liệu/tính toán hoặc MODEL_SIM; không phải bench.

| Yêu cầu | Đối chiếu độc lập | Artifact / trạng thái |
|---|---|---|
| Chỉ INMP441 + ICS-40730, không sửa V1 | Master §1–3; D15/D28/D31–36 | git diff chỉ bốn thư mục được giao; PASS |
| A1/A2/A3, primary một topology | Master §6.1; ICS tr.3/8; AN-1165 tr.4–6; PCM186x tr.1 | design.md, A1 CONDITIONAL |
| Mic sensitivity, source/DC | DS-000139 Rev1.1 tr.3 bảng1 | 180Ω/0,72V/−38dBV, tolerance±2dB; PASS đối chiếu |
| SE unused output | ICS tr.8 | U1.3 NC, không short; PASS |
| SPL30–110 và G1/10/20/40 | Master §6.2; áp suất chuẩn20µPa | headroom.csv, 1632 tổ hợp; PASS tính toán; clipping FAIL giữ nguyên |
| ADC fullscale/bias/impedance | SLES177B tr.4/6 | 3Vpp@5V, VREF=VCC/2,60kΩ typical; PASS đối chiếu |
| Op-amp supply, CM/swing, loading | DS20001685F tr.3/4/15 | netlist + design.md + ANA_SIM01; CONDITIONAL phần cứng |
| Coupling tất cả pole, target≤1dB@20/100 | ICS tr.9; PCM tr.6/19 Fig26; AN-1165 tr.5 | transfer.csv, coupling_corners.csv; PASS trong sweep giả định |
| Anti-alias/lung band | PCM tr.6/21 §10.1.3 | 100Ω/10nF, digital pass/stop, checks/metrics; alias ngoài band PENDING_HARDWARE |
| Noise3band, contributors | MCP tr.4; PCM tr.6 và footnote5; ICS tr.3 | noise_budget.csv + ANA_SIM03; MODEL_SIM, LF PSD hãng thiếu |
| Không suy noise LF chính xác từdBA | ICS tr.3, PCM tr.6 | sweep1/f/ADC×1/3/10, A-weight normalization; PASS về giới hạn claim |
| Vref riêng/correlation | PCM tr.19/21; mạch noninverting AN-1165 tr.5 | buffer riêng, correlated coefficient, không tải VREF ADC; PASS mô hình |
| R/C matching, offset, nhiệt | MCP tr.3/4; ratio4R worst-case | a2_matching.csv, ANA_SIM05, Ib/drift notes; CONDITIONAL, không process guarantee |
| MCLK256Fs/slave16k | PCM tr.14 bảng1; tr.16 bảng2 | 4,096MHz; MD1=MD0=0; PASS đối chiếu |
| BCLK64Fs, FMTI²S | PCM tr.16/17 Fig24; timing tr.7 | 1,024MHz, FMT0, slot32/24bit; PASS đối chiếu, firmware/LA PENDING |
| Exact14pin + mic4pin + opamp8pin | PCM tr.3; ICS tr.6 bảng4; MCP tr.15 bảng3-1 | reference_netlist.md, đã xem bản render trang; PASS đối chiếu |
| Supply5VA/3V3D | PCM tr.4/21 | netlist; final rail5V BLOCKED, không đổi power V1 |
| Startup/mute/clock halt | PCM tr.7/16/17 | 0,25ms+560ms+fade, discard3,5s provisional; PENDING_HARDWARE |
| Unused ADC channel | PCM tr.19/21 chỉ yêu cầu AC coupling, không có chỉ thị riêng unused | C8 AC-ground, không direct DC-ground; DESIGN_ASSUMPTION |
| GPIO MCLK đề xuất, không freeze | D28/master §6.3 | GPIO8 (D-V2-09, coordinator chốt 2026-11-29: firmware Gate D và ICD đã dùng GPIO8; GPIO8 là đề xuất ban đầu của C); CONDITIONAL |
| ANA_SIM01 DC min/typ/max rail | Master §6.4 | 4,5/5/5,5V + offset/nhiệt; MODEL_SIM |
| ANA_SIM02 Bode/corners | Master §6.4 | AC1–100kHz/4gain, upper corner ngoài sweep ghi lowerbound; MODEL_SIM |
| ANA_SIM03 noise integration | Master §6.4 | LT.noise + Python white cross-check + assumptions sweep; MODEL_SIM |
| ANA_SIM04 tones/gain/overload/charging | Master §6.4 | 38case, burst/startup và clip FAIL; THD/recovery thật BLOCKED |
| ANA_SIM05 tolerance/CMRR | Master §6.4 | 12case LT + Python36 cornerR/C + A2matching; MODEL_SIM |
| ANA_SIM06 stability/load/ripple/ref | Master §6.4; vendor model limit | 10case model hệ thống; stability/PSRR MCP6022 thật BLOCKED |
| ANA_SIM07 end-to-end/scale | Master §6.4 | 8tone micHPF→AFE→ADC loading/quantization, timingJSON; ADC decimator/I²S PENDING |
| Netlist bảng, schematic Wave2 | Gói w1-afe (ưu tiên hơn schematic master Wave1) | reference_netlist.md; KiCad giao Wave2, không claim ERC |
| Model vendor/provenance | ZIP MCP6021_MM_B, header bao gồmMCP6022 | sources.json + .log lỗi gốc; FAIL hội tụ giữ nguyên, model thay thế gắn nhãn |
| Procurement | Master/auditA; chưa có xác nhận mua | PENDING_PROCUREMENT; không mua, không đổi sensor |
| Tái chạy + xem toàn bộ hình | Quy tắc tự kiểm1–5 của brief | Handoff Tự kiểm + reproduction.json + visual_review.md |

Run, hash và trạng thái cuối cùng xem [handoff](../../../reports/handoff/v2_w1-afe.md). Các hàng BLOCKED/PENDING là công việc coordinator/owner/engineer phải tiếp tục, không được nâng mức bằng chứng khi merge.
