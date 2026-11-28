# Wave 3 · BOM Việt Nam và MAX809T

Ngày 28/11/2026, worktree `E:/PROJECTS/ong_nghe_wt/bom-vn`, branch `wave3/bom-vn`, baseline `8cf7d8a5c3b28f2e470b13f6b2ff7e0de64bde7f`.

- Đã tra bốn kênh Hshop, Thế Giới IC, IC Đây Rồi và Shopee cho 11 mã BOM, gồm TLV803 của Rev.B làm đối chứng, và 9 nhóm thụ động, nút, đầu nối. Bảng có 96 dòng gồm nhà bán dự phòng, giá/tồn quan sát được, trạng thái khớp mã và tìm kiếm `MANUAL_CHECK`. AP2112 trên Shopee có listing nêu đúng mã đích và nguồn do người dùng xác nhận, chi tiết biến thể và tồn kho cần kiểm khi mua. JLC Việt Nam có listing đúng mã MAX809TEUR+T ADI và ESP32-S3-WROOM-1-N8R8. [CSV](../../hardware/handoff/bom_sourcing_vn.csv) · [Tóm tắt mua hàng](../../hardware/handoff/sourcing_vn.md)
- Schematic chọn MAX809TEUR+T SOT-23-3 active-low push-pull. RESET_N đi qua R1 8,2 kΩ ±1% đến EN, R13 100 kΩ ±1% kéo RESET_N xuống GND theo mạch hãng, C5 100 nF bypass, C6 DNP. SW2 kéo EN xuống sau R1. USB-Serial/JTAG gốc xử lý tự vào download mode, BOOT/RESET tay và UART0 dùng để phục hồi. [Schematic](../../hardware/schematic/stethoscope_v1/README.md) · [Tính R/C và timing](../../hardware/handoff/reference_circuits.md#reset-và-nạp--rst-0103-mcu-01)
- Đã cập nhật BOM, RST-01–03, USB-02, pin map, Q01–Q02 và tiêu chí đo T01. Tham số và corner mô hình push-pull đã bàn giao Codex-C. [Yêu cầu](../../hardware/handoff/requirements.md) · [Tham số model](../../hardware/handoff/max809t_model_params.md) · [Điểm mở](../../hardware/handoff/open_questions.md)

## Datasheet và truy vết

`E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/MAX803-MAX810Z_Rev11_ADI.pdf` là bản Maxim/Analog Devices **19-0344 Rev.11, 10/17**, 8 trang. Đã xác minh chữ ký `%PDF` và SHA256 **`10caf212e77acdb6741e1c40c65af1e5b370ad682e6fcbfd05d1919a069253be`**. Đã đọc bản trên ADI. Kết nối tải trực tiếp từ máy làm việc bị reset/timeout, nên tệp cục bộ lấy qua bản sao lưu trữ Adom và đối chiếu tiền tố SHA256 công bố `10caf212e77acdb6`. Bản Rev.10 cũ vẫn là nguồn lịch sử. [URL hãng](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [URL tải bản sao](https://wiki.adom.inc/api/pages/adom/max810leur-t/files/docs/max810leur-t-datasheet.pdf?v=c46390ea52ad.b1) · [Nguồn tiền tố hash](https://wiki.adom.inc/adom/max810leur-t/files/README.md)

Nguồn pinout MAX809T là ADI Rev.11 tr.5. Symbol mới nằm trong `lib/Stetho.kicad_sym` và `generate.py`. KiCad 10.0.8 dùng bộ ký hiệu chuẩn đã ghi trong handoff schematic gốc, tag 10.0.8 commit `45efbd93be87e365a21d743daf9b8a07e6414df6`, CC-BY-SA 4.0 kèm ngoại lệ KiCad. Không lấy code từ `references/upstream/`. [Handoff schematic gốc](wave3_schematic-src.md) · [Giấy phép thư viện](https://www.kicad.org/libraries/license/)

## Tái lập và run

Từ root worktree chạy:

```powershell
$ErrorActionPreference = 'Stop'
$cli = 'C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe'
$src = 'hardware/schematic/stethoscope_v1'
$sch = "$src/stethoscope_v1.kicad_sch"
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_HW_SCH_erc_max809'
New-Item -ItemType Directory -Path $run | Out-Null
python "$src/generate.py"
& $cli version
& $cli sch erc --exit-code-violations $sch -o "$run/erc.rpt"
& $cli sch export pdf $sch -o "$run/stethoscope_v1.pdf"
& $cli sch export netlist $sch -o "$run/stethoscope_v1.net"
python "$src/check_netlist.py" "$run/stethoscope_v1.net"
```

Run bàn giao `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T132615Z_HW_SCH_erc_max809/` chứa `manifest.json` với SHA256 nguồn, input và output, `run_kicad.ps1`, `metrics.csv`, báo cáo ERC, netlist, PDF 8 trang, ảnh sheet reset và log kiểm. Dùng `check_pdf.py` và `check_bom_and_isolation.py` trong run để lặp kiểm PDF, CSV và đối chứng sai chân.

Các run trước được lưu riêng. `20261128T131834Z_HW_SCH_erc_max809` và `20261128T132343Z_HW_SCH_erc_max809` đạt ERC nhưng nhãn trên trang reset cần chỉnh. `20261128T132438Z_HW_SCH_erc_max809` đạt ERC và netlist, bộ kiểm PDF đếm cả chữ R1 trong ghi chú nên báo lỗi. Run bàn giao kiểm đúng cặp nhãn cạnh ký hiệu R1 và đã xem bản render.

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---|---|---|---|
| BOM-VN-01 | 11 mã BOM, 20 nhóm kể cả phần bổ sung, 96 dòng. Đủ bốn kênh cho từng mã BOM | mã / nhóm / dòng | SOURCE_REPORTED từ listing + TOOL_CHECK CSV | PASS kiểm bao phủ. Áp dụng trạng thái từng dòng khi đặt |
| BOM-VN-02 | MAX809TEUR+T JLC Việt Nam 27.500 cho 1–9, tồn hiển thị 7.122 | VND/cái, cái | SOURCE_REPORTED từ listing ngày tra | PROVISIONAL báo giá/tồn khi mua |
| RST-DS-01 | VTH 3,04/3,08/3,11 tại 25 °C, 3,00–3,15 tại −40…+85 °C | V | SOURCE_REPORTED, ADI tr.2 | PASS đối chiếu giá trị suffix T |
| RST-DS-02 | tRP 140/240/560 tại −40…+85 °C, 100–840 tại +85…+105 °C | ms | SOURCE_REPORTED, ADI tr.3 | PASS đối chiếu bảng. T01 NOT_RUN |
| RST-DS-03 | 1 GND / 2 RESET_N push-pull active-low / 3 VCC, SOT-23-3. VOL ≤0,30 ở VCC >1,0 và sink 50 µA, VCC min toàn dải của EUR 1,2 | pad / V | SOURCE_REPORTED, ADI tr.2–5, 7 | PASS đối chiếu pin và điều kiện |
| RST-EN-01 | Khi nút chập EN xuống GND, dòng U3 ≤479,8 tại VCC 3,6 V. Với đường kéo xuống 100 Ω và rò 10 µA, EN ≤44,8 mV tại 3,6 V | µA / mV | DERIVED từ mạch và điều kiện VOH | PROVISIONAL, chờ SIM02 push-pull/T01 |
| RST-EN-02 | Biên VIH +74,7 tại VCC tiến tới 3,15 V từ phía trên, biên VIL +367,2 tại VDD 3,0 V, giả thiết rò ±10 µA. C6 1 nF cho khoảng 28,9 µs đến VIH theo bước áp bảo thủ | mV / µs | DERIVED | PROVISIONAL, C6 mặc định DNP |
| RST-EN-03 | Đáy rail mục tiêu 3,135 V thấp hơn VTH max 3,15 V khoảng 15 mV trước ripple | mV | DERIVED | PROVISIONAL. Có corner có thể không nhả EN |
| HW-SCH-01 | 0 lỗi, 0 cảnh báo ERC KiCad 10.0.8 | lỗi / cảnh báo | TOOL_CHECK | PASS theo cấu hình mặc định |
| HW-SCH-02 | 12 net kiểm trên 54 net xuất, RESET_N và EN tách qua R1, đối chứng đổi U3:2 bị báo lỗi | net | TOOL_CHECK | PASS |
| HW-SCH-03 | 8 trang, trang 3 reset, R1 và giá trị hiện riêng | trang | TOOL_CHECK | PASS export và xem trang sửa |
| USB-SJ-01 | USB-Serial/JTAG gốc có tự vào download mode. V1 bỏ DTR/RTS ngoài | chức năng | SOURCE_REPORTED, Espressif | PROVISIONAL, native USB trên board NOT_RUN |

## Đề xuất coordinator và việc tiếp theo

- **D22 đề xuất:** Theo quyết định người dùng 28/11/2026, thay supervisor ứng viên open-drain ở D16 bằng **ADI MAX809TEUR+T** push-pull active-low, SOT-23-3. Dùng R1 8,2 kΩ nối RESET_N→EN, R13 100 kΩ xuống GND, C6 DNP và SW2 phía EN. Nạp qua USB-Serial/JTAG gốc, có BOOT/RESET tay và UART0 dự phòng. Dùng AP2112K-3.3TRG1 Diodes theo baseline, người dùng xác nhận có nguồn Shopee. Mạch MAX809T chờ SIM02 push-pull và T01 trước release.
- **STATUS/SESSION_STATE:** Ghi run ERC + PDF + netlist ở mức TOOL_CHECK, nguồn BOM ở mức SOURCE_REPORTED và các phép tính ở mức DERIVED. Giữ lịch sử SIM02 RC-only FAIL, SIM02 Rev.B TLV và SIM05. T01, biên rail và khả năng nạp trên board còn mở.
- **Codex-C:** Dùng tham số Rev.11, quét cực trị VTH/tRP, glitch/brownout, nguồn thấp, xung tải, giữ RESET khi HIGH và C6 DNP/1 nF. Xác định rail startup floor, nhiệt độ và guard band cụ thể. Giữ số đo/điều kiện tách khỏi model. [Tham số và điều kiện sweep](../../hardware/handoff/max809t_model_params.md)
- **Điện/firmware:** Xác nhận đúng mã và lô khi nhận, kiểm MAX809T trên fixture và đo T01 đồng thời VIN, 3V3, RESET_N, EN. Kiểm nạp USB gốc và phục hồi bằng BOOT/RESET hoặc UART0, sau đó tiếp tục T02–T03. [Trình tự T01](../../hardware/handoff/test_points_bringup.md#t01--nguồn-reset-và-nạp)
