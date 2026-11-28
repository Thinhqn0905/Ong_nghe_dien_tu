# AFE + ADC V2 — lựa chọn có điều kiện

V2-W1C / w1-afe · 2026-11-29. **Primary CONDITIONAL: A1, ICS-40730 OUT+ → MCP6022 gain10 → PCM1808.** Gate C1 có reference netlist và budget, còn sourcing/rail5 V/noise thật/model vendor cần giải quyết. Không freeze analog sản xuất. V1 INMP441 và D31–D36 giữ nguyên.

Nguồn hãng được kiểm `%PDF`/SHA256, URL, revision, ngày truy cập trong [sources.json](sources.json). Tái dùng audit A ở repo chính `runs/20261128T171532Z_V2-W1A_source_audit/manifest.json`; không tải lại bản đã có và trùng hash. Bảng nối dây: [reference_netlist.md](reference_netlist.md). Script: `simulation/python/afe/run.py`; phép tính đều có đơn vị trong CSV.

## A1/A2/A3 và sourcing

| Tiêu chí | A1 — SE + MCP6022 + PCM1808 | A2 — diff→SE + PCM1808 | A3 — ADC differential/PGA PCM1860/61 |
|---|---|---|---|
| Mic sensitivity | −38 dBV/Pa, 12,589 mV/Pa | −32 dBV/Pa, 25,119 mV/Pa | −32 dBV/Pa |
| Noise | Mic vẫn74 dBA SNR; ADC quy input bị bất lợi6 dB vì signal nhỏ hơn. Model white AFE+ADC/mic≈0,67 tạiG10 | Signal gấp đôi, có thể giảm đóng góp tương đối ADC/op-amp; R và noise gain phải tính lại | PGA/ADC tích hợp; SNR103/110 dB của PCM1860/61 ở điều kiện hãng, không phải noise mic low-band |
| CMRR | Không có rejection vi sai ở dây mic; CMRR op-amp không thay được | Có lợi nếu hai nhánh cân bằng; ratio R, C, trở nguồn180/250Ω và input loading giới hạn | Nhận diff trực tiếp; vẫn kiểm CM/input impedance theo PGA và layout |
| Lõi analog thêm ngoài ADC, bỏ decoupling/strap | 6R+4C, 2 amplifier trong1 MCP6022 | Ước tính7R+5C, 2 amplifier gồm buffer bias; cần mạng ratio0,1% và coupling matched; chưa là BOM | Bỏ op-amp ngoài, cần coupling hai nhánh và cấu hình TSSOP-30 (PCM1860/1861DBT); count chính xác chờ topology/MPN |
| Supply | Mic3,3 V; op-amp5 V; ADC5 V+3,3 V | Như A1 | Mic3,3 V; ADC3,3 V; đơn giản hơn về rail |
| Sourcing | Có lead PCM1808/MCP6022 trong master; chưa xác nhận mua được/package/module thực | Thêm matching part chưa xác nhận | Chưa qua sourcing; không thay ADC primary khi chưa review |
| Độ phức tạp | Phù hợp bring-up từng khối; reference rõ | Nhạy mismatch input LF, trở nguồn, CMRR; cần review riêng | Phần mềm/hardware config và nguồn mua cần làm rõ; HW PGA0/12/32dB không đúng sweep1/10/20/40× liên tục |

A1 được chọn để thử điện nhanh nhất trong ứng viên đã có lead, không phải kết luận noise tối ưu. DS-000139 tr.3 bảng1 và tr.8 cho **74 dBA cho cả SE/diff**; giảm sensitivity6 dB không tự làm mic SNR giảm6 dB. Tr.3 noise floor−106 dBV không ghi rõ SE/diff trong dòng đó, tương ứng5 µVrms của diff ở−32 dBV/74 dB; không áp thẳng5 µV vào SE. Trở OUT+180Ω, OUT−250Ω, diff430Ω; model A1 dùng180Ω. OUT− để NC theo tr.8.

**PENDING_PROCUREMENT:** ICS-40730 đang có cảnh báo EOL trong master/audit A; chưa có mẫu, carrier hoặc xác nhận đơn. Lead JLC ngoài nhóm shop ưu tiên cần owner/coordinator xử lý; không mua hay đổi sensor. MCP6022-I/SN, PCM1808PWR/module Shopee mới là lead ở master §4, chưa xác minh seller/stock/schematic board. A3 PCM1860/61 cần sourcing mới, không được gọi AVAILABLE. Không chốt giá hay tổng BOM dựa listing cũ. Rail5 V từ pin chưa được thiết kế; nguồn lab hai rail chỉ dùng bench/phantom.

Nguồn A3: [TI SLAS831D](https://www.ti.com/lit/ds/symlink/pcm1860.pdf) tr.1, bảng đặc tính theo đúng variant khi xét tiếp. Datasheet có chức năng khác nhưng V2 chỉ sử dụng hai sensor đã giao, không mở thêm backend.

## Sensitivity, gain, headroom

`p_rms=20e−6×10^(SPL/20) Pa`; `Vmic=p_rms×10^(sensitivity_dBV/20)×Hmic(f)`. 94 dB tương ứng0,100237? **Không:** phải gần1 Pa; self-check kiểm0,997–1,003 Pa. Giá trị chính xác do script ghi ở bảng headroom, không lấy94 dB bằng1 Pa tuyệt đối. Mic HPF20 Hz bậc1 là **DESIGN_ASSUMPTION** theo điểm−3 dB typical tr.3, không phải curve đã digitize hay tolerance hãng. Sensitivity−40/−38/−36 dBV/Pa là min/typ/max SE tại1 kHz. Normalization HPF tại1 kHz sai khác dưới0,002 dB, ghi rõ để B thay model chính thức.

Sweep SPL30–110 dB bước5 dB, gain1/10/20/40, tone20/30/40/60/100/500/1000/2000 Hz, sensitivity3 giá trị: 1632 hàng. SPL là áp suất **giả định tại mic**, chưa biết trong cavity FT-801. PCM1808 fullscale `0,6VCC Vpp`: tại5 V là3 Vpp=1,06066 Vrms sin. `headroom=20log10(VFS/VADC)`; chỉ là sine headroom, handling crest cao hơn. Khoảng110 dB,+2 dB sensitivity,G20/G40 clip ADC; giữ FAIL. G10 khởi đầu, G1 cho bring-up; chỉ tăng gain sau đo handling/offset.

Tại1 kHz nominal, chưa kể loading nhỏ: SPL94 cho mic≈12,6 mVrms; SPL110≈79,6 mVrms. Giới hạn SPL fullscale danh định xấp xỉ132,5/112,5/106,5/100,4 dB cho G1/10/20/40 (trừ2 dB nếu mic nhạy nhất). G1 có thể vượt overload123 dB của mic trước ADC. Mic AOP123 dB tại10%THD không phải mức bảo đảm tín hiệu sạch; không dự đoán THD từ clipping model.

MCP6022 được cấp5 V, input≈2,5 V; fullscale ADC yêu cầu op-amp khoảng1–4 V, còn biên so với0,3–4,7 V dùng làm margin thiết kế. Tải feedback≈10 kΩ ởG10 và ADC≈60 kΩ, Cload qua100Ω. Tr.3 DS20001685F: input CM−0,3..VDD+0,3 V; Aol được đặc tả output0,3..VDD−0,3; không dùng mức swing15/20mV tại điều kiện thử khác để hứa headroom. ±500µV Vos tạiVCM0 V cho I-grade; sweep±2,5mV là stress assumption cho nhiệt/CM, không ghi như guarantee I/SN tại2,5 V. Ib150pA tại85°C vớiRbias100k tạo15µV, nhânDC noisegain40 ra0,6mV; room typical1pA chỉ0,1µV input. Leakage tụ chưa biết có thể lớn hơn. Drift±3,5µV/°C là typical; stress70−25°C thêm157,5µV input, không phải bound.

## Coupling, bias, anti-alias

`Cin=2,2µF`, `Rbias=100k`, `Rmic=180Ω`: pole≈0,722 Hz và loading plateau100k/100180. `Cout=2,2µF`, `Riso=100Ω`, `RADC=60k typical`: pole≈1,204 Hz. Không có feedback HPF. HPF nội ADC `0,019Fs/1000` =0,304 Hz tại16 kHz (SLES177B tr.6), mô hình bậc1 dùng cho budget, chưa phải hệ số filter số thực. Các cực nối tiếp được nhân **complex**, không cộng riêng suy hao ước lượng.

Nominal AFE+ADC20 Hz/100 Hz≈−0,0215 dB; sweep effective C×0,5/0,8/1,2, R±1%, ADC R×0,5/1/1,5 (giả định vì hãng không cho min/max), Caa±20% cho worst≈−0,257 dB. Target≥−1 dB đạt trong **phạm vi khảo sát**, không bảo đảm mọi lô/hardware. Case cũ Cout1µF, C×0,5 vàRADC×0,5 ra−1,045 dB được giữ trong run FAIL; sửa Cout2,2µF, không xóa lịch sử. Cần capacitor hiệu dụng≥1,1µF và kiểm leakage/temperature trên exact part khi mua.

VBIAS riêng=divider10k/10k,47µF rồi buffer U2B; khoảng2,5 V, τ0,235s. Sai số divider1% đối chiều tạoVmid2,475–2,525V tại5 V. Noise từ buffer reference đi vào cảRbias vàRg, **correlated**: hệ số tại output `(1−G×Hin)×Hout`, không cộng hai nhánh cùng source theo RSS. Reference ADC chỉ dùng decoupling100nF+10µF. Power-on/DCoffset tụ phải settle; mute/discard3,5s đề xuất, kiểm lại bench.

RC ngoài100Ω/10nF có fc không tải159,15kHz; attenuation2 kHz rất nhỏ, không phá lung band. Đây là RF/charge isolation theo SLES177B tr.21 §10.1.3, **không tự tạo stopband tại8 kHz**. ADC có analog LPF−3dB1,3MHz, modulator64Fs; digital passband0,454Fs=7264Hz, stopband0,583Fs=9328Hz, ripple±0,05dB, attenuation−65dB (tr.6). Các thông số này không cho phép hứa khử mọi tone gần Fs hay quanh modulator sampling image; alias/EMI/ripple phải inject tone ngoài band ở A-B01. Không nhầm cutoff159kHz thành filter chống alias brickwall tạiFs/2. Điện tử100–2000Hz phải≤1dB variation: kiểm từ complex transfer và LTspice, trừ gain danh định. Cap load stability/loop phase margin của MCP6022 thật chưa được model thay thế chứng minh.

## Noise budget có giới hạn

Tr.4 DS20001685F:8,7nV/√Hz tại10kHz,3fA/√Hz tại1kHz;2,9µVpp tại0,1–10Hz không đủ định nghĩa PSD. Script dùng `en²=(8,7nV)²×(1+fk/f)`, fk=0/100/1000Hz **assumed**; tích phân PSD ở20–60/20–500/50–2000Hz. Tách opamp, feedbackR, Rbias, sourceR180Ω (extra bảo thủ, không suy noise MEMS từ trở ra), currentnoise, correlatedVref, Riso và ADC proxy. Thermal `4kTR`, T298,15K; k chuẩnSI.

ADC proxy lấy1,06066/10^(99/20)≈11,90µVrms rồi giả định white trên20kHz; hệ sốnoise×1/3/10. **Đây không phải unweighted ADC noise ởFs16k.** SLES177B tr.6:99dB A-weighted tại48kHz/master512Fs, ghi chú5 hệ đo400HzHPF/20kHzLPF. Thiếu PSD20–60Hz, không đặt noise guarantee. Sweep này giúp phát hiện rủi ro, không tạo bound vật lý.

| Band Hz | Electronics input µVrms, G10, fk0/ADC×1 | Mic input µVrms trong cùng giả định | Electronics/mic | Electronics input µVrms, fk1000/ADC×10 |
|---|---:|---:|---:|---:|
| 20–60 | 0,09494 | 0,14166 | 0,670 | 0,66250 |
| 20–500 | 0,32857 | 0,49111 | 0,669 | 1,97775 |
| 50–2000 | 0,66216 | 0,98992 | 0,669 | 3,82256 |

Mic PSD mỗi shape1+fk/f được chuẩn hóa cùng74dBA bằng tích phân A-weight20–20kHz, tạo các kịch bản có cùng SNR hãng nhưng LF noise khác nhau. Không suy chính xác LFnoise từdBA; không cascade HPF mic thêm vào PSD output đã giả định. Input-referred bảng là outputRMS/G danh định, không phải deconvolution theo từngf. Equivalent SPL tuyệt đối **PENDING_HARDWARE**, vì thiếu calibration/curvePSD; sensitivity1kHz chưa đủ xác định SPLnoise cảband.

White scenario electronics thấp hơn mic nhưng không đạt0,4× (penalty≈1,61dB so mục tiêu≈0,65dB); scenario khác có thể vượt mic. Gate noise **CONDITIONAL**, cần A-B01 short/terminatedADC và A-B02 AFE. Không chọnG40 chỉ để hạ input-referredADC vì headroom sẽ giảm12dB soG10.

A2 CMRR chỉ do worst4R độc lập: gain10≈48,63dB với1%,68,77dB với0,1% (`a2_matching.csv`). Đây là lý tưởng trở nguồn0 vàC matched; trở OUT+180/OUT−250Ω, coupling và ngõ vào một-opamp không đối xứng có thể làm tệ hơn nhiều. Không tuyên bố CMRR68dB cho mạch A2 thật; nếu chuyểnA2 cần balanced loading, ratio network và AC CMRR sweep riêng. Digital subtract2ADC channel cũng chưa được triển khai: noise2ADC, mismatch ±3%FSR và phase phải kiểm, không mặc định tối ưu.

## Clock/mode cho D

PCM1808 slave được phépFs16kHz, SCKI256Fs=4,096MHz theo SLES177B tr.14 bảng1/tr.16 bảng2; không cần mặc định48kHz. MD1=MD0=0,FMT=0. ESP32 master cấp đồng bộMCLK/BCLK/WS từ cùng clocktree, BCLK64Fs=1,024MHz,2slot32bit, mỗi slot24bit có nghĩa, Philips1bit delay, leftWS=low. Không dùng32BCLK/frame;48BCLK chỉ cho384Fs. Không dùngBCLK thaySCKI.

MCLK period244,14ns, half122,07ns đạt high/low≥8ns và duty40–60%; BCLK half488,28ns≥1,5MCLKperiod366,21ns (tr.7). Scope xác minh rise/fall≤20ns, LRCKsetup50ns/hold10ns trước BCK rising; DOUTvalid≤40ns sauBCK falling. Timing số từ datasheet không thay build/LA. **MCLK GPIO8 theo D-V2-09**, giữGPIO4/5/6 theoD28; timing thực CONDITIONAL đến khi đo. Tắt/ tháo digital cartridge tránh contention.

**Schematic A1 hiện hành.** Pinout theo ICD 08. MD0/MD1/FMT kéo xuống DGND qua R7/R8/R9, mỗi điện trở 10 kΩ. Gain cố định 10×. D-V2-21 gán TDK C2012X7R1E225K125AB cho C2/C7 và Nichicon UWT1C100MCL1GB cho C10/C12/C14. Các giá trị điện dung danh định vẫn là 2,2 µF và 10 µF theo thiết kế C1. [Reference netlist](reference_netlist.md) · [Chọn tụ A1](cap_selection.md)

Startup tr.16/17: reset1024SCKI=0,25ms, DOUTvalid sau8960/Fs=560ms, fade-in48/fin=2,4s cho20Hz; trường hợp khôngzero-cross timeout8192/Fs rồi48/Fs. Đề xuất discard≥3,5s sau hai rail ổn và clock liên tục; không ghi mặc định chỉ30ms (30ms là VBAT D36). Clock halt≥4µs gây reset, sync loss cần bỏ dữ liệu/đánh dấu discontinuity, chờ lại ổn. D phải verify alignment/sign extension/rawint32, kênh phải vẫn clock nhưng bỏ ở monooutput, lưugain/calibration/nativeFs. Group delay digital nominal17,4/Fs=1,0875ms, khác startup.

## Mô phỏng và giới hạn

Entry point: `py -3.10 simulation/python/afe/run.py --label <tên_mới>`, với `PYTHONIOENCODING=utf-8`. Mỗi run mới ở repo chính `runs/<UTC>_ANA_SIM_<label>/` có source snapshot, hash đầu vào, exact LTspice commands, .cir/.log/.raw/CSV/PNG/manifest. `--opamp vendor` tái hiện thử model Microchip; `--budget-only` tính budget. Không sửa run cũ khi chạy lại.

Model vendor MCP6021_MM_B, Rev.B 27-Aug-06 Level1.17, header ghi bao gồm MCP6022; không hỗ trợ process Monte Carlo hay detailed THD. Bản gốc giữ trong references, không chép vendor code vào git. Mạch gain/reference không hội tụ trên LTspice24.0.12; thử translation TABLE cũng chưa giải quyết được. Giữ log và trạng thái FAIL/BLOCKED. Không coi model hệ thống thay thế là model hãng đã kiểm chứng.

`opamp_assumed.lib` dùng **DESIGN_ASSUMPTION**: A0=100dB, dominant pole100Hz, GBW10MHz, Rout50Ω, swing cách rail0,1V, white noise8,7nV/√Hz. Không có slew/current limit, flicker, PSRR nội, THD hay drift vật lý. ADC hệ thống chỉ có60kΩ tới VCC/2 và clip±0,3VCC. Python budget nhân HPF0,304Hz; ADC24 CSV chỉ sample/quantize, không mô phỏng decimator/I²S. Mic dùng DC0,72V,180Ω; ANA_SIM07 thêm HPF20Hz. ANA_SIM01–06 kích điện trực tiếp tại OUT+ để không tính mic LF hai lần. Noise mic/ADC chỉ có trong budget Python, không có trong LTspice `.noise`.

Python dùng VBIAS lý tưởng và tính finite Aol/Rout khi đối chiếu AC; SPICE có buffer hữu hạn. Sai khác tối đa khoảng0,049% trong1Hz–100kHz, so tiêu chí0,1% dựa ảnh hưởng trở ra buffer/feedback. Run trước sai khác tới10,4% vì công thức bỏ tải Rout; đã giữ FAIL rồi bổ sung tải. Lượt tolerance0,001% cũng giữ FAIL vì không phù hợp giả định VBIAS lý tưởng. Đối chiếu noise white cho phép2% do nhiệt resistor SPICE27°C và approximation/filter; không coi khớp hai hiện thực là validation phần cứng.

| ID | Thực hiện | Gate còn mở |
|---|---|---|
| ANA_SIM01 | 3 rail4,5/5/5,5V; bias/input/output/ADC | Margin model đạt; CM và bias thật cần đo |
| ANA_SIM02 | 4 gain, AC1Hz–100kHz, Bode và Python cross-check | Pole thấp≈1,52Hz; pole cao>100kHz, chưa thấy trong sweep |
| ANA_SIM03 | 3 gain, tích phân3 band, cross-check white; budget mic/ADC | Noise low-band thực CONDITIONAL |
| ANA_SIM04 | 32 case tone/gain,4 handling,1 burst,1 startup | Giữ2 case handling clip FAIL; recovery/THD thật BLOCKED |
| ANA_SIM05 | 12 case C/offset/temperature; Python R/C/ADC impedance/A2 matching | Không phải process/thermal guarantee |
| ANA_SIM06 | 6 case Cload/ripple,1 reference injection,3 step | Stability và PSRR MCP6022 thật BLOCKED |
| ANA_SIM07 | 8 tone, mic HPF→AFE→ADC load/clip, signed24 CSV và timing JSON | ADC filter/serial timing PENDING_HARDWARE |

ANA_SIM04 là overlay tổng quan nhiều case; định danh/giá trị chi tiết lấy `cases.json` và `metrics.csv`. Burst/startup có hình riêng với trục giây; step tải có hình riêng microsecond. Không dùng peak transient chưa settle làm gain calibration.

Công suất tham chiếu: PCM1808 tr.6 có ICC8,6/11mA typ/max, IDD5,9/8mA tại48kHz. MCP6022 tr.3 có1/1,35mA mỗi amplifier; divider10k/10k tốn0,25mA tại5V. Dòng5V tham chiếu typ≈10,85mA, max≈14mA (chưa kể tải tín hiệu); 3V3 tối đa tham chiếu≈8,375mA gồm mic. Đây không phải guarantee Fs16k. Nguồn5V từ pin chưa thiết kế; boost/thermal/ripple cần Wave2. V1 AP2112 và các ngưỡng D31–36 giữ nguyên.

Kết quả mô hình C1 ở [handoff w1-afe](../../../reports/handoff/v2_w1-afe.md). Schematic KiCad, review pin/footprint/ERC và giới hạn Wave2 ở [handoff w2-sch-analog](../../../reports/handoff/v2_w2-sch-analog.md).
