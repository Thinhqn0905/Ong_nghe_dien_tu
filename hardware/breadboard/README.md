# Bench · thử từng khối

Fixture DevKit thu **một nhánh mỗi ca** với DIN GPIO6 (INMP441 hoặc PCM1808). Trên main V3, J2 digital dùng GPIO6 và J7 analog dùng GPIO21 qua MAIN.R28. Với main, dùng preset `dual`, USB I2S5 và VBAT sense hợp lệ. Các lệnh UART dưới đây dành cho fixture một nhánh. [ICD main](../handoff/08_pin_map_icd.md) · [Thu trên main](../handoff/12_firmware_handoff.md)

Chuẩn bị [sơ đồ đấu dây](wiring.md), [BOM thử](bom_thu.md) và [phiếu đo](phieu_do.md). Dùng nhãn in và continuity trên mẫu thật. Tên pad IC và tên header phải được đối chiếu riêng. Lắp DevKit ESP32-S3 chỉ khi giảng viên cho phép. Phương án kế tiếp là WROOM-1-N8R8 trên fixture 2,54 mm đã hàn, có nguồn và tụ, EN/BOOT và đường nạp đã kiểm. Dùng carrier đã hàn cho mọi IC SMD. AFE, PCM1808 và dây analog ưu tiên fixture hàn gọn thay vì dây nhảy dài.

## Chuẩn bị lab

1. G0 ghi MPN/lô, ảnh hai mặt có thước, nhãn/continuity, rail và kích thước theo [checklist cơ khí](../../mechanical/measurement_checklist.md). Chụp pin map thật của DevKit/fixture, HS1271V, PCM1808 và carrier trước khi đấu. Nếu nhãn khác sơ đồ, dừng hàng đó để truy mạch.
2. Trải thảm/vòng ESD, tắt nguồn trước khi đổi dây hoặc cartridge. Rút nhánh đối diện. Đặt giới hạn dòng theo tải và khả năng fixture. Soi package/pin 1, đo short giữa rail và GND, xác nhận rail riêng trước khi nối module. Dùng DMM, scope và logic analyzer mức 3,3 V. Đầu probe mass ngắn. Kiểm mass nối đất của scope, generator và nguồn trước khi nối, dùng điểm GND đã định, tránh tạo vòng mass hoặc kẹp mass vào rail.
3. Dùng [fixture hai rail](fixture_two_rail.md) để đối chiếu rail và đường nguồn J7/J6 trên main V3, gồm cách ly LDO, giới hạn dòng và đo đủ tám hốc khi cartridge rời theo D-V2-15. USB–UART chỉ nối tín hiệu và GND. **5V_ANA chỉ vào VCC PCM1808 và VDD MCP6022.** Giữ I²S không drive khi ADC chưa có đủ nguồn. Với INMP441 cấp riêng, chỉ phát WS/SCK khi VDD mic hợp lệ và dừng clock trước khi cắt VDD mic. Giữ dây clock ngắn và dây analog sát đường hồi mass.
4. Chỉ đặt đầu nghe lên phantom khi có USB, generator, scope hoặc nguồn lab nối mạch. Thử người nằm ngoài protocol này. Nếu làm sau, cần pin độc lập không dây nối thiết bị lưới, cách ly được đánh giá và quy trình giảng viên/lab phê duyệt.

## Trình tự và điều kiện

| Ca | Setup và phép đo | Kết quả dự kiến hoặc điểm dừng |
|---|---|---|
| D-B01 | INMP441 đơn lẻ từ rail 3,3 V đã kiểm, dùng tone acoustic 1 kHz. Đo VDD tại mic và LA cả SCK/WS/SD | 1,024 MHz, 16 kHz, 64 BCLK/frame, slot trái, Philips trễ 1 bit. Bus và rail sạch trong giới hạn tài liệu. WAV có tone 1 kHz trong độ phân giải FFT và sai số nguồn/clock đã ghi |
| D-B02 | Ở setup D-B01, thu 30 s. Lưu LA, UART raw, DMA raw, console và proof packing. Đo tần số tone và kiểm header WAV | 480.000 mẫu PCM16 mono 16 kHz, CRC/sequence/DMA overflow có đối chiếu, số mẫu rơi và clipping báo rõ. Giữ capture lỗi. Dùng ca không rơi mẫu để đối chiếu âm học |
| A-B01 | PCM1808 riêng qua tụ AC, clock GPIO8/4/5, slot VINL. Đo SHORT/TERMINATED, sweep tone và ngoại suy full scale | `PENDING_HARDWARE`. Có thể chạy khi có PCM1808 và fixture phù hợp |
| A-B02 | MCP6022 gain 10×, generator qua attenuator và trở ra mô phỏng mic. Đo scope AFE trước, sau đó dùng ADC đã kiểm để đo sweep và noise quy đầu vào | `PENDING_HARDWARE`. Có thể chạy khi có MCP6022, mạng A1 và PCM1808 đã qua A-B01 |
| A-B03 | ICS-40730 trên carrier → AFE → PCM1808. Kiểm port, bias, tone LF và WAV 30 s | `BLOCKED` · `BLOCKING_ANALOG_BENCH`. Chờ đúng mic và carrier đã lắp, sau A-B01/A-B02. [Quyết định procurement](../../docs/design/sourcing/procurement_decision.md) |
| P-B01 | AP2112K-3.3 độc lập theo sơ đồ. Giữ 4,3 V để có mốc bảng hãng ở 10 mA. Kiểm thêm 3,8/4,0/4,1/4,5/4,95 V với tải 10/33/100/150 mA. Bắt đầu từ tải thấp, lấy tải thấp làm mốc trước mỗi bước. Ghi VIN tại chân, VOUT, ripple, dòng, ambient và nhiệt theo thời gian | 3,3 V danh nghĩa, đối chiếu ±1,5% ở điều kiện bảng phù hợp, tr. 8. Khi dropout ghi VIN−VOUT và biên dự tính trước. Chờ nhiệt ổn hoặc dừng khi nhiệt tăng bất thường, rail bất ổn hay chạm giới hạn fixture đã duyệt. Kiểm tải đỉnh riêng trên fixture có đo nhiệt. Mức 600 mA của IC chưa là giới hạn cụm |
| P-B02 | Nguồn + EN/BOR theo D31–D36. Scope đồng thời VIN sau chọn nguồn, 3V3 tại module, EN tại module. Ghi log reset reason. Ramp nhanh/chậm (gồm ca 50 ms từng FAIL mô phỏng), dips với các độ sâu/thời gian được fixture cho phép, power cycle và hồi pin. Ghi GPIO1/VBAT bằng kênh scope bổ sung hoặc lượt lặp riêng. Soi EN giữ thấp/nhả và xác minh boot/đếm lần reset | Xác minh RC/chuỗi reset trên trace. Nếu dip bao trùm vùng BOR danh nghĩa 2,98 V và đủ dài, đối chiếu log reset và min rail. Ca mất log ghi thiếu bằng chứng. Thử pin giảm từ >4,1 V qua cảnh báo đến <4,0 V theo số đọc hiệu chuẩn, chờ ≥30 ms trước lượt đọc đầu. Khi STOP, tăng lại VIN khi MCU chưa reset để kiểm không tự thu lại. Sau reset kiểm quy tắc khởi động theo D26 |
| G1 | FT-801 diaphragm trên phantom, L30 kín, giữ lực/điểm đặt. Reference xác minh dải thấp | Ảnh, trace, độ lặp sau ≥3 lần lắp nếu khả thi. Kiểm kín, vùng rò đối chứng và drift nguồn |
| G2 | A/B hai cartridge, ba chiều dài, 8 tone, từng đoạn lấy mốc 100 Hz, gain đã hiệu chuẩn | Transfer, band 20–60 Hz, delta và uncertainty. Chênh trong uncertainty ghi chưa phân biệt được |
| G3 | Phát mẫu tim/phổi hợp pháp hoặc tổng hợp, paired ON/OFF và handling | Raw/PCM16/DSP WAV, SNR theo band, clipping/dropout, độ lặp âm đặc trưng |
| G4 | Đọc số đo, procurement, fit, điện và noise của mỗi nhánh | Chốt đề xuất chỉ khi có dữ liệu thực. Ghi cấu hình còn mở và lý do |

[Quy trình G1–G4 chi tiết](../../mechanical/acoustic_test_protocol.md)

## Thu analog

### Build và nạp PCM1808

Chạy tại gốc worktree bằng PowerShell. Đặt `$flashPort` theo cổng nạp của fixture. UART1 GPIO17 → RX USB–UART 3,3 V dùng cổng thu riêng ở 921600 baud 8N1, lấy GND chung và để hở dây VCC. Giữ log console UART0 riêng.

- **Fixture một nhánh cấp thẳng rail MCU đã cách ly.** Dùng `bench_ft2r` theo D-V2-17 với CH1 giới hạn dòng và VOUT LDO đã cách ly. Kiểm đường cấp CH2 5V_ANA của fixture; MAIN.J6 là đầu 5 V của main V3. Kiểm cách ly và trình tự cấp rail theo fixture trước khi thu. [FT-2R](fixture_two_rail.md) · [D-V2-17](../../decisions/DECISIONS.md)
- **PCM1808 với sense trước LDO.** Đổi dòng chọn preset bên dưới thành `$preset = 'pcm1808'` cho cấu hình có nguồn MCU trước LDO đã kiểm. Sense GPIO1 dùng cầu 160 kΩ/51 kΩ 1% và 100 nF, chờ 30 ms theo D32/D36. Xác minh số đọc >4,1 V trước ca thu. Preset chuẩn áp dụng lockout dưới 4,0 V theo D31. Ngưỡng vận hành pin analog vẫn theo D-V2-10.

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
$env:PYTHONIOENCODING = 'utf-8'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
$fw = (Resolve-Path firmware/capture_i2s).Path.Replace('\','/')
$utc = [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$preset = 'bench_ft2r'
$run = "E:/PROJECTS/ong_nghe_dien_tu/runs/${utc}_W3_ANALOG_${preset}"
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
$idf = "$env:IDF_PATH/tools/idf.py"
$idfArgs = @('-C', $fw, '-B', "$run/build", '-D', "SDKCONFIG=$run/sdkconfig",
    '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.$preset")
python $idf @idfArgs set-target esp32s3 *> "$run/set-target.log"
if ($LASTEXITCODE -ne 0) { throw "Xem $run/set-target.log" }
python $idf @idfArgs build *> "$run/build.log"
if ($LASTEXITCODE -ne 0) { throw "Xem $run/build.log" }
python $idf @idfArgs -p $flashPort flash *> "$run/flash.log"
if ($LASTEXITCODE -ne 0) { throw "Xem $run/flash.log" }
```

Lưu manifest build/nạp với phiên bản IDF, commit, lệnh, `sdkconfig`, log và hash binary. `bench_ft2r` phát I2S4 (header 72 byte) và cảnh báo VBAT BYPASS trên UART0. `pcm1808` phát I2S3 (header 64 byte). Cả hai bật MCLK GPIO8 trước RX. Kiểm `settling_discarded_samples` = 56.064 mẫu với mặc định 3.500 ms (219 block × 256, 3,504 s tại Fs danh định). Mốc này tính từ RX, nên scope xác nhận cả thời gian ổn định tính từ rail và clock. Header ghi gain danh định 20.000 milli-dB cho preset A1. Với A-B01, ghi rõ ADC đo trực tiếp và dùng scale từ hồi quy. [Hợp đồng capture](../../docs/design/fw/capture_contract.md)

### Capture và phân tích từng bước

Với FT-2R, lưu raw `.wire`, cảnh báo UART0 và xác minh file JSON gốc của `capture` có `wire_version=4` cùng `vbat_bypass=1` trước khi chạy `inspect`. `vbat_mv` là sense trước LDO, có thể gần 0 mV. Nếu cờ hoặc version sai, giữ file lỗi và kiểm preset đã nạp trước khi thu lại. Nạp lại preset chuẩn trước khi vận hành bằng pin.

Lặp `capture` và `inspect` cho từng tone/mức/termination với `$testId` là A-B01, A-B02 hoặc A-B03. Cài `$case`, `$stem`, `$capturePort` và `$setupJson` theo từng lượt. Dùng `$samples = 16384` cho tone sweep để có hơn 20 chu kỳ ở 20 Hz. Dùng 480000 cho nền và cho A-B03 ở 1 kHz. Bật trace LA trước thu, dùng WS đo từ đúng cửa sổ và proof đối chiếu DMA có mẫu âm lẫn dương. Điền `$captureMetadata` là sidecar bổ sung clock của capture đã lưu, `$packingProof` là proof đã ghi hash và `$verifiedShift` là shift xác minh từ LA, dự kiến 8. [Schema setup, proof và plan](../../docs/design/fw/capture_contract.md)

```powershell
py -3.10 experiments/tools/bench.py capture --test-id $testId --case $case --port $capturePort --setup $setupJson --stem $stem --samples $samples --timeout-s 45
py -3.10 experiments/tools/bench.py inspect --test-id $testId --case "${case}_packing" --metadata $captureMetadata --packing-shift $verifiedShift --packing-proof $packingProof
```

Mỗi plan đặt `analog_channel` là `left` và trỏ `metadata` tới sidecar từ `inspect`. Điền `measured_fs_hz`, `clock_trace_file` trong metadata và `source_state` theo đúng ca. Kiểm clocks tại ADC (MCLK/BCK/WS), 64 BCK/frame, 32 BCK/slot, WS thấp ở slot VINL, MSB trễ một BCK. Chỉ chuyển bước sau khi kiểm scope, LA, CRC, drop/gap và clipping. Các công cụ ghi run mới dưới repo chính.

1. **A-B01.** Đo cả SHORT và TERMINATED qua tụ. Bật sine 1 kHz, bắt đầu với 0,10 Vpp đo tại VINL sau tụ. Tăng theo mức mục tiêu 0,50/1,00/2,00 Vpp khi bias, scope và PCM đều ổn định. Dừng tăng trước 2,00 Vpp nếu waveform méo, biên tới rail thu hẹp hoặc PCM clip. Ngoại suy full scale bằng ≥3 mức sạch tại 1 kHz. Sweep thêm 20/30/40/60/100/500/2000 Hz với mức nhỏ. Điền `noise[]` cho SHORT/TERMINATED, `tones[]` với `frequency_hz`, `source_vrms` đo sau tụ và `reference_file`. Đặt `full_scale_frequency_hz` = 1000 và chốt `max_linearity_error_db` trước đo (mốc thử đề xuất 0,25 dB). Lưu slope và hồ sơ ADC của đúng fixture. `adc_fs_peak_v` cho A-B02 bằng nửa full-scale Vpp đã xác minh.
2. **A-B02.** Thử scope AMP_OUT trước khi ghép ADC và kiểm nguồn/tải. Bắt đầu với vài mVrms tại MIC_P, sau đó có thể dùng mục tiêu 10 mVrms (ví dụ nguồn 1 Vrms và pad có ratio đo gần 0,01). Với gain 10, mục tiêu AMP_OUT AC khoảng 100 mVrms. Đo sweep 20/30/40/60/100/500/1000/2000 Hz, bước nhỏ và power-on settle, VBIAS/DC, headroom và noise TERMINATED. Nếu tăng biên độ, giữ khoảng an toàn quanh rail, giữ VINL ≤2,00 Vpp như A-B01 và dừng khi có dấu hiệu nén/méo. Trong `tones[]`, điền `source_vrms` **trước pad**, `reference_file`, `frequency_hz`, `attenuator_ratio` đo từ đầu generator tới MIC_P và `attenuator_calibration_file`. Thêm `noise[]`, `adc_fs_peak_v`, `adc_calibration_file`. Nếu nhập `scope_file`, điền cả `bias_v` và `settle_s`. Tool quy noise RMS toàn cửa sổ về MIC_P bằng thang ADC và gain đo tại 100 Hz/1 kHz. Muốn đối chiếu ngân sách theo dải, tích phân PSD của raw ở cùng dải và quy về đầu vào bằng gain đã đo. Ghi BW, termination, floor nguồn/probe và baseline ADC.
3. **A-B03.** Sau khi có carrier, đối chiếu offset và nguồn bằng scope, kích âm từ mức thấp trên phantom và lưu tham chiếu drive từng tone. Thu 20/30/40/60/1000 Hz. Plan gồm `tones[]` với `frequency_hz` và `metadata`, cùng `max_abs_dc_fs` chốt trước thu (mốc thử 0,05 FS). PCM1808 có HPF nên mean PCM và bias DC tại chân là hai phép đo riêng. Kiểm file PCM24 đo và PCM16 nghe ở 1 kHz, định dạng mono 16 kHz, đúng 480.000 mẫu, 1.875 frame và bộ đếm transport lỗi bằng 0.

```powershell
py -3.10 experiments/tools/bench_v2.py --test-id A-B01 --case adc_check --plan $adcPlan
py -3.10 experiments/tools/bench_v2.py --test-id A-B02 --case afe_check --plan $afePlan
py -3.10 experiments/tools/bench_v2.py --test-id A-B03 --case mic_check --plan $micPlan
```

## Mốc đối chiếu Gate C1

| Hạng mục | Kỳ vọng và cách đối chiếu |
|---|---|
| ADC scale và headroom | PCM1808 danh định 0,6 × VCC = 3,00 Vpp ở 5 V (1,50 Vpeak, 1,061 Vrms sine). Mức thử 2,00 Vpp để lại khoảng 3,52 dB theo scale danh định. So fit với số đo scope, xem phần dư THD+N và đỉnh PCM. [TI tr. 4, 6](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| Gain và bias | **MODEL_SIM** · Gain 10× (20 dB) ở midband, VMID/VBIAS khoảng 2,5 V và AMP_OUT về trong ±10 mV quanh 2,5 V sau khoảng 2,29 s ở ca startup mô hình. Ghi thời gian thực từ rail/clock và kiểm đã ổn định trước cửa sổ thu. |
| Coupling và dải | **MODEL_SIM** · Cin/Cout 2,2 µF, hiệu dụng ≥1,1 µF. So tại 20 Hz với 100 Hz, kỳ vọng −0,0215 dB danh định, góc bất lợi đã khảo sát khoảng −0,257 dB, mục tiêu ≥−1 dB. Kiểm biến thiên ≤1 dB trong 100–2000 Hz. Mạng R6/C6 cho góc không tải ≈159 kHz. |
| Headroom A1 | **MODEL_SIM** · Full scale danh định đặt AMP_OUT xấp xỉ 1–4 V quanh bias 2,5 V, trong biên thiết kế 0,3–4,7 V. Tại 1 kHz và 110 dB SPL giả định ở mic, sensitivity danh định cho ≈0,80 Vrms tại ADC, dư ≈2,5 dB. Với sensitivity +2 dB, dư ≈0,5 dB. Gain 20×/40× clip trong ca stress 110 dB, giữ kết quả FAIL của mô hình. SPL trong cavity và crest factor của handling còn chờ đo. |
| Noise A1 | **MODEL_SIM** · Kịch bản white, ADC ×1, gain 10: electronics quy đầu vào khoảng 0,095/0,329/0,662 µVrms ở 20–60/20–500/50–2000 Hz. Tỷ số electronics/mic ≈0,67, vượt mục tiêu 0,4. Kịch bản bất lợi cho khoảng 0,663/1,98/3,82 µVrms. Thiếu PSD thật, noise tiêu chí còn `CONDITIONAL`. Noise breadboard gồm cả fixture và nhiễu ghép. |

[Mô hình và điều kiện Gate C1](../../docs/design/afe/design.md) · [Handoff mô phỏng](../../reports/handoff/v2_w1-afe.md) · [Phiếu đo](phieu_do.md)

## Thu và giữ dữ liệu

Dùng [hướng dẫn build firmware](../../firmware/README.md) và [hợp đồng capture một nhánh](../../docs/design/fw/capture_contract.md). Với lượt thu digital bên dưới, nạp preset `inmp441` và đấu mạch sense theo [sơ đồ D-B01](wiring.md#d-b01d-b02--inmp441). Giữ log, commit và tùy chọn capture. Nối GPIO17 TX → RX của USB–UART mức 3,3 V và GND chung. Ghi console riêng. Cổng capture đặt 921600 baud 8N1. Chọn COM và metadata thực.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/bench.py capture --test-id T03 --case v2_DB02 --port $capturePort --setup $setupJson --stem $stem --samples 480000
py -3.10 experiments/tools/bench.py inspect --test-id T03 --case v2_DB02_packing --metadata $captureMetadata --packing-shift $verifiedShift --packing-proof $packingProof
```

`T03` là ID dùng cho lượt thu digital trên. Ghi `D-B02` hoặc `D-B01` trong sổ bench và dẫn về run đó. Lấy shift từ LA đối chiếu mẫu âm/dương của cùng capture. Dùng [pipeline bench](../../experiments/README.md#bench-v2) cho A-B01–03 và G2/G3. Khi mới có trace scope/LA, giữ phần PCM hoặc WAV ở `BLOCKED` theo đầu vào còn thiếu.

Mỗi ca lưu file gốc scope/LA, PNG trace, log, raw/WAV nếu có, ảnh setup, phiếu và SHA256 vào run mới dưới repo chính, theo [output contract](../../docs/02_output_contract.md). Ghi tempo/drive, nominal và measured Fs, channel, scale int24/int32, điều kiện drop/clipping, revision capture và nhật ký lỗi. Kết quả bench thật còn `PENDING_HARDWARE`. A-B03 còn `PENDING_PROCUREMENT` cho ICS-40730/carrier và phụ thuộc kết quả thử riêng ADC/AFE. [Danh sách G0](../../docs/design/sourcing/g0_shopping_list.md)
