# Ống nghe điện tử

Thu âm tim (20–500 Hz) và âm phổi (50–2.000 Hz) qua đầu nghe ALPK2 FT-801, adapter kín và hai cảm biến: **ICS-43434** (I²S số, thay INMP441 theo `D-V4-01`; INMP441 chỉ còn preset firmware legacy) và **ICS-40730** (analog, AFE MCP6022 + ADC PCM1808 trên cartridge A1). ESP32-S3-WROOM-1-N8R8 thu raw 16 kHz (USB Serial-JTAG) và truyền BLE GATT (`57E70001..0004`) tới ứng dụng .NET 8 MAUI `StethoMonitor` (nhánh/worktree `firmware` và `app` theo `D-V4-02`). [Đề bài](ong_nghe_dien_tu.md) · [Quyết định](decisions/DECISIONS.md) · [Changelog](CHANGELOG.md)

**Trạng thái:** `HANDOFF_DRAFT` — chờ kỹ sư nhận hồ sơ (phiếu 16). Mọi phép đo phần cứng `PENDING_HARDWARE`. Phiên bản cũ: tag `v1-handoff`, `v2-handoff`.

## Kiến trúc hiện hành

```mermaid
flowchart LR
    ft["ALPK2 FT-801"] --> pvc["Ống PVC tự do ≤ 30 mm"] --> ad["Adapter: top A một cổng / manifold B2"]
    ad --> dig["ICS-43434 · board mic U3"]
    ad --> ana["ICS-40730 · gá A"] --> afe["MCP6022 ×10"] --> adc["PCM1808 slave"]
    dig -->|"U3 · SD GPIO6"| mcu["ESP32-S3"]
    adc -->|"CN3 · DIN GPIO21 · MCLK GPIO8"| mcu
    mcu -->|"BCLK/WS GPIO4/5 chung"| dig
    mcu -->|"BCLK/WS GPIO4/5 chung"| adc
    mcu -->|"USB Serial-JTAG · BLE GATT"| host["Máy tính · raw, WAV, DSP"]
    bat["3×AA / USB → AP2112 3,3 V"] --> mcu
    lab["5 V lab → CN2 → F1 → Q2 → 5V_ANA"] --> adc
```

| Cấu hình | Lắp | Thu |
|---|---|---|
| A-D | Top A + ICS-43434 | DIGITAL_ONLY |
| A-A | Top A + ICS-40730/A1 | ANALOG_ONLY |
| B | Manifold B2 + cả hai mic | DIGITAL_ONLY, ANALOG_ONLY hoặc DUAL_CAPTURE |

Đúng 01 ICS-43434 + 01 ICS-40730 cho cả ba cấu hình. Board hiện hành: [PCB v1](hardware/pcb_v1/review/SUMMARY.md) (R1 cartridge = 10k). Lắp/tháo khi tắt nguồn. 5 V analog chạy pin chưa thiết kế (`BLOCKING_MANUFACTURING`).

## Đọc theo vai trò

| Bạn là | Bắt đầu từ |
|---|---|
| Kỹ sư phần cứng | [hardware/HANDOFF.md](hardware/HANDOFF.md) → [phiếu 16](hardware/handoff/16_engineer_acceptance.md) |
| Cơ khí / in 3D | [mechanical/README.md](mechanical/README.md) |
| Firmware | [firmware/README.md](firmware/README.md) · [thiết kế firmware](docs/design/fw/README.md) |
| Thiết kế, tính toán, nguồn mua | [docs/README.md](docs/README.md) |
| DSP, mô phỏng, bench | [simulation/](simulation/README.md) · [dsp/](dsp/README.md) · [experiments/](experiments/README.md) |

## Thư mục

| Thư mục | Nội dung |
|---|---|
| [`hardware/`](hardware/README.md) | **[PCB v1](hardware/pcb_v1/README.md)** (board hiện hành: KiCad, Gerber, cơ khí in 3D, kiểm chứng), schematic cũ, hồ sơ bàn giao, bench |
| [`firmware/`](firmware/README.md) | ESP-IDF v6.1.1 [`capture_i2s`](firmware/capture_i2s/README.md): ICS-43434, PCM1808, dual, BLE, DSP; khớp PCB v1 |
| [`app/`](app/README.md) | Ứng dụng .NET MAUI `StethoMonitor` (code ở nhánh `app`) |
| [`mechanical/`](mechanical/README.md) | CAD adapter FT-801, mô hình âm học, G0, in 3D, phantom |
| [`simulation/`](simulation/README.md) | LTspice, Python, MATLAB cho nguồn, AFE và DSP |
| [`dsp/`](dsp/README.md) | Thư viện DSP Python `stetho_dsp` |
| [`experiments/`](experiments/README.md) | Công cụ bench: đọc frame, WAV, kiểm capture |
| [`docs/`](docs/README.md) | Đặc tả, hợp đồng đầu ra, thiết kế theo khối, kế hoạch |
| [`decisions/`](decisions/README.md), [`requirements/`](requirements/README.md) | Quyết định kỹ thuật, truy vết yêu cầu |
| [`configs/`](configs/README.md) | Cấu hình Phase 1 (`phase1.json`) |
| [`references/`](references/README.md) | Catalog nguồn, dữ liệu số hóa, ghi chú; PDF tải về giữ ở local |
| [`reports/`](reports/README.md) | Lịch sử handoff, review, bằng chứng |
| [`scripts/`](scripts/README.md) | Kiểm workspace, hồi quy `regress.ps1` |
| [`flow/`](flow/README.md) | Điều phối worker |

Nhánh: `main` (toàn bộ), `firmware` (worktree chỉ `firmware/`), `app`, `hardware`, `mechanical`. Đầu ra mô phỏng nặng nằm ngoài git ở `E:/PROJECTS/ongnghe/temp/`.

## Chạy trên Windows

```powershell
python -m pip install -r simulation/python/requirements.txt
python scripts/check_workspace.py
powershell.exe -NoProfile -File .\scripts\regress.ps1   # hồi quy toàn bộ, ~15 phút
```

Công cụ: Python 3.10, ESP-IDF v6.1.1 (`E:/Espressif`, cài bằng [flow/install_esp_idf.ps1](flow/install_esp_idf.ps1)), MATLAB R2025a, LTspice 24, KiCad 10, FreeCAD 1.1. Run ghi vào `runs/<yyyymmddThhmmssZ>_<test_id>_<case>/` (gitignore) theo [quy cách đầu ra](docs/02_output_contract.md).

## Nhãn bằng chứng

`DATASHEET`/`SOURCE_REPORTED` số hãng · `DERIVED` tính từ đầu vào ghi rõ · `TOOL_CHECK`, `FIRMWARE_BUILD`, `SYNTHETIC_TEST` kiểm công cụ/build/dữ liệu tổng hợp · `MODEL_SIM`, `CIRCUIT_SIM` phụ thuộc mô hình · `BENCH_MEASURED`, `PHANTOM_MEASURED` cần đo thật · `PENDING_*`, `BLOCKED`, `PROVISIONAL`, `CONDITIONAL` khi còn thiếu. Mỗi run có `manifest.json`, log, raw và SHA256.
