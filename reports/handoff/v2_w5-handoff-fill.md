# Bàn giao V2 · Điền phần analog

## Task ID / Branch / Commit

`w5-handoff-fill` · `v2w/w5-handoff-fill` · đầu vào `v2/dual-path` tại `2992aae69c6fc94c1531a0a14c49ae4c42b02446`. Tra SHA bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w5-handoff-fill.md`.

## Goal · Mục tiêu

Cập nhật hồ sơ §13 theo A1, sourcing, nguồn, capture và DSP đã merge. Giao dữ liệu và đường tái lập để coordinator và kỹ sư có thể review theo §16. [Chỉ mục 01–15](../../hardware/handoff/README.md)

## Inputs and source revisions · Đầu vào

- Master §1–3, §13, §15–16; D15–D36 và D-V2-08/09/10. Nguồn chính nằm ở baseline đã nêu, đối chiếu với V1 `42378ba969256e5a70ddf48c8a8b28420fd80c0c`. Đã đọc meta và Evidence Integrity ở repo chính. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách đầu ra](../../docs/02_output_contract.md) · [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- AFE `4913e8d`, đối chứng `f11120d`, ICD `dbb20f2`, power `70bf5d7` và D-V2-10 `88b0776`, BOM/G0 `05b740b` / `f04ad97`. [Gate C1](v2_w1-afe.md) · [Đối chứng](v2_w1-xcheck.md) · [Nguồn](v2_w2-power.md) · [Sourcing](../../docs/design/sourcing/procurement_decision.md)
- Gate D dùng nguồn build `31f1265`, Wave 3 scaling `d1f8add`, DSP S05 `53e5ddf` và smoke mặc định ở `2992aae`. [Firmware](v2_w1-fw.md) · [Scaling](v2_w3-fix-bench.md) · [DSP V2](v2_w1-dsp.md) · [S05/ANA_DSP03](v2_w2-fix-s05.md)
- PDF tại repo chính, gồm DS-000139 Rev.1.1, PCN-000772, SLES177B, DS20001685F, SLAS831D và nguồn WROOM/INMP441 V1. Dùng snapshot và provenance của các gói đã merge. [Nguồn AFE](../../docs/design/afe/sources.json) · [Nguồn power](../../docs/design/power/sources.json) · [Nguồn procurement](../../docs/design/sourcing/source_audit.md)

## Commands executed / tool versions · Lệnh và phiên bản

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 simulation/python/regress_all.py
py -3.10 simulation/python/regress_all.py
py -3.10 reports/handoff/check_w5_handoff.py fill
py -3.10 reports/handoff/check_w5_handoff.py fill_replay
git diff --cached --check
```

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3. Render PDF bằng PyMuPDF 1.28.2 và xem contact sheet tạo bằng Pillow 12.3.0. Lệnh tái chạy LTspice, MATLAB và firmware nằm trong mục 06/12 với manifest nguồn.

## Artifacts and evidence paths · Tệp và đường dẫn bằng chứng

| Đầu ra | Đường dẫn |
|---|---|
| Tài liệu và BOM | [Chỉ mục](../../hardware/handoff/README.md) · [BOM digital và analog](../../hardware/handoff/07_bom.csv) · [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) |
| Audit | [Script](check_w5_handoff.py), `checks.json` và `manifest.json` trong hai run `*_W5_HANDOFF_fill` / `*_W5_HANDOFF_fill_replay` dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. |
| Smoke DSP | `20261128T175855Z_DSP_REGRESSION_smoke` và `20261128T175859Z_DSP_REGRESSION_smoke` cùng thư mục runs. Xem `manifest.json`, `results.csv` và `run.log`. |
| Review trực quan | `20261128T180220Z_W5_HANDOFF_visual` cùng thư mục runs. Manifest giữ hash của hình nguồn và render, gồm liên kết tới contact sheet schematic digital và CAD kế thừa. |
| Run kế thừa và ca FAIL | [Mô phỏng](../../hardware/handoff/06_simulation_summary.md) · [Nguồn](../../hardware/handoff/09_power_budget.md) · [Build và replay capture](../../hardware/handoff/12_firmware_handoff.md) |

## Results · Kết quả

- **HANDOFF_DRAFT.** A1 AFE gain 10×, coupling 2,2 µF và PCM1808 GPIO8 được ghi theo D-V2-08/09, nguồn bench 3,30 V/5,00 V theo D-V2-10. Các mức và giới hạn được dẫn tại mục 03–09.
- **PASS · SYNTHETIC_TEST.** Hai lượt DSP smoke mặc định, 6/6 mục và 24/24 pytest mỗi lượt. `results.csv` trùng SHA256 `4c44214811e0218c083bf55fb7123d819789ffccf308223a42b5e020ea6766cd`. Hook ANA_DSP03_AFE nạp profile Gate C1. S05 và kết quả tích hợp chi tiết ở mức MODEL_SIM kế thừa.
- **PASS · TOOL_CHECK.** Kiểm chỉ mục, liên kết, số lượng/ref A1, dấu vết FAIL và giá trị khóa. Các lượt audit có `checks.json` để đối chiếu.
- **CONDITIONAL / PENDING.** A1 bench tiếp tục có điều kiện; KiCad analog PENDING_SCH, procurement mic/carrier BLOCKING_ANALOG_BENCH, nguồn 5 V standalone BLOCKING_MANUFACTURING. Ngưỡng pin analog 4,05 V/4,25 V là mốc thử MODEL_SIM. Các gate điện và phantom vật lý PENDING_HARDWARE.

## Scope of evidence · Phạm vi bằng chứng

Gói này chạy TOOL_CHECK cho hồ sơ và SYNTHETIC_TEST cho DSP. Các mục kỹ thuật trích SOURCE_REPORTED, DESIGN_ASSUMPTION, MODEL_SIM, FIRMWARE_BUILD và SYNTHETIC_TEST theo manifest gốc. Review ERC kế thừa chỉ áp dụng schematic digital. BENCH_MEASURED và PHANTOM_MEASURED còn chờ owner.

## Limitations / assumptions · Giới hạn và giả định

- Dùng một BOM tham chiếu với nhãn COMMON và hai nhánh, số lượng cho một bộ thử. Các dòng bare/module/ADC dự phòng là lựa chọn có điều kiện. Dữ liệu giá lấy từ snapshot sourcing đã merge; giá gói, cước, MOQ và trạng thái hàng cần xác nhận khi đặt. Exact MPN thụ động và footprint analog còn chờ review KiCad và chọn part.
- Bản wiring bench cũ còn chỗ trống cần người lắp điền. Mục 13 dẫn trực tiếp tới A1/ICD/D-V2-10 để xác nhận sơ đồ fixture và tránh ghép AC hai lần. Handoff AFE lịch sử còn phương án MCLK trước khi chốt; mục 08 dùng quyết định D-V2-09.
- Gói chỉ thay tài liệu và kiểm hồ sơ. Dùng lại bằng chứng build, LTspice, MATLAB, ERC và CAD. Nhiễu LF/PSRR, hiệu chuẩn gain/ADC, proof LA và fit cần đo. Hình ANA_SIM04 là overlay tổng quan; dùng manifest và CSV để đọc tiêu chí clipping theo từng ca.

## Impact on V1 and shared interface · Ảnh hưởng đến V1

D31 dừng digital dưới 4,0 V, D32 160 kΩ/51 kΩ, D35 RC 10 kΩ/1 µF và BOR 2,98 V, D36 chờ 30 ms. Mốc pin analog chờ đo riêng theo D-V2-10. ICD giữ BCLK/WS/DIN ở GPIO4/5/6; MCLK GPIO8 và 5V_ANA chỉ dùng trên A1, qua J_CART hoặc dây chuyển theo net. Raw DMA/PCM24 và đầu ra PCM16 theo hợp đồng capture.

## Open decisions / next step · Quyết định mở và bước tiếp theo

**Đề xuất D-V2-12 (coordinator cấp số khi ghi).** Dùng BOM mục 07 cùng D-V2-08/09/10 làm tham chiếu review fixture A1. Khi KiCad analog được merge, đối chiếu các ref/MPN/chân/rail theo netlist xuất, hoàn tất ERC và review độc lập rồi cập nhật PENDING_SCH. Giữ riêng điều kiện sourcing, 5 V standalone, proof LA và A-B01–03/G2–G3. Giữ HANDOFF_DRAFT đến khi coordinator và kỹ sư ghi nhận đủ đầu vào tiếp nhận. [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) · [Checklist phát hành](../../hardware/handoff/15_release_checklist.md)

## Tự kiểm

| Mục spec | Đối chiếu |
|---|---|
| README / 01 / 02 | §1–3/13, chỉ hai cảm biến, tắt nguồn khi thay, raw trước DSP, baseline hai rail analog. |
| 03 | DS-000139 tr.3/6/8–9, PCN-000772 tr.1, DS20001685F tr.15, SLES177B tr.3–4, SLAS831D tr.1 và snapshot procurement. |
| 04 | Digital dẫn source/ERC/netlist/review V1. Analog có link worktree Codex-C, netlist tham chiếu và PENDING_SCH. |
| 05 | DS-000139 Bảng 1 và cấu hình OUT+, DS20001685F DC/common-mode và Bảng 3-1, SLES177B tr.4/6/14–17/19/21. So mốc full scale, coupling, bias, clock và headroom với đối chứng. |
| 06 | Run và manifest AFE/đối chứng/nguồn/DSP. Giữ clipping G20/G40, Cout lịch sử, vendor BLOCKED, ripple 2 kHz và FAIL V1. |
| 07 | So ref với A1, D27 và BOM summary V1. Kiểm MPN đã biết, số lượng, provenance giá và nhãn branch; giá trị thiếu có trạng thái. |
| 08 | WROOM Bảng 3-1, SLES177B Bảng 1–3/H.24, DS-000139 Bảng 4, D-V2-09, thứ tự header A1/J_CART và unused VINR. |
| 09 | D31/D32/D35/D36, D-V2-10, AP2112 tr.3/8, SLES177B §6.3/6.5, DS20001685F tr.3, DS-000139 tr.3. So bảng typ/stress và ca 2 kHz với power tree. |
| 10 / 11 | DS-000139 H.8–10 và SLES177B tr.21 cho footprint/return; G0 port, gioăng và đầu nối chờ mẫu. Mục 11 giữ liên kết CAD và hướng dẫn lắp. |
| 12 / 13 | §8/11, INMP441 tr.10–12, PCM1808 tr.16–17. So preset, packing, clock, test points, build và kế hoạch A-B01–03/G2/G3 với hợp đồng capture. |
| 14 / 15 / 16 | Kiểm mỗi nhóm blocker, owner, tiêu chí review và trạng thái HANDOFF_DRAFT. |

Các khả năng sai đã kiểm riêng

1. **Lẫn MCLK/đảo chân hoặc nối nhầm rail.** So D-V2-09, Kconfig, netlist A1 và bảng J_CART. Dây chuyển theo net, xác minh rail tại ADC trước khi thu.
2. **Sai full scale, Hz hoặc gain.** Tính `3/(2√2)`, đối chiếu 16 kHz × 256 và × 64, xem ca clipping và chênh lệch S05. Quét placeholder và giá trị đã thay thế ở tài liệu hiện hành.
3. **Áp ngưỡng pin digital sang analog hoặc coi boost đã đạt.** Kiểm D-V2-10, đồ thị 2 kHz, mốc thử và C07 với chờ 30 ms. Giữ FAIL và yêu cầu trace dưới tải.
4. **Đếm thiếu tụ hoặc chọn đồng thời ADC.** Kiểm từng ref A1, 14 tụ và 9 điện trở, đọc cột branch và ghi điều kiện bare/module/fallback. Carrier và passive chưa chốt giá được gắn trạng thái.
5. **Mất liên kết hoặc đọc sai đồ thị.** Audit chỉ mục và các đích trong repo; kiểm link chờ schematic trên máy. Đã xem 11 hình AFE, 3 trang đối chứng, 3 trang power, 7 hình/trang DSP, 8 trang schematic digital và 4 preview CAD. Kiểm trục, đơn vị và nhãn. Đồ thị A/B replay dùng coupling giả định, profile Gate C1 được kiểm riêng bởi ANA_DSP03. Chú thích settling cũ trên sheet VBAT vẫn theo dõi ở Q11.
