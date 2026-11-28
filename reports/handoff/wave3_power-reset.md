# Bàn giao Wave 3 — power-reset, codex-C

Ngày 2026-11-28; worktree `E:/PROJECTS/ong_nghe_wt/power-reset`, branch `wave3/power-reset`. Phạm vi C01–C08, làm SIM02 Rev.B trước SIM05 Rev.B. Chỉ sửa `simulation/ltspice/`, `hardware/schematic/reset_power_notes/`, `reports/handoff/`; không sửa các file trạng thái/quyết định/checklist/config chung, không đổi branch/push/topology.

**Kết luận:** có reference supervisor và ADC cho schematic draft; chưa đóng nghiệm thu phần cứng. SIM02 phương án C_EN1nF đạt các kiểm tra của model tại 72/72 case; ba stress C_EN1µF FAIL do kéo EN xuống chậm. SIM05 chính: 93 PASS_IN_ENVELOPE / 7 FAIL_IN_ENVELOPE / 164 OUT_OF_ENVELOPE; run biên bổ sung: 24 / 0 / 4. Tổng SIM05 292 case: **117 / 7 / 168**, bảy FAIL do ước lượng nhiệt. C07 vẫn PROVISIONAL/BLOCKED cho hiệu chuẩn, lưu dữ liệu trước mất nguồn và chặn reset loop. Không HW_PASS/HARDWARE_TEST.

## Tệp và nguồn tái sử dụng

- [C01–C02 reference reset](../../hardware/schematic/reset_power_notes/C02_reset_reference.md): chọn khảo sát TLV803EA30DBZR, so MAX803TEXR+/MCP130T-315I/TT, nguồn mua, đúng pinout, R/C, reset tay/auto-programming và giới hạn nguồn thấp.
- [C05–C08 reference nguồn/ADC](../../hardware/schematic/reset_power_notes/C07_battery_reference.md): giữ 3×AA/AP2112K, sense sau selector, R120k/47k +100nF, sai số/ngưỡng/debounce, nhiệt và rebound; default có thể đưa vào KiCad **draft**, các mục BLOCKED phải giữ nguyên nhãn.
- [Model, corner và tiêu chí](../../simulation/ltspice/REVB.md); netlist `sim02_en/revb.cir`, `sim05_sources/revb.cir`; model `models/tlv803e_behavioral.lib`, `models/ap2112_revb.lib`; entry [revb.py](../../simulation/ltspice/tools/revb.py), hậu kiểm [verify_revb.py](../../simulation/ltspice/tools/verify_revb.py).
- Tái sử dụng code nội bộ commit `f3a23a9937d6a3c489d5b67a036f11f55ca49272`, `simulation/ltspice/tools/run.py`: `read_text` dòng29, `read_raw` dòng38, `read_measures` dòng63, `csv_write` dòng85, `sha` dòng92. Không sửa parser/netlist/model Wave1, không dùng code/model upstream hoặc tái phân phối model hãng. Tài liệu hãng chỉ là nguồn thông số, không phải mã được sao chép.
- Parent lúc chạy: `548346dbb39c1ca0f5be3d3473732dbde98d0e1c`. Source chưa commit lúc chạy được nhận diện bằng SHA256 và snapshot trong từng run; không suy parent đã chứa implementation. SIM02 snapshot có trước phần bổ sung SIM05; hậu kiểm source cuối tính lại toàn bộ metrics, kể cả guard không chấp nhận thiếu cửa sổ VIL.

Đã đọc AGENTS, STATUS, SESSION_STATE, checklist phiên, DECISIONS D15–D17, Evidence_Integrity, output contract, phase1, đề bài §6.3/6.4/7.2, Wave3 §0/1/2/7/8, handoff Wave1 LTspice và review B. Checklist/bằng chứng/kết luận phiên nằm ở handoff này; coordinator cập nhật file dùng chung.

## Run và lệnh tái lập

Gốc run: **`E:/PROJECTS/ong_nghe_dien_tu/runs/`**, không phải `runs/` riêng trong worktree.

| Nhãn | Run | Số case | Outcome |
|---|---|---:|---|
| S2B | `20261128T124825Z_SIM02_revb` | 75 | COMPLETED_WITH_FAILURES, giữ RC-only và stress tụ FAIL |
| S5B | `20261128T125736Z_SIM05_revb` | 264 | COMPLETED_WITH_FAILURES, bảy FAIL nhiệt |
| S5E | `20261128T130646Z_SIM05_revb_boundary` | 28 | COMPLETED; 24 PASS_IN_ENVELOPE, 4 OUT_OF_ENVELOPE stress600mA |

Mỗi case chính thức có `.cir/.raw/.log/CSV`; mỗi run có PNG300dpi/PDF vector cho case đại diện, `cases.json`, `metrics.csv`, `summary.json`, input/model/runner snapshots và manifest SHA256. Run SIM05 thêm `battery_policy.csv` và `rebound_analysis.csv` mức **MODEL_SIM**, không phải trace firmware/bench. LTspice24.0.12, Python3.10.11, numpy2.0.2, scipy1.15.3, matplotlib3.10.8. Executable `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`, flags `-b -ascii`.

```powershell
python simulation/ltspice/tools/run.py self-check
python simulation/ltspice/tools/revb.py self-check
python simulation/ltspice/tools/revb.py SIM02
python simulation/ltspice/tools/revb.py SIM05
python simulation/ltspice/tools/revb.py SIM05-boundary
```

Các lệnh SIM tạo thư mục mới; không chạy LTspice đè `.cir` gốc trong run. Replay từng case bằng bản copy sang thư mục mới kèm `.lib` đã snapshot; command executable đầy đủ trong manifest. Hậu kiểm bộ artifact đã bàn giao:

```powershell
python simulation/ltspice/tools/verify_revb.py E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T124825Z_SIM02_revb E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T125736Z_SIM05_revb E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130646Z_SIM05_revb_boundary --output reports/handoff/wave3_power-reset_verification_replay.json
```

Dùng tên output chưa tồn tại. Hậu kiểm hash input/output (dùng snapshot khi source làm việc đã tiến lên), parse lại log/raw, so `.meas` với raw trong50µV, EN cuối test≥0.75VDD, tính lại mọi metric/status và đối chiếu loaded VIN boundary trong50µV. Kết quả cuối ở [JSON hậu kiểm](wave3_power-reset_verification_final.json); đây là TOOL_CHECK, không nâng kết quả thiết kế.

**TOOL_CHECK PASS:** 2.420/2.420 hash input/output khớp (S2B560, S5B1655, S5E205), parse và tính lại367case khớp toàn bộ metric/status đã lưu. Sai lệch `.meas`/raw lớn nhất lần lượt5.06528/5.12995/4.61116µV, dưới50µV. EN cuối S2B thấp nhất0.998925×VDD, trên0.75×VDD. Hai entry-point self-check đều PASS; trường hợp thiếu cửa sổ VIL bị từ chối, không tạo số0/PASS giả.

## C01–C04: supervisor và so sánh RC-only

Chọn **TLV803EA30DBZR**, SOT-23-3: **1 GND / 2 RESET_N / 3 VDD**, marking330A. Ngưỡng rơi3.08V±2%, hysteresis0.9–1.5%, timeout130–270ms. `R` cuối DBZR là reel; biến thể có ký tự R trước DBZ có pinout khác. Link mua [Mouser Việt Nam, đúng MPN](https://www.mouser.vn/vi/ProductDetail/Texas-Instruments/TLV803EA30DBZR?qs=t7xnP681wgXmujPB%252B9RDpg%3D%3D): listing cut-tape/MOQ1; chưa xác nhận kho trong nước/giá giao/đã mua. Vì vậy C01 PROVISIONAL cho procurement, không giả định thay bằng IC cùng họ.

Supervisor giám sát3V3, open-drain nối EN; pull-up10kΩ±1%, bypass100nF; reset tay và auto kéo xuống chung. C_EN footprint **DNP mặc định**, khảo sát1nF±20%; 1µF là stress, không lắp mặc định. Auto-programming chưa có transistor/USB-UART cụ thể nên compatibility trình tự nạp là BLOCKED; mô phỏng nút kéo EN thấp chỉ kiểm kết nối điện đơn giản.

75 case gồm6 ramp×8 corner ghép và9 nhóm sự kiện×3 corner; không full factorial mọi dung sai. Hai mạch RC-only/supervisor nhận **cùng waveform trong Rev.B**, cùng biên EN0.25VDD và mốc rail3.0V. Bảng dưới không đồng nhất lưới với36 case Wave1 (Wave1 còn C DC-bias và mốc timing2.8V).

| Ramp | RC-only đạt margin≥50µs | Supervisor đạt | Margin nhỏ nhất RC / supervisor |
|---|---:|---:|---:|
| 0.1ms | 8/8 | 8/8 | 2.23759 /130.01221 ms |
| 1ms | 8/8 | 8/8 | 1.87462 /130.02592 ms |
| 10ms | 0/8 | 8/8 | −4.29249 /130.14411 ms |
| 50ms | 0/8 | 8/8 | −40.65613 /130.70047 ms |
| 100ms | 0/8 | 8/8 | −86.11067 /131.38592 ms |
| 500ms | 0/8 | 8/8 | −449.74705 /136.90956 ms |

Nguồn bảng: S2B `summary.json`, case001–048; mức CIRCUIT_SIM. Ngoài32 FAIL ramp còn3 FAIL RC ở nonlinear, tổng35/75. Kết quả mới không thay/xóa FAIL SIM02 Wave1.

| ID / actual | Giá trị | Đơn vị | Mức | Trạng thái và nguồn |
|---|---:|---|---|---|
| C04 nhả EN sau rail3.0V, toàn75case | min130.00276 | ms | CIRCUIT_SIM | PASS75/75 so≥0.05ms; S2B `all_release_stabilization_min` |
| C03 đối chứng timeout48ramp | max17.52556 | µs sai số | CIRCUIT_SIM, expected DERIVED | PASS48/48 so≤40µs; `timeout_equation_error` |
| C04 số lần nhả theo từng stimulus | 75/75 | case | CIRCUIT_SIM | PASS `event_count`; noise trong hysteresis không assert, noise vượt ngưỡng chỉ giữ một reset tới phục hồi |
| C04 reset tay low | 5.00227–5.00344 | ms | CIRCUIT_SIM | PASS3/3 so≥50µs; EN max3.3265mV; case070–072 |
| C04 reset low brownout/load/stress | 130.169–289.974 | ms | CIRCUIT_SIM | PASS9/9 so≥50µs; `reset_low_width` |
| C04 dip→EN<VIL, C_EN1nF | 32.7842–56.3787 | µs | CIRCUIT_SIM | RECORDED, có propagation/xả tụ; case055–060 |
| C04 dip→EN<VIL, C_EN1µF | 5.22202/6.50054/7.79015 | ms | CIRCUIT_SIM | stress, RECORDED; case073–075 |
| C04 VIL sau cửa sổ chẩn đoán5ms, C_EN1µF | vượt VIL0.06437/0.44412/0.72624 | V | CIRCUIT_SIM | **FAIL3/3**; `settled_vil_margin` case073–075 |

Thiếu model TI được xử lý bằng behavioral engineering model, không gắn nhãn vendor. Propagation30µs chỉ typical, max50µs chỉ trong điều kiện overdrive datasheet; model bỏ glitch5µs theo giả định qualification, không chứng minh immunity mọi overdrive. VDD<0.7V output undefined nên crossing ở đó không được tính là reset release; vùng0.7–1.7V với pull-up10k cũng chưa được datasheet bảo đảm như model giả định. Tiêu chí VIL chỉ đánh giá từ1.7V. Supervisor không giữ rail, không ngắt pin và không bảo đảm MCU chưa chạy ngoài spec trong thời gian propagation của sụt nguồn nhanh. T01/PCB vẫn NOT_RUN.

## C05–C08: pin, envelope, nhiệt và pin yếu

Suite S5B có OCV3.3/3.8/3.9/4.2/4.5/4.95V, Ri pack0.45/0.9/3Ω, tải50/100/200/300/400/500mA và stress600mA DC/xung. Xung high2ms/10ms từ50mA; thêm12 corner Vref/R/C/ESR/divider. OCV và VIN chân LDO là hai node riêng; công tắc/dây/contact nằm trong REXT. Fresh Ri lấy từ E91; OCV grid, Ri3Ω, REXT và tải là giả định, không phải số đo pack/BLE. Không mô hình tuổi pin/SOC/polarization/temperature hay thời lượng.

Envelope khảo sát: loaded VIN≥3.8V, Ipeak≤500mA; TA40°C, θJA184°C/W giả định; PASS nếu rail3.135–3.465V và Tj estimate≤125°C. 125°C là target bảo thủ, không phải absolute max150°C. Tất cả600mA là OUT_OF_ENVELOPE. Tj DERIVED từ Pavg hai chu kỳ cuối; không mô phỏng thermal transient/shutdown. Chưa có copper area thật nên **nghiệm thu nhiệt PCB BLOCKED**, kể cả case tính toán PASS.

| ID / actual | Giá trị | Đơn vị | Mức | Trạng thái / nguồn |
|---|---:|---|---|---|
| C08 phân loại S5B | 93 /7 /164 | case PASS /FAIL /OUT | CIRCUIT_SIM + nhiệt DERIVED | S5B `case_classification` |
| C08 phân loại S5E | 24 /0 /4 | case PASS /FAIL /OUT | CIRCUIT_SIM + nhiệt DERIVED | S5E `case_classification`; bốn OUT là600mA |
| C08 rail trong100case thuộc envelope S5B | 3.233984–3.347888 | V | CIRCUIT_SIM | Điện áp đạt±5%; bảy case vẫn FAIL nhiệt |
| C06 loss average trong7FAIL | 0.471059–0.696094 | W | CIRCUIT_SIM | S5B179/219/221/233/235/261/262 |
| C06 Tj estimate trong7FAIL | 126.675–168.081 | °C | DERIVED | FAIL target125°C, hai case vượt absolute150°C; không phải nhiệt đo |
| C05 rail toàn S5B | min1.731993 | V | CIRCUIT_SIM | OUT tại pin yếu/tải stress; không xóa các trường hợp thiếu nguồn |
| C06 đối chứng phương trình DC | max0.118503 | µV sai số | CIRCUIT_SIM, expected DERIVED | PASS132/132 so≤50µV trong S5B |
| C06 boundary loaded VIN3.8/3.9V | max0.65135 | µV sai số | CIRCUIT_SIM | 28case S5E; không dùng OCV3.8V thay loaded3.8V |
| C07 ADC trong S5B | max1.397491 | V | CIRCUIT_SIM | PASS264/264 cho analog voltage≤1.6V, chưa phải ADC accuracy |
| C07 R120k/47k±1% tại pack4.95V/bench5.25V | max1.41323 /1.49888 | V | DERIVED | Nằm trong range ATTEN2; C07 reference |
| C07 ngưỡng đo3.8V, chưa calibrate divider | VIN thật có thể≈3.71090 | V | DERIVED | **PROVISIONAL**, overread≈90.4mV; không bảo đảm VIN≥3.8V |
| C07 rebound yếu OCV3.9V/Rtổng3.1Ω | rail boot2.39109 / sau-reset3.29984 | V | MODEL_SIM | Nguy cơ boot/reset loop, không dự báo tần số; `rebound_analysis.csv` |

Run boundary bổ sung sau khi nhận ra lưới OCV chính chưa lấy đúng loaded VIN biên. Chỉ thêm28case, không xóa/thay 264case hay bảy FAIL. OCV tính ngược cho VIN3.8/3.9V có IQ/divider; Vref−1.5%, C hiệu dụng thấp/ESR cao. Min VIN tại biên3.8V có sai số khoảng33nV do dòng bleed; ngưỡng phân loại dùng tolerance1µV đã khai báo trong source, không nới mục tiêu rail/nhiệt.

Ví dụ rủi ro nhiệt cần coordinator xem: S5B case221, OCV4.95V/Ri0.45Ω/500mA DC: VIN4.67494V, rail3.28350V, Pavg0.696094W, Tj estimate168.081°C với θ184/TA40. Model không shutdown nên vẫn cho rail đẹp; không được dùng rail này để cho phép500mA liên tục. Case179 ở OCV4.5V/500mA đã vượt target125°C. Xem sensitivity θ300/TA60 trong metrics. Đề xuất khảo sát copper và AP2112M-3.3TRG1 SO-8 trước khi đổi topology; chưa tự thay AP2112K.

Model AP2112 phản hồi tĩnh với slope load/dropout/limiter giả định, chưa có loop response/foldback/ESR-stability/PSRR/noise/thermal. Trong100case thuộc envelope, rail cao hơn threshold nhả supervisor worst-case ít nhất45.26mV, nhưng đây chỉ là margin điện áp model; không phải reset MCU thật hay coupled firmware simulation. Nghiệm thu transient/không brownout vẫn PROVISIONAL, cần step-load/boot thật.

Wave1 FAIL giữ nguyên: `20261128T122117Z_SIM02_wave1` (ramp50ms), `20261128T122627Z_SIM05_wave1` (9/27 AA ngoài3.0–3.6V, 18/27 chuyển nguồn FAIL); nguồn [handoff Wave1](wave1_ltspice.md). Không chạy lại Wave1. Tải Wave1 là điện trở, Rev.B là constant-current có taper dưới2.5V; không dùng chênh rail để tuyên bố cải thiện trực tiếp, không relabel FAIL cũ thành PASS.

## Các blocker và đề xuất cập nhật chung

| Mục | Trạng thái và việc tiếp |
|---|---|
| C01/C02 mua + KiCad | PROVISIONAL; mua đúng TLV803EA30DBZR, kiểm pin1GND/2RESET/3VDD, marking/footprint và mạch auto-program. C_EN DNP/1nF khảo sát, không dùng1µF mặc định. |
| C03/C04 reset | CIRCUIT_SIM đã chạy; PCB ramp/sụt nguồn/threshold/glitch/nút/auto nạp NOT_RUN. Giữ ba stress1µF FAIL. Không đóng T01/G0 từ model. |
| C05/C06 envelope | Cần đo Ri pack/holder/switch, profile boot/thu/BLE và DC-bias tụ; copper/temperature thật thiếu → BLOCKED nhiệt. Hạn chế dòng trung bình theo Pbudget, không cấp phép500/600mA liên tục mọi VIN. |
| C07 ADC/threshold | Calibrate divider+ADC với DMM/tải; nguồn v2.2 chỉ cho accuracy ATTEN2 trong điều kiện cụ thể. Rth33.77kΩ, C100nF, tau3.377ms; settle≥30ms là RC, acquisition SAR vẫn BLOCKED vì thiếu tham số/đo. |
| C07 lưu dữ liệu | WARN3mẫu<3.9V, clear≥4.0V; STOP2mẫu<3.8V rồi chốt không tự thu lại là contract MODEL_SIM. Chưa có firmware/finalize latency/rail-fall trace. 32µF chỉ giữ khoảng0.192ms lý tưởng ở50mA/ΔV0.3V; không bảo đảm flush20ms khi tháo pin. |
| C07 rebound | Chốt STOP phần mềm chưa chặn boot loop trước khi firmware chạy. Đề xuất UVLO hysteresis hoặc shutdown latch tới khi tắt công tắc/thay pin nếu preflight/stop sớm không chứng minh được; cần coordinator chốt, chưa thêm mạch. |

Đề xuất **STATUS/SESSION_STATE**: thêm ba run Rev.B và số phân loại trên; SIM02 timing tốt với supervisor nhưng stress tụ FAIL; SIM05 vẫn có FAIL nhiệt; C07 và T01 chưa đóng. **DECISIONS D16**: chốt ứng viên khảo sát đúng suffix/pinout và C_EN DNP sau review procurement. **D17**: giữ topology, ghi VIN≥3.8V là loaded, WARN/STOP còn sơ bộ; chỉ riêng sai số DC chưa hiệu chuẩn đã cần dự phòng khoảng0.1V, chưa gồm sag/flush. Chưa tự nâng ngưỡng hay thay regulator; bổ sung quyết định chặn reset loop khi có bằng chứng bench. Checklist coordinator: công cụ/mô hình/run/handoff xong; phần đo/thermal/ADC/auto nạp/firmware lưu dữ liệu vẫn mở.

Bước tiếp: coordinator review độc lập các metric ảnh hưởng BOM; mua supervisor và đúng tụ/LDO; default tích hợp C02/C07 vào schematic draft với nhãn PROVISIONAL; T01 trên phantom/bench có giới hạn dòng để đo đồng thời VIN/3V3/EN, ADC, boot/load pulse/nhiệt và weak-pack recovery; đo thời gian flush rồi chốt ngưỡng/UVLO. Chưa có bằng chứng để đổi cảm biến, MCU, topology hay mở BLE.

## Datasheet/provenance và các run không dùng kết luận

PDF local ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, đã kiểm header `%PDF` trước khi lưu, không ghi đè file có sẵn. Bốn PDF mới tải trong phiên:

| File | URL chính hãng | SHA256 |
|---|---|---|
| TLV803E.pdf | https://www.ti.com/lit/ds/symlink/tlv803e.pdf | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` |
| MCP120-MCP130.pdf | https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf | `4a71b5087051894f5b8a696c039152071bf6f1419520dbb93e55caf7390fece8` |
| E91NA0426.pdf | https://data.energizer.com/pdfs/E91NA0426.pdf | `9168114bbb994df6e05f22ea4499dab7c78748199969ca002d53736616f1535c` |
| ESP32-S3.pdf | https://documentation.espressif.com/esp32-s3_datasheet_en.pdf | `2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f` |

TLV: SLVSES2J body May2021, addendum23Jan2026; tr.4/8/9/17–19/24/26/29. MCP: DS11184D tr.1/2/6. E91: E91NA0426 tr.1. ESP32-S3: v2.2 tr.65–66. AP2112 có sẵn: DS39724 Rev.2-2 June2017 tr.3/8/12, SHA `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f`; WROOM v1.8 tr.16/27–28, SHA `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435`; INMP441 Rev.1.1 tr.4, SHA `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`.

MAX803 Rev11 xem được tại [ADI chính hãng](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf), nhưng tải local hai lần timeout/remote disconnect, không có PDF/hash mới và không dùng làm model. Hai URL Energizer `/pdfs/e91.pdf` và một lần mở Mouser không trả được trang; dùng đúng E91NA0426 và listing có ghi giới hạn xác nhận ở C02/C07, không bịa nguồn mua đã hoàn tất.

| Run thăm dò giữ nguyên | Lý do không dùng làm kết luận |
|---|---|
| `20261128T124601Z_SIM02_revb` | BLOCKED hậu xử lý vì save tên node nội bộ không xuất ra raw |
| `20261128T124637Z_SIM02_revb` | BLOCKED tương tự; sửa model bằng diagnostic port `ready`, không thêm chân vật lý IC |
| `20261128T124658Z_SIM02_revb` | Dừng ở38case khi phát hiện cách tính crossing lấy vùng VDD<0.7V undefined thành release; không có final manifest. Raw/cir giữ nguyên, không dùng số của run này. |

Hai run thăm dò BLOCKED không thay cho S2B; việc loại crossing undefined được giải thích theo datasheet, không xóa FAIL RC hoặc stress tụ. Tất cả kết luận vẫn là SOURCE_REPORTED/DERIVED/MODEL_SIM/CIRCUIT_SIM/TOOL_CHECK theo từng hàng; bench và hệ thống chưa kiểm.
