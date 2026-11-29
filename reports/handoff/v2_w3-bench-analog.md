# Bàn giao Wave 3 · Bench analog A1

## Task ID / Branch / Commit

`w3-bench-analog` · `v2w/w3-bench-analog` · tài liệu bench `d475734700529d847afaf98de2c3ebe7b26476ba`. Baseline build và công cụ `e31995a2b2b1b5a68161e621ff211e9435b111e9`.

## Goal

Chuẩn bị để owner lần lượt kiểm PCM1808, MCP6022 gain 10× và chuỗi ICS-40730 → MCP6022 → PCM1808. Bàn giao dây theo nhãn đã truy chân, BOM thử, phiếu đo và lệnh thu/phân tích. [Master V2 §3, §6, §11, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- D-V2-08–11 và D31/D32/D35/D36. ICD 08 dùng JST XH 8 chân. Đối chiếu netlist repo với bản Codex-C sau chỉnh schematic tại commit `2194f65c4e2a9dc41823c629c85924a1f85ea530`. Diff đổi metadata export và thứ tự một dòng khai báo pin; phép kiểm kết nối và BOM khớp. [Quyết định](../../decisions/DECISIONS.md) · [ICD 08](../../hardware/handoff/08_pin_map_icd.md) · [Netlist A1](../../hardware/schematic/cartridge_a1/cartridge_a1.net) · [Bản netlist Codex-C đã kiểm](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_doccheck/analog_v2_codex-c.net>)
- Mức tham chiếu từ Gate C1 và tài liệu TI PCM1808 SLES177B, Microchip DS20001685F, TDK DS-000139 Rev. 1.1. Rà bản PDF local đã duyệt, dấu `%PDF`, SHA256 và revision. [Thiết kế và ngân sách A1](../../docs/design/afe/design.md) · [URL, trang và SHA256](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_doccheck/sources.json>)
- Trạng thái ICS-40730/carrier theo tờ trình procurement. Capture preset PCM1808 và schema CLI theo firmware và bộ công cụ đã tích hợp. [Procurement](../../docs/design/sourcing/procurement_decision.md) · [Hợp đồng capture](../../docs/design/fw/capture_contract.md)

## Commands executed / tool versions

ESP-IDF v6.1.1 và Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, pyserial 3.5. Render bằng markdown-it-py 4.0.0, Playwright 1.65.2 với Edge headless, PyMuPDF 1.28.2. Chạy `idf.py set-target esp32s3` rồi `build` theo khối lệnh README trong hai thư mục riêng. Chạy `esptool --chip esp32s3 image-info` trên hai binary.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net
$audit = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_doccheck'
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py "$audit/analog_v2_codex-c.net"
py -3.10 experiments/tools/check_bench_v2.py --case w3analog28181923v1
py -3.10 experiments/tools/check_bench_v2.py --case w3analog28181923v2
py -3.10 experiments/tools/check_bench.py
git diff --check
```

## Artifacts and evidence paths

- [Quy trình và Gate C1](../../hardware/breadboard/README.md) · [Đấu dây](../../hardware/breadboard/wiring.md) · [BOM](../../hardware/breadboard/bom_thu.md) · [Phiếu đo](../../hardware/breadboard/phieu_do.md)
- Manifest cùng SDKCONFIG, binary, log và hash cho [build lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_verify1/manifest.json>) và [build lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_verify2/manifest.json>).
- [Manifest tự kiểm, render và nguồn](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_doccheck/manifest.json>) · [Đối chiếu hai lượt](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T181923Z_W3_ANALOG_doccheck/comparison.json>)

## Results

| ID | Trạng thái và kết quả |
|---|---|
| A-B01 | `PENDING_HARDWARE`. Có thể chạy với PCM1808/fixture phù hợp. Đã ghi mức khởi đầu 0,10 Vpp và trần thử đề xuất 2,00 Vpp, kèm hiệu chuẩn scale từ vùng tuyến tính. |
| A-B02 | `PENDING_HARDWARE`. Có thể chạy với MCP6022, mạng A1 và PCM1808 đã qua A-B01; mốc 10× và noise input-referred theo dải đã có trong phiếu và README. |
| A-B03 | `BLOCKED` · `BLOCKING_ANALOG_BENCH` do `PENDING_PROCUREMENT` cho ICS-40730 đúng mã và carrier đã lắp. Lệnh và tiêu chí 480.000 mẫu tại 1 kHz đã có. |
| Lặp build | `FIRMWARE_BUILD`. Hai lượt build PASS với cùng SHA256 SDKCONFIG và binary 223.296 byte. Cả hai image có hash xác thực hợp lệ. SHA256 hai binary khác nhau và esptool ghi thời điểm compile khác nhau. |
| Lặp phân tích | `SYNTHETIC_TEST`. Hai lượt PASS, khớp 21 ca, 3.647 giá trị/trạng thái metric và SHA256 của 95 wire tổng hợp. Bao gồm A-B01/02/03, G2/G3 và các ca clipping, drop, Fs, slot hoặc thiếu đầu vào. |

## Scope of evidence

`HANDOFF_READY` cho gói tài liệu. Gain, coupling, headroom và noise budget là `MODEL_SIM` theo Gate C1. Kết quả build và hồi quy ở mức công cụ đã nêu. Flash, trace scope/LA, hiệu chuẩn, capture serial và phantom đều chờ fixture thật.

## Limitations / assumptions

- Fixture bare theo netlist nối cứng ba strap xuống DGND. ICD mô tả biến thể kéo xuống 10 kΩ. Module cần truy nhãn và kiểm mức thấp, rail, tụ, oscillator và hướng clock trên mẫu trước khi nối.
- Trần thử 2,00 Vpp, mốc tuyến tính 0,25 dB và `max_abs_dc_fs` 0,05 FS là giá trị đề xuất để owner chốt trước đo. Mốc ADC 3,00 Vpp điển hình áp dụng tại VCC 5 V và cần hiệu chuẩn fixture. Độ nhiễu thực, PSRR, stability, bias, settling và SPL trong cavity còn mở.
- Nhà sản xuất đặc tả noise PCM1808 ở điều kiện khác Fs 16 kHz và dải bench. Noise tích phân tại breadboard gồm ADC, AFE và setup. Cần lưu BW, termination và bất định.

## Impact on V1 and shared interface

Phạm vi diff gồm tài liệu breadboard và handoff. Các mục D-B01/D-B02, P-B01/P-B02 và G1–G4 tiếp tục dùng quy trình V1/V2 hiện hành. Hồi quy host V1 bằng `check_bench.py` PASS. Analog dùng preset I2S3 và J_CART 8 chân. [Manifest hồi quy V1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T182903Z_TOOL_CHECK_bench_fw/manifest.json>)

## Open decisions / next step

**Đề xuất D-V2-12, coordinator cấp số chính thức.** Chấp nhận bench theo thứ tự A-B01 → A-B02 → A-B03 và giao owner đo ngay các ca điện khi có fixture. Đồng bộ cách ghi strap giữa ICD và sơ đồ để mô tả đúng biến thể bare nối cứng và cách kiểm module. Chốt scale, noise, headroom và settling bằng run vật lý. Giữ `BLOCKING_ANALOG_BENCH` cho A-B03 tới khi có ICS-40730 và carrier lắp được.

## Tự kiểm

| Spec và cách kết quả có thể sai | Kiểm tra |
|---|---|
| §3, §6.3, §11.1 · Đảo pin 1 hoặc đưa 5 V vào miền số | Rà đủ tám chân JST theo ICD, ba rail/nút VREF, chân 1–14 và recommended ratings PCM1808 tr. 3–4, hồi mass/decouple tr. 19 và 21. Đối chiếu netlist tại cả hai worktree với BOM 38/38 và 17 net/87 chân nối. Mẫu thật phải qua continuity và short trước cấp nguồn. |
| §3, §8.1, §11.1 · Nhầm BCK với SCKI, mode master hoặc lấy slot phải | So SLES177B tr. 14 Bảng 1, tr. 16 Bảng 2–3 và tr. 17 Hình 24 với GPIO/clock preset và netlist, kiểm default slot 0. Hồi quy proof dịch 8 và từ chối dịch sai. Scope/LA vật lý chờ fixture. |
| §6.2, §11.1 · Đảo tỷ số attenuator, sai Vpp/Vrms hoặc chồng tụ AC | Rà MCP6022 tr. 1, 3–4, PCM1808 tr. 4, 6, 19 Hình 26 và TDK tr. 3 Bảng 1, tr. 6 Bảng 4, tr. 8–9 Hình 7. So 3 Vpp ↔ 1,061 Vrms, 2 Vpp ↔ 3,52 dB dư, gain 1+9/1; pin OUT− hở và mỗi đường giữ một tụ. |
| §6.2, §11.1 · Dùng sai bandwidth hoặc đo DC bằng PCM | Đối chiếu bảng noise Gate C1 và HPF PCM1808 tr. 6, 14. Phiếu tách ADC nền SHORT/TERMINATED, noise AFE quy MIC_P, PSD theo dải và bias đo scope. |
| D31–D36, D-V2-11 · Sense sai rail khiến STOP hoặc nhầm 30 ms với 3,5 s | Kiểm SDKCONFIG của cả hai lượt, đối chiếu cầu 160/51 kΩ, ngưỡng 4,0 V, lựa chọn BOR và 219 × 256 mẫu. Tính lại biên GPIO1 ở VIN 5,5 V với sai số điện trở 1%. |
| §2.8, §15–16 · Thiếu bằng chứng, lẫn mô phỏng với phép đo hoặc khó đọc | So ID/trạng thái của cả bốn tài liệu, render và tự xem từng trang tài liệu cùng 15 trang datasheet đã dẫn. Rà liên kết cục bộ, so run mới, lưu kết quả FAIL có chủ đích của hồi quy. |
