# SIM01–SIM05 · Wave 1

Một entry point: `python simulation/ltspice/tools/run.py <SIM01|SIM02|SIM03|SIM04|SIM05|SMOKE|all|self-check>`.
Chạy `self-check`, rồi `all` để chạy smoke → SIM02 → SIM01 → SIM03 → SIM04 → SIM05.
Python dùng numpy/scipy/matplotlib đã cài, không thêm dependency. Không cần MATLAB cho gói này.

Executable đã kiểm tra: `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`, FileVersion 24.0.12.0.
Registry cũ `D:/AnalogDesign/LTspice.exe` không đúng. Help cục bộ `LTspiceHelp/commandlineswitches.htm`
ghi `-b` chạy batch và `-ascii` xuất raw text; smoke thực thi xác nhận cả hai cờ.
Parser chỉ nhận ASCII raw một analysis, không `.step`; mỗi corner là một `.cir` riêng.
Log AC có magnitude dB/phase0 được chuyển sang đơn vị tuyến tính; đọc UTF-8/UTF-16 hoặc ANSI cp1252.
Log có lỗi solver/netlist bị từ chối kể cả khi LTspice trả exit0 và vẫn có `.meas`.
Kiểm tra đủ điểm, số biến, index, finite, trục tăng và đủ tên `.meas`; thiếu dữ liệu phải báo lỗi.

Mỗi SIM tạo thư mục mới trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`, không ghi đè.
`cases.json` ánh xạ case → tham số SI; `.cir` là đầu vào thực thi đã chốt của case.
`.raw/.log` giữ nguyên; `caseNNN.csv` lấy raw đầy đủ (AC có cột real/imag).
`metrics.csv` ghi số `.meas` và chỉ số trích raw, có unit, source_file và evidence_level.
`RECORDED` chỉ là số ghi nhận, chưa có tiêu chí độc lập để kết luận PASS.
`COMPLETED_WITH_FAILURES` nghĩa chạy đủ nhưng có corner vi phạm tiêu chí, không che kết quả FAIL.
`manifest.json` hash inputs/outputs, command, tool version, source commit, giả định và giới hạn.
Không hash chính manifest vào chính nó. `run_snapshot.py`/`model_notes.md` giữ phiên bản code/tài liệu lúc chạy.

## Nguồn và ánh xạ tham số

PDF đọc từ repo chính, không sao chép thư mục references vào worktree. Trang là trang PDF (trùng số in).
Hash PDF trong manifest là định danh bản đã dùng; không lấy giá trị từ phiên bản web thay cho PDF.
Không dùng code upstream hoặc model vendor. Code trong gói do worker viết mới.

| Tham số | Giá trị / ánh xạ | Nguồn và điều kiện | Mức |
|---|---|---|---|
| AP2112 Vref | 3.3 V | AP2112 DS39724 Rev.2-2, June 2017, tr.8 bảng AP2112-3.3, VIN=4.3V, 1–30mA, TA=25°C; accuracy ±1.5% không được sweep trong Wave 1 | SOURCE_REPORTED |
| Dropout | 5/8 mV @10mA, 125/200mV @300mA, 250/400mV @600mA (typ/max) | AP2112 tr.8, bảng Electrical Characteristics | SOURCE_REPORTED |
| RDROP | 0.25/0.6 hoặc 0.4/0.6 Ω; dropout = I×RDROP | Nội suy tuyến tính từ mốc 600mA; khớp mốc 300mA, không khớp chính xác 10mA; không phải curve hãng | DERIVED |
| Rloop | 3.3×0.002 = 0.0066 Ω | Từ load regulation typ 0.2%/A, AP2112 tr.8 (1–600mA, VIN=4.3V). Dùng slope tĩnh, không thay thế vòng điều khiển | DERIVED |
| IQ | 55µA | AP2112 tr.8, no-load, VIN=4.3V, TA=25°C; model giữ cố định mọi VIN | SOURCE_REPORTED / giả định ngoài điều kiện |
| Dòng bảo đảm | 600mA min | AP2112 tr.8; không phải ngưỡng limiter | SOURCE_REPORTED |
| ILIM | 650mA hard clamp | Giả định mô hình; datasheet không cho ngưỡng hard clamp. Không đồng nhất với 600mA rating hoặc 50mA short foldback | MODEL ASSUMPTION |
| Cout | 1µF và 10µF hiệu dụng | AP2112 tr.1–2: stable with 1µF, X7R/X5R; 10µF từ đề bài §6.4 | SOURCE_REPORTED / cấu hình |
| ESR | 0.02/0.1 Ω; 100nF ESR=0.02 Ω | Giả định khảo sát, chưa có MPN/tài liệu tụ. C 1µF là corner derating giả định của tụ danh định 10µF | MODEL ASSUMPTION |
| EN R/C | 10kΩ / 1µF | ESP32-S3-WROOM-1 & -1U datasheet v1.8, tr.41; R ±1%, C ±20% theo task, bias 0.5/1 khảo sát | SOURCE_REPORTED / task / giả định |
| EN low/high | 0.25×VDD / 0.75×VDD | WROOM v1.8 tr.28, tiếp bảng 6-3: VIL_nRST max, VIH_nRST min; tại VDD=3.3V là 0.825/2.475V. Đây là biên bảo đảm, không phải một ngưỡng chuyển cố định | SOURCE_REPORTED |
| tSTBL, tRST | ≥50µs | WROOM v1.8 tr.16 bảng 4-6, Fig.4-2 (mốc rail 2.8V); module vẫn phải đạt operating supply 3.0–3.6V, tr.27 bảng 6-2 | SOURCE_REPORTED |
| RESET switch | Ron=10Ω, Roff=1TΩ, bấm khoảng120–125ms, cạnh1µs | Giả định contact sạch; không mô phỏng bounce/leakage/ESD | MODEL ASSUMPTION |

Hướng dẫn hãng đối chiếu thêm: [Espressif Schematic Checklist, Chip Power-up and Reset Timing](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing)
(đọc 2026-11-28): RC cần phù hợp nguồn thực, có cảnh báo ramp chậm. Ngưỡng/timing dùng PDF đã hash.

## SIM01 — mô hình LDO

`Ipass = clamp(min((3.3−Vout)/0.0066, (Vin−Vout)/RDROP), 0, 0.65)` A,
dòng lấy trực tiếp từ input sang output; thêm IQ=55µA. Model không hút ngược.
Rbleed100MΩ là đường DC số học tránh node floating lúc giải operating point; chưa gán leakage thực cho IC.
Rloop tạo regulation slope tĩnh, RDROP giới hạn headroom và ILIM giới hạn dòng.
Đây là behavioral model tự xây, không phải macro-model AP2112 đã hiệu chuẩn.
Tham số không có datasheet được gắn giả định thay vì gán nhãn hãng.

24 corners VIN=3.8/4.3/5.0V × Cout=1/10µF × ESR=0.02/0.1Ω × dropout typ/max,
tải 50→400mA cạnh1µs, high1ms. Một case bổ sung 50→500mA ở5V, Cout10µF/dropout max.
500mA chỉ là xung khảo sát trong mô hình không nhiệt; **không cấp phép bench 500mA liên tục**.
AP2112 tr.3 θJA SOT25=184°C/W và tr.8 shutdown typ160°C không được dùng làm bảo đảm nhiệt.

Rail kiểm theo mục tiêu §6.4 ±5% (3.135–3.465V) khi đủ headroom. Settling đo từ hết cạnh lên,
sai số ≤1% của3.3V so mức cao cuối xung; nếu đã ở trong band, ghi0s là kết quả trích raw.
Ripple là p-p cửa sổ tải cao 2.8–2.9ms, không phải noise/PSRR thực. I/P/headroom từ `.meas`.
Tổn hao LDO=`(VIN−VOUT)×Ipass+VIN×IQ`; đối chiếu mức tải cao với `VOUT=3.3−0.0066×I` trong10µV.
Không mô phỏng startup, EN LDO, foldback, thermal, noise, bandwidth/phase margin, load BLE hoặc MLCC chi tiết.
Vì không có động học điều khiển, settling/ripple có thể lạc quan; chỉ dùng khảo sát tĩnh/headroom.

## SIM02 — nghiệm độc lập RC

36 corners: R=9.9/10/10.1kΩ × C tolerance=0.8/1/1.2 × bias=0.5/1 × ramp=1µs/50ms.
EN không có pin leakage hay capacitance ngoài C; 50nA input max và 2pF trong bảng6-3 tr.27 chưa đưa vào model.
Với τ=RC, nguồn tăng tuyến tính 0→V=3.3 trong T:

- t≤T: `EN(t)=(V/T)×[t−τ(1−exp(−t/τ))]`.
- t>T: `EN(t)=V−(Vτ/T)×(1−exp(−T/τ))×exp(−(t−T)/τ)`.
- Giới hạn nguồn step: `t75=−τ ln(0.25)`, không đồng nhất với τ.

`checkpoints.csv`: expected/time constant thuộc DERIVED; actual từ log thuộc CIRCUIT_SIM;
delta t75 ≤2µs và max sai số waveform trước reset ≤0.2mV là tiêu chí đối chứng đặt trước chạy.
Mỗi case giữ `caseNNN_derived.csv` (DERIVED) để tái lập đối chứng trước reset.
Reset phải giữ EN<0.825V ≥50µs. Startup trích crossing cả0.25/0.75×VDD(t), trừ thời điểm rail2.8V,
so ≥50µs. Biên low giúp phát hiện nguy cơ nhả reset sớm trong vùng threshold chưa xác định.
PASS timing chỉ cho model RC/nguồn lý tưởng đã khai báo; không xác nhận module boot.

## SIM03 — PDN

AC inject1A vào node PDN, nguồn AC-ground qua R0.1Ω/L100nH. So có/không cả bốn tụ.
Vị trí đại diện:100nF sát pin,4.7µF local,10µF rail,22µF module; cùng node, ESL gộp khác nhau,
chưa có đường mạch giữa từng vị trí. Tụ tương ứng ESR=0.02/0.03/0.03/0.04Ω,
ESL=0.5/1/1/2nH. Tất cả parasitic là giả định; C là hiệu dụng, không thêm DC bias.
Tất cả L khai báo `Rser=0` để tránh ESR mặc định của LTspice cộng thêm vào các ESR đã ghi.
Quét10Hz–100MHz,100 điểm/dec; Z=V/1A. `z_peak` là max toàn dải (có thể ở biên).
Case không tụ dùng C=1e-30F mỗi nhánh thay cho open lý tưởng để giữ topology, tải AC không đáng kể.
Không gọi max ở biên là peak cộng hưởng. `resonances.csv` chỉ liệt kê cực đại nội tại trên lưới (không nội suy).
Đối chứng Python DERIVED: `Z=1/[1/(Rpath+jωLpath)+Σ1/(ESR+jωESL+1/jωC)]`, sai số phức tương đối≤1e-6.
Không có target impedance để kết luận PASS thiết kế.
Không mô phỏng Zout LDO thực hoặc coupling acoustic. Giá trị trên100MHz ngoài phạm vi.

## SIM04 — clock

Clock1.024MHz, cạnh2ns, driver12Ω, R damping0/22/33Ω (0 được thay1µΩ vì solver).
T-line lossless Z0=50Ω, TD=0.2ns/2ns tương đương40/400mm nếu vận tốc2×10^8m/s;
tải15pF, leak1MΩ. Tất cả là giả định khảo sát; chưa có IBIS/MPN load hoặc geometry PCB.
Xuất overshoot/undershoot, high-state p-p30–450ns và settling5% sau cạnh lên đầu (sau12ns+TD).
Overshoot không có clamp có thể lớn; không suy dòng injection hoặc an toàn chân từ model này.

## SIM05 — pin/USB

27 corners: 3×AA pack VOC=3.3/3.8/4.5V, Ri tổng=0.3/1.5/3Ω, tải định mức50/400/500mA ở3.3V.
Ri không phải số đo pin hoặc đường cong dung lượng. Tải **điện trở**3.3/I, dòng giảm khi rail sụt;
không thay cho tải constant-power/firmware BLE. USB5V qua0.2Ω; contact selector0.05Ω.
Selector AA ngắt10ms rồi USB nối sau100µs, không nối hai nguồn song song;
tụ input10µF/output10+22+0.1µF, ESR giả định0.03/0.03/0.04/0.02Ω.
So rail steady AA/USB và min chuyển nguồn với3.0–3.6V; dưới3.0V là nguy cơ brownout/out-of-spec,
không phải đo reset thật. Không mô phỏng chống ngược, PTC, contact bounce, discharge chemistry hay thời lượng.
Tổn hao điện không phải nhiệt độ. Bất kỳ corner500mA nào cũng cần T01/nhiệt trước áp dụng bench.

## Phạm vi và tự kiểm

Thay đổi chỉ tới templates `.cir`, model `.lib`, runner/parser và README trong thư mục này;
không có caller cũ hoặc fixture bị thay đổi. Handoff ở `reports/handoff/wave1_ltspice.md`.
Không sửa cấu hình/gate/STATUS/DECISIONS; đề xuất ở handoff. Không thêm dependency hoặc nhánh electret.
`self-check` kiểm ASCII real/complex, parse WHEN/aggregate, từ chối thiếu `.meas`, nghiệm RC giới hạn step,
và nội suy crossing. Run thực đối chiếu RC, đọc đủ toàn raw, kiểm SHA256 bằng bước hậu kiểm riêng.

## Thư mục con

| Thư mục | Nội dung |
|---|---|
| `tools/` | `run.py` (entry point), parser raw/log, `verify_revb.py` |
| `models/` | Model hành vi tự viết: AP2112 (`ap2112_behavioral`, `ap2112_revb`), LM393, TLV803E |
| `smoke_rc/` | Mạch RC kiểm cờ `-b`/`-ascii` của LTspice |
| `sim01_ldo/` | SIM01: LDO AP2112, tải và dropout |
| `sim02_en/` | SIM02: thời gian EN/reset (rev B, rev D) |
| `sim03_pdn/` | SIM03: mạng phân phối nguồn 3V3 |
| `sim04_clock/` | SIM04: tín hiệu clock I²S |
| `sim05_sources/` | SIM05: chuyển nguồn pin/USB |
| `power_v2/` | PWR_SIM01–03 và PWR_SIM05V_01–05: nguồn V2 và đầu vào 5 V lab (J6, F1, Q2) |

Mô phỏng cho PCB v1 nằm ở [hardware/pcb_v1/review](../../hardware/pcb_v1/review/SUMMARY.md).
