# Bàn giao · Đối chứng 5V_ANA main V2

## Task ID / Branch / Commit

`w2-xcheck-5v` · profile default · `v2w/w2-xcheck-5v`. Baseline `5624e21513ba217a846067d14c13e1a5bb8e5a63`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-xcheck-5v.md`. Manifest ghi SHA256 của entry point đã chạy.

## Goal

Kiểm độc lập bằng Python đường J6 → F1 100 mA → Q2 AO3401A → TP9/J_CART.8 → J1.8. Tính biên DC/xung, dòng nạp và công suất, ứng suất và dòng khi đảo cực. Đối chiếu với đầu ra cuối Codex-C khi có. [Master prompt §1–3, §10, §15–16](../../docs/design/MASTER_PROMPT_V2.md) · [D-V2-10/12/15](../../decisions/DECISIONS.md)

## Inputs and source revisions

- Netlist main và cartridge, BOM `MAIN_F1`, ngân sách nguồn V2. Main xác nhận F1 ở phía drain Q2, source là TP9/J_CART.8. Cartridge xác nhận C4/C5/C9/C10 mắc trực tiếp song song 5V_ANA–GND. [Mạch và đầu vào](../../docs/design/xcheck/5v_ana.md#đầu-vào-và-vị-trí-đo)
- AOS AO3401A Rev. 3.1, TI PCM1808 SLES177B và Microchip MCP6022 DS20001685F từ kho datasheet ở repo chính. Script kiểm chữ ký `%PDF` và SHA256 trong mỗi lượt, ghi đường dẫn, URL, trang và ngày kiểm bản lưu vào manifest. [Manifest A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/manifest.json>)
- Quy tắc người dùng, meta ở repo chính, D15–D36, quy cách đầu ra và bàn giao V1. [Output contract](../../docs/02_output_contract.md) · [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)

## Commands executed / tool versions

Chạy tại gốc worktree với Python 3.10.11 và Matplotlib 3.10.8. Dùng `pdftoppm` (Poppler 24.04.0) để render từng PDF và `Compare-Object` / `Get-FileHash` để kiểm tái lập.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
python simulation/python/xcheck_5v/run.py --case a
python simulation/python/xcheck_5v/run.py --case b
pdftoppm -r 115 -singlefile -png "$run/xcheck_5v.pdf" "$run/pdf_render"
```

`$run` lần lượt trỏ vào run A và run B. Lượt phát triển đầu tiên dừng ở cột CSV `refdes`. Đã sửa selector theo cột `id` của BOM và giữ nguyên log lượt cũ. [Entry point](../../simulation/python/xcheck_5v/run.py) · [Log lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190156Z_V2_W2_XCHECK_5V_a/run.log>)

## Artifacts and evidence paths

| Mục | Nguồn |
|---|---|
| Báo cáo và bảng đối chiếu | [5v_ana.md](../../docs/design/xcheck/5v_ana.md) |
| Run A | [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/manifest.json>) · [PDF](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/xcheck_5v.pdf>) · [Các phép tự kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190838Z_V2_W2_XCHECK_5V_a/checks.json>) |
| Run B | [Manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190848Z_V2_W2_XCHECK_5V_b/manifest.json>) · [PNG](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190848Z_V2_W2_XCHECK_5V_b/xcheck_5v.png>) |
| Trace tính toán | `metrics.csv`, `dc.csv`, `pulse.csv`, `inrush.csv`, `reverse.csv`, `netlist_inputs.json` có SHA256 ở mỗi manifest. |

## Results

| Mục | Trạng thái | Kết quả |
|---|---|---|
| Chạy lại | PASS · MODEL_SIM | Hai lượt exit 0. Mỗi lượt 324 ca DC, 648 ca xung, 972 ca inrush, 9 ca đảo cực, 5/5 tự kiểm. Mười đầu ra của entry point trùng SHA256. |
| Điện áp | CONDITIONAL · MODEL_SIM | VIN 4,75 V, F1 5 Ω và dây 0,5 Ω cho 4,67216 V DC và 4,63880 V ở tải 20 mA xác lập tại IC. Với dây 1 Ω, F1 15 Ω đã FAIL ngưỡng PCM1808 ở xung 100 µs. Góc F1 20 Ω cũng FAIL tại 14 mA. |
| Inrush | CONDITIONAL · MODEL_SIM | 11,2 µF trực tiếp. Ở 5 V, F1 5 Ω/dây 0,5 Ω, kênh dẫn ngay cho 0,899 A, Q2 48,5 mW/F1 4,04 W. CC lý tưởng 100 mA cho 0,100 A, Q2 0,60 mW/F1 50 mW và 5,29×10⁻⁶ A²·s. |
| Đảo cực | CONDITIONAL · MODEL_SIM | Ở −5 V với tụ đã xả, VGS xấp xỉ 0 V, diode phân cực ngược. Rò 1/5 µA là proxy từ điểm IDSS AOS ở −30 V và 25/55 °C. Nếu rail còn +5 V thì VGS ban đầu ≈−5 V và kênh có thể dẫn ngược. |
| Đối chiếu Codex-C | BLOCKED | Chờ kết quả cuối có điều kiện đối chiếu được. |

## Scope of evidence

`MODEL_SIM` cho đường nguồn, tải bước, RC nạp tụ, trạng thái diode và proxy đảo cực. Điện trở F1/dây, ca nhạy nhiệt và điều kiện xung/CC là `DESIGN_ASSUMPTION`. F1 `PENDING_PROCUREMENT`. Inrush, dòng đảo, ripple, trình tự nguồn và điện áp tại ADC đều `PENDING_HARDWARE`.

## Limitations / assumptions

MPN F1, R lớn nhất theo nhiệt, đường cong thời gian–dòng, I²t và độ bền xung lặp còn thiếu. Phân bố điện trở dây trước J6 và sau TP9 theo tỷ lệ 50/50. Nạp tụ mô hình với tải IC ngắt, bước áp lý tưởng, diode Vf cố định hoặc kênh dẫn tức thời. Cần dạng xung thực để kiểm SOA Q2, biến thiên C/ESR/ESL, đóng cắt đầu nối, điện cảm dây và động học CC. Rò của cartridge khi 3V3/I²S đang có điện cần kiểm riêng.

## Impact on V1 and shared interface

Đối chứng áp dụng đường J6 và chân 8 dành cho cartridge analog. V1 tra D31/D32/D35/D36 với dừng digital dưới 4,0 V, chia VBAT 160 kΩ/51 kΩ, chờ 30 ms, EN RC 10 kΩ/1 µF và brownout 2,98 V. Supervisor rời thuộc lịch sử. Interface bench theo D-V2-15, J_CART ↔ J1 nối 1:1 và tháo/lắp cartridge khi tắt nguồn.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp số.** Giữ D-V2-12 `CONDITIONAL`. Dùng ngân sách F1 ≤11,44 Ω tại tải 20 mA xác lập, nguồn lab 4,75 V trước dây 1 Ω và dự trù Q2 60 mΩ làm mốc sàng lọc biên 0 mV. Chốt MPN theo R lớn nhất với dự trữ điện áp, I²t, derating và xung lặp. Sau đó đo đồng thời điện áp J6/TP9/VCC PCM1808, dòng J6 và VGS khi khởi động/tải bước, kiểm đảo cực nguội trên fixture giới hạn dòng. Đóng hàng đối chiếu khi có bản cuối Codex-C. [Phân tích và bảng so](../../docs/design/xcheck/5v_ana.md#đối-chiếu-với-codex-c)

## Tự kiểm

| Đối chiếu spec và datasheet | Kết quả |
|---|---|
| §1–3, §10 và D-V2-12/15 | Netlist và BOM xác nhận đúng nút J6, F1, Q2 và J_CART.8/J1.8. Giữ thiết kế dual-path INMP441 và ICS-40730. |
| Brief mục 1, AOS tr. 2–3 | Kiểm RDS(on) theo biên VGS ở **source TP9**. Tính tay ca 5 Ω/0,5 Ω cho ΔVF1 70 mV, ΔVQ2 0,84 mV ở 14 mA. |
| Brief mục 1, TI tr. 4 §6.3 và Microchip tr. 3 §1 | Kiểm 4,50–5,50 V và 2,50–5,50 V tại chân IC. Kiểm dòng 14,2 mA như điểm nhạy và giữ các ca FAIL khi xuống dưới dải. |
| Brief mục 2, AOS tr. 1–4 | Kiểm cực D/S, ứng suất G/S/D, IDSS tại điều kiện hãng, công suất và I²t. Các đường SOA hãng cần dạng xung và điều kiện tản nhiệt tương ứng. |
| Brief mục 3 và §15–16 | Bảng Python/C/sai lệch/kết luận. Hai lượt mới trùng 10/10 hash đầu ra. Đã xem trang PDF render duy nhất và đồ thị PNG, kiểm nhãn trục, legend, mốc 4,50 V và khung. Hai PDF, hai PNG và hai ảnh render tương ứng trùng SHA256. |

| Kết quả có thể sai nếu | Đã kiểm |
|---|---|
| Cộng VMID hoặc VREF vào tụ nạp tức thời | Đối chiếu từng đầu tụ với net thật. C4/C5/C9/C10 cộng đúng 11,2 µF. R4 cách ly C3 và C14 nằm trên ADC_VREF. |
| Cộng 20 mA lên trên dòng DC hoặc dùng TP9 thay chân IC | Kiểm giới hạn 14→20 mA ở hai đầu thời gian. Ca 15 Ω/1 Ω đổi PASS DC sang FAIL xung và báo riêng TP9/VCC. |
| Dùng định mức F1 làm đỉnh nạp | So RC nguồn áp với CC lý tưởng. Kiểm bảo toàn năng lượng ½CV² trên ca nạp không tải và I²t. |
| Đảo anode/cathode hoặc giữ VGS = 0 V khi tụ đang tích điện | Kiểm dấu VDS luôn âm ở mốc hở đảo cực và dấu VGS đổi giữa ca đã xả và giữ +5 V. |
