# MASTER PROMPT — MECHANICAL V3: FT-801, adapter A/B, một main PCB
**Giao Claude điều phối Codex | 29/11/2026 | Phân tích rồi thực thi, không chỉ lập kế hoạch**

## 0. Nhiệm vụ và phạm vi

Đọc branch `hardware` tại https://github.com/Thinhqn0905/Ong_nghe_dien_tu/tree/hardware.
Baseline đã khảo sát: commit `263ed2e27dac2871ca623cdb3c4e1f977882f152` (Merge main: phiếu 16 bảng giao việc, lead Shopee ICS-40730). Workspace dự kiến `E:/PROJECTS/ong_nghe_dien_tu`.

Kiểm tra HEAD, git status và workspace thật. Nếu HEAD đã tiến, audit delta. Bảo toàn mọi công việc V1/V2, dữ liệu chưa commit; không reset --hard, không force-push. Tạo branch/worktree riêng từ hardware, ví dụ `mech/v3-modular-dual`, tích hợp qua review. Không tự ý đặt hàng hoặc merge main.

**Thực thi CAD, kiểm hình học, mô hình âm học, gói gửi xưởng và reference interface điện cần thiết.** Không dừng ở báo cáo ý tưởng nếu còn tạo được artifact bằng tool. Người phụ trách hardware thực hiện layout/fabrication; không routing, Gerber, đặt in hay sản xuất thay owner. Không mở rộng sang APP/BLE hoàn chỉnh hoặc full enclosure khi chưa có PCB outline.

## 1. Quyết định đã chốt của owner

Chính xác hai cảm biến: **INMP441 digital I²S và ICS-40730 analog**. Giữ A1 MCP6022 + PCM1808 theo baseline, ESP32-S3-WROOM-1-N8R8, ALPK2 FT-801, DSP dùng chung. Không thêm IM73D122, PDM, electret hoặc sensor thứ ba. Giữ nguyên đầu nghe, màng và cơ chế xoay Bell/Diaphragm.

**SỐ LƯỢNG VẬT LÝ BẮT BUỘC: 01 INMP441 + 01 ICS-40730, tổng cộng đúng 02 microphone trong một thiết bị.** A-D, A-A và B là các cấu hình lắp thay thế của cùng bộ linh kiện, không phải ba cụm cảm biến được lắp đồng thời. B chỉ chuyển chính INMP441 và ICS-40730 đã dùng cho A vào cùng manifold; không thêm mic, không nhân đôi cartridge điện tử/A1, không tạo nhánh cảm biến thứ ba. Các hình assembly phải thể hiện rõ phương án loại trừ nhau và BOM không cộng dồn số lượng mic giữa A và B. Linh kiện dự phòng nếu có phải ghi riêng, không thuộc BOM lắp máy.

**Một main PCB cố định hỗ trợ cả A và B.** Phần cơ khí modular, có thể thử cả hai và chọn kết cấu cuối sau khi đo. Không thiết kế hai main PCB.

| Cơ khí | Lắp | Capture |
|---|---|---|
| A-D | Một INMP441 | DIGITAL_ONLY |
| A-A | Một ICS-40730/A1 | ANALOG_ONLY |
| B | Chính 01 INMP441 và 01 ICS-40730 đã dùng ở A, lắp cùng buồng/đường âm chung | DIGITAL_ONLY, ANALOG_ONLY, DUAL_CAPTURE |
| Legacy V2 | Một cartridge theo ICD hiện hành | Chỉ một nhánh, giữ hồi quy |

Trong B, có thể chọn một luồng mà không tháo mic còn lại. Tắt nguồn riêng từng nhánh chỉ khi thiết kế sequencing/backfeed được duyệt; không bắt buộc cắt nguồn nếu chỉ chọn stream phần mềm. Không hot-swap. A trước để thu WAV nhanh, B là yêu cầu dự trù ngay trước khi freeze main. Thiết kế cả hai cơ khí, không tự loại một hướng. Không bắt buộc cùng một chi tiết in giống hệt nếu một top/manifold thay thế giúp giảm dead volume và dễ in hơn.

## 2. Hiện trạng repository đã đọc — kế thừa, không dựng lại từ đầu

### 2.1 CAD V2 đã có

- `mechanical/README.md`: FreeCAD V2 dùng đế chung FT-801, hai cartridge lắp từng chiếc khi tắt nguồn. Gate E CONDITIONAL.
- `mechanical/adapter_v2_build.py`, `mechanical/adapter_v2.FCStd`: builder và source tham số.
- `mechanical/adapter_v2_base_PROVISIONAL_PREVIEW.{step,stl}`, `mount_inmp441_PROVISIONAL_PREVIEW.{step,stl}`, `mount_ics40730_PROVISIONAL_PREVIEW.{step,stl}` trong mechanical: đã có 3 cặp export.
- `mechanical/adapter_v2_inmp441_{exploded,section}.png` và `adapter_v2_ics40730_{exploded,section}.png`: hình sẵn.
- `reports/handoff/v2_w2-cad-connector.md`: báo cáo FreeCAD 1.1.4, giao thể tích nominal 0 mm³, đường dò âm 1 solid không cản, nén gioăng 20%, khe dây 7 mm, hở bao rút 3,2 mm, STEP/STL import lại hợp lệ theo báo cáo. Đây là TOOL_CHECK/DESIGN_ASSUMPTION, không phải fit/rò âm đã đo.
- `mechanical/measurement_checklist.md`, `assembly_guide.md`, `print_specification.md`, `acoustic_test_protocol.md`: G0–G4 và T04–T07 đã có. Mở rộng, không nhân bản protocol.
- `mechanical/cad_reuse_analysis.md`, `mechanical/references/README.md`, `mechanical/references/ft801_verified_specs.md`: khảo sát CAD công khai và FT-801 đã có.

Seed V2: PVC Y-05 ID danh nghĩa 4 mm, barb tip/peak/root 3,85/5/4 mm, dài 7 mm, bore 2,6 mm, thành hướng kính min 0,625 mm; gioăng ID/OD sau ép 2,8/5,4 mm, dày tự do/ép 1,25/1,00 mm; khe +Y 7 mm; lỗ PCB digital/analog 0,8/2 mm, bao PCB Ø14 × 1,6 / 14 × 16 × 1,6 mm. Ngoại trừ dữ kiện hãng đã xác minh, các số là PROVISIONAL. Không coi barb Ø5 là OD shaft. Thành 0,625 mm là rủi ro in, không mặc định đạt vì CAD pass.

### 2.2 Mâu thuẫn điện cần xử lý để giữ một main PCB

- `docs/design/01_architecture.md` và D-V2-02/14 trong `decisions/DECISIONS.md` hiện cấm thu đồng thời, dùng một DIN.
- `hardware/handoff/08_pin_map_icd.md` V2 draft 6: MAIN.J7 = J_CART JST XH 8P, GPIO4 BCLK, GPIO5 WS, GPIO6 DIN, GPIO8 MCLK. J2 fixture V1 6P cũng dùng DIN hiện hữu. Hai cổng này chưa phải hai kênh độc lập.
- `hardware/handoff/11_connector_mechanical.md`: phích XH nằm ngoài gá, khe 7 mm chỉ luồn một bó dây. Không mặc định hai bó vừa.
- `hardware/schematic/main/08_Cartridge_V2.kicad_sch`, `hardware/schematic/cartridge_a1/`, `docs/design/afe/reference_netlist.md`: AFE/ADC ở cartridge/board analog riêng; giữ A1, không tự chuyển AFE lên main.
- `firmware/capture_i2s/main/capture_backend.c`, `capture_profile.c`, `Kconfig.projbuild`, `docs/design/fw/capture_contract.md`: preset INMP441/PCM1808 dùng chung GPIO4/5/6; schema I2S1–I2S4; bảo toàn build/hồi quy.
- `docs/design/power/power_tree.md`, `hardware/handoff/09_power_budget.md`, `hardware/breadboard/fixture_two_rail.md`: A1 CONDITIONAL, bench FT-2R 3,30 V + 5,00 V; 5 V qua J6/F1/Q2 tới J7.8. Nguồn pin analog chưa duyệt; còn ripple và reverse-current. Không mở lại supervisor rời.
- `docs/design/OWNER_DECISIONS.md`: có lead Shopee robotbit.vn ~81.000đ ICS-40730/mic; chưa xác nhận hàng/lô/carrier/hàn LGA. Analog PENDING_HARDWARE, HANDOFF_DRAFT chờ kỹ sư nhận phiếu 16.

**Kết luận:** A đã có CAD preview. B là phần mới. Main PCB revision mới cần sửa interface trước khi chế tạo để đáp ứng B; không tuyên bố schematic V2 hiện tại đã hỗ trợ dual.

## 3. Nguồn và tài liệu phải đọc

Đọc toàn bộ file tại §2, `README.md`, `docs/design/00_baseline_and_scope.md`, `02_decision_register.md`, `03_task_graph.md`, `MASTER_PROMPT_V2.md`, `CHANGELOG_V2.md`, `hardware/handoff/14_OPEN_ISSUES.md`, `15_release_checklist.md`, `16_engineer_acceptance.md`, `docs/02_output_contract.md`, `requirements/TRACEABILITY.md`. Tìm STATUS/SESSION_STATE thật trong workspace, không tạo bản cạnh tranh.

Nguồn ngoài kiểm đúng revision, trang/hình và license; ưu tiên bản đã lưu:
- FT-801: https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/
- IFU: https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf
- INMP441: https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf
- ICS-40730: https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf
- JST XH: https://www.jst-mfg.com/product/pdf/eng/eXH.pdf
- PCM1808: https://www.ti.com/lit/ds/symlink/pcm1808.pdf
- ESP32-S3 I²S: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html (đối chiếu ESP-IDF 6.1.1).
- OMES: https://www.mdpi.com/2076-3417/15/21/11569
- R02: https://doi.org/10.1016/j.compeleceng.2025.110810
- CAD tham khảo: https://github.com/ccteng/Stethogram ; https://github.com/Fioscopeco/Fioscope_3d_print_v1 ; https://github.com/Hxpnot1c/Digital-Stethoscope ; https://www.thingiverse.com/thing:6069614 .

Không thiết kế lại chestpiece GliaX/Fioscope. Chỉ dùng CAD công khai khi license cho phép, ghi attribution và version. Không lấy ảnh render làm số đo. Nếu nguồn không truy cập được, ghi BLOCKED và làm tiếp việc không phụ thuộc.

## 4. M0 — Audit và regression V2

1. Ghi branch/commit/status/tool versions, inventory REUSE / EXTEND / SUPERSEDE / HOLD, dependency và issue register.
2. Chạy builder V2 vào run mới, so nominal và guard ca cũ, mở FCStd, import STEP/STL. Không chép PASS cũ thành kết quả V3.
3. Giữ đường dẫn artifact V2, tạo V3 riêng. Ghi ADR supersede đúng phạm vi D-V2-02/14 về chỉ một cartridge; vẫn giữ cấm nối hai output và giữ quy trình legacy V2 an toàn.
4. Kiểm toolchain theo README. Ví dụ PowerShell:
```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$run = Join-Path $runs ((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')+'_M0_V2_recheck')
& $fc mechanical/adapter_v2_build.py --run $run
py -3.10 mechanical/adapter_v2_build.py --render $run
```
Nếu tool lỗi, lưu log và blocker; không ngăn xây các phần độc lập.

## 5. M1 — Kiến trúc adapter modular A/B

Giữ PVC nguyên bản trên shaft FT-801, lấy đoạn thẳng trước nhánh Y. Thiết kế **một interface inlet chung** với top/manifold thay thế:
- A-D/A-A: tái sử dụng đế và hai mount V2 nếu khớp interface.
- B: một inlet, hai bottom-port, mỗi mic có gasket và cữ nén riêng. So B1 plenum nhỏ chung với B2 Y/T hai nhánh ngắn gần tương đương về acoustic impedance. Chọn một concept để build đầy đủ theo thể tích, số mối kín, độ dài, in được, fit, tháo lắp. Không cần tối ưu cả hai B tới sản xuất.
- Nếu sửa đế V2 để tạo mặt ghép chuẩn, ghi delta và giữ V2 legacy. Không buộc phải dùng chung nguyên xi thân nếu làm tăng thể tích chết.
- Nếu dùng manifold B và tháo một mic: phải có blank insert kín, xét dead volume nhánh bịt; ưu tiên top một cổng riêng cho A nếu plug gây suy hao. Không để cổng trống hở. Chọn một stream trong B không được mở cổng âm thứ hai.
- Bottom port hướng vào đường âm; không chắn lỗ hoặc đè pad/linh kiện/thiếc. Cữ nén tránh cong PCB, thân chịu tải; không dùng mic làm kết cấu chịu lực. Đỡ adapter/dây, không cản xoay shaft.
- AFE/ADC sát ICS-40730 theo A1. Envelope carrier không phải envelope cả A1. Nếu A1 chưa có outline, ghi TBD/provisional và chỉ dựng bao tham chiếu; không ép A1 vào PCB 14×16 mm. Giữ analog trace ngắn, review nếu cần board con.
- Phích/harness ngoài buồng âm; hai bó riêng, có strain relief. Không gộp 14 dây vào khe 7 mm mà chưa kiểm. Không thiết kế vỏ cuối khi chưa có main outline.

Tạo `interface_control.md`: datums X/Y/Z, tâm port, mặt kín, interface inlet/top, khóa hướng, min/max/dung sai, loại dữ kiện DATASHEET/MEASURED/DERIVED/PROVISIONAL, material, gasket seat/compression, fastener, lắp/tháo, connector envelopes, bend radius, keep-out PCB và bảng tương thích A-D/A-A/B/legacy.

## 6. M2 — Delta điện bắt buộc cho main cố định, phối hợp kỹ sư

C/D review song song M1, không yêu cầu PCB hoàn tất mới dựng CAD preview.

1. Giữ A1 và INMP441. Đề xuất hai cổng điện độc lập J_DIG/J_ANA; có thể reuse J2 digital, J7 analog nếu tách DIN và mapping đúng. J7 analog giữ 8P 1:1 nếu khả thi. Pin 8 5V_ANA; pin 3 BCLK logic 3,3 V. Chọn connector mua được VN, chống nhầm, ghi exact MPN.
2. Giữ GPIO4/5/6 baseline digital, GPIO8 MCLK analog đã có. Tìm DIN thứ hai từ pin map thật; loại strap 0/3/45/46, PSRAM 35–37, USB19/20, UART, VBAT GPIO1, LED7 và chân đã dùng. Không tự chốt số GPIO chưa review.
3. Đánh giá clock: ưu tiên một nguồn BCLK/WS chung, hai DIN độc lập, hai I²S RX với một master và bộ nhận thứ hai đồng bộ/slave nếu SDK/GPIO matrix thực sự cho phép. PCM1808 slave, MCLK 256×Fs đồng bộ BCLK/WS. Chứng minh không có hai driver clock tranh chấp, init/start/stop và pin routing.
4. Nếu common clock không khả thi, đánh giá hai controller clock độc lập, đo alignment, drift và resample nếu cần. Không gọi sample-synchronous chỉ vì cùng Fs. Không nối trực tiếp SD/DOUT dù chọn slot trái/phải: PCM1808 có thể drive cả hai slot. Cấm harness Y cho DIN.
5. Chọn một luồng bằng software khi B có hai mic; power gating riêng chỉ nếu chứng minh rail/clock sequencing, high-Z và không backfeed qua tín hiệu. Không giả định chân CHIPEN breakout đã expose.
6. Tính budget DUAL (DC, peak, inrush, thermal AP2112, 5V_ANA, ripple, noise/return). Giữ FT-2R bench hiện có, rà lại giới hạn 30 mA và rủi ro tụ nguồn đã nạp; không coi CC đủ bảo vệ cắm ngược. Không chốt pin analog/dual khi còn FAIL.
7. Vẽ reference block/pin/net delta, ICD và kiểm ERC/netlist nếu sửa reference. Không routing hoặc Gerber. Kỹ sư chốt main trước fabrication. Nếu chưa duyệt, giữ CONDITIONAL_ELECTRICAL, không thử dual trên wiring V2 cũ.
8. Firmware: giữ preset V2, định nghĩa DIGITAL_ONLY/ANALOG_ONLY/DUAL_CAPTURE, raw native hai stream riêng, sensor_id, clock, epoch, counters, timestamp, drop/overflow, clipping, calibration; không mix hai stream trước khi lưu raw. Build/test hồi quy theo tool; chưa có board dual thì PENDING_HARDWARE.
9. 2 kênh PCM16 × 16 kHz = 64.000 B/s payload, raw int32 dual = 128.000 B/s chưa header > UART 921600 8N1 lý tưởng 92.160 B/s. Review transport USB CDC hoặc lưu local; không bắt buộc BLE dual. Đo marker alignment/ADC latency và drift.
10. Deliverable: bảng topology, provisional dual ICD, pin/resource conflict, power/noise constraints, firmware feasibility, independent review, delta bắt buộc cho kỹ sư. Không biến scope CAD thành wave thiết kế điện mới toàn bộ.

## 7. M3 — Tạo CAD bằng FreeCAD, không chỉ viết kế hoạch

Kế thừa builder `mechanical/adapter_v2_build.py`. Tạo `mechanical/adapter/adapter_build.py`, FCStd tham số, dùng FreeCAD Python đã cài. Một nguồn tham số Spreadsheet + JSON/CSV; không hardcode trùng. Chạy build, render, import lại.

| Part | Chức năng |
|---|---|
| common_inlet | PVC/barb, giao diện top dùng chung |
| single_top hoặc reuse V2 base | Một port A |
| dual_manifold | Một inlet, hai port B |
| digital_mount | HS1271V, gasket, dây |
| analog_mount | ICS-40730 carrier/A1 envelope |
| seal_template | Gioăng riêng từng port và interface |
| blank_insert (nếu cần) | Bịt cổng không dùng |
| coupons | Barb, bore, seal seat, clamp, fastener |

Tham số cần nguồn/bound/guard/đơn vị: TubeFit, Bore, BranchL_D/A, BranchBore_D/A, PlenumVolume, PortSpacing, gasket ID/OD/độ nén, Carrier/Clamp/Wire, AlignMargin. Tọa độ và độ dài âm hữu hiệu phải tính cả PCB hole/port/cavity. Mọi kích thước chưa đo ghi PROVISIONAL; G0 quyết định số cuối.

Tạo air-domain riêng, tính L/A/V bằng hình học thật; kiểm port thông từ inlet. In PETG ưu tiên, PLA coupon nếu tiện, gasket silicone mua sẵn. TPU chỉ khi kiểm kín. Không mặc định infill 100% kín khí. Thành 0,625 mm của V2 phải xem lại với nozzle/line width. Không có support kẹt trong lỗ; nếu cần đổi split/hướng in. Gá có cữ nén và tháo được, không cong PCB.

Tạo 3 cấu hình assembly loại trừ nhau A-D/A-A/B (reuse cùng hai sensor reference, không tạo BOM 4 mic), exploded, section qua từng port, orthographic/drawing kích thước, hình air-domain từ CAD thật. Xuất từng part STEP/STL đơn vị mm, source FCStd, tham số và manifest. Mặc định hậu tố PROVISIONAL_PREVIEW. Có CLI tái lập kiểu `--run`, `--set`, `--render`, giữ lệnh thật trong README.

### Kiểm bắt buộc
- B-rep valid, số solid, STEP import lại; STL manifold/watertight mesh, không self-intersection, bbox/đơn vị đúng, volume sai khác mục tiêu <1% so STEP hoặc giải thích.
- Collision riêng từng assembly A, B kiểm đồng thời hai mic; phân biệt intentional gasket/fit với collision lỗi.
- Inlet thông tới từng port active, không bị chắn theo nominal và tolerance; blank nếu dùng bịt đúng đường. Mesh kín không phải chứng minh kín khí thực.
- Alignment port worst-case, gasket không che lỗ sau nén, mặt tỳ 360°, gối/kẹp/vít, độ dày thành, bore, cáp/housing/rút phích/strain relief.
- Sweep nominal và biên dung sai. Negative controls: lệch port, gasket che port/quá nén, thành mỏng, hai bó dây cấn, một nhánh B bịt ngoài ý muốn, plug lỗi, phích không rút được. Giữ ca FAIL và chứng minh guard phát hiện.
- Re-run và đối chiếu geometry/hash; nếu FCStd metadata timestamp đổi, so geometry/tham số thay vì đòi byte-identical.

## 8. M4 — Mô hình âm học, dùng kết quả để chọn geometry

Không cần COMSOL nếu chưa có tải màng/kích thước thật. Làm mô hình lumped/1D bằng Python, MATLAB cross-check nếu có.

- Trích L/A/V từng segment từ CAD; SI units, c, rho, nhiệt độ, assumptions. Acoustic inertance M=ρL_eff/A, compliance C=V/(ρc²); Z=R+jωM hoặc 1/(jωC). B hai nhánh song song, tính tải tổng và transfer từng port. Dùng transmission-line khi kL không nhỏ; xét loss nhớt-nhiệt, leak shunt, tải màng/mic chưa biết bằng sweep proxy có ghi uncertainty.
- Helmholtz/quarter-wave chỉ là sàng lọc, không phải resonance đo của hệ FT-801.
- Sweep chiều dài tự do PVC 15/30/60 mm, A/B, thể tích, branch mismatch, leak, port tolerance, boundary; tone 20/30/40/60/100/200/500/1000/1600/2000 Hz.
- Xuất magnitude/phase, K(100) tuyệt đối nếu hiệu chuẩn, đáp tuyến relative 100 Hz, branch imbalance/delay, sensitivity. Không chuẩn hóa riêng rồi bỏ qua suy hao chung. Tách model cơ khí và đáp ứng mic/AFE; không double HPF.
- So A-D với B-D, A-A với B-A, sau đó B-D/B-A cùng phiên. Cùng khoang không đảm bảo cùng waveform; hai mic khác tải/port/geometry. Không tuyên bố analog thắng khi chưa đo.
- Mốc số mới chỉ PROPOSED, review với tiêu chí V1/V2 và bất định. Nếu chưa đủ data, MODEL_SIM chỉ dùng sàng lọc mẫu.

## 9. M5 — Đo G0, mua vật tư, gói in

Mở rộng `mechanical/measurement_checklist.md` M0-01…M0-10, tạo CSV dễ điền và hướng dẫn ảnh một trang:
- FT-801/Y-05: shaft ID/OD/vai/hướng xoay, ống ID/OD/thành, độ ngập, lực cắm/rút/bán kính uốn; chiều dài cắt = tự do + hai độ ngập.
- HS1271V: outline, dày, tâm/đường kính port, vùng phẳng 360°, pad/thiếc/linh kiện hai mặt, đầu cắm.
- ICS-40730: đúng MPN/lô, package/land/stencil hãng, carrier sau hàn, lỗ thông và lệch tâm; IC LGA trần không cắm breadboard, cần kỹ sư hàn. Không keo chắn port.
- A1 board thật: outline/chiều cao linh kiện, connector, mounting; main PCB envelope và vị trí 2 cổng do kỹ sư xác nhận.
- Hai harness cùng lắp: kích thước, bend radius, hành trình thao tác, strain relief; gasket vật liệu/ID/OD/dày trước-sau ép, hồi phục qua ≥3 lượt.
- Ghi từng số đọc, min/max, độ phân giải, ảnh có thước, sample/lô, nguồn, SHA, trạng thái. Không điền nominal vào measured.

Sourcing ưu tiên Hshop, Linh Kiện/IC Đây Rồi, Shopee Việt Nam; FT-801 từ shop y tế, gia công ở xưởng địa phương. Phân biệt listing, tồn thật, kho VN/hàng quốc tế, lead time, chi phí. Không dùng JLC/TME/LCSC nếu chưa được owner duyệt. Kiểm lead robotbit ICS-40730; nếu chưa mua thì vẫn làm A-D và B preview. Tận dụng PVC gốc; mua silicone, M3, vòng đệm, ê-cu, dây rút theo kích thước. Tổng đồ án 1–3 triệu; không bịa giá.

RFQ cho xưởng bằng tiếng Việt, part/revision/mm/số lượng, PETG/PLA, nozzle/line width/layer, hướng in, support exclusions, bù co, mặt kín, lỗ thông, coupon. Yêu cầu báo giá và nhận xét khả năng in. Preview chỉ hỏi giá, không đặt in. Sau G0 in coupon, đo fit/lỗ/thành/gioăng rồi cập nhật CAD; in A trước, B sau. Bộ release có STL/STEP/source và hướng dẫn lắp, BOM, check. Owner gửi/đặt in, không tự chi tiền.

## 10. M6 — Bench và acoustic phantom (chỉ khi có mẫu thật)

Giữ protocol V2 G1–G4/T04–T07. Kiểm điện độc lập trước, phantom khi nối USB/lab/scope; không áp vào người nếu chưa có cách ly an toàn đã kiểm chứng. Không khí thổi mạnh/chất lỏng/siêu âm hoặc áp thử trực tiếp MEMS. Test rò thô bằng dummy cap tháo PCB, tee bịt và lỗ chuẩn.

| ID | Test |
|---|---|
| M6-01 | A-D bench I²S, tone/WAV, raw đúng packing |
| M6-02 | A-A A1 FT-2R, A-B01/02/03, gain/settling/noise |
| M6-03 | A-D/A-A fit/rò/tháo lắp ≥3 lượt |
| M6-04 | B fit, hai đường âm, cả hai port kín |
| M6-05 | B-D/B-A: hai mic cùng lắp, chọn stream, điện đã duyệt |
| M6-06 | B dual: main revision mới, clock, rail, alignment/drift/drop |
| M6-07 | A-D/B-D và A-A/B-A, transfer, reference 20–2000 Hz |
| M6-08 | S1/S2, chu kỳ phổi, raw/WAV, SNR từng band, handling noise |
| M6-09 | Review uncertainty, ease of use, công suất, chi phí, chọn geometry demo |

Giữ mode diaphragm, lực/vị trí, tube/source/gain/environment; AB/BA xen kẽ và ≥3 lần nếu đủ mẫu. Loa thường chưa đủ 20 Hz, reference thiếu dải thì BLOCKED tại điểm thiếu. Lưu raw native hai nhánh riêng, gain/calibration, timestamp, marker, ADC delay, sequence, clipping, drop; dữ liệu có quyền sử dụng. SNR P_ON > P_OFF > 0, cùng filter/gain/time; không lấy SNR A-weighted datasheet làm SNR âm tim. Không bịa HARDWARE_TEST.

## 11. Phân công theo wave

| Wave | Profile | Output/dependency |
|---|---|---|
| M-W0 | Claude + default | Audit, V2 regression, ADR và task graph |
| M-W1 | A | Source/ICD cơ khí, G0/sourcing/CAD reuse/license |
| M-W1 | E | Concept A/B, builder V3 kế thừa V2 |
| M-W1 | C + D | Dual ICD/clock/power/firmware feasibility, interface input |
| M-W2 | E | Build 3 assembly, verify/negative controls, export/render |
| M-W2 | B | Acoustic model từ L/A/V CAD, sensitivity |
| M-W3 | A + E | Review hình học/export/print, phiếu G0/coupon/RFQ |
| M-W3 | C + D | Review chéo interface và regression, delta cho kỹ sư |
| M-W4 | Claude | Tích hợp, preview package, báo cáo và blocker |
| M-W5 | Owner + kỹ sư/xưởng | G0, coupon, cập nhật CAD, in |
| M-W6 | Owner + coordinator | Phantom, update handoff, chọn geometry |

Dùng worktree riêng, không để A/E hoặc C/D ghi đè cùng source. Profile default kiểm độc lập số liệu. Không giả vờ worker đã chạy nếu không có tool. M-W0–4 thực thi ngay trong khả năng; M-W5–6 chờ evidence vật lý. B bị blocker điện không ngăn A hoặc CAD B preview.

## 12. Deliverables

```text
mechanical/adapter/
  README.md
  audit_baseline.md
  design_decisions.md
  task_graph.md
  interface_control.md
  concept_tradeoff.md
  parameters.csv
  adapter_v3_build.py
  adapter_v3.FCStd
  measurements_template.csv
  measurement_guide.md
  exports/preview/       # *_PROVISIONAL_PREVIEW.step/.stl theo part
  drawings/              # exploded, section, assembly, air-domain A-D/A-A/B
  coupons/
  acoustic_model/         # code, config, plots, CSV, assumptions
  mechanical_bom.csv
  assembly_guide.md
  print_specification.md
  print_shop_rfq.md
  acoustic_test_protocol.md
  verification_matrix.csv
  OPEN_ISSUES.md
  release_checklist.md
  manifest.json
reports/handoff/
  v3_mech_baseline.md
  v3_mech_cad.md
  v3_mech_acoustics.md
  v3_mech_dual_icd.md
  v3_mech_integration.md
```

Cập nhật mechanical README, architecture, decision register, ICD 08/11, task graph, open issues, release checklist, traceability và trạng thái thực tế. Dùng V3 docs riêng nếu phù hợp, link superseded scope từ V2, giữ hướng dẫn legacy an toàn. Theo output contract repo, run mới lưu command, versions, commit/sha, source hashes, tham số, raw/log/results, plot và reviewer. Kiểm LFS/.gitignore, không commit toolchain hoặc dữ liệu nhạy cảm.

## 13. Gate và tiêu chí dừng

| Gate | Điều kiện đạt | Khi thiếu |
|---|---|---|
| MG0 | Audit và regression có evidence | BLOCKED_TOOL nếu tool thiếu |
| MG1 | ADR, A/B cùng main concept, 2 harness, dual ICD review | CONDITIONAL_ELECTRICAL |
| MG2 | CAD 3 assembly, kiểm geometry/guard, exports và hình | CAD_PREVIEW_READY khi đạt, không phải PRINT_READY |
| MG3 | Model A/B traceable, uncertainty, review | MODEL_SIM/BLOCKED_MODEL |
| MG4 | G0 số đo thật, xác nhận carrier/interface | PENDING_HARDWARE |
| MG5 | Coupon thật đạt fit, thành/lỗ/gioăng | PENDING_COUPON |
| MG6 | CAD cập nhật G0/coupon, slicer và xưởng xác nhận | PRINT_READY_FOR_PROTOTYPE khi đủ |
| MG7 | Lắp/rò/phantom đo thật, B điện qua gate | PENDING_HARDWARE |
| MG8 | Kỹ sư nhận hồ sơ và phiếu 16 | HANDOFF_DRAFT nếu chưa ký |

Mỗi gate có evidence path, kết quả, scope, reviewer. TOOL_CHECK ≠ MODEL_SIM ≠ FIRMWARE_BUILD ≠ HARDWARE_TEST. Không gọi ACOUSTIC_VALIDATED, PRINT_READY hay MANUFACTURING_READY thiếu chứng cứ. HANDOFF_READY theo định nghĩa repo, cần kỹ sư xác nhận.

**Sau M-W4, trả một gói preview thực sự và báo cáo ngắn:**
1. Những phần tái sử dụng và artifact mới, file mở trước.
2. Hình A-D/A-A/B từ CAD, kết quả kiểm geometry/model.
3. Delta main PCB để B hoạt động, blocker chưa giải quyết; không nói chỉ sửa cơ khí nếu ICD hiện tại chưa đáp ứng.
4. Danh sách linh kiện/vật tư cần mua và phiếu G0 cần điền.
5. File gửi xưởng hỏi giá và file chưa được đặt in. Kiểm BOM lắp máy đúng 01 INMP441 + 01 ICS-40730, không cộng dồn theo các cấu hình CAD.
6. Quyết định cần owner/giảng viên/kỹ sư duyệt và bước tiếp theo ngắn nhất.

Không hỏi lại việc dùng hai mic hoặc A+B. Không mở rộng full enclosure. Hãy bắt đầu M-W0, thực thi các phần không phụ thuộc ngay, tạo artifact thực, giữ mọi FAIL và ghi rõ điều kiện chưa kiểm chứng.
