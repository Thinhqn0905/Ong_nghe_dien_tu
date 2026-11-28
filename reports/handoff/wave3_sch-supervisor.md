# Bàn giao Wave 3 · sch-supervisor

Sheet `02_Reset_Supervisor` đã thay U3 TBD bằng TL431ACDR + LM393DR theo D30. Sheet `06_Battery_Monitor` ghi ba vùng D31 tại VBAT sau SW1. Trang PDF 8 giữ TP1–TP7 và chỉ vị trí TP8–TP12 trên sheet reset. Bản schematic dùng cho review và dựng mẫu, với giá trị reset **PROVISIONAL**. [Project KiCad](../../hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_pro) · [PDF 8 trang A3](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf)

## Kết quả và tái lập

| ID | Giá trị | Đơn vị | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| HW-SCH-ERC | 0 lỗi, 0 cảnh báo | vi phạm | TOOL_CHECK, `erc.rpt` ở hai run sạch | PASS |
| HW-SCH-NET | 31 net, 155 đầu chân, 33 NC, 31 giá trị, 3 footprint, 2 DNP | net / chân / mục | TOOL_CHECK, `stethoscope_v1.net`, `netlist-check.log` | PASS |
| HW-SCH-VIS | 8 trang A3, 150 dpi, 2481 × 1754 | trang / dpi / pixel | TOOL_CHECK, `page-1.png` đến `page-8.png`, đọc từng trang | PASS |
| HW-SCH-REPLAY | 8/8 SHA-256 PNG trùng, source và netlist tương đương | trang | TOOL_CHECK, `metrics.csv`, `manifest.json` | PASS |
| HW-SCH-D31 | < 4,0 dừng thu, 4,0–4,1 cảnh báo, > 4,1 bình thường | V | TOOL_CHECK, quyết định D31 và PDF tr.7 | PASS ghi chú |
| HW-SCH-TRIM | Vfall mục tiêu 3,045 tại 25 °C | V | DERIVED, `reset_alt_model_params.md`, PDF tr.3 | PROVISIONAL |
| HW-SCH-REV-D | Kết quả SIM02 Rev.D chưa có tại đường dẫn bàn giao của Codex-C khi chốt gói | — | BLOCKED, thiếu `C02_discrete_supervisor.md` | Giá trị reset PROVISIONAL |
| HW-SCH-T01 | Chờ mẫu phần cứng để đo EN và rail | — | NOT_RUN | PENDING_HARDWARE |

Run dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

- Đã kiểm tra sạch lần 1 và đọc cả tám PNG trong `20261128T141754Z_HW_SCH_supervisor`.
- Đã kiểm tra sạch lần 2 và lấy nguồn xuất bản từ `20261128T141823Z_HW_SCH_supervisor`. PDF đã giao có SHA-256 `4552b2750613292332b65fbc3b65fa84cf4f2865ee50bdc16f2f7434cb48a894`.
- Run chẩn đoán `20261128T141504Z_HW_SCH_supervisor` ghi ba cảnh báo đầu dây tại nhánh Rh và hai ngõ ra U4. Đã dời nhãn tới đầu dây, rồi chạy lại trong hai thư mục mới. Báo cáo FAIL ban đầu được giữ.

```powershell
$verify = 'hardware/schematic/stethoscope_v1/verify.py'
$first = python $verify
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra schematic thất bại' }
python $verify --repeat-of $first
```

Chạy từ gốc worktree với Python 3.10.11, KiCad CLI 10.0.8 và MiKTeX `pdftoppm` 24.04.0. Truy vết tool, đầu vào, mã nguồn sinh, lệnh, ngưỡng kiểm và SHA-256 qua `manifest.json`. Khi cần đổi vị trí cài đặt, dùng `--kicad` và `--main-repo`.

## Tự kiểm

Bảng net đầy đủ tại [check_netlist.py dòng 11](../../hardware/schematic/stethoscope_v1/check_netlist.py#L11) được lập trước khi chỉnh generator. Mỗi hàng yêu cầu đúng tập đầu chân, gồm cả nhánh EN đi qua sheet hệ thống tới U1.3 và TP3.

| Yêu cầu | Kết quả và vị trí kiểm |
|---|---|
| U3 TL431ACDR SOIC-8 | PASS CAD. TI TL431 tr.4 package D, K nối 1/8, GND nối 2/3/6/7, cờ NC 4/5. PNG tr.3, netlist K/GND/NC. |
| U4 LM393DR SOIC-8 và C5 bypass | PASS CAD. TI LM393 tr.3, A pin 3/2/1 = S/VREF/GOOD, B pin 5/6/7 = TD/VREF/EN, pin 8/4 = 3V3_SYS/GND. C5 100 nF nối chung hai net này, ghi yêu cầu bố trí sát chân 8/4 của U4 ở PDF tr.3. Vị trí PCB chờ layout. |
| Chuẩn áp và cầu chia | PASS CAD. R15 220 Ω cấp K. R16 và R17 1 kΩ nối tiếp làm RA 2 kΩ, R18 1 kΩ làm RB. Netlist K/RA_MID/VREF, PDF tr.3, bảng tay `reset_alt_model_params.md` mục Đấu nối mẫu thử. |
| Ngưỡng và hysteresis | PASS CAD. R19 7,5 kΩ nối RV1 5 kΩ, wiper 2 nối đầu 3 tại S. R20 3,30 kΩ kéo S xuống GND, R21 4,70 kΩ kéo GOOD lên 3V3_SYS, R22 1,00 MΩ nối GOOD về S. PDF tr.3, netlist RT_TRIM/S/GOOD. |
| Timer và hướng xả | PASS CAD. R23 47 kΩ nối GOOD–TD, C12 1 µF nối TD–GND. Đường xả TD → R24 1,2 kΩ → D1.1 anode → D1.3 cathode tại GOOD. D1.2 hở có cờ NC. PDF tr.3, Diodes tr.1–2, netlist TD/TD_DISCH/GOOD. |
| Kéo EN, nút RESET, DNP | PASS CAD. R14 10 kΩ ±1% lên 3V3_SYS. U4.7 open collector và SW2 cùng kéo EN xuống. R13 100 kΩ và C6 1 nF (`C_EN`) nối EN–GND và có cờ DNP trong netlist. Dùng nối trực tiếp U4.7–EN theo nhánh chính của handoff. |
| Hiệu chỉnh và trạng thái mô hình | PASS ghi chú. PDF tr.3 và [generate.py dòng 507](../../hardware/schematic/stethoscope_v1/generate.py#L507) ghi 25 °C, hướng chỉnh RV1, cạnh rơi 3,045 V và phép đo lại. Mạch và giá trị tiếp tục PROVISIONAL. |
| D31 | PASS ghi chú. PDF tr.7 và [generate.py dòng 673](../../hardware/schematic/stethoscope_v1/generate.py#L673) ghi đúng phân vùng, gồm cảnh báo ở cả biên 4,0 và 4,1 V. Netlist đối chiếu 120 kΩ/47 kΩ, 100 nF, GPIO1 và VIN sau SW1. |
| Test point | PASS CAD. PNG tr.8 và netlist đối chiếu TP1–TP7. Chú thích tr.8 dẫn TP8 K, TP9 VREF, TP10 S, TP11 GOOD, TP12 TD về sheet reset. Đọc rõ từng TP trên PNG tr.3. Các node nội bộ nằm trên cùng sheet với mạch. |

### Đọc từng PNG ở 150 dpi

| Trang | Nội dung đã kiểm |
|---|---|
| 1 · Hệ thống | Đọc bảy sheet, đường EN tới MCU và test point, các giao điểm 3V3_SYS/GND/VBAT và chỉ dẫn TP8–TP12. |
| 2 · Nguồn | Đọc chân AP2112, SW1 chọn AA/USB, C1–C4, cờ U2.4 và vị trí VBAT sau SW1. |
| 3 · Reset | Đọc chân U3/U4, rail, mass, TP8–TP12, các nhãn GOOD/TD/EN, dấu NC, hướng BAT54S, C5, hai ký hiệu DNP và toàn bộ hướng dẫn chỉnh. |
| 4 · ESP32-S3 | Đọc EN, BOOT, tụ nguồn, GPIO và chân UART/USB/I²S. Các cờ NC tách khỏi nhãn net. |
| 5 · INMP441 | Đọc header J2, nối GND và L/R, hai tụ C9/C11, đường SD và điện trở R4. |
| 6 · USB | Đọc A/B và cực D+/D−, hai điện trở CC, cờ NC trên SHIELD và SBU. |
| 7 · VBAT | Đọc 120 kΩ, 47 kΩ, 100 nF, chú thích D31 và điều kiện đo VIN có tải. |
| 8 · Test points | Đọc bảy đầu đo hệ thống và chỉ dẫn năm đầu đo reset. |

### Các cách kết quả có thể sai

1. **Nhầm package hoặc đảo hai đầu vào comparator.** So hình top view TI tr.4/tr.3 và dấu IN+/IN− trên PNG với netlist đầy đủ. Hai kênh dùng chung một U4, đủ tám pad, cả hai ngõ ra khai báo open collector.
2. **BAT54S mắc ngược làm tụ nạp nhanh và xả chậm.** So hình diode nối tiếp Diodes tr.1 với symbol quay 180° và so từng đầu chân. Đường 47 kΩ nạp từ GOOD, nhánh 1,2 kΩ đặt anode tại phía TD để xả về GOOD. Pin 2 khai báo NC.
3. **ERC sạch nhưng quên cầu kéo, bỏ tụ hoặc DNP chỉ xuất hiện trong tên.** Đối chiếu cả tập đầu chân và giá trị của R14/R21, C5/C12, đồng thời kiểm cờ `dnp` cho đúng R13/C6 trong netlist. Mỗi điểm đo mới có một pad nối đúng net.
4. **Sai hướng chỉnh hoặc ngưỡng chỉnh không lặp lại.** Với cùng rail, tăng điện trở nhánh trên làm giảm S, do đó rail phải cao hơn để S đạt VREF. Đường wiper–đầu 3 được kiểm trên sơ đồ và netlist. Giá trị đặt và độ lặp phải đo trên mẫu vì VOS, dòng bias và điều kiện VCC thấp thay đổi theo mẫu và nhiệt độ.

### Nguồn

Tái sử dụng generator, cấu trúc thư viện và quy trình kiểm KiCad của dự án tại `28bf8c527f4b705745f342be299e4483c8273882:hardware/schematic/stethoscope_v1/`, trên baseline `05a7fed83a8bce4ed68203ace97a81339b44e4fa`. Symbol BAT54S và trimmer lấy từ `Diode.kicad_sym` và `Device.kicad_sym` của KiCad 10.0.8, theo [giấy phép thư viện KiCad](https://www.kicad.org/libraries/license/). Hai symbol IC mới vẽ theo pinout hãng. Tái sử dụng tham số mạch từ [handoff reset-alt](../../hardware/handoff/reset_alt_model_params.md) ở commit `3a5e136`.

Ba datasheet đã có sẵn trong `references/datasheets/` của repo chính.

| Tệp | Trang dùng | SHA-256 và nguồn |
|---|---|---|
| `TL431_TI.pdf`, SLVS543S | 4, 9 | `ed2e90697de4e2c553195514adf1ee59cda42863716b6ef702b8304a5b921d22` · [TI TL431](https://www.ti.com/lit/ds/symlink/tl431.pdf) |
| `LM393_TI.pdf`, SLCS005AH | 3, 8, 10 | `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` · [TI LM393](https://www.ti.com/lit/ds/symlink/lm393.pdf) |
| `BAT54S_Diodes.pdf`, DS11005 Rev.35-2 | 1–2 | `60fc13d1c6e1086759bfbb91871c1a4648db7464461d3904a539d5c52a668bfa` · [Diodes BAT54S](https://www.diodes.com/datasheet/download/BAT54S.pdf) |

## Điểm mở và bước tiếp theo

- SIM02 Rev.D chờ handoff Codex-C. Sau khi có kết quả, đối chiếu ramp chậm, vùng nguồn thấp, sụt ngắn, timing và corner nhiệt với linh kiện trong schematic. Nhánh xả qua BAT54S vẫn phụ thuộc VOL, Vf và thời gian TD đi qua VREF. Các giới hạn common-mode và hành vi OUT ở VCC thấp của LM393 vẫn cần đối chiếu mô phỏng và bench.
- T01 dùng fixture có rail chỉnh được tại WROOM và cô lập đầu ra LDO trước khi cấp rail từ nguồn bench. Khởi tạo ở 3,3 V, đặt RV1 xấp xỉ 1,37 kΩ nếu đo được khi mất nguồn, rồi chỉnh lặp cạnh rơi GOOD về 3,045 V tại 25 °C. Dùng probe trở kháng cao. Ghi thêm cạnh tăng, hysteresis, độ trễ nhả/kéo EN, mức EN thấp và kiểm nút tay. Chốt footprint trimmer, điểm đo và vị trí C5 ở bước review layout.
- Đề xuất STATUS và SESSION_STATE ghi tích hợp sơ đồ D30/D31 với hai run TOOL_CHECK PASS, SIM02 Rev.D và T01 còn mở. Đề xuất DECISIONS ghi rõ giá trị nhánh rời PROVISIONAL và cần đo hiệu chỉnh từng mẫu trước khi chốt BOM.
