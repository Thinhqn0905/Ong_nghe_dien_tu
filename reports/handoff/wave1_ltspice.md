# Bàn giao Wave 1 — ltspice

Ngày 2026-11-28, branch `wave1/ltspice`. Đã triển khai và chạy SIM01–SIM05, ưu tiên SIM02/SIM01.
Chỉ sửa `simulation/ltspice/` và `reports/handoff/`; chưa sửa STATUS, SESSION_STATE, checklist, quyết định hoặc cấu hình chung.
96 case điện + 1 smoke, mỗi case có `.cir/.raw/.log/CSV`; mỗi run có PNG300dpi, PDF vector và manifest SHA256.
Đây là CIRCUIT_SIM (smoke là TOOL_CHECK), chưa có dữ liệu BENCH_MEASURED hay SYSTEM_DEMO.

## Đã làm và tái lập

- [Netlist, mô hình, nguồn tham số và giới hạn](../../simulation/ltspice/README.md): mỗi SIM một template `.cir`, model LDO behavioral dùng chung.
- [Entry point/parser](../../simulation/ltspice/tools/run.py): đọc raw ASCII real/complex, log UTF-8/UTF-16/ANSI, chuyển AC dB sang ohm; kiểm thiếu số đo và lỗi netlist/solver.
- [Hậu kiểm và bảng số tổng hợp](wave1_ltspice_verification.json): self-check, hash mọi input/output (đối chiếu snapshot khi source đã thay đổi), parse lại toàn bộ log/raw bằng parser cuối cùng.
- Không sử dụng code upstream, không có model AP2112 của hãng trong gói; không thêm dependency.

Tại worktree đã chứa commit này:

```powershell
python simulation/ltspice/tools/run.py self-check
python simulation/ltspice/tools/run.py all
# Hoặc chạy riêng:
python simulation/ltspice/tools/run.py SIM02
python simulation/ltspice/tools/run.py SIM01
```

`all` chạy smoke → SIM02 → SIM01 → SIM03 → SIM04 → SIM05. Mỗi lần tạo thư mục mới ở repo chính,
không xóa/ghi đè run cũ. Python3.10.11, numpy2.0.2, scipy1.15.3, matplotlib3.10.8; bản cụ thể có trong manifest.
LTspice24.0.12 (FileVersion24.0.12.0) chạy được tại **`D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`**.
Registry cũ `D:/AnalogDesign/LTspice.exe` sai. Cờ đã kiểm là `-b -ascii`; command đầy đủ từng case nằm trong manifest.
Muốn replay nguyên corner đã chốt, chạy executable với `-b -ascii <caseNNN.cir>` trên **bản copy vào thư mục mới**,
kèm `ap2112_behavioral.lib` khi case dùng LDO; không chạy đè artifact gốc.

## Run dùng làm bằng chứng

Gốc mọi đường dẫn dưới đây: `E:/PROJECTS/ong_nghe_dien_tu/runs/`.
Mỗi thư mục có `manifest.json`, `cases.json`, `metrics.csv`, `.cir/.log/.raw`, CSV waveform và hình.
Các giá trị trong bảng kết quả chỉ lấy từ những run này. Input hash và snapshot xác định phiên bản thực thi,
kể cả các run được tạo trước lúc commit; không suy rằng `source_commit` đã chứa source chưa commit.

| Nhãn | Thư mục run | Số case | Outcome manifest |
|---|---|---:|---|
| RC | `20261128T122108Z_SMOKE_wave1` | 1 | COMPLETED |
| S1 | `20261128T122559Z_SIM01_wave1` | 25 | COMPLETED |
| S2 | `20261128T122117Z_SIM02_wave1` | 36 | COMPLETED_WITH_FAILURES |
| S3 | `20261128T122544Z_SIM03_wave1` | 2 | COMPLETED |
| S4 | `20261128T122333Z_SIM04_wave1` | 6 | COMPLETED |
| S5 | `20261128T122627Z_SIM05_wave1` | 27 | COMPLETED_WITH_FAILURES |

`COMPLETED_WITH_FAILURES` là đã chạy đủ, có corner không đạt tiêu chí. `RECORDED` trong metrics là số ghi nhận,
không tự suy PASS. Mọi PASS dưới đây chỉ áp dụng kiểm tra cụ thể trong mô hình/công cụ.

## Kết quả

| ID / kiểm tra | Giá trị actual | Đơn vị | Evidence level | Kết quả / expected | Nguồn |
|---|---:|---|---|---|---|
| RC t63 | 10.0005 | ms | TOOL_CHECK | PASS; expected10.0005ms, tolerance2µs | RC `case001.log`, `metrics.csv` |
| SIM01 rail toàn bộ25case | 3.29670–3.29967 | V | CIRCUIT_SIM | PASS25/25 so mục tiêu3.135–3.465V | S1 `metrics.csv`, `case*.log` |
| SIM01 đối chiếu mức tải cao với phương trình tĩnh | ≤2.177×10⁻¹⁰ | V sai số | CIRCUIT_SIM, expected DERIVED | PASS25/25, tolerance10µV | S1 `static_equation_error` |
| SIM01 công suất mất LDO lớn nhất | 0.851936 | W | CIRCUIT_SIM | BLOCKED nghiệm thu nhiệt; chưa có nhiệt bench | S1 `case025.log`, IHI500mA, VIN5V |
| SIM02 đối chiếu t75 | ≤0.048655 | µs sai số | CIRCUIT_SIM, expected DERIVED | PASS36/36; tolerance2µs | S2 `checkpoints.csv` |
| SIM02 đối chiếu waveform trước reset | ≤0.626591 | µV sai số | CIRCUIT_SIM, expected DERIVED | PASS36/36; tolerance200µV | S2 `metrics.csv`, `case*_derived.csv` |
| SIM02 startup ramp1µs tại biên EN thấp | 18/18 | case | CIRCUIT_SIM | PASS; delay sau rail2.8V≥50µs | S2 `startup_low_margin`, case lẻ |
| SIM02 startup ramp50ms tại biên EN thấp | 18/18 vi phạm | case | CIRCUIT_SIM | FAIL; margin nhỏ nhất−40.024999ms | S2 `startup_low_margin`, case chẵn |
| SIM02 startup ramp50ms tại biên EN cao | 15/18 vi phạm | case | CIRCUIT_SIM | FAIL tại15case;3case đạt biên cao vẫn không bảo đảm biên thấp | S2 `startup_high_margin` |
| SIM02 reset dưới0.825V | 6.130–8.458 | ms | CIRCUIT_SIM | PASS36/36 so minimum50µs | S2 `reset_low_width` |
| SIM03 đối chiếu Z phức | ≤3.763×10⁻¹⁵ | sai số tương đối | CIRCUIT_SIM, expected DERIVED | PASS2/2, tolerance10⁻⁶ | S3 `impedance_analytic_relative_error` |
| SIM03 Z max không tụ / có tụ | 62.831872 / 0.136297 | Ω | CIRCUIT_SIM | BLOCKED nghiệm thu PDN: thiếu target Z/PCB thực | S3 `z_peak`; cả hai ở biên100MHz |
| SIM04 đã xuất đủ | 6/6 | case | TOOL_CHECK | PASS số artifact theo R×chiều dài yêu cầu | S4 manifest/cases.json, hậu kiểm |
| SIM04 long line, R0: Vrx min/max | −2.19959 / 5.51997 | V | CIRCUIT_SIM | BLOCKED nghiệm thu chân: thiếu IBIS/clamp/scope | S4 `case002.log` |
| SIM05 rail AA steady | 2.16347–3.29967 | V | CIRCUIT_SIM | FAIL9/27 so3.0–3.6V;18case PASS | S5 `aa_rail_in_spec` |
| SIM05 rail USB steady | 3.29670–3.29967 | V | CIRCUIT_SIM | PASS27/27 so3.0–3.6V | S5 `usb_rail_in_spec` |
| SIM05 rail nhỏ nhất lúc đổi nguồn | 1.52227 | V | CIRCUIT_SIM | FAIL18/27 so3.0–3.6V;9case PASS | S5 `switch_min_in_spec` |

S1 còn xuất ripple, settling, input power, dòng tải và headroom. Ripple p-p cửa sổ ổn định và settling1% đều
ra0 theo log/raw của **mô hình tĩnh**; không dùng những số này để khẳng định đáp ứng AP2112 thật.
Case25 là xung500mA high1ms, không có phép xác nhận nhiệt hoặc cho phép tải500mA liên tục.
Mô hình chưa sweep sai số Vref±1.5%, line regulation, IQ tolerance hay động học vòng điều khiển.

S2 dùng ngưỡng0.25/0.75×VDD(t) để kiểm startup, còn `.meas t_low/t_high` dùng0.825/2.475V tại3.3V.
WROOM v1.8 tr.28 bảng6-3 là biên bảo đảm, không cho một ngưỡng chuyển duy nhất. Timing50µs và mốc2.8V
theo tr.16 bảng4-6/Fig.4-2; rail module operating vẫn phải3.0–3.6V (tr.27).
Không kết luận module thật chắc chắn boot/fail từ RC lý tưởng. Ramp chậm cần supervisor hoặc điều kiện nguồn được xác minh;
hướng dẫn [Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#chip-power-up-and-reset-timing)
cũng cảnh báo RC có thể không đủ với nguồn lên/xuống chậm.

S3 có một cực đại nội tại trên lưới khi có tụ: khoảng15.848932MHz, |Z|≈0.0669828Ω
(`resonances.csv`, case002). Max toàn dải ở100MHz không được gọi là cộng hưởng.
ESR/ESL/đường nguồn đều giả định; bố trí bốn tụ cùng node chưa thay cho extraction PCB.

S4 long line, R22Ω: overshoot0.66038V; R33Ω:0.16984V (`case004/006.log`). Với R0 là2.21997V.
Các số chỉ so sánh trong nguồn12Ω, cạnh2ns, đường50Ω lossless, tải15pF, không có clamp.
Chưa chốt R33Ω hoặc suy an toàn GPIO từ mô hình này.

S5 case009 (pack3.3V, Ri3Ω, tải danh định500mA) cho AA steady2.16347V và switch min1.52227V.
Tải là điện trở3.3/I, không phải tải constant-power/BLE; dưới3.0V được gắn out-of-spec/nguy cơ brownout,
không phải reset firmware đã đo. USB/AA độc lập, selector break-before-make100µs.
Không suy thời lượng AA hoặc nhiệt độ từ những số này.

## Lỗi đã xử lý và run cũ

Giữ nguyên mọi thư mục sau để truy vết; không dùng số của chúng thay run chính thức bên trên:

| Run cũ | Trạng thái / lý do loại khỏi kết luận cuối |
|---|---|
| `20261128T121611Z_SMOKE_RC_batch` | Smoke thăm dò đầu tiên chưa có manifest; không dùng số đo, đã thay bằng RC chính thức |
| `20261128T122201Z_SIM01_wave1` | Parser cũ chưa chặn cảnh báo ERROR node floating; công thức tổn hao IQ chưa đầy đủ; thay bằng S1 |
| `20261128T122500Z_SIM01_wave1` | BLOCKED do log báo node floating; thêm đường DC100MΩ trong model, giữ cơ chế solver tự tìm operating point |
| `20261128T122221Z_SIM03_wave1` | BLOCKED: `.if/.endif` bị Unknown control card dù exit0; log AC ANSI/dB chưa hỗ trợ |
| `20261128T122320Z_SIM03_wave1` | Chạy xong với C gần-open thay `.if`, nhưng chưa đối chứng Z độc lập; thay bằng S3 |
| `20261128T122500Z_SIM03_wave1` | Đối chứng FAIL do ESR mặc định1mΩ của L; khai báo Rser=0 rồi chạy lại S3 |
| `20261128T122333Z_SIM05_wave1` | BLOCKED giả do parser chặn cả Newton failed được Gmin phục hồi; đã phân biệt lỗi fatal/.meas với fallback hội tụ |
| `20261128T122441Z_SIM05_wave1` | Chạy đủ, có rail FAIL; thay bằng S5 sau khi model thêm Rbleed100MΩ |

LTspice có thể trả exit0 và ghi số đo sau lỗi netlist; vì thế phải kiểm nội dung log.
Ngược lại, Newton/Gmin/source stepping không thành công ở bước trung gian có thể được thuật toán sau phục hồi;
không gắn nhãn lỗi chỉ vì có chữ `failed`. Parser cuối được chạy lại trên toàn bộ log/raw chính thức.
Tài liệu hãng cục bộ `LTspiceHelp/linductor.htm` xác nhận Rser mặc định1mΩ; hash trong hậu kiểm.

## Checklist bàn giao và đề xuất cho người tích hợp

- Đã đọc trạng thái, checklist, evidence, spec, contract, cấu hình, quyết định và đúng §6.3/6.4/7.2 đề bài.
- Đã kiểm smoke, self-check, RC đối chứng, Z đối chứng, giữ raw/log và hash đầy đủ.
- Bằng chứng kết thúc phiên nằm trong handoff này và JSON hậu kiểm; không cập nhật các file dùng chung vì phạm vi worker cấm.
- Đề xuất STATUS/SESSION_STATE: sửa đường dẫn LTspice đúng, ghi SIM01–SIM05 đã CIRCUIT_SIM; SIM02 ramp chậm/SIM05 có FAIL, nghiệm thu bench còn mở.
- Đề xuất checklist: đánh dấu công cụ/netlist/run hoàn tất, chưa đánh dấu T01/boot/brownout/nhiệt hoàn tất.
- Đề xuất DECISIONS (chờ người tích hợp chốt): cho phép behavioral model chỉ phục vụ khảo sát; ghi nguy cơ EN khi ramp chậm và sụt rail khi đổi nguồn.
  Không tự thay baseline, gate G2, LDO, pin hay topology nguồn.

Wave2: lấy đúng MPN tụ và đường DC-bias/ESR/ESL; model vendor hoặc đo step-load/nhiệt cho AP2112;
đo ramp/EN/reset thực (phantom, nguồn giới hạn dòng), cân nhắc supervisor nếu ramp chậm;
đo scope clock tại chân nhận rồi chọn damping; đo Ri pack AA/PTC/contact và profile tải thu+BLE;
kiểm hold-up100µs và chính sách cấp nguồn trước khi chốt selector. T01 vẫn bắt buộc cho rail/nhiệt/brownout.
