# Bàn giao Wave 3 — power-budget, codex-C

Ngày 2026-11-28; worktree `E:/PROJECTS/ong_nghe_wt/power-budget`, branch `wave3/power-budget`; parent `2565143dba42a63f3575debdb782ee5c0bab4dd5`. Đã đọc AGENTS, STATUS, SESSION_STATE, checklist phiên, Evidence_Integrity, output contract, phase1, đề bài §1.2/6.4, brief Wave3 §0/2/7/8, task power-budget, D23–D26/D28, handoff Rev.B và review Wave1 B. Dùng ponytail full, chỉ thêm công cụ tính/tái xử lý cần thiết.

**Kết luận:** không thể xác nhận budget ADC ≤0.1 V. Bound bảo thủ các phần đã định lượng ở20ms là127.33/129.53mV tại3.9/4.0V, chưa gồm các phần unknown. Overread tĩnh đã97.89/99.33mV; case180 cho overread RC234.660mV do tải xung dù VIN thuộc envelope. AP2112K vẫn CONDITIONAL; ởVIN4.95V/TA45°C, đề xuất191mA liên tục với θ184/VOUT3.135V/dự phòng20% công suất. Bảy FAIL nhiệt Rev.B giữ nguyên; hai case vượt150°C. Không HW_PASS, không BENCH_MEASURED.

## Đã làm và phạm vi

| Tệp | Nội dung |
|---|---|
| [C07_adc_error_budget.md](../../hardware/schematic/reset_power_notes/C07_adc_error_budget.md) | RC20ms, SAR/charge sharing có tham số unknown, R worst-case/RSS, ADC calibration, rò/nhiệt/đường/sag, D24 và đề xuất calibration/biên |
| [C06_ap2112_thermal_limits.md](../../hardware/schematic/reset_power_notes/C06_ap2112_thermal_limits.md) | 36 điểm VIN×TA, target125/absolute150/biên20%, tái kiểm7FAIL, dòng SoC I²S/UART/BLE và phép đo bàn giao |
| [C07_battery_reference.md](../../hardware/schematic/reset_power_notes/C07_battery_reference.md) | Chỉ thêm banner phân biệt contract Rev.B lịch sử với D23/D24/D28 hiện hành; không sửa/xóa kết quả cũ |
| [power_budget.py](../../simulation/ltspice/tools/power_budget.py) | Entry point tự kiểm, tính CSV, đọc lại raw/log/cir, giữ source snapshot/hash, hai PNG300dpi/PDF vector, render từng trang PDF ra PNG150dpi, manifest |
| [wave3_power-budget_verification.json](wave3_power-budget_verification.json) | Bằng chứng TOOL_CHECK: hash, tái lập và đối chứng số học độc lập |

Không thay supervisor, MCU/cảm biến/topology/BOM, firmware, ngưỡng đã chốt hoặc config chung. Không sửa STATUS/SESSION_STATE/DECISIONS/Instruction/docs01–02; cập nhật checklist phiên và đề xuất trạng thái nằm trong handoff này cho coordinator. Không đổi branch/push hoặc ghi vào worktree khác; references chỉ thêm TRM chính hãng theo quyền task, runs chỉ tạo thư mục mới.

Tái sử dụng **code nội bộ**, không sao chép upstream/vendor model:

- `simulation/ltspice/tools/run.py` commit `f3a23a9937d6a3c489d5b67a036f11f55ca49272`: `read_raw`:38, `read_measures`:63, `csv_write`:85, `sha`:92. Giữ validation parser; không sửa callers, API hay tests cũ.
- `simulation/ltspice/tools/revb.py` commit `a299ffb5be37ae77f9e097cecc199f61aed45a26`: `power_metrics`:164. Netlist `sim05_sources/revb.cir`, model `models/ap2112_revb.lib` cùng run gốc được giữ nguyên; đọc bản snapshot đã khớp manifest. Model là engineering behavioral nội bộ, không phải model hãng và không có thermal shutdown.
- Điều khoản tái sử dụng: phạm vi code nội bộ repo; không đưa code `references/upstream/` hoặc thư viện/model bên thứ ba vào thay đổi. Datasheet chỉ trích thông số kèm URL/trang/hash, không dùng như giấy phép model vendor.

## Run và tái lập

Gốc run chung **`E:/PROJECTS/ong_nghe_dien_tu/runs/`**. Các run đều giữ nguyên, không có case FAIL bị xóa.

| Nhãn | Thư mục | Vai trò / outcome |
|---|---|---|
| B0 | `20261128T135314Z_SIM05_power_budget` | Lần đầu tính; COMPLETED_WITH_OPEN_ITEMS. Script sau đó chỉ thêm bước render PDF; snapshot ban đầu giữ nguyên |
| B1 | `20261128T135613Z_SIM05_power_budget` | Run bàn giao, source cuối; COMPLETED_WITH_OPEN_ITEMS |
| B2 | `20261128T135821Z_SIM05_power_budget` | Tái lập sạch bằng process Python mới và thư mục mới; COMPLETED_WITH_OPEN_ITEMS |
| V | `20261128T135925Z_TOOL_CHECK_power_budget` | Hậu kiểm độc lập, script `verify.py`, JSON, source online snapshot, render hai PDF B0 và manifest riêng |
| S5B | `20261128T125736Z_SIM05_revb` | Input gốc264case; chỉ đọc7FAIL và case180. Không chạy lại suite hoặc ghi vào run này |

Từ gốc worktree:

```powershell
python simulation/ltspice/tools/power_budget.py --self-check
python -B simulation/ltspice/tools/power_budget.py
```

Lệnh thứ hai tạo run mới, yêu cầu thư mục references/run S5B nêu trên. Python3.10.11, NumPy2.0.2, SciPy1.15.3 (qua công cụ cũ), Matplotlib3.10.8, PyMuPDF1.28.2 đã có trong môi trường. LTspice mới NOT_RUN; dữ liệu điện CIRCUIT_SIM đến từ LTspice24.0.12 của Rev.B, có snapshot `.cir/.raw/.log/.lib` tám case trong mỗi run mới. Công thức/mô hình và nhiệt là DERIVED. Tool version, tham số SI, input/output hash và command nằm trong manifest.

B1 và B2 có **8 CSV +4 PNG giống byte**, gồm PNG300dpi gốc và PNG render PDF150dpi. PDF khác metadata thời gian, hình/nội dung được kiểm qua render. Source chưa commit khi chạy được nhận diện bằng snapshot SHA256; parent không được coi là đã chứa implementation. Hậu kiểm250/250 bản ghi input/output của3run khớp; B0 dùng snapshot script trước khi thêm rendering.

`V/verify.py` là snapshot hậu kiểm chạy ngoài repo, kết quả ở `V/verification.json` và JSON tracked bên trên. Nó dùng thư viện chuẩn/scipy để giải cân bằng nhiệt bằng root solver và RC bằng ODE, không gọi công thức mới của runner. Có guard không ghi đè JSON handoff; khi tái chạy cần chọn tên output mới trong bản copy checker. `V/attempt01.txt` và `verify_attempt01.py` giữ lần checker FAIL vì chỉ đối chiếu source hiện hành, chưa dùng snapshot của B0; checker cuối thêm fallback **chỉ chấp nhận snapshot đúng hash**, không bỏ kiểm hash. Không có kết quả mô phỏng nào bị sửa để chữa lỗi checker.

## Bảng kết quả chính

Mọi giá trị ADC dưới đây quy về VIN. ADC ±10mV và pad leak50nA chỉ có điều kiện25°C của tài liệu; leak là sensitivity digital pad, chưa bảo đảm rò analog ADC. Các số tổng không được gọi là tổng sai số được hãng bảo đảm.

| ID | Giá trị | Đơn vị | Mức | Trạng thái / nguồn B1 |
|---|---:|---|---|---|
| C07-RC τ nominal/max giả định | 3.377246 /4.093222 | ms | DERIVED | R1%, C±20% kế thừa; `settling.csv`, source script:18–23 |
| C07-START20 tại3.9/4.0V | 29.447 /30.202 | mV underread | DERIVED | Corner R+C, không gồm SAR; `adc_budget.csv` |
| C07-R-WC tại3.9/4.0V | +56.294 /+57.737 | mV overread | DERIVED | Tolerance R1%; `adc_budget.csv` |
| C07-R-RSS tại3.9/4.0V | 39.632 /40.648 | mV | DERIVED | RSS tolerance, không phải worst-case/CI; `adc_budget.csv` |
| C07-ADC-CAL | ±35.532 | mV tại VIN | DERIVED từ SOURCE_REPORTED | ±10mV/k, ESP datasheet tr.66; không cộng lại INL/Vref |
| C07-STATIC tại3.9/4.0V | 97.886 /99.329 | mV overread | DERIVED | Chưa nhiệt/đường/sag/ADC loading ngoài characterization |
| C07-ABS20 tại3.9/4.0V | 127.333 /129.532 | mV | DERIVED | Bound bảo thủ phần biết >100mV: FAIL budget phần biết, không phải số đo thực |
| C07-SAR charge sharing | chưa xác định Cs thật | — | DERIVED sensitivity /BLOCKED | `charge_sharing_sensitivity.csv`; TRM không cho Cs/Rswitch/tacq bảo đảm |
| C07-TOTAL toàn điều kiện | chưa có bound | V | BLOCKED | ADC drift/rò analog, R TCR/MPN, layout/tải/latency chưa biết; không ghi0 |
| C07-SAG case180 overread max | 234.660 | mV | CIRCUIT_SIM | VINmin4.224942V; `case180.raw`, cửa sổ20–40ms; no SAR |
| C06-LIMIT tạiVIN4.95/TA45 | 263.265 | mA liên tục | DERIVED | Target125, VOUT3.3, θ184, IQ80µA giả định; `thermal_limits.csv` |
| C06-RECOMMENDED cùng điểm | 191.422 (bàn giao191) | mA liên tục | DERIVED | VOUT3.135, dự phòng20% công suất; CONDITIONAL |
| C06-7FAIL Tj | 126.675–168.081 | °C | DERIVED, P CIRCUIT_SIM | Giữ7/7FAIL; case221/261 vượt150°C; `revb_seven_failures.csv` |
| C06-I²S/UART capture nhẹ | khoảng30–60 phần SoC | mA | DERIVED estimate | 80–160MHz, dựa modem-sleep typ; không phải workload đo, chưa cộng memory/board |
| C06-BLE TX0/9/21dBm | 176 /193 /335 | mA peak | SOURCE_REPORTED | ESP tr.67; không phải dòng trung bình/giới hạn board |
| C06-PCB nhiệt /OCVmax mới | chưa đo/chưa có guaranteed max | — | BLOCKED | 4.95V chỉ bound khảo sát kế thừa, không maximum E91 được bảo đảm |

## Checklist đối chiếu spec từng mục

Đánh dấu **đã phân tích** không có nghĩa đã đóng nghiệm thu phần cứng. `C07`/`C06` bên dưới là hai note mới; line lấy từ bản commit này.

| Yêu cầu task / nguồn | Bằng chứng | Kết quả / phần còn mở |
|---|---|---|
| D23: 120k/47k1%,100nF,GPIO1/ADC1,6dB,curve-fit,≥20ms | C07:7, TRM tr.1468/1469; runner:18–23 | Đã bám cấu hình; không thay firmware |
| Cs/acquisition tra nguồn chính hãng, ghi trang | C07:11–18, TRM§39.3 tr.1465–1473, ESP tr.65/66 | Đã tra; Cs/Rswitch/tacq guarantee **BLOCKED**; 2pF pad không gán thành Cs |
| Rth/C settling20ms | C07:20–31, B1 `settling.csv`, runner:151 | Đã tính nominal/corner, không nhầm RC với SAR |
| Charge sharing | C07:33–47, runner:32/158; self-check truy hồi | Có công thức+sweep Cs giả định, không bịa thông số silicon |
| Budget3.9/4.0V, R worst-case và RSS | C07:49–64, B1 `adc_budget.csv`, runner:40 | Đã tính, RSS không dùng ký bảo vệ |
| ADC sau calibration theo Espressif | C07:13/60, ESP v2.2 tr.66 bảng5-6 | ±10mV ATTEN2 đúng điều kiện; source impedance33.8k chưa được chứng minh |
| Nhiệt độ +rò ADC | C07:61/65–70, ESP tr.65/66, B1 sensitivity CSV | Có sensitivity R/TCR, digital leak25°C; analog/drift toàn nhiệt **BLOCKED** |
| Sụt sense–VIN LDO | C07:72 | Công thức Rpost/ground; layout thật **BLOCKED**, REXT trước sense không đếm hai lần |
| Sag xung /D24≤0.1V | C07:74–95, B1 case180/pulse_sag | Có tính +raw đối chiếu; không thể xác nhận100mV; đề xuất biên/calibration, giữ D24 hiện hành |
| AP2112 θ184/Tjmax +margin | C06:7–24, AP2112 tr.3/8/12, runner:26 | Target125/absolute150 và dự phòng20% rõ ràng |
| VIN3.8–4.8V ×TA25/35/45 và pin mới max | C06:26–64, B1 `thermal_limits.csv`36rows | Đủ grid +4.95V khảo sát; max hãng pin mới vẫn **BLOCKED** |
| Giữ/review7FAIL nhiệt | C06:66–80, B1 raw/log/cir7case; runner:118–145 | Tính lại toàn bộ metric/status khớp; không xóa FAIL |
| I²S/UART Wi-Fi off, BLE phase sau | C06:82–101, ESP tr.67–68 | Nguồn typ/peak và estimate tách riêng; workload/memory thật **PROVISIONAL** |
| Phép đo kỹ sư: peak/avg/nhiệt PCB | C06:103–113, C07:101 | Bảng điều kiện/raw/uncertainty; bench NOT_RUN |
| Run+manifest +đúng2note +handoff | B1/B2, ba tệp trên; manifest SHA256 | Đã tạo; checklist/trạng thái chung chỉ đề xuất, không sửa |
| Tự kiểm thị giác /rerun /≥3 phản biện | Mục dưới, JSON hậu kiểm và V | Hoàn thành kiểm trong phạm vi model; không nâng mức |

## Tự kiểm

1. **Thị giác:** render và mở từng trang của2PDF×3run =6trang; mở2PNG300dpi bản cuối, đối chiếu với render. Không trang trống/chữ mất/cắt nhãn; trục VIN/V/mV/ms/°C/mA đúng; mốc125/150 và case221/261 thấy rõ; trace case180 cho lag đúng dấu. B1/B2 PNG giống byte. Không có schematic/PDF schematic mới cần ERC trong phạm vi này.
2. **Spec và nguồn:** checklist trên phủ từng đầu việc, kể cả phần chưa đạt; xác nhận AP2112 package K/SOT25 và θ tr.3, không dùng θSO8 hay θJC; ESP ±10mV là điều kiệnDC/25°C, không all-temperature; GPIO1=ADC1_CH0/atten2=6dB đúng TRM. PDF mới có header `%PDF` và SHA256.
3. **Tái lập:** entry `--self-check` PASS; B2 chạy `python -B` process mới/thư mục mới. 8CSV+4PNG B1/B2 giống byte. Hash250/250 record khớp; không chạy lại Wave1–2 hoặc264case Rev.B khi raw đã đủ.
4. **Đối chứng độc lập:**36điểm×3cột nhiệt giải bằng root solver sai lệch max1.11e−16A; RC solve_ivp so công thức max8.15e−12V (<1e−8V); lưới20.402điểm dung saiR ở2ngưỡng xác nhận cực trị đúngcorner/dấu. Tự kiểm charge sharing dùng1000bước truy hồi so nghiệm xác lập; guard đầu vào vật lý sai bị từ chối.

Phản biện đã kiểm:

| Có thể sai ở đâu | Cách kiểm / kết quả |
|---|---|
| Nhầm2pF pad là tụ SAR, hoặc lấy25clock làm acquisition | Đọc ESP tr.65 và TRM tr.1467/1469–1471: không có Cs/tacq guarantee; giữ BLOCKED, sweep không gọi là nguồn hãng |
| Quên quy sai số ADC về VIN, đảo dấu startup/sag, cộng sag hai lần | Duyệt Rcorner +lưới độc lập; ±10mV/k=35.532mV; startup underread, fallingVIN overread; case180 raw xác nhận dương234.660mV; REXT trước sense không thêm thành Rpost |
| DùngOCV làmVIN hoặc VOUT3.3 checorner Vref thấp | Đọc lại case raw và .meas; bảng7case dùng VINloaded/VOUTactual. Case261 vẫn154.229°C, không đổi thànhPASS |
| Lấy150/160°C shutdown làm nhiệt vận hành hoặc nhầmθpackage | AP tr.3/8/12: target125 từRev.B, absolute150, θJA184SOT25; cột absolute chỉ đối chiếu stress; PCB chưa có nên BLOCKED |
| DùngBLE peak làmIavg hoặc cộng trùng modem baseline | Note tách typ/peak, điều kiệnCPU/peripheral và duty; không gọi estimate là dòng đo. Pavg đúng tích phân power, không tự khẳng định peak nhiệt đạt |
| Gọi4.95V làmax hãngE91, hoặc nghĩ20ms bảo đảm mọi tải | E91tr.1 không choOCVmax; giữ giả định. RC20ms còn30.2mV và tải xung làmlag>0.2V; D24 chưa ký đạt |
| Contract cũ STOP3.8V lọt vào bàn giao mới | Thêm banner noteRev.B và dẫn D23/D24/D28; threshold hiện hành giữ3.9/4.0V, đề xuất biên mới chỉ là đề xuất |

**Chưa kiểm được:** phần siliconSAR/analog leakage toàn nhiệt, acquisition thực, R/CMPN và TCR/DC-bias thật, memory/boot/capture/BLEboard current, packOCVmax, sense/ground resistance, copper/θ/nhiệt trong vỏ, clamp khi mất3V3, startupADC>1.4V ởcorner pack4.95V, flush/dừng không mấtdữliệu. T01/PCB/phantom/firmware/SYSTEM_DEMO NOT_RUN. Không làm supervisor theo phân công.

## Nguồn và provenance

| PDF local | URL / trang dùng | SHA256 |
|---|---|---|
| **Mới** `ESP32-S3_TRM.pdf`, v1.8,1531trang | https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf ; §39.3 tr.1465–1473 | `4484bf8a69035ec42a731c58c64ada6fbd1f1618c5559409f134d9ea083f444f` |
| `ESP32-S3.pdf`, v2.2 | https://documentation.espressif.com/esp32-s3_datasheet_en.pdf ; tr.65–68 | `2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f` |
| `AP2112.pdf`, DS39724Rev.2-2 | https://www.diodes.com/datasheet/download/AP2112.pdf ; tr.3/8/12 | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` |
| `E91NA0426.pdf` | https://data.energizer.com/pdfs/E91NA0426.pdf ; tr.1 | `9168114bbb994df6e05f22ea4499dab7c78748199969ca002d53736616f1535c` |

Tất cả ở repo chính `references/datasheets/`; kiểm headerPDF trước dùng, TRM mới không ghi đè file cũ. B1 giữ `source_excerpts.txt` các trang được dùng tính toán/architecture; hash PDF đầy đủ ở manifest. API calibration và điều kiện startup ADC GPIO lấy từ [Espressif calibration](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/adc/adc_calibration.html) và [hardware checklist ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc), snapshotHTML trong V cùng `online_sources.json` URL/hash (SHA lần lượt `36d65745884ff53ff845ff546884cf1fa85300dd05724203117c6fcca795c1f6` và `6316656a4a72fbc4d3c39ac9d6336cadda03a57eb25a4758bee43429593ce2f3`).

## Điểm mở, đề xuất trạng thái/quyết định và bước kế tiếp

**STATUS/SESSION_STATE:** thêm B1/B2 và JSON hậu kiểm; ghi C07 PENDING_HARDWARE, budget100mV chưa chứng minh, C06 CONDITIONAL theo VIN/TA và7FAIL vẫn tồn tại. Không thay trạng thái FAIL cũ bằng các dòng giới hạn tính toán.

**D23:** giữ cấu hình hiện hành; đề xuất tăng thời gian chờ nếu cần (<10mV startup worst cần24.52ms), kiểm bằng board thật. **D24:** đề xuất hiệu chuẩn từng board cảdivider+ADC và xác nhận residual/drift; nếu chỉ cần biên tĩnh tạm thời, xem stop4.0V/cảnh báo tới4.1V, vẫn PROVISIONAL và không đủ mọi xung. Chốt sau khi đo `Eover+ΔVIN trong thời gian quyết định/dừng`, không tự nâng ngưỡng trong worker. **D25:** dùng bảng C06 làm envelope nhiệt sơ bộ,191mA tại4.95V/45°C với giả định đã nêu; cần boardcurrent/thermal trước cho phép thu/BLE. **D26:** giữ no-auto-resume; UVLO/latch nếu cần vẫn là việcphầncứng, không thêm mạch trong gói này.

Việc tiếp: kỹ sư xác nhận đúngMPN/R/C/PCB và pack mới max; đo đồng thờiIpeak/Iavg/VIN/VOUT/ADC/EN, nhiệt local và case khi capture/boot/flash; hiệu chuẩn board tại3.8–4.1V rồi thử tải xung/pha đọc/nhiệt; kiểm startup ADC, stop/flush và rebound. Coordinator cập nhật quyết định nếu biên0.1V không đóng được. BLE đo riêng phase sau; không mở nhánh cảm biến hay thay topology từ kết quả tính toán này.
