# Bàn giao V2 · Wave 1A · Datasheet, literature và sourcing

## Task ID / Branch / Commit

`V2-W1A / v2w/w1-sourcing`. Baseline `4d4ab228670fd5f9d9f0939013f9f76e0811011b`. Commit giao tài liệu tra bằng `git log -1 --format=%H -- reports/handoff/v2_w1-sourcing.md`.

## Goal

Cung cấp thông số có trang/hình/bảng để W1C/W1E bắt đầu, khảo sát nguồn mua theo §5.1 và ghi điều kiện mở bench analog. Dự toán cho một bộ thử hai cartridge dùng chung MCU/đầu nghe và một ADC.

## Inputs and source revisions

- Master §1–3, §5, §15–16, quyết định D15–D36, hợp đồng output và bàn giao V1. D20 giữ R03 ở mức tham khảo qua ghi chú, R02 và bản IEEE R04 dùng PDF người dùng cung cấp.
- ICS-40730 DS-000139 Rev. 1.1, AN-1165 Rev. 1.0, PCN-000772, INMP441 DS-INMP441-00 Rev. 1.1, PCM1808 SLES177B, PCM1860/61 SLAS831D, MCP6022 DS20001685F, MCP6002 DS20001733L, model Microchip Rev. B. URL và SHA‑256 trong [kiểm kê nguồn](../../docs/design/sourcing/source_audit.md).
- Snapshot sourcing ngày 29/11/2026 UTC+7. Bản đọc trực tiếp và chỉ mục công khai dùng để ghi giá/variant. Bảng chi phí baseline từ [BOM V1](../../hardware/handoff/bom_v1_summary.csv).

## Commands executed / tool versions

- `$env:PYTHONIOENCODING='utf-8'`, `py -3.10 docs/design/sourcing/audit_sources.py --fetch --render` để tải/kiểm chữ ký, revision và hash, trích trang và render. `py -3.10 docs/design/sourcing/audit_sources.py --render` để làm lại từ bản local. Python 3.10.11, PyMuPDF 1.28.2, Requests 2.31.0.
- GET bằng Python Requests và đối chiếu trang hãng/kênh mua qua web. Đối chiếu SHA‑256 các URL TI bằng byte gốc. `git diff --cached --check` kiểm patch.

## Artifacts and evidence paths

| Đầu ra | Đường dẫn |
|---|---|
| Bảng sensor, ADC và op-amp | [sensor_specs.md](../../docs/design/sourcing/sensor_specs.md) |
| PDF/revision/hash và sai khác từ brief/trang hãng | [source_audit.md](../../docs/design/sourcing/source_audit.md) |
| CSV 15 cột theo §5.1, ứng viên và dự toán | [sourcing_v2.csv](../../docs/design/sourcing/sourcing_v2.csv) · [bom_budget.md](../../docs/design/sourcing/bom_budget.md) |
| Đối chiếu R01–R04 | [literature_v2.md](../../docs/design/sourcing/literature_v2.md) |
| Entry point | [audit_sources.py](../../docs/design/sourcing/audit_sources.py) |
| PDF, ZIP gốc | `E:/PROJECTS/ong_nghe_dien_tu/references/{datasheets,papers,vendor_models}/` |
| Hai manifest tái lập tại repo chính | `runs/20261128T172536Z_V2-W1A_source_audit/manifest.json`, `runs/20261128T172600Z_V2-W1A_source_audit/manifest.json` |
| Log HTTP và probe model | `runs/20261128T171532Z_V2-W1A_source_audit/http_seed_checks.txt` và `runs/20261128T170837Z_V2-W1A_source_audit/model_endpoint_attempts.txt` ở repo chính |

## Results

- **Gate A tài liệu — `HANDOFF_READY`.** Có bảng trích trang, kiểm kê nguồn/MPN/revision, BOM ứng viên, blocker. Kiểm tài liệu đủ dùng cho mô hình tham chiếu.
- **Bench analog — `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH`.** PCN-000772 xác nhận EOL cho bare ICS-40730 và flex eval. Ba kênh ưu tiên chưa có listing đúng mã xác minh được. JLC có listing bare IC theo yêu cầu báo giá, DigiKey UK có đúng flex eval theo catalog quốc tế. Chủ dự án cần duyệt ngoại lệ và có xác nhận giao trước khi mở bench.
- **ADC và chi phí — `CONDITIONAL`.** PCM1808 module cho bench, PCM1808PWR cho schematic. Một dự phòng là PCM1861DBT, có listing Mouser ngoài ưu tiên. Dự toán PCM1808 **1.848.612–2.738.612 đ**, PCM1861DBT **1.889.612–2.839.612 đ**, gồm phần dự trù và giả định theo [dự toán](../../docs/design/sourcing/bom_budget.md).

## Scope of evidence

`SOURCE_REPORTED` cho datasheet, PCN, paper và quan sát trên listing. `TOOL_CHECK` cho chữ ký, ZIP CRC, SHA‑256, render, CSV và tính tái lập. `DESIGN_ASSUMPTION` cho chọn ADC/AFE, các phép quy đổi và dự toán chưa có giá. Chưa có `BENCH_MEASURED` hoặc `PHANTOM_MEASURED`.

## Limitations / assumptions

- Brief hãng Rev. 0.1 đọc từ chỉ mục, GET gốc 404. Datasheet Rev. 1.1 quyết định tham số mô hình. Không có giới hạn C tải trực tiếp cho ICS-40730 trong bảng điện. Noise A-weighted cần bổ sung PSD nếu phân tích 20–60 Hz.
- Các trang Shopee có thể trả HTTP 200 với nội dung giống nhau giữa nhiều ID. Giá chỉ mục, quy cách và giao cần `MANUAL_CHECK`. Seed MCP6002 trả 404 trên cả hai domain. Không xác nhận tồn kho, chưa xác nhận chi phí trọn gói/lô hoặc đặt hàng.
- Model hãng thuộc gói AFE về tương thích LTspice và đối chiếu noise/headroom. ADC module cần xác minh PCB thực tế, nguồn, strap, clock và connector. Dự toán lấy một bộ và một mic analog. Thiết bị lab dùng nguồn sẵn có.

## Impact on V1 and shared interface

Giữ D28 cho nhánh INMP441, D31 dừng dưới 4,0 V, D32 160 kΩ/51 kΩ, D36 30 ms và D35 RC 10 kΩ/1 µF + brownout 2,98 V. Dùng nguồn tham chiếu V1 để dự toán vì gói này chỉ thay đổi tài liệu sourcing. Đối với PCM1808 slave chuyển yêu cầu 5 V analog, 3,3 V logic và SCKI đồng bộ cho W1C/W1D. W1E dùng H. 8–10 của ICS Rev. 1.1 để định nghĩa carrier tạm thời. Các gate digital/analog vật lý mở sau khi có mẫu và đo.

## Open decisions / next step

**Đề xuất D-V2-01 (coordinator cấp số chính thức).** Giữ ICS‑40730 cho nhánh analog. Mặc định tiếp tục thiết kế/mô hình khi bench analog bị chặn. Nếu owner duyệt ngoại lệ nguồn mua, khảo sát một ICS‑40730 bare từ JLC theo lô/marking, giá giao trọn gói, ETA và phương án lắp bottom-port. PCM1808 tiếp tục là ADC tham chiếu. PCM1861DBT là ADC dự phòng duy nhất khi cần kiến trúc 3,3 V/vi sai và điều kiện mua khả thi. W1C/W1D chốt clock/rail tại bench. W1E xác nhận port/fit trên mẫu.

## Tự kiểm

| Mục bắt buộc | Kiểm đã thực hiện |
|---|---|
| §5.2, tải đúng file/revision | So header, mở PDF, đối chiếu trang mã/revision và hash. AN-1165 và INMP441 cần đọc text theo thứ tự PDF để tránh footer bị tách dòng sai. PCM1860 và PCM1861 trùng hash thực tế. MCP6002 local là revision L. ZIP model có member nguyên gốc, Rev. B và tham chiếu MCP6022 trong header. |
| §5.3, hai mic và AFE | Đối chiếu từng hàng INMP441 B. 1–3, B. 7, H. 5/14/16. ICS B. 1/3/4 và H. 2–11 kiểm supply, current, bias, Z/C tải, PSR, LF/AOP, swing, pinout, kích thước, reflow và cổng. Op-amp đối chiếu B. 1-1/1-2 và H. 2-8/2-12. |
| §5.3, hai ADC | Dò bảng điện §6.3/6.5, B. 1–3, H. 11–12/24/26 SLES177B và B. 1/4/5, §7.3/7.5/9.3.16 SLAS831D. Đã sửa số trang H. 26 (tr. 19), B. 1 PCM186x (tr. 29) và vị trí H. 24 sau khi nhìn trang PDF. |
| §5.1, nguồn và ngân sách | CSV đọc được toàn bộ 33 dòng, 15 cột, đúng thứ tự và không lặp cặp MPN/URL. So seed và snapshot dự toán theo quy cách lẻ/gói. Cộng riêng phần giả định, tính lại tổng và kịch bản mic dư. |
| §5.2, literature | Đối chiếu R01 đường ADC analog/SPI và MEMS số/I²S, R02 H. 3 adapter, R03 theo D20 và R04 các hình phantom/màng. |
| Render và đọc trang | Render contact sheet từng trang nguồn trong dải trích dẫn, xem bố cục và các hình/bảng mấu chốt. Đã xem bản render 5 tệp Markdown trên Edge và kiểm cấu trúc CSV. |
| Chạy lại | Hai lần chạy từ nguồn local ở các run trên cho cùng SHA‑256 của 12 PDF, 1 ZIP, bộ tài liệu trong thư mục sourcing và toàn bộ 41 đầu ra. Kết quả kiểm CSV 33 dòng trùng nhau. Kiểm 13 liên kết local đều trỏ tới tệp có thật. |

Các cách kết quả có thể sai đã kiểm

1. **Đảo OUT+ và OUT− hoặc lấy Z theo Product Center.** So trực tiếp Rev. 1.1 H. 2/B. 4 và tr. 14, đối chiếu B. 1. Pin 2 là OUT+ 180 Ω, pin 3 là OUT− 250 Ω.
2. **Lấy 124 dB SPL/25 Hz từ brief hoặc trộn PSR với PSRR.** Đọc B. 1 và H. 3–5, ghi riêng điều kiện và dùng 123 dB SPL, 20 Hz typical. Xét PCN riêng cho EOL.
3. **Bỏ SCKI hoặc đổi frame/rail theo quảng cáo module.** H. 26, B. 1–3 và §6.3 xác nhận SCKI, slave 64 BCK/frame cho phương án 256×, 5 V/3,3 V. Mốc HPF tính lại từ Fs.
4. **Đọc chung HTTP 200 thành còn hàng hoặc nhầm giá hai IC là đơn giá.** So hash payload các seed Shopee, đối chiếu ID/tiêu đề/gói 2 trên chỉ mục. Giữ `MANUAL_CHECK`, 36.000 đ/gói. Ngân sách chọn module, không cộng bare ADC.
5. **Đọc model theo tên linh kiện hoặc nhầm current typical 3,3 V.** Đối chiếu header ZIP và cột max dòng ICS. Model gọi `MCP6021`. ICS tại 3,3 V chỉ có 375 µA max.
