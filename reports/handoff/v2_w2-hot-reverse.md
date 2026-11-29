# Bàn giao V2 · w2-hot-reverse · D-V2-25

## Task ID / Branch / Commit

`w2-hot-reverse` · profile codex-C · branch `v2w/w2-hot-reverse` · ngày 29/11/2026 ICT.
Commit bàn giao: `git log -1 --format=%H -- reports/handoff/v2_w2-hot-reverse.md`.
Baseline trước thay đổi: `86d2d5838d7c2b8e546b7678cf0e9d0d9d1c076f`; hash từng input nằm trong manifest mỗi run.

## Goal

Định lượng lỗi cắm ngược J6 −5,00 V khi rail tại chân IC còn 4,90 V, với nguồn lab CC 30/100 mA có trở trong. So ba đề xuất: thêm Schottky nối tiếp Q2; thay Q2 bằng ideal diode LM66100; giữ Q2, thêm Zener và bleeder. **Chỉ đề xuất; không sửa schematic/BOM/quyết định.**

## Inputs and source revisions

- Đọc meta ở `E:/PROJECTS/ong_nghe_dien_tu/`: `AGENTS.md`, `STATUS.md`, `SESSION_STATE.md`, `Instruction/Session_Checklist.md`, `Instruction/Evidence_Integrity.md`. Đọc [master §§1–3, 10, 15–16](../../docs/design/MASTER_PROMPT_V2.md), [quyết định D15–D36, D-V2-16/24/25](../../decisions/DECISIONS.md), [output contract](../../docs/02_output_contract.md), [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md), [run trước](v2_w2-pwr-5v-sim.md) và [điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md).
- Kiểm netlist thực: J6.1 → F1 → Q2.3 (D), Q2.2 (S) → TP9/J7.8; Q2.1 qua R26 10 kΩ xuống GND; diode thân D → S. A1 có U2.8 MCP6022 và U3.3 PCM1808 cùng rail, U2.4/U3.2 về GND. Tụ trực tiếp 11,2 µF; VMID 47 µF qua divider 10 kΩ/10 kΩ. C10 hiện **10 µF/16 V** theo D-V2-22, không dùng kiểm chuỗi `10uF 10V` của runner lịch sử.
- Tái sử dụng nguyên [model Q2/tải/capacitance cũ](../../simulation/ltspice/power_v2/j6_5v_behavioral.inc), parser RAW/log và hàm hash/CSV trong `simulation/ltspice/tools/run.py`. Runner mới sinh riêng `j6_variant.inc` trong từng run; các deck 01–04 không đổi.

| Tài liệu hãng | Trang / dữ liệu dùng |
|---|---|
| [TI PCM1808 SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf), PDF local `PCM1808_SLES177B.pdf` | Tr. 4 §6.1: VCC −0,3…6,5 V; §6.3: hoạt động 4,5…5,5 V. Tr. 6: ICC 11 mA max ở điều kiện datasheet. Giới hạn dòng input ±10 mA **loại trừ chân nguồn**, không dùng làm giới hạn dòng VCC. |
| [Microchip MCP6022 DS20001685F](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf), PDF local `MCP6022_DS20001685F.pdf` | Tr. 3: VDD−VSS tối đa 7,0 V; **không ghi minimum nguồn −0,3 V**. Khoảng VSS−0,3…VDD+0,3 V là cho các I/O khác, không phải nguồn. Dòng output/supply ±30 mA là Abs Max; nguồn hoạt động 2,5…5,5 V, IQ 1,35 mA max/kênh. |
| [AOS AO3401A Rev.3.1](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf), PDF local `AO3401A.pdf` | Tr. 1–2: VGS ±12 V, RDS(on) max 60 mΩ tại −4,5 V/25 °C; 120 mΩ là độ nhạy nóng. Tr. 2: Ciss/Coss/Crss typ dùng lại proxy cũ. Không chứng nhận SOA từ năng lượng tính ở đây. |
| [Bourns MF-NSMF](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf), PDF local `Bourns_MF-NSMF_v2-w2-f1-select.pdf` | Tr. 1/3: MF-NSMF020X-2; giữ mốc D-V2-16: 3,5 Ω/25 °C, 5 Ω/60 °C. F1 chỉ là R cố định trong mô hình; không suy trip hoặc chịu xung. |
| [Vishay SS14, document 88746](https://www.vishay.com/docs/88746/ss12.pdf), PDF mới `SS14_Vishay_88746_hot_reverse.pdf` | Tr. 1: 40 V/1 A, SMA. Tr. 2: VF max 0,50 V tại 1 A/25 °C; rò max 0,2 mA ở điện áp chặn định mức/25 °C, 6 mA/100 °C. Tr. 3 Fig.3 là đường typ; **không bảo đảm VF=0,25 V hoặc rò 2 µA ở mọi mẫu/nhiệt**. |
| [TI LM66100 SLVSEZ8A](https://www.ti.com/lit/ds/symlink/lm66100.pdf), PDF mới `LM66100_SLVSEZ8A_hot_reverse.pdf` | Tr. 3: pin 1 VIN, 2 GND, 3 CE, 4 NC, 5 ST, 6 VOUT. Tr. 4: VIN Abs Max −6…6 V, VOUT/CE −0,3…6 V, operating VIN 1,5…5,5 V. Tr. 5: RON max 120 mΩ tại 5 V/toàn nhiệt, 140 mΩ tại 3,6 V; VOFF 0/35/80 mV min/typ/max; IRCB 0,5 A typ/1 A max; tOFF 2 µs **typ** với CL 100 nF/RL 1 kΩ. Tr. 9 Fig.13: **CE nối VOUT** để chặn dòng ngược. Tr. 13: CIN 1 µF là khuyến nghị thông thường. |
| [Vishay 1N4734A, document 85816 Rev.2.7](https://www.vishay.com/docs/85816/1n4728a.pdf), PDF mới `1N4734A_Vishay_85816_hot_reverse.pdf` | Tr. 1–2: Zener 5,6 V, tolerance ±5%, IZT 45 mA, ZZT 5 Ω max; proxy generic trong run không phải model MPN hãng. Cần đối chiếu hãng/lô thực trước chọn BOM. |

PDF mới lưu trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, kiểm `%PDF-`; file `.source.json` ghi URL, SHA256 và UTC truy cập. PDF nguồn đã được render để xem bảng. Snapshot listing HTML lưu đúng đuôi `.html` ở `references/upstream/hot_reverse_20261129/`; không lưu HTML thành PDF.

## Commands executed / tool versions

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
py -3.10 simulation/python/power_v2/hot_reverse.py --case baseline
py -3.10 simulation/python/power_v2/hot_reverse.py --case replay
py -3.10 E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231837Z_PWR_SIM05V_QA_review/audit.py
git diff --check
```

Runner gọi `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe -b -ascii PWR_SIM05V_05.cir` trong từng thư mục case. Phiên bản thực: LTspice 24.0.12.0, Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8, PyMuPDF 1.28.2; command đầy đủ trong manifest. Một thread, Gear, reltol 1e−5, abstol 1 pA, RAW không nén. `.nodeset` chỉ giúp tìm điểm làm việc, không ép trạng thái `.ic` lên tụ ký sinh.

## Artifacts and evidence paths

- [Entry point + tự kiểm](../../simulation/python/power_v2/hot_reverse.py), [deck mới PWR_SIM05V_05](../../simulation/ltspice/power_v2/PWR_SIM05V_05.cir).
- [Baseline cuối](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231729Z_PWR_SIM05V_05_baseline/manifest.json>) · [Replay cuối](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231729Z_PWR_SIM05V_05_replay/manifest.json>) · [QA cặp run](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231837Z_PWR_SIM05V_QA_review/manifest.json>).
- Mỗi run giữ snapshot runner, model biến thể, `.cir/.raw/.log`, console, waveform CSV, `summary.csv`, `metrics.csv`, bảng đối chứng và hình PNG 300 dpi/PDF vector một trang kèm bản render.
- Lượt khảo sát `20261128T230530Z_PWR_SIM05V_05_baseline` là **BLOCKED** do assertion kiểm C10 lịch sử (10 V) không còn khớp schematic 16 V. Lượt `20261128T230627Z_PWR_SIM05V_05_baseline` giữ nguyên **BLOCKED** và manifest phục hồi: proxy LM66100 khi đó thiếu nhánh khóa dưới dải hoạt động/cực âm, nên không dùng các số rail âm đó để kết luận về LM66100 thật.
- Run `20261128T230931Z_PWR_SIM05V_05_baseline` giữ **BLOCKED**: đối chứng số qua nhưng nhãn trục PDF vượt mép 1,736 point. Run `20261128T231548Z_PWR_SIM05V_05_baseline` ngắt để sửa lề, giữ manifest/raw. Sau sửa đã xem bản layout ở `20261128T231704Z_PWR_SIM05V_QA_layout`; hai run cuối chạy lại từ entry point với cùng source cuối.

## Results

**CONDITIONAL · MODEL_SIM.** CC 30 mA không tự loại xung do tụ đầu ra nguồn. Mỗi lượt **47 ca**, gồm 24 ca lỗi trên bốn topology, 16 ca đúng cực và 7 ca đối chứng/độ nhạy. Dòng âm nội IC thật vẫn **BLOCKED** cho dự đoán chính xác vì thiếu model clamp/đường 3V3 và tín hiệu; kết quả nhánh tải proxy được báo riêng, không biến thành số đo silicon.

Hai lượt cuối đều exit 0; **28 đối chứng số/lượt PASS**, giữ **21 metric FAIL/lượt** của control, chặn dòng Q2/Zener và headroom Schottky. [QA/checks.json](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T231837Z_PWR_SIM05V_QA_review/checks.json>) xác nhận **720 bản ghi hash input/output** khớp; mọi CSV, deck/model và PNG tương ứng trùng byte. Hai PDF một trang render trùng pixel, bbox nhãn trong trang; đã xem riêng cả hai bản render cuối.

### Q2 hiện hành: CC và tụ nguồn

F1 5 Ω, RON 120 mΩ, dây vòng 1 Ω, ESR nguồn 0,1 Ω; năng lượng là **tiêu tán proxy**, tích phân từ lúc cắm tới 20 ms.

| CC (mA) | COUT nguồn (µF) | Đỉnh ngược kênh Q2 (A) | VCC PCM1808 / VDD MCP6022 min (V) | E_Q2 (µJ) | E_F1 (µJ) | Rail <0 V / <−0,3 V (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0 | 0,03000 | +0,03564 | 3,10 | 5,57 | 0 / 0 |
| 30 | 10 | 1,59189 | +0,03537 | 6,89 | 207,80 | 0 / 0 |
| 30 | 100 | 1,59189 | +0,03515 | 17,03 | 294,73 | 0 / 0 |
| 100 | 0 | 0,10000 | +0,03531 | 5,92 | 23,02 | 0 / 0 |
| 100 | 10 | 1,59302 | +0,03534 | 7,71 | 214,66 | 0 / 0 |
| 100 | 100 | 1,59302 | +0,03514 | 17,15 | 295,61 | 0 / 0 |

Nhánh vòng CC luôn ≤30/100 mA trong từng ca. Khi có tụ nguồn, **I(J6)** peak khoảng 1,623/1,624 A và dòng kênh Q2 khoảng 1,592/1,593 A; phần còn lại gồm điện dung ký sinh. Khi COUT=0, runner bỏ hẳn tụ nguồn, không thay bằng tụ rất nhỏ gây spike số. I²t F1 tại 30 mA/100 µF là **5,89465×10⁻⁵ A²s**. R nguồn 2 Ω/COUT=0 vẫn cho đỉnh kênh gần 30 mA vì nguồn vào CC.

Trong sáu ca trên, dòng âm hai nhánh tải proxy PCM/MCP đều **0 A**; không có clamp IC được mô hình hóa ở các ca này. Rail sụt rồi Q2 tắt theo luật VSG giả định của model cũ, nên kết quả là **không phát hiện vi phạm −0,3 V trong model**, không phải bảo đảm chịu ngược. Ca ép kênh ON không clamp xuống **−4,996 V**, rail âm khoảng **18,501 ms**, dưới −0,3 V khoảng **18,388 ms** và còn âm ở cuối cửa sổ. Control có clamp giả/CC 100 mA xuống **−0,7985 V**, dòng âm mỗi nhánh **49,85 mA**, vượt Abs Max supply ±30 mA của MCP6022; xác nhận bộ phân tích phát hiện dòng chảy ngược, không dùng số đó để dự đoán silicon.

### Năng lượng của ba đề xuất, cùng CC 30 mA/COUT 100 µF

| Topology | Đỉnh ngược nhánh bảo vệ (A) | E_Q2 / phần tử thay Q2 (µJ) | E_F1 (µJ) | Ý nghĩa |
|---|---:|---:|---:|---|
| Q2 hiện hành | 1,59189 | 17,027 | 294,732 | FAIL chặn ngược khi tụ còn điện |
| Q2 + Schottky | 0,000001979 | 0,0385 | <0,001 | Rò proxy; E_Q2 không cộng nhiệt diode nối tiếp |
| LM66100 proxy, trễ 2 µs | 1,59189 | 0,716 | 24,546 | Peak không bị loại; proxy ngắt giảm năng lượng |
| Q2 + Zener + 1 kΩ | 1,59189 | 16,998 | 294,126 | FAIL sửa đường dẫn ngược |

Tăng trễ ideal proxy từ 2 lên 20 µs làm năng lượng phần tử tăng **0,716 → 4,597 µJ**, E_F1 **24,546 → 186,955 µJ**. Đây là khảo sát độ nhạy, không phải tolerance hoặc giá trị worst-case LM66100. Tại CC nhỏ/COUT=0, sụt trên RON có thể chưa đạt VOFF; rail có thể xả đáng kể trước khi nhánh khóa VIN thấp giả định tác động. Không mặc định ideal diode giữ nguyên rail khi đầu vào bị đảo.

### Điều kiện và cách tính

- Nguồn đảo cực đặt −5,00 V, R nguồn 0,2 Ω (thêm đối chứng 2 Ω), CC 30/100 mA tức thời, một quadrant. Tụ đầu ra nguồn 0/10/100 µF, ESR 0,1 Ω; nằm ngoài vòng CC. Nguồn thật chưa biết COUT/ESR/băng thông hoặc mạch chống dòng ngược: các giá trị là **DESIGN_ASSUMPTION**.
- Tham số `VIN` của deck chỉ dùng cho ca đúng cực; ca lỗi giữ nguồn đảo cực cố định −5,00 V và nguồn nạp rail riêng 4,90 V.
- Nạp rail 4,90 V, VMID 2,45 V bằng nguồn riêng, tháo nguồn nạp trước khi nối J6 ở 120 µs. Đo rail ngay trước cắm; không áp `.ic` lên các node ký sinh. Dây vòng 1 Ω chia hai phía, F1 5 Ω và Q2 120 mΩ là góc chính; đúng cực thêm F1 3,5 Ω/Q2 60 mΩ. Xung tải 1 ms từ khoảng 14,2 lên 20 mA.
- PCM1808 và MCP6022 chung `ana`, nên cùng điện áp nguồn trong model. `BPCM` 11 mA, `BMCP` 2,7 mA giảm theo rail dưới 2,5 V và bằng 0 khi âm; đây là tải thuận, **không phải model clamp IC**. Hai control ép kênh ON có/không clamp 10 Ω ở −0,3 V kiểm detector điện áp/dòng; không dùng clamp đó như dữ liệu IC.
- `negative_ms = ∫1[Vana<0]dt`; `below_abs_ms = ∫1[Vana<−0,3]dt`, nội suy giao ngưỡng. Cửa sổ lỗi đến 20 ms, không suy thời gian ngoài cửa sổ. E_F1 = ∫I_F1²·R_F1 dt; I²t xuất riêng. E_Q2 = ∫V_DS·(I_kênh+I_diode)dt; với phương án thay Q2, cột cùng tên là năng lượng proxy phần tử bảo vệ mới. Không suy độ bền/trip/nhiệt từ các tích phân này.
- Schottky đặt **sau Q2, trước dây ra A1**; proxy VF=0,25/0,50 V, Rs=50 mΩ, rò tương đương R 5 MΩ. Dòng ngược Q2 có thể gồm xả tụ ký sinh phía trước diode; dùng riêng dòng qua `BSER` để đánh giá nhánh được bảo vệ.
- LM66100 thay Q2, **CE=VOUT**, RON 120 mΩ, hysteresis typ ON khi VIN−VOUT >150 mV/OFF khi <−35 mV, trễ thuần 2 µs; thêm độ nhạy 20 µs. Bắt đầu ON là tình huống bất lợi khi rail còn điện. Khóa khi VIN<1,5 V là **giả định ngoài dải hoạt động**, không phải UVLO hãng công bố. RON tại 4,75 V, rò tại VOUT−VIN gần 10 V, RPP/đáp ứng thật khi thiếu nguồn và max tOFF chưa được bảo đảm bởi proxy này.
- Zener generic 5,6 V (cathode về rail, anode GND) + 1 kΩ từ rail xuống GND giữ Q2. Zener thuận không bảo đảm kẹp trên −0,3 V; cả Zener lẫn bleeder không cắt đường dẫn ngược Q2 lúc rail đang 4,9 V. Bleeder tiêu thụ khoảng 25 mW tại 5 V, tăng gần 5 mA tải liên tục.
- Xả thụ động: khi tháo J6 và tắt toàn bộ tải IC, giải hệ hai tụ 11,2/47 µF với R4/R5 10 kΩ và bleeder 1 kΩ, từ 4,90/2,45 V. Rail xuống 0,30 V sau **39,689 ms** (`bleeder.csv`). Không rút thành quy tắc chờ 40 ms cho phần cứng: dung sai, backfeed hoặc nguồn còn nối làm kết quả thay đổi; phải đo xác nhận đã xả.

### So ba phương án và nguồn mua

| Phương án | Chặn ngược | 5V_ANA min ở nguồn 4,75 V | BOM / giá quan sát | Mua được / trạng thái |
|---|---|---|---|---|
| Thêm Schottky SS14 | Chặn đường từ tụ A1 về J6; leakage/nhiệt cần đo | **4,373 V** (F1 5 Ω); **4,404 V** (3,5 Ω), VF=0,25 V: **FAIL**. VF=0,50 V/F1 5 Ω: **4,123 V** | Thêm 1 diode SMA; listing SS14 generic 3.000đ/gói 10, khoảng 300đ/con | [IC Đây Rồi](https://icdayroi.com/ss14) có trang/giỏ hàng; hãng/suffix không xác định, không đồng nhất với Vishay. **PENDING_PROCUREMENT** |
| LM66100DCKR thay Q2 | Chặn sau thời gian đáp ứng; không chặn ngay đỉnh xung; cần xác nhận dưới dải nguồn | **4,624 V** (F1 5 Ω); **4,654 V** (3,5 Ω), đúng cực | 1 IC SC-70-6 thay Q2 + CIN 1 µF, tụ output hiện có; snapshot **0,2007 USD/con, MOQ 5**, chưa gồm tụ/ship/thuế | [LCSC C2869734](https://www.lcsc.com/product-detail/power-distribution-switches_texas-instruments-lm66100dckr_C2869734.html): HTML trả stockNumber **44.235** khi truy cập, là kho quốc tế, cần owner duyệt ngoại lệ; chưa xác nhận nguồn nội địa trong các truy vấn Hshop/IC Đây Rồi/Thế Giới IC. **PENDING_PROCUREMENT** |
| Giữ Q2 + Zener 5,6 V + bleeder 1 kΩ | **Không** sửa cơ chế dẫn ngược lúc tụ còn điện | **4,595 V** (F1 5 Ω); **4,633 V** (3,5 Ω), đúng cực | Thêm 1 Zener + 1 R. Listing 1N4734 5,6 V: 3.000đ/gói 10; giá R và hãng/lô chưa xác minh | [Danh mục Zener IC Đây Rồi](https://icdayroi.com/zener); generic 1N4734 khác exact Vishay 1N4734A. **PENDING_PROCUREMENT** |

Giá/tồn là snapshot truy cập 29/11/2026 ICT, không phải báo giá hoặc cam kết giao. Snapshot HTML/JSON và hash đi kèm QA; không mua hàng, không tự thêm vào BOM chung.

## Scope of evidence

**MODEL_SIM** cho LTspice/Python; **DESIGN_ASSUMPTION** cho CC động học lý tưởng, COUT/ESR, R nóng, tải và proxy ứng viên. PASS chỉ áp dụng đối chứng số và ngưỡng ghi trong CSV. Không có bằng chứng bench/phantom, SOA/trip hoặc an toàn IC thật. Nguồn mua **PENDING_PROCUREMENT**, kiểm phần cứng **PENDING_HARDWARE**.

## Limitations / assumptions

Ngoài các giới hạn tại bảng/cách tính: chưa có ESR/ESL tụ A1, inductance dây, bounce, diode recovery, quá áp inductive, F1 tự nóng/trip, Q2 SOA/nhiệt, CC có độ trễ, output-disable thực, chassis/earth của nguồn, CIN 1 µF cục bộ của LM66100, clamp IC, VREF nội PCM1808 hoặc backfeed từ 3V3/I²S/USB. Dòng 1,592 A là ca F1 5 Ω/dây 1 Ω đã khai báo, **không phải bound đỉnh ở F1/dây nhỏ hơn**. Thời gian rail âm 0 trong proxy không chứng minh không hỏng IC. Không gán giới hạn nguồn −0,3 V của PCM1808 cho MCP6022; ±30 mA Abs Max MCP6022 không phải dòng an toàn để cố tình cấp ngược.

## Impact on V1 and shared interface

Chỉ thêm source mô phỏng, handoff và một mục D-V2-25 ở `14_OPEN_ISSUES.md`. Schematic/BOM/firmware/net giao diện không đổi. D31 digital dừng <4,0 V, D32 160k/51k, D35 RC + brownout 2,98 V và D36 chờ 30 ms giữ nguyên; supervisor rời là HISTORY. Không push, đổi branch, sửa worktree khác, PCB layout/Gerber, APP/BLE hoặc mua hàng. Chưa chạy lại firmware/ERC vì không sửa các nguồn đó.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp số:** giữ D-V2-25 mở. CC 30 mA là điều kiện bench cần thiết nhưng không bảo đảm chặn xung từ tụ nguồn. Ưu tiên kỹ sư đánh giá LM66100 với CE=VOUT nếu duyệt được nguồn mua, kèm model/trace hot-reverse, max phản ứng, leakage ở chênh gần 10 V, CIN 1 µF và phần tử chịu xung. Đây là ứng viên **CONDITIONAL**, chưa chốt BOM. Schottky là phương án fixture dễ mua nếu giới hạn nguồn đúng 5,00 V và đo xác nhận VCC dưới tải luôn ≥4,50 V; không chấp nhận mặc định toàn dải 4,75 V. Không dùng riêng Zener + bleeder để đóng lỗi chặn ngược.

Trước thử A1: xác định model nguồn lab, COUT/ESR/thời gian CC, xác minh CC bằng tải giả khi tháo cartridge. Kiểm cực/khóa cơ khí/nhãn dây D-V2-18, tắt nguồn, xả và **đo xác nhận rail đã hết điện** trước khi thay dây. Chỉ khảo sát lỗi đảo cực trên fixture/tải giả có kiểm soát; kỹ sư xác nhận phương án cuối bằng trace J6/TP9/VCC/VGS/dòng và nhiệt, kể cả trường hợp 3V3/clock còn nguồn.

## Tự kiểm

| Dòng spec / khả năng sai | Kiểm và giới hạn |
|---|---|
| Quy tắc §§1–3, 15–16; phạm vi và V1 | Đọc nguồn hiện hành, kiểm branch/status/diff; chỉ file được giao, không nâng mức bằng chứng. |
| CC 30/100 mA + trở trong + rail còn 4,9 V | Ma trận COUT 0/10/100 µF; assertion precharge và dòng nhánh CC; không nhầm dòng tụ với dòng vòng CC. |
| Có thể nhầm chiều Q2 hoặc chân IC | Assertion netlist D/S/G/J6/J7, cả hai chân tụ/nguồn/GND và VMID; đối chiếu AOS tr.1–2, TI tr.4/19, Microchip tr.1/3. |
| Có thể áp sai Abs Max | Xem bảng PDF PCM1808 tr.4 và MCP6022 tr.3; đánh dấu thiếu minimum nguồn MCP6022, phân biệt dòng input với supply. |
| Có thể nhầm peak displacement với dòng kênh | Lưu riêng I(VJ6), I(BCC), I(BQ2), I(DBODY), I(BSER); peak thuần R 1,591384 A so LT 1,591894 A, lệch **0,0321%**, dưới ngưỡng 2%. |
| Có thể sai bước thời gian/tích phân năng lượng | Giảm maxstep 2→1 µs ở Q2/ideal: delta rail tối đa **4,47 nV**, năng lượng tương đối tối đa **0,002604%** (ngưỡng 2%). ∫I_C dt so C·ΔV lệch tối đa **0,00969%** (ngưỡng 0,5%). |
| Có thể ngưỡng âm/nhánh dòng không được kiểm | Control ép kênh ON gây rail <−0,3 V; control clamp giả gây dòng âm rõ rệt. Giữ FAIL, không dùng như model IC. |
| Có thể bỏ qua headroom của phương án sửa | Mỗi phương án chạy đúng cực 4,75/5,00 V, F1 3,5/5 Ω và tải xung; 17 đối chứng KVL Python lệch tối đa **0,01175 mV**, dưới ngưỡng 2 mV; giữ VF=0,50 V FAIL. |
| Có thể coi LM66100 như diode ngắt tức thời | Xem tr.5/9, CE=VOUT; Schmitt + trễ, độ nhạy 20 µs; khóa dưới 1,5 V ghi giả định, không gán bảo đảm IC. |
| Có thể nhầm listing với exact MPN sẵn mua | Lưu HTML và ngày/hash; SS14/Zener generic chưa hãng, LCSC ngoại lệ; không tuyên bố nguồn nội địa đã đạt gate. |
| Tái lập và hình từng trang | Hai run 47 ca exit 0; QA 720 bản ghi hash khớp, CSV/deck/model/PNG trùng byte; PDF mỗi run một trang, render trùng pixel, nhãn không vượt trang. Đã tự xem cả hai trang render cuối; giữ các run BLOCKED trước đó. |
