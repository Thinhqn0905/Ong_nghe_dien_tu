# Bàn giao Wave 3 · sch-divider

Sheet `06_Battery_Monitor` dùng R11 160 kΩ ±1%, R12 51 kΩ ±1% và C10 100 nF theo D32. Ghi chú trên trang 7 nêu hệ số `51/211`, cửa sổ startup của Espressif và ngưỡng D31. Gói bàn giao phần cứng áp dụng D30 (TL431ACDR + LM393DR) và giữ hồ sơ MAX809T để đối chứng. [PDF A3, 8 trang](../../hardware/schematic/stethoscope_v1/stethoscope_v1.pdf) · [Yêu cầu điện](../../hardware/handoff/requirements.md) · [BOM](../../hardware/handoff/bom_candidates.csv)

## Run và lệnh tái lập

Gốc run là `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Run đầu `20261128T142431Z_HW_SCH_divider`. Run lặp sạch và nguồn PDF bàn giao là `20261128T142627Z_HW_SCH_divider`. Dùng Python 3.10.11, KiCad CLI 10.0.8 và MiKTeX `pdftoppm` 24.04.0. Chạy từ gốc worktree.

```powershell
$verify = 'hardware/schematic/stethoscope_v1/verify.py'
$first = (py -3.10 $verify --case divider | Select-Object -First 1)
if ($LASTEXITCODE -ne 0) { throw 'Run đầu lỗi' }
py -3.10 $verify --case divider --repeat-of $first
```

Mỗi run có `manifest.json` với baseline `82bd3374a1897e0b69b388db77636bd60b87702e`, SHA-256 đầu vào/đầu ra, bản sao script, source sinh sạch và lệnh thực thi. Bằng chứng thô gồm `erc.rpt`, `stethoscope_v1.net`, `netlist-check.log`, `metrics.csv`, PDF và PNG 150 dpi. SHA-256 PDF bàn giao là `81db010ea259a4bbd9302fa3a3625e6b0d9815839ecaa4ed7f23e987ecc2df5e`. SHA-256 netlist run lặp là `1353f4ee7d5b335c3a10e95d118a5ffa2231d59eaa56851c029a3105e17346b9`.

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái và điều kiện |
|---|---|---|---|---|
| HW-SCH-D32 | R11/R12 = 160/51, mỗi R ±1%, C10 = 100 | kΩ, %, nF | TOOL_CHECK | PASS theo D32, cả hai run |
| HW-SCH-ERC | 0 lỗi, 0 cảnh báo | mục | TOOL_CHECK | PASS, `erc.rpt` cả hai run |
| HW-SCH-NET | 31 net, 155 đầu chân, 33 NC, 31 giá trị, 3 footprint, 2 DNP | mục | TOOL_CHECK | PASS, đủ danh sách kỳ vọng trong `check_netlist.py` |
| HW-SCH-PDF | 8/8 trang có PNG trùng SHA-256 giữa hai run | trang | TOOL_CHECK | PASS, source và danh sách net/linh kiện cũng trùng |
| ADC-01 · hãng | ≤1,4 trong 5 ms sau CHIP_PU lên 0,75×VDD, mỗi lần khởi động | V, ms | SOURCE_REPORTED | Tiêu chí nhánh áp thấp D32 |
| ADC-01 · biên R | 1,34965 tại VIN 5,5, thấp hơn giới hạn khoảng 50,35 | V, mV | DERIVED | PASS phép tính DC với dung sai điện trở, tải và rò ADC giả định bằng 0 |
| ADC-02 · D31 | VIN 4,0/4,1 tương ứng VADC danh định 0,96682/0,99100 | V | DERIVED | PROVISIONAL hiệu chuẩn và áp dụng trên firmware/mẫu |
| ADC-02 · RC | Rth 38,67, τ 3,87, sai số bước 5,5 V sau 20 ms khoảng 31 quy về VIN | kΩ, ms, mV | DERIVED | PROVISIONAL ở R/C danh định với C10 ban đầu 0 V |
| C07/T01 | Chưa có trace ADC/EN/VIN hoặc mẫu để đo sai số động, dòng chích và ngưỡng | — | NOT_RUN | PENDING_HARDWARE. Ngân sách C07 theo tỉ số mới còn mở |

Phép tính biên dùng `VADC = VIN × R12/(R11+R12)`. Quét bốn tổ hợp đầu mút ±1% độc lập cho cực đại ở R11 = 158,4 kΩ và R12 = 51,51 kΩ. Thế vào `5,5 × 51,51/(158,4+51,51)` cho 1,34965 V. Với cùng giả định, trần 1,4 V tương ứng VIN khoảng 5,705 V. Kiểm giới hạn VIN và overshoot trong cửa sổ EN trên mẫu. Nhánh RC danh định dùng `τ = (R11∥R12) × C10`, sai số dưới mức cuối quy về VIN là `5,5 × exp(−20 ms/τ)`. [Espressif, mục ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc)

## Tự kiểm

| Mục brief / datasheet | Đối chiếu | Kết quả |
|---|---|---|
| R11 trên, R12 dưới, giữ C10 | `generate.py:674`, `check_netlist.py:58`, netlist và PNG trang 7 | PASS |
| VBAT sau SW1 và đầu vào ADC đúng pad | Net `VBAT` chứa SW1.2, U2.1, U2.3, R11.1 và TP1.1. Net `VBAT_ADC` chứa R11.2, R12.1, C10.1, U1.39. `GND` chứa R12.2/C10.2. AP2112 tr.2 xác nhận U2.1 VIN, U2.3 EN. WROOM v1.8 tr.12 xác nhận pad 39 = GPIO1/ADC1_CH0. | PASS CAD |
| Espressif ADC 0,1 µF và cửa sổ startup | Mục ADC xác nhận GPIO1/ADC1_CH0, tụ 0,1 µF và tiêu chí ≤1,4 V hoặc >2,0 V trong cửa sổ quy định. D32 dùng nhánh ≤1,4 V. `generate.py:691`, PNG trang 7 và ADC-01. | PASS tài liệu và phép tính biên. Trace T01 NOT_RUN |
| Ngưỡng D31 và chính sách D26 | PDF trang 7 và `requirements.md:23` dùng dừng <4,0 V, cảnh báo từ 4,0 đến 4,1 V gồm hai đầu, bình thường >4,1 V và giữ dừng qua hồi áp. | PASS tài liệu. Kiểm firmware/mẫu còn mở |
| Đồng bộ handoff ADC và supervisor | `requirements.md:13` và `:22`, `reference_circuits.md:25` và `:58`, `bom_candidates.csv:5`, `open_questions.md:9`, pinmap, sourcing và bring-up. So pin U3/U4 với TI TL431 tr.4 và LM393 tr.3. BOM CSV phân tích được, lần lượt 17 dòng/10 cột và 96 dòng/15 cột dữ liệu. | PASS tài liệu. Giá trị reset vẫn PROVISIONAL |
| Rà giá trị cũ | `rg -n -i '120k\|120 kΩ\|47 kΩ\|36 kΩ' hardware` và rà thêm `47k\|36k\|MAX809`. Các giá trị ADC cũ nằm trong snapshot `reset_power_notes/` ngoài phạm vi ghi và bốn dòng tra nguồn 36/10 kΩ được ghi là lịch sử. Các tham chiếu 47 kΩ đang áp dụng thuộc R23/nhánh TD D30. MAX809T được ghi là lịch sử hoặc đối chứng. | PASS, tài liệu và schematic hiện hành đều theo D32 |
| ERC, netlist, PDF, chạy sạch | Hai run trên. Checker từ chối netlist đối chứng supervisor do đúng hai sai khác R11/R12. So PNG với `20261128T141823Z_HW_SCH_supervisor` cho 7/8 trang trùng SHA-256, sai khác duy nhất ở trang 7. | PASS |

Đã mở và đọc cả tám ảnh PNG của run lặp. Hai lần sinh đều render tám trang. Kết quả đọc ảnh như sau.

| Trang | Nội dung đã đọc trên ảnh |
|---|---|
| 1 | Bảy sheet và các đường VBAT, VBAT_ADC, EN, GND, 3V3_SYS |
| 2 | J1, SW1, U2, C1–C4, điểm VBAT sau SW1 và cờ NC ở U2.4 |
| 3 | TL431ACDR/LM393DR, C5, R14, R23, TD, BAT54S, RESET và dấu DNP của R13/C6 |
| 4 | U1 pad 39 nhận VBAT_ADC, pad 3 nhận EN, đường BOOT, I²S và cổng UART |
| 5 | L/R của J2 về GND, tụ C9/C11, R4 và nhãn ba tín hiệu I²S |
| 6 | J3, ghép D±, R6/R7 ở CC1/CC2 và ghi chú review ESD |
| 7 | Hai điện trở đúng vị trí, C10 song song R12, các nút nối và toàn bộ chú thích D31/D32 nằm gọn trong khung |
| 8 | TP1–TP7 và ghi chú năm điểm đo supervisor TP8–TP12 |

### Phản biện kết quả

1. **Đảo R trên/dưới hoặc nhầm cực trị.** Kiểm bốn tổ hợp ±1% và tính lại từ vị trí linh kiện trong netlist. Biên tăng khi R11 giảm và R12 tăng. Giá trị danh định ở 5,5 V là 1,32938 V, thấp hơn biên 1,34965 V.
2. **ERC sạch dù hở ADC hoặc mất tụ.** Đối chiếu đầy đủ đầu chân của ba net VBAT/VBAT_ADC/GND và đọc nút nối trên ảnh. Checker cũng kiểm giá trị C10 và danh sách DNP, bắt được hai điện trở cũ khi chạy với netlist đối chứng.
3. **Nhầm mốc 5 ms với thời gian chờ đọc ADC.** Đối chiếu mục ADC của hãng và trang 7. Cửa sổ 5 ms bắt đầu sau EN lên 0,75×VDD. Mốc chờ đọc ≥20 ms là tạm và chịu dung sai C, nguồn biến động, tải ADC và điều kiện lúc reset.
4. **Đọc sai áp/ngưỡng vì firmware dùng cấu hình khác phần cứng.** Kconfig của baseline tại các dòng 28–36, 58–66 vẫn mặc định 120/47 kΩ và 3900/4000 mV. `battery_adc.c:77` dùng tỉ số từ Kconfig. Nếu dùng mặc định cũ với mạch D32, phép quy đổi danh định báo thấp khoảng 14,1%. Cấu hình hiệu lực và hành vi thực cần kiểm từ bản build được dùng trên mẫu.

### Tài liệu hãng

Các PDF dưới đây đã có trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Manifest lưu thêm hash thư viện KiCad, datasheet BAT54S và những đầu vào khác.

| PDF | Trang dùng | SHA-256 và nguồn |
|---|---|---|
| `ESP32-S3-WROOM-1.pdf`, v1.8 | 12 | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` · [Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| `AP2112.pdf`, DS39724 Rev.2-2 | 2 | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` · [Diodes](https://www.diodes.com/datasheet/download/AP2112.pdf) |
| `TL431_TI.pdf`, SLVS543S | 4 | `ed2e90697de4e2c553195514adf1ee59cda42863716b6ef702b8304a5b921d22` · [TI](https://www.ti.com/lit/ds/symlink/tl431.pdf) |
| `LM393_TI.pdf`, SLCS005AH | 3 | `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` · [TI](https://www.ti.com/lit/ds/symlink/lm393.pdf) |

## Điểm mở và đề xuất điều phối

- Firmware cần đồng bộ cấu hình 160/51 kΩ và 4000/4100 mV. Kiểm bản build dùng trên board, nhận biết chế độ AA, debounce, flush, giữ dừng và hành vi khi reboot.
- C07 cần ngân sách theo D32. T01 đo VIN/ADC/EN trong khởi động và power-cycle, settling, sai số quanh hai ngưỡng, dòng chích lúc mất 3V3 và đáp ứng với sụt áp ngắn. Xác nhận MPN/footprint và nguồn mua R11/R12/C10 cùng review PCB.
- Đề xuất STATUS ghi `HW_SCH_divider TOOL_CHECK PASS` và phép tính ADC-01 `DERIVED`, giữ C07/T01 `PENDING_HARDWARE`. Đề xuất DECISIONS đánh dấu D32 đã có schematic và ghi chú VBAT là VIN sau SW1, gồm chế độ USB. Giữ biên D31, đầu việc ngân sách ADC và xác minh supervisor D30.
