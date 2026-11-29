# Ống nghe điện tử Bluetooth

Đồ án V1 thu âm tim và phổi qua đầu nghe ALPK2 FT-801, adapter kín và một mic số INMP441. ESP32-S3-WROOM-1-N8R8 thu mono ở 16 kHz và xuất dữ liệu thô để kiểm tra trên máy tính. Dải DSP mục tiêu là 20–500 Hz cho tim và 50–2.000 Hz cho phổi. BLE và ứng dụng di động thuộc phase cuối. [Đề bài](ong_nghe_dien_tu.md) · [Quyết định triển khai](decisions/DECISIONS.md)

## Kiến trúc V1

```mermaid
flowchart LR
    ft["Đầu nghe ALPK2 FT-801"] --> adapter["Ống ngắn và adapter kín"]
    adapter --> mic["INMP441"]
    mic -->|"I²S Philips · 16 kHz · 2×32 bit · lấy slot trái"| mcu["ESP32-S3-WROOM-1-N8R8"]
    mcu -->|"UART1 qua USB–UART · raw DMA"| host["Máy tính · raw, WAV và phân tích DSP"]
    host <-->|"USB native · nạp và debug"| mcu
    battery["3×AA alkaline"] --> selector["Chọn một nguồn"]
    usb["USB bench"] --> selector
    selector --> ldo["AP2112K-3.3"]
    selector --> divider["Cầu chia 160k/51k"]
    divider -->|"VBAT · GPIO1 ADC1"| mcu
    ldo --> rail["Rail 3V3"]
    rail --> mic
    rail --> mcu
    rail --> rc["RC EN 10k/1µF + nút RESET"]
    rc -->|"EN · brownout nội 2,98 V"| mcu
    mcu -.-> ble["BLE GATT · phase cuối"]
    ble -.-> app["Ứng dụng di động · phase cuối"]
```

Sơ đồ thể hiện kiến trúc mục tiêu D15/D25/D28/D32–D35. AP2112 còn `CONDITIONAL` theo nhiệt và tải. Reset dùng RC 10k/1 µF theo Espressif + brownout nội ESP32-S3 2,98 V (D35); Q1 chống lắp ngược pin, U5 ESD USB (D33). Giá trị còn `PROVISIONAL` chờ đo T01. Bàn giao phần cứng ở branch `hardware`. [Phần cứng V1](hardware/README.md)

## Trạng thái Phase 1

- DSP01–07 đã chạy ở mức `MODEL_SIM`. DSP02/03 có replay PCG và tám WAV nguồn KAUH v3 trong Wave 3. T04–T06 trên phantom vẫn chờ thực hiện để quyết định G2. Trạng thái Wave 1–2 (`STATUS.md`, local) · [Replay KAUH](reports/handoff/wave3_lung-replay.md) · [Protocol phantom](mechanical/phantom_protocol_t04_t07.md)
- SIM01–05 có bằng chứng `CIRCUIT_SIM`. Wave 1 còn ca FAIL ở SIM02/SIM05. Rev.B khảo sát reset và giới hạn vận hành nguồn. Các kết quả phụ thuộc model và cần T01 trên phần cứng. [Handoff Wave 1](reports/handoff/wave1_ltspice.md) · [Handoff Rev.B](reports/handoff/wave3_power-reset.md)
- Firmware capture có `BUILD_PASS` trên ESP-IDF v6.1.1 và kiểm host `TOOL_CHECK` trên dữ liệu tổng hợp. T01–T10 chưa có nghiệm thu bench/hệ thống trong các bàn giao này. [Firmware và các điểm mở](firmware/README.md)

## V2 dual-path

V2 dùng chung đầu nghe ALPK2 FT-801 và ESP32-S3-WROOM-1-N8R8. Tắt nguồn trước khi thay cartridge và chỉ nối một đầu ra I²S vào DIN mỗi lần. [Kiến trúc và hợp đồng dữ liệu](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/docs/v2/01_architecture.md) · [Master Prompt V2](docs/design/MASTER_PROMPT_V2.md)

```mermaid
flowchart TD
    ft["ALPK2 FT-801"] --> adapter["Ống PVC và đế adapter chung"]
    adapter -->|"Đổi khi tắt nguồn"| digital["Cartridge INMP441"]
    adapter -->|"Đổi khi tắt nguồn"| analog["Cartridge ICS-40730"]
    analog --> afe["AFE MCP6022 · ghép AC, bias, gain, lọc"]
    afe --> adc["ADC PCM1808"]
    digital -->|"I²S"| mcu["ESP32-S3"]
    adc -->|"I²S"| mcu
    mcu --> raw["Raw native và metadata"]
    raw --> dsp["Mono 16 kHz · DSP tim/phổi · WAV"]
```

| Gate | Trạng thái và phần còn mở |
|---|---|
| A · Nguồn và linh kiện | Hồ sơ tài liệu `HANDOFF_READY`. ICS-40730 và flex EVB tương ứng thuộc PCN EOL, nguồn mua phù hợp còn `PENDING_PROCUREMENT` và chặn bench toàn chuỗi analog. [Handoff A](reports/handoff/v2_w1-sourcing.md) · [Phương án mua](docs/design/sourcing/procurement_decision.md) |
| C1 · AFE/ADC | A1 gain 10× `CONDITIONAL`, có netlist và `MODEL_SIM`. Còn schematic KiCad analog, xác nhận rail 5 V và đo nhiễu/clock thực. [Handoff C1](reports/handoff/v2_w1-afe.md) · [Nguồn V2](docs/design/power/README.md) |
| D · Firmware | Hai preset có `FIRMWARE_BUILD` và replay `SYNTHETIC_TEST`. Clock, packing trên LA và capture vật lý `PENDING_HARDWARE`. [Handoff D](reports/handoff/v2_w1-fw.md) |
| E · Cơ khí | Đế chung và hai cartridge đã kiểm hình học danh nghĩa, `CONDITIONAL` đến khi đo mẫu thật ở G0. [Handoff E](reports/handoff/v2_w2-cad-connector.md) |
| B · DSP | Có hồi quy V1, so sánh A/B `MODEL_SIM` và regression `SYNTHETIC_TEST` với profile C1. So sánh bench/phantom `PENDING_HARDWARE`. [Handoff B](reports/handoff/v2_w1-dsp.md) · [Tích hợp AFE](reports/handoff/v2_w2-fix-s05.md) |

[Chỉ mục V2](docs/design/README.md) · [Hồ sơ bàn giao phần cứng V2](hardware/handoff/README.md) · [Thử từng khối trên bench](hardware/breadboard/) · [Danh sách chuẩn bị G0](docs/design/sourcing/g0_shopping_list.md)

## Bắt đầu trên Windows

1. Mở PowerShell tại gốc repo và dùng Python 3.10. Lệnh kiểm workspace cần chạy ở checkout chính `E:/PROJECTS/ong_nghe_dien_tu` có các thư mục và nguồn local theo catalog. Kiểm tra báo lỗi nếu thiếu thư mục, ví dụ `hardware/pcb_v1/` trong worktree chỉ có file Git. [Yêu cầu đầu vào của trình kiểm](scripts/README.md) · [Nguồn local](references/README.md)

   ```powershell
   python -m pip install -r simulation/python/requirements.txt
   python scripts/check_workspace.py
   ```

2. Chọn công cụ theo bài cần chạy. Dùng cửa sổ PowerShell riêng cho ESP-IDF để giữ môi trường Python ở bước 1 cho DSP và bench host. Với máy chưa có ESP-IDF v6.1.1, chạy script cài đặt từ gốc repo. Script cài toolchain dành cho ESP32-S3 trên ổ E và gọi kiểm phiên bản. [Script cài ESP-IDF](flow/install_esp_idf.ps1)

   ```powershell
   .\flow\install_esp_idf.ps1
   ```

   | Công cụ | Vị trí hoặc yêu cầu |
   |---|---|
   | ESP-IDF v6.1.1 | `E:/Espressif/esp-idf-v6.1.1`, toolchain `E:/Espressif/tools`. Xem [lệnh kích hoạt và build](firmware/README.md). |
   | MATLAB R2025a | `E:/Programer/bin/matlab.exe`, cần Signal Processing Toolbox cho DSP01. [Đối chiếu MATLAB](simulation/matlab/README.md) |
   | LTspice 24.x | `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`. Có thể cấu hình bằng `LTSPICE_EXE`. [Mô phỏng điện](simulation/ltspice/README.md) |
   | KiCad 10 | `kicad-cli` qua PATH hoặc `C:/Users/ADMIN/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe` trên máy bàn giao. [Kiểm schematic](hardware/schematic/main/README.md) |

3. Chọn test ID trong [đặc tả Phase 1](docs/01_phase1_sensor_simulation.md) rồi mở README của nhóm tương ứng. Với phép đo thật, dùng [quy trình bench](experiments/README.md) sau khi có fixture và xác nhận G0.

## Bản đồ thư mục

| Thư mục | Nội dung |
|---|---|
| [`requirements/`](requirements/README.md), [`decisions/`](decisions/README.md), `Instruction/` (`Instruction/README.md`, local) | Truy vết và G0, quyết định kỹ thuật, hướng dẫn phiên và quy tắc bằng chứng |
| [`docs/`](docs/README.md), [`configs/`](configs/README.md) | Đặc tả Phase 1, quy cách đầu ra và JSON mô phỏng |
| [`references/`](references/README.md) | Catalog, provenance, ghi chú và cách lấy nguồn cục bộ |
| [`simulation/`](simulation/README.md), [`dsp/`](dsp/README.md) | Python, MATLAB, LTspice và thư viện bộ lọc/phổ |
| [`hardware/`](hardware/README.md), [`mechanical/`](mechanical/README.md) | Bàn giao điện, schematic tham chiếu, CAD adapter và phantom |
| [`firmware/`](firmware/README.md), [`experiments/`](experiments/README.md), [`app/`](app/README.md) | Thu I²S, công cụ bench và kế hoạch ứng dụng cuối dự án |
| [`scripts/`](scripts/README.md), [`flow/`](flow/README.md), [`reports/`](reports/README.md) | Kiểm workspace, quy trình worker, handoff, review và log |
| `runs/` | Hiện vật cục bộ, bị gitignore. Tạo thư mục mới `runs/<yyyymmddThhmmssZ>_<test_id>_<case>/` dưới repo chính mỗi lần chạy. |

## Worktree và bàn giao

Coordinator phân công gói trong brief. Worker làm trong `E:/PROJECTS/ong_nghe_wt/<gói>`, dùng launcher `flow/wave1/launch.ps1` (`flow/wave1/launch.ps1`, local), tự kiểm và commit phạm vi được giao. Ghi lệnh, run, kết quả và điểm mở tại [`reports/handoff/`](reports/handoff) để coordinator kiểm lại và tích hợp. [Quy trình worker](flow/README.md)

Gói phần cứng nằm ở branch `hardware`, đường dẫn `hardware/handoff/`. Đọc bản trên branch bằng `git show hardware:hardware/handoff/README.md` khi ref cục bộ đã có. Bản trong checkout hiện tại và schematic nằm dưới [`hardware/`](hardware/README.md).

## Bằng chứng

`SOURCE_REPORTED` là số liệu hãng hoặc bài báo. `DERIVED` là tính toán từ đầu vào đã ghi. `TOOL_CHECK` và `BUILD_PASS` ghi kiểm môi trường, định dạng, thử tổng hợp hoặc build. `MODEL_SIM` và `CIRCUIT_SIM` phụ thuộc giả định mô hình. `BENCH_MEASURED` yêu cầu dữ liệu từ phép đo thật. `SYSTEM_DEMO` cần pipeline tích hợp. Dùng `NOT_RUN`, `BLOCKED` hoặc `PROVISIONAL` khi còn thiếu phép thử, đầu vào hoặc xác nhận thiết kế. Quy tắc bằng chứng (`Instruction/Evidence_Integrity.md`, local)

Mỗi run giữ `manifest.json`, log, dữ liệu gốc, tham số có đơn vị, phiên bản công cụ và SHA256 theo [quy cách đầu ra](docs/02_output_contract.md).
