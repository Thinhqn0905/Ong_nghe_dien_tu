# Delta điện tối thiểu giao kỹ sư — M-W1

**M-W2 · CONDITIONAL_ELECTRICAL. GPIO21/pad23 DIN_ANA vẫn chốt D-V3M-10 (codex-D), chờ kỹ sư duyệt; GPIO6 DIN_DIG.** Đã sửa duy nhất source main hiện hành `stethoscope_v1` theo D-V3M-06/07; không tạo main thứ hai, không sửa A1/firmware. [Handoff M-W2](../../../reports/handoff/v3_m2-sch-dual.md) ghi ERC/netlist/PDF/regression; không là bằng chứng sản xuất hoặc đo phần cứng. Điểm vào: [dual_icd.md](dual_icd.md), [pin_resource.md](pin_resource.md), [power_dual.md](power_dual.md); [reference máy đọc](dual_reference.json), [checker](check_dual.py).

E01–E05/E09 đã phản ánh trong schematic: J7.6 → MAIN.R28.2 / R28.1 → U1.23 và TP10; R28 0 Ω/0603/0603WAF0000T5E. `DIN_ANA_GPIO=21` là hằng chọn chân trong generator; checker giữ pad23 độc lập để bắt lỗi, đổi chân phải cập nhật ICD/checker sau M-W3. J2 đổi XH6P theo E03; fan-out giữ R2/R3 chung trước điểm rẽ, chưa thêm R nhánh khi không có trace. Các hàng E06–E10 vẫn cần review hệ/firmware/bench; không coi schematic PASS đóng MG4/MG7.

## 1. Việc bắt buộc trên main revision mới

| ID | Delta tối thiểu | Kiểm kỹ sư cần làm trước khi freeze |
|---|---|---|
| E01 | Tách J7.6 khỏi I2S_SD/U1.6/J2.5; nối DIN_ANA từ J7.6 tới U1.23 (GPIO21), thêm TP riêng | Netlist chứng minh không nối hai output; pad23 hết NC đúng chủ đích, không lẫn GPIO17/U1.10 UART1 |
| E02 | Giữ J2.5/U1.6 là DIN_DIG, R4 100 kΩ và TP7 trên nhánh digital | Chỉ INMP441 phát net này; không còn R4 tải DIN_ANA |
| E03 | J2 đổi thành J_DIG XH6P B6B-XH-A(LF)(SN), XHP-6; J7 giữ J_ANA XH8P B8B-XH-A(LF)(SN), XHP-8 | J2 cũ header2,54 mm không drop-in XH2,50 mm; footprint/pin1/bao/lực giữ/MPN theo mẫu |
| E04 | J_ANA ↔ A1.J1 giữ1:1; pin8=5V_ANA, pin3=BCLK3,3 V | Continuity/cách ly cả8 dây và điện áp từng hốc rời; hai mặt ghép phản chiếu |
| E05 | Một nguồn BCLK GPIO4/WS GPIO5 fan-out trên main tới hai cổng; MCLK GPIO8/R27 chỉ tới A1 | R2/R3/R27 0 Ω giữ; trace tại cả hai tải quyết định22/33 Ω hoặc sửa damping; không hai driver clock |
| E06 | Giữ A1 tại cartridge, gain10×, PCM1808 slave000, DOUT qua R28; INMP441 slot trái | Không nhân đôi A1/mic, không sửa chestpiece; raw native riêng, không SD Y |
| E07 | B chọn stream bằng phần mềm, cả hai nhánh vẫn có nguồn | Không thêm gating; kiểm boot/reset/stop và mất rail/backfeed trước dual |
| E08 | Giữ FT-2R, J6/F1/Q2, CH2 30 mA; rà tải3V3 DUAL và return hai harness | Đo inrush/DC/peak/nhiệt/rail; chốt reverse-current D-V2-25/26 riêng, không dùng CC làm bảo vệ ngược |
| E09 | Nhãn revision main và harness, pin1, hai bó riêng/strain relief, TP DIN_ANA | Phích ngoài khoang âm, không nhét14 dây vào khe7 mm; giao bao connector cho gói cơ khí |
| E10 | Profile main V3 analog GPIO21, legacy V2 analog GPIO6 | codex-D thực hiện build/hồi quy và xác nhận matrix common-clock; kỹ sư ký pin map cùng SHA firmware/main |

Không cần thêm nguồn clock, mux dữ liệu, load switch hoặc buffer mặc định. Nếu kết quả scope/SDK buộc thay kiến trúc thì ghi câu hỏi owner, không tự chốt hai clock độc lập. Lõi nguồn/reset/VBAT/USB/UART và A1 giữ theo quyết định hiện hành; **pin analog/dual chưa được chốt**.

## 2. Topology và contract review W3

Reference JSON mô tả **đề xuất logic**, không thay netlist KiCad/ERC. Checker M-W2 đối chiếu bảng connector, netlist V3 lưu trong repo (hai DIN/R28/TP10/fan-out), các ứng viên còn NC, nguồn clock/reference, budget và ca lỗi có chủ đích. `verify.py --case v3_dual` kiểm ERC/netlist sinh mới; kỹ sư vẫn phải duyệt trước fabrication.

Codex-D cần chứng minh một master phát GPIO4/5/8, RX thứ hai input-only nhận lại GPIO4/5 qua matrix và DIN GPIO21; init/enable/disable không chuyển GPIO4/5 sang input-only hoặc ghi output thứ hai. Khi B chọn DIGITAL_ONLY nhưng analog còn gắn, giữ A1 đủ hai rail; khi chọn ANALOG_ONLY vẫn cấp INMP441 vì WS/SCK chung còn chạy. ADC và mic có group delay khác nhau; clock chung chưa chứng minh alignment tuyệt đối. Phải lưu epoch/counter/timestamp/drop/overflow/native24-bit riêng và đo marker/ADC delay/drift. Trên main V2 cũ chỉ thử một cartridge.

Payload hai PCM16@16k=64.000 B/s; raw hai int32@16k=128.000 B/s chưa header, cao hơn UART921600 8N1 lý tưởng92.160 B/s. Gói firmware quyết transport khả thi, ghi giới hạn; không hứa dual raw qua UART cũ. Stream software và transport không được làm clock master dừng trong lúc nhánh khác còn capture.

## 3. Checklist theo từng yêu cầu và nguồn

| Yêu cầu | Căn cứ / trang-bảng | Artifact / kết quả trong gói |
|---|---|---|
| §0–3, §13; baseline và quyết định thắng prompt | MASTER_PROMPT_MECH_V3; D-V3M-01…03 | B chỉ trên main mới; V2 không đổi; MG1 CONDITIONAL_ELECTRICAL |
| §1 đúng02 mic, cùng bộ A/B | D-V3M-02 | Reference sensor_count INMP441=1, ICS-40730=1; không BOM cộng dồn |
| §6.1 J_DIG6P/J_ANA8P, pin/net/chiều/mức | ICD08 draft6, main netlist; JST tr.2/4/5 | Bảng14 chân, analog1:1, pin8/pin3 và J2 footprint delta rõ |
| §6.1 connector exact, chống nhầm, mua VN | JST tr.1/3–5; listing IC Đây Rồi | Exact MPN đề xuất; generic VN không chứng minh JST, PENDING_PROCUREMENT |
| §6.2 pin map/loại xung đột | WROOM v1.8 tr.11–12 Bảng3-1, §4; D28 | GPIO21/pad23 PROVISIONAL và toàn bộ ứng viên/nhóm loại |
| §6.3 clock master/slave, tải/R/ringing | TI tr.7 §6.6, tr.16 Bảng2/3; INMP441 tr.5/11 | Một master, ratio256:64:1; sweep RC có giới hạn; scope PENDING_HARDWARE |
| §6.3 init/start/stop và GPIO matrix | ESP-IDF6.1.1, capture_backend V2 | Đầu vào W3 cho codex-D; không claim FIRMWARE_BUILD dual ở gói này |
| §6.5 stream/power gating | INMP441 tr.10/11; TI tr.4 §6.1 | Giữ cấp hai nhánh trong B; không giả định Ioff/high-Z khi mất nguồn |
| §6.6 DC/peak/inrush/nhiệt | WROOM tr.27–29; INMP441 tr.4; ICS tr.3; MCP tr.3; TI tr.6; AP2112 tr.3/8 | power_dual §1–2; checker tính lại, measured chưa có |
| §6.6 FT-2R30 mA, reverse-current | D-V2-25/26, FT-2Rr2 | FAIL giữ nguyên; CC không chặn tụ nguồn, LM66100 chưa duyệt |
| §6.6 ripple/return/pin analog | TI tr.21 §9/10; PWR_SIM02/03 V2 | power_dual §4; chưa freeze pin/threshold analog/dual |
| §6.7 reference kiểm bằng script | dual_reference.json / main V3+A1 netlist | TOOL_CHECK logic, netlist, negative controls; ERC riêng ở verify.py |
| §6.10 cross-review và delta kỹ sư | Task graph M-W3 C↔D | E01–E10; W3 review PENDING, không giả chữ ký/đã review |

## 4. Mâu thuẫn, giới hạn và điều kiện đóng

Prompt yêu cầu reuse J2 và connector chống nhầm: J2 **V2** là header trần2,54 mm, M-W2 reuse ref/pinout/net và đổi sang JST XH6P2,50 mm. M-W0/ICD V2 ghi main30net nhưng baseline V2 thực có **31net**, gồm MCLK_MCU/MCLK tách bởi R27. Main V3 hiện hành có **33net** sau thêm DIN_ANA/DIN_ANA_MCU; A1 vẫn21net. Dùng file đã hash làm căn cứ; legacy V2 được tái tạo bằng case v2_main, chỉ các bảng handoff08/10/11 được bổ sung V3 trong phạm vi M-W2.

Quy tắc meta repo chính còn mô tả baseline một INMP441 và electret nếu G2; D-V2-01/D-V3M-02 và brief owner hiện hành quy định đúng INMP441+ICS-40730, nên gói này theo quyết định mới. Meta yêu cầu cập nhật STATUS/SESSION_STATE cuối phiên nhưng brief chỉ cho đọc meta repo chính; trạng thái được ghi trong handoff, không sửa meta. Spec tổng có thuật ngữ gate in mạnh hơn; gói này chỉ dùng trạng thái evidence cho phép trong brief.

Đóng MG1 điện cần kỹ sư duyệt GPIO21/connector/reference net mới; W3 C↔D đối chiếu code build thật; đo rail/clock/DIN/sequencing và reverse-current theo gate riêng. Mua đúng connector và ICS/carrier chưa xong; không tuyên bố board V2 hỗ trợ dual hay analog độc lập chạy pin. Xem câu hỏi owner và tự kiểm ở [handoff](../../../reports/handoff/v3_m1-dual-icd.md).

## 5. Tái lập kiểm tra

Từ gốc worktree, mỗi lần chạy tạo run UTC mới ở repo chính:

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 docs/design/electrical/check_dual.py
```

Checker chỉ đọc source/docs/reference và ghi run/manifest (command, version, commit, input hashes, parameters, actual/expected, negative controls). Chạy lại entry point rồi so results/metrics; giữ ca FAIL có chủ đích. Không cần FreeCAD/MATLAB/IDF cho kiểm tài liệu điện; không gọi những tool này để tạo bằng chứng dual giả.
