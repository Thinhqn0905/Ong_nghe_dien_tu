# Bàn giao Wave 3 · Công cụ phân tích bench V2

## Task ID / Branch / Commit

`w3-benchtools` · `v2w/w3-benchtools` · commit triển khai `bef5bfdbb04df28e8444044b9d032102004db63b`. Baseline tích hợp firmware `043d5771bc28138251c138d6d08f8d2d439f1cc1`.

## Goal

Chuẩn bị luồng thu và phân tích A-B01/A-B02/A-B03 và A/B G2/G3 cho owner, dùng I2S2, metadata và dữ liệu PCM24. Bàn giao ICD firmware, kiểm thử tổng hợp và regression V1. [Master V2 §3, §8.1, §11, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions

- Handoff W1-D, header C và parser đã tích hợp, D15–D36, quy cách đầu ra, pha bench V1 và các dải DSP từ `configs/phase1.json`. D31/D32/D35/D36 áp dụng dừng <4,0 V, cầu 160 kΩ/51 kΩ, RC EN + brownout 2,98 V và chờ 30 ms. [Firmware W1-D](v2_w1-fw.md) · [Quyết định](../../decisions/DECISIONS.md) · [Quy cách đầu ra](../../docs/02_output_contract.md) · [Cấu hình DSP](../../configs/phase1.json)
- INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12, ICS-40730 DS-000139 Rev. 1.1 tr. 1, 4, 9 và PCM1808 SLES177B tr. 4, 6, 14, 16–17, 19. Dùng PDF đã lưu, kiểm chữ ký `%PDF`. Manifest render ghi SHA256 của từng tệp. [Nguồn và trang render](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T172832Z_W3_DOC_datasheets/manifest.json>) · [Nguồn W1-D](v2_w1-fw.md)
- Test pin dùng `sdkconfig.h` ESP-IDF v6.1.1 từ hai build Gate D có sẵn. [Manifest build nguồn](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171008Z_D_GATE_fw_replay1/manifest.json>)

## Commands executed / tool versions

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3 và pyserial 3.5. Test pin dùng MinGW GCC 6.3.0. Lệnh GCC với đường dẫn đầu vào cho từng profile nằm trong manifest test pin.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/check_bench_v2.py --case final1
py -3.10 experiments/tools/check_bench_v2.py --case final2
py -3.10 experiments/tools/check_bench.py
py -3.10 E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173838Z_W3_REPLAY_compare/compare.py
git diff --check
```

Luồng CLI `bench.py capture --wire-file` → `bench.py inspect` được chạy thêm với ID A-B03. Mỗi lượt phân tích gọi `bench_v2.py --test-id … --case … --plan …` trong subprocess. [Manifest capture CLI](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173740Z_A-B03_w3_cli_capture/manifest.json>) · [Manifest inspect CLI](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173744Z_A-B03_w3_cli_inspect/manifest.json>) · [Lệnh phân tích và đối chiếu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173838Z_W3_REPLAY_compare/manifest.json>)

## Artifacts and evidence paths

- Hợp đồng I2S2, pin/role/Kconfig, setup/packing, scale, bandwidth và cách lập kế hoạch đo. [ICD capture](../../docs/design/fw/capture_contract.md)
- Entry point phân tích và fixture định lượng. [bench_v2.py](../../experiments/tools/bench_v2.py) · [check_bench_v2.py](../../experiments/tools/check_bench_v2.py) · [bench.py](../../experiments/tools/bench.py)
- Fixture, plans và kết quả tổng hợp của hai lượt trong repo chính. Hai lượt khớp 12 ca với 1.116 dòng giá trị/trạng thái, SHA256 của 91 file wire và 21 đầu ra WAV/JSON so sánh. [Lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173627Z_W3_SYNTH_final1/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173627Z_W3_SYNTH_final2/manifest.json>) · [Đối chiếu trên mã bàn giao](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173838Z_W3_REPLAY_compare/replay-comparison.json>)
- [Regression Python, lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T172835Z_TOOL_CHECK_bench_fw/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173627Z_TOOL_CHECK_bench_fw/manifest.json>) · [Test pin, lượt 1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T172832Z_W3_REG_battery/manifest.json>) · [Lượt 2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173624Z_W3_REG_battery_replay/manifest.json>)

## Results

| Hạng mục | Trạng thái | Mức và tiêu chí |
|---|---|---|
| A-B01 | PASS | `SYNTHETIC_TEST`. Noise SHORT và TERMINATED, sweep, fit tuyến tính ba mức, ngoại suy 3 Vpp từ slope fixture và THD+N −40 dB từ sóng hài 1%. |
| A-B02 | PASS | `SYNTHETIC_TEST`. Đủ 8 điểm, gain ở 100 Hz đúng 20 V/V, đáp tuyến 20 Hz đúng −6,02 dB so với 100 Hz, noise quy đầu vào đúng theo tỷ số đã đặt. |
| A-B03 | PASS | `SYNTHETIC_TEST`. Bốn điểm thấp, 1 kHz, mean 0,01 FS, WAV PCM16 mono 16 kHz dài 480.000 mẫu và byte đầu khớp scale. |
| G2, G3 | CONDITIONAL | `SYNTHETIC_TEST`. Đúng ba cặp, G2 phân giải delta 20–60 Hz và ghi `inconclusive` tại 500 Hz. G3 khớp delta SNR heart khoảng 6,02 dB, ghi `inconclusive` với lung, xuất WAV raw/DSP và kiểm band energy của noise/handling. |
| Ca lỗi và thiếu | PASS kiểm thử | `SYNTHETIC_TEST`. Clipping, drop, lệch DC, Fs sai và sai slot đều bị từ chối với FAIL. Thiếu điểm LF hoặc thiếu cặp lặp trả BLOCKED. |
| V1 | PASS | `check_bench.py` PASS I2S1/PWR1 hai lượt, cùng bảng metrics sau bỏ đường dẫn. Host C đạt 54/54 cho mỗi profile ở cả hai lượt, CSV trùng SHA256. |
| Bench vật lý và USB CDC | PENDING_HARDWARE | Chờ fixture, clock/packing từ LA, rail và bias từ scope, hiệu chuẩn điện/âm, UART 30 s và thử USB CDC. |

## Scope of evidence

`HANDOFF_READY` cho phần công cụ và ICD dùng thử. Wire, âm thanh, lỗi, tham chiếu và kết quả kiểm A/B mới đều ở mức `SYNTHETIC_TEST`. Số liệu UART trong ICD là `DESIGN_ASSUMPTION` theo 921600 8N1 và frame 1084 byte. Kết quả build hai backend thuộc Gate D đã bàn giao. [Handoff Gate D](v2_w1-fw.md)

## Limitations / assumptions

- A-B01 ước lượng full scale bằng ngoại suy từ vùng tuyến tính và báo biên độ kích cao nhất trong chuỗi ngoại suy. THD+N là phần dư fit tone + DC trong băng thông lấy mẫu. Datasheet PCM1808 tr. 6 dùng điều kiện 48/96 kHz và băng thông thiết bị đo riêng.
- A-B02 yêu cầu số đo scale ADC, ratio attenuator dưới tải và nguồn tham chiếu. Noise quy đầu vào gồm tổng đóng góp của AFE, generator/termination, fixture và ADC. HPF PCM1808 loại DC nên A-B03 ghi mean PCM và cần scope cho bias analog.
- Chọn dung sai Fs mặc định 1000 ppm cho công cụ, cho phép owner ghi đè. G2 dùng trung bình đồng trọng số theo dB của 20/30/40/60 Hz, G3 dùng PSD Hann và giả thiết noise ổn định giữa ON/OFF. Ghép U95 theo cặp, dùng Student t cho phần lặp và RSS với U95 hệ thống do owner cung cấp. Mức năng lượng raw dùng FS²·s trên scale từng chuỗi. Kết luận tuyệt đối cần hiệu chuẩn.
- Bằng chứng bench qua serial cần LA gắn với đúng capture, trace WS và SHA256. G2/G3 dùng cùng điều kiện fixture và vẫn cần owner xác minh nguồn LF, port seal, force, thứ tự lắp và sự độc lập của các lần lặp. `--wire-file` của ID Wave 3 dùng cho fixture tổng hợp.

## Impact on V1 and shared interface

Diff firmware trống. Đường đọc I2S1/PWR1, định dạng PCM16 của V1 và default INMP441 vẫn được kiểm bằng regressions. Host thêm các ID W3 trên CLI capture/inspect, và dùng entry point phân tích riêng với I2S2. Contract dùng V1/V2 raw native trước DSP, rồi mới hạ PCM16 cho WAV.

## Open decisions / next step

**Đề xuất D-V2-10.** Dùng plan và metadata I2S2 của gói này cho Wave 3. Báo delta A/B theo cặp cùng U95, dùng `inconclusive` khi |Δ| ≤ U95 và giữ mốc −12 dB ở 20–60 Hz làm checkpoint provisional cho digital. Chốt calibration, channel và uncertainty budget sau bring-up ADC và kiểm nguồn phantom. Owner chạy A-B01 → A-B02 → A-B03, rồi dùng G2/G3 theo fixture chung. [Quy trình capture và phân tích](../../docs/design/fw/capture_contract.md)

## Tự kiểm

| Spec và khả năng sai | Kiểm tra |
|---|---|
| §3 và §8.1 · Nhầm endian, format, slot, bội MCLK hoặc scale | Đối chiếu từng offset với `capture_format.h` và parser, INMP441 tr. 11–12 Fig. 7–10, PCM1808 tr. 14 Bảng 1, tr. 16 Bảng 2–3 và tr. 17 Fig. 24. Fixture dùng byte đệm 0xA5 và mẫu 24-bit signed. Đối chiếu byte WAV và kiểm sai slot. |
| §8.1–8.2 · Đếm trùng drop hoặc chấp nhận sai tốc độ | So sequence với window và counter nguồn, giữ CRC và trạng thái nguồn trong metadata. Bỏ một frame cho mục drop, phát riêng frame 48 kHz cho mục sai Fs. Hai ca báo gap, riêng sai Fs báo thêm invalid header. |
| §11.1 A-B01 · Lẫn RMS/peak/peak-to-peak hoặc fit nhầm bậc hài | Đối chứng Vpp từ slope tạo fixture, biên độ RMS của nguồn và sóng hài có tỷ số 1/100. So điều kiện input và rail theo PCM1808 tr. 4 §6.3, tr. 6 Electrical Characteristics và tr. 19 Fig. 26. |
| §11.1 A-B02/A-B03 · Đảo tỷ số attenuator, đọc mean PCM thành bias hoặc bỏ sót clipping | Đối chứng gain từ tone đã biết, noise quy đầu vào và relative 100 Hz. Kiểm DC lỗi, biên mã PCM và 480.000 mẫu ở 1 kHz. ICS-40730 tr. 1 và tr. 9 Fig. 7 mô tả ngõ ra vi sai, tụ coupling và hệ quả LF, tr. 4 Bảng 2 là giới hạn nguồn tuyệt đối. PCM1808 tr. 14 §7.1 xác nhận HPF số. |
| §11.2 · Chuẩn hóa sai nguồn, đảo dấu delta, thiếu lặp hoặc sai tích phân SNR | Đối chứng điểm 100 Hz, delta analog − digital, t Student với n = 3, số đo narrowband tổng hợp và energy theo thời lượng. So cả nhánh được phân giải và nhánh `inconclusive`. Hai cặp trả BLOCKED. |
| §15–16 · Thiếu file hoặc hỏng trình bày | Hai bộ fixture được tạo độc lập, chạy lại CLI phân tích vào run mới và đối chiếu metric/status, hash wire/WAV và JSON so sánh. Kiểm cấu trúc bảng Markdown, link tương đối và parse đúng JSON ví dụ. Render rồi mở từng trang trong 12 PNG datasheet, rà chữ, bảng và timing diagram. Đầu ra phân tích gồm CSV/JSON/WAV. |
