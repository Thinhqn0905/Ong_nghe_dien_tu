# Bàn giao Wave 3 — sup-discrete-sim, SIM02 Rev.D / D30

Ngày 2026-11-28; worktree `E:/PROJECTS/ong_nghe_wt/sup-discrete-sim`, branch `wave3/sup-discrete-sim`. **Kết luận thiết kế: FAIL / PROVISIONAL**, mức cao nhất **CIRCUIT_SIM**. Chưa đủ căn cứ chốt supervisor TL431ACDR + LM393DR: trạng thái OUT thiếu áp quyết định glitch khởi động; nhánh TD bỏ lỡ sụt nguồn ngắn; góc ngưỡng/trimmer có thể vi phạm envelope. Không sửa schematic/BOM, baseline RC-only/Rev.B, nguồn, MCU hoặc cảm biến; không HW_PASS.

## Tệp bàn giao và tái sử dụng

- [REVD.md](../../simulation/ltspice/REVD.md): model, thay đổi cú pháp, stimulus, góc và định nghĩa phép đo.
- [revd.py](../../simulation/ltspice/tools/revd.py), [netlist](../../simulation/ltspice/sim02_en/revd.cir), [LM393 behavioral](../../simulation/ltspice/models/lm393_revd_behavioral.lib), [hậu kiểm](../../simulation/ltspice/tools/verify_revd.py).
- [C02_discrete_supervisor.md](../../hardware/schematic/reset_power_notes/C02_discrete_supervisor.md): giữ R/C mẫu thử, phân tích điện tích TD, đề xuất review đường assert nhanh; chưa triển khai thay đổi phần cứng.
- Dùng `read_raw`, `read_text`, `read_measures`, `csv_write`, `sha` từ `simulation/ltspice/tools/run.py`, và `edges`/`pwl` từ `tools/revb.py`; mã nội bộ có tại commit cha `05a7fed83a8bce4ed68203ace97a81339b44e4fa`. Snapshot và SHA256 xác định implementation chưa commit lúc chạy. Không tái sử dụng code trong `references/upstream/`.
- Đã đọc AGENTS, STATUS, SESSION_STATE, checklist, phase1/output contract/Evidence_Integrity, D30/D31, đề bài §1.2/6.3/7.2, brief §0/1/C03–04/7/8, reset_alt_model_params/selection, handoff power-reset/reset-alt và review Wave1. Trạng thái/checklist phiên ghi tại đây; coordinator cập nhật file dùng chung.

## Model hãng và provenance

Tệp gốc ở `E:/PROJECTS/ong_nghe_dien_tu/references/vendor_models/`, không commit hoặc đổi license model hãng. Đã kiểm chữ ký PK, ZIP CRC/member, model text và SHA256; giữ notices hãng. Product HTML lưu cùng thư mục, hash trong manifest; chi tiết tải ở `SIM02_RevD_provenance_20261128.json`.

| Tệp / URL | SHA256 | Cách dùng |
|---|---|---|
| `TI_TL431_SLVM071B.zip` · [TI](https://www.ti.com/lit/zip/slvm071), từ [trang TL431](https://www.ti.com/product/TL431) | `4088a3a91d919311cfb1b2096412100ba00a3ce2589c5d5bdb9a8bf475b57003` | Model transient/AC TL431 Final2.10, 29NOV2017. Không có grade A riêng; corner ngoài biểu diễn sai số. |
| `TI_LM393_SLCJ016B.zip` · [TI](https://www.ti.com/lit/zip/slcj016), từ [trang LM393](https://www.ti.com/product/LM393) | `2b32be0bebb6a3c9bcc93e2a6d9ba1e359c2dcfc34dc43e396798e22bda980d8` | **REJECTED_WRONG_PART**: `lm393.lib` chỉ khai báo LM2903B, I_bias3,5nA/VOS0,37mV, không phải LM393DR. Không đổi tên để dùng. URL slcj016b cho cùng hash; slcj016a trả404. Dùng behavioral LM393 và ghi rõ từng giả định. |
| LM385B-1.2 · [TI product](https://www.ti.com/product/LM385B-1.2) | Hash HTML trong manifest | Trang không liệt kê model SPICE; không có archive được nhận là model. Hai case dự phòng dùng shunt behavioral, không gắn nhãn vendor hoặc xác minh grade B. |
| `Diodes_BAT54S.spice.txt` · [Diodes](https://www.diodes.com/spice/download/431/BAT54S.spice.txt) | `31bd9a1e64a71ae4cf52fa1c0d434512c86838ab557e515f1035e3d17c141e06` | Model hãng DI_BAT54S một junction, dùng nguyên tham số. Curl Windows tải thành công; Python gặp lỗi chứng chỉ/403, Nexperia trả403. |
| `sloj174.zip` · [TI model cũ](https://www.ti.com/lit/zip/sloj174) | `7723fca410c50e1b893e1a02ce1f61288e26cf7f87b511e5b08c768f57bf67c2` | Đối chiếu nguồn, không dùng trong suite chính. |

TL431 chuyển đổi: chuẩn hóa newline; thay ba E VALUE I(V) bằng nguồn H tương đương15,6/10/100Ω; DCLAMP N0,001→0,1 vì LTspice tự giới hạn như vậy. Mọi thay đổi ở `model_port.json`; giữ cả `TL431_original.lib` và `TL431_LT.lib` trong run. Chỉnh N chưa được đối chiếu với PSpice, nên **không tuyên bố port tương đương hoàn toàn**. Hai cảnh báo node nội bộ IKA/N16985445 ít kết nối thuộc file hãng, không phải net ngoài schematic.

**Model BAT54S không khớp bao rò datasheet:** tham số IS34,9µA ở27°C cho rò ngược khoảng30,49µA ở25°C trong raw, trong khi DS11005 tr.2 cho max2µA tại25V. Dòng rò nạp TD qua đường diode có thể làm delay ngắn hơn RC lý tưởng. Không sửa model hãng để đạt spec; delay/nhiệt giữ PROVISIONAL. LM393 và LM385 behavioral không cung cấp bao bảo đảm low-VCC, overdrive, drift hoặc hồi phục input TD vượt VCC.

PDF có sẵn, đã kiểm `%PDF`, không tải lại: TL431_TI.pdf SHA `ed2e90697de4e2c553195514adf1ee59cda42863716b6ef702b8304a5b921d22` tr.4/9; LM393_TI.pdf `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` tr.3/8/10; LM385B-1.2_TI.pdf `97e20d3ada7f59b2cd3a2886b0096d17df29cc5c38d53f8021b0848d33ab8dda` tr.3/5/7; BAT54S_Diodes.pdf `60fc13d1c6e1086759bfbb91871c1a4648db7464461d3904a539d5c52a668bfa` tr.1/2; WROOM v1.8 `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` tr.27/28. Nguồn/điều kiện theo [reset_alt_model_params](../../hardware/handoff/reset_alt_model_params.md); [Espressif timing](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing) quy định tSTBL/tRST≥50µs.

## Run và lệnh tái lập

Gốc `E:/PROJECTS/ong_nghe_dien_tu/runs/`; LTspice24.0.12, flags `-b -ascii`, Python3.10.11. Tool/version, command, hash input/output, thông số SI/°C, source snapshot và giới hạn ở từng manifest.

CHỜ_HẬU_KIỂM_RUNS

```powershell
python simulation/ltspice/tools/revd.py self-check
python simulation/ltspice/tools/revd.py run
python simulation/ltspice/tools/revd.py run
python simulation/ltspice/tools/revd.py run --boundary
python simulation/ltspice/tools/revd.py run --boundary
```

Chạy **tuần tự**. Mỗi lệnh tạo thư mục mới. Bộ chính95case; bộ boundary10case chọn hai biên KCL của nhóm R/Vref/offset và nhiệt, thêm hai đầu trim. Boundary kiểm cả sweep chậm và khả năng nhả ở3,135V. Các R±1% là corner phối hợp, không là tích Descartes mọi R; trimmer chỉ hai đầu danh định, chưa bao dung sai cơ khí/tiếp xúc. Ramp/plateau/noise/load là stimulus tổng hợp áp đặt, không là đo nguồn/PCB. Dip/noise ở400ms, có assert cả ba EN đã nhả ở399ms; run80ms không dùng so tái reset Rev.B. Solver cuối Gear, reltol1e-4; giới hạn EN−0,3V/VDD+0,3V được kiểm riêng.

Hậu kiểm: `python simulation/ltspice/tools/verify_revd.py <run1> <run2> --output <json_mới>`. Hai bộ kết quả [chính](wave3_sup-discrete-sim_verification.json) và [boundary](wave3_sup-discrete-sim_boundary_verification.json) là TOOL_CHECK, không nâng mức mạch. Mỗi case hoàn tất giữ `.cir/.raw/.log/.csv`; case BLOCKED giữ raw/log chưa hoàn chỉnh và không tính metric mạch. Sáu PDF vector một trang của mỗi run chính có PNG300dpi và bản render từng trang.

## Bảng kết quả và C04

CHỜ_HẬU_KIỂM_METRICS

So cùng stimulus và cùng phép đo EN; model Rev.B giữ nguyên. Kết quả72/72 C_EN1nF ở run `20261128T124825Z_SIM02_revb` vẫn được giữ trong [handoff cũ](wave3_power-reset.md). Bộ Rev.D soi thêm vùng vừa qua0,7V, bắt điện tích C_EN còn lại từ vùng undefined; spike của baseline behavioral là giới hạn mô hình/tiêu chí miền khảo sát mới, **không** là bằng chứng TLV803E thật FAIL.

Margin EN từ lúc rail qua3,0V chỉ là một phần của C04. Ramp500ms có thể nhả trong lúc rail vẫn tăng; phải kiểm thêm settling/plateau. Dòng I(Vrail) đo riêng nhánh rời, không tính hai baseline. Reset low thiếu hai cạnh hoàn chỉnh để trống, ghi FAIL/BLOCKED theo nguyên nhân; không dựng0 hoặc bỏ case. Dip5µs chỉ ghi nhận vì propagation tại3V3 chưa có cận bảo đảm.

## Đối chiếu spec và tự kiểm

| Mục yêu cầu | Cách kiểm / bằng chứng | Kết luận |
|---|---|---|
| Model hãng TL431/TL431A | ZIP/member, hash, original/ported lib và model_port.json; grade A bằng budget ngoài | CIRCUIT_SIM / PROVISIONAL port |
| Model đúng LM393, LM385B; diode | Kiểm subckt/header/part và trang sản phẩm; không dùng LM2903B thay LM393; giữ rò diode hãng | Behavioral khai báo; thiếu model đúng / rò không khớp spec |
| Ramp0,1/1/10/50/100/500ms, phi tuyến | `revd.py:cases/stimulus`,12ramp +nonlinear, VDD/K/VREF/S/GOOD/TD/EN raw | Đã chạy; LOW=0/1 là giả định, không bảo đảm silicon |
| VCC thấp / glitch power-up | Tám plateau2,2/2,5/2,8/2,99V trong200ms, hai trạng thái OUT; tham chiếu LM393 tr.8 note2 | Phụ thuộc trạng thái OUT, không đóng POR |
| Power cycle, brownout, load dip, nhiễu |3cycle;15dip +load/trace;4noise; cùng RC-only/Rev.B | Có phản ví dụ reset ngắn và recovery |
| R±1%, Vref min/max, VOS, nhiệt, trim |32corner phối hợp;8stress0/70°C; RT7,5k/8,87k/12,5k;10boundary | Nhiệt bị giới hạn model; không là bao worst-case đảm bảo |
| C04: rail hợp lệ/ổn định, tSTBL≥50µs | Tách crossing3,0V, EN0,25×VDD, plateau và recovery | FAIL/PROVISIONAL; không đồng nhất crossing với settling |
| C04: reset≥50µs, VIL/VIH | Raw có cạnh VIL hoàn chỉnh, width; final EN≥0,75×VDD; đối chiếu WROOM tr.27–28 | Sụt2,9V ngắn bỏ lỡ, FAIL |
| C04: propagation/glitch/no oscillation | Latency gồm xả TD; ghi5µs riêng; đếm cạnh nhiễu; final1ms sau timeout | Không tuyên bố bảo đảm ngoài model |
| Delay/Iq/dòng sink, diode đối chứng/C_EN | I(Vrail)/I(Rdis)/I(Rpu)/I(Rg), `.meas`, đối chứng không diode/VOL0,7/C_EN1nF | Đã lưu raw; rò/VOL/nguồn thấp còn PROVISIONAL |
| Mỗi đầu ra trực quan |12trang datasheet render, mở đọc;6PDF/run chính render từng trang và mở; kiểm trục ms/V, legend và dữ liệu | CHỜ_HẬU_KIỂM_VISUAL |
| Chạy lại sạch | Hai run chính, hai run boundary, thư mục riêng; hash/raw/metric/KCL độc lập | CHỜ_HẬU_KIỂM_REPLAY |
| Phạm vi/schematic/R/C | Chỉ thêm nguồn mô phỏng/notes/handoff; không sửa schematic hay file chung | R/C chỉ đề xuất; coordinator cập nhật trạng thái |

**Phản biện đã kiểm:**

1. Nhầm part/pin/grade: file LM393 của TI thực là LM2903B; đã bác bỏ. So top view LM393/TL431, pin model K/A/FDBK với pad. LM385 tr.3 có mô tả cực mâu thuẫn; tr.7 nêu cathode nhận dòng, cần fixture xác nhận mẫu.
2. Nhầm dấu offset/bias/hysteresis: LM393 bias đi ra input; đối chiếu KCL độc lập và chiều Vrise>Vfall, không chỉ so chương trình với chính nó. Ngõ GOOD hồi tiếp về S, độc lập EN.
3. Cho OUT low giả định thành bảo đảm POR: chạy cả LOW0/LOW1, giữ plateau dài; không loại glitch chỉ vì MCU chưa hoạt động dưới3V. Không diễn giải kết quả Hi-Z/low là xác suất hay bao silicon.
4. Lấy thời gian comparator1,3µs thay cho toàn mạch: đo latency VIL gồm xả TD; phản ví dụ50µs/200µs/2ms và VOL0,7V/no-diode. Budget `Q≈2,47µC/4mA≥617µs` giải thích vì sao chỉ giảm Rdis không đủ.
5. Tin model hãng là datasheet: chỉ ra rò BAT54S và TL431 N bị clip, thermal timeout; phân biệt CIRCUIT_SIM, DERIVED, TOOL_CHECK, bench NOT_RUN.
6. PASS giả do cửa sổ/cạnh thiếu: self-check dữ liệu early-release và thiếu cạnh reset; sửa cửa sổ final1ms, STOP sweep0,8s và đưa sự kiện tới400ms để Rev.B nhả trước thử sụt. Assert kiểm trạng thái này tại399ms. Run cũ giữ nguyên; raw incomplete không đưa vào metric.
7. Sai do solver hoặc trang PDF: probe cold-start/load-dip/sweep với Gear có ENmin0V, so với undershoot số khoảng−0,93V ở Trapezoidal. Không thêm kẹp giả. Sửa lề ylabel và kiểm mọi word PDF nằm trong trang; vẫn phải mở từng trang, vì kiểm chữ không bắt được khung không có dữ liệu.

## Run thăm dò được giữ nguyên

`20261128T141404Z_SIM02_revd_vendor_probe`: TL431 chưa port, có cảnh báo I(V)/N; không dùng nghiệm thu. `141729Z`/`141833Z` SIM02_revd_discrete: hai-case smoke, chưa là suite. `141854Z`: dừng sau42case khi cập nhật bộ đo; ghi BLOCKED/process nonzero. `142308Z`/`142349Z`: timeout khi chạy nhiều instance, không dùng kết luận. `142814Z_SIM02_revd_threads_probe`: tùy chọn numthreads không được LTspice24 hỗ trợ; không đưa vào source. `142828Z_SIM02_revd_solver_probe`: cùng case dip chạy riêng hoàn tất; cho thấy timeout đồng thời không được coi là lỗi mạch. `142843Z_SIM02_revd_discrete`: giữ84case trước thermal timeout, cửa sổ cũ chưa dùng kết luận. `143450Z_SIM02_revd_gear_probe`: Gear30s cũng timeout ở70°C/DELTA âm. `143601Z_SIM02_revd_discrete`:91case xong/4thermal BLOCKED nhưng stimulus80ms, không dùng bảng so sánh cuối. `144317Z`/`144500Z` dừng khi sửa warm-up/solver/layout; giữ mọi file đã sinh. `144646Z_SIM02_revd_qa_probe`:3case Gear, kiểm solver/counterexample trước suite cuối. `144736Z_SIM02_revd_plot_check`: kiểm chữ/lề, trang2–3 không có mẫu trong cửa sổ mới vì dùng raw80ms cũ; có inspection_notes, không là đầu ra điện chính thức. Tất cả ở cùng ngày20261128; mỗi thư mục có manifest/raw/log hiện hữu theo công việc đã chạy, không xóa FAIL hoặc đè dữ liệu.

## Điểm mở, đề xuất trạng thái và việc tiếp theo

- **STATUS/SESSION_STATE đề xuất:** thêm SIM02 Rev.D FAIL/PROVISIONAL cùng run chính/boundary, counterexample sụt ngắn, POR phụ thuộc model và phần nhiệt BLOCKED; giữ các FAIL RC-only/Rev.B lịch sử. TOOL_CHECK tái lập không có nghĩa mạch PASS.
- **DECISIONS D30 đề xuất:** tiếp tục là mạch mẫu có trim, chưa chốt BOM/PCB. Không tự thay supervisor/nguồn. Review cơ chế assert nhanh và giữ reset đủ50µs tách khỏi timeout nhả; xem C02 notes trước mọi đổi R/C.
- Xin TI model đúng LM393DR và xác minh TL431 port/BAT54S leak. Nếu không có, đo fixture có giới hạn dòng: VCC thấp, ramp chậm, plateau dưới3V, sụt5/50/200µs/2/20ms, chỉnh Vfall3,045V và đo Vrise/nhiệt. Đo EN tại pad WROOM, không chỉ tại comparator.
- Chưa kiểm phần cứng/phantom, auto-program/reset tay thực tế, nhiễu thật, input TD vượt VCC, bao mọi tolerance độc lập hoặc full thermal drift. Không thay các phần đó bằng model để đóng gate.
