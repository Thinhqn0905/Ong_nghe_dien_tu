# Hợp đồng capture V2 và quy trình phân tích Wave 3

## Giao diện firmware

| Tín hiệu | ESP32-S3-WROOM-1-N8R8 | INMP441 | PCM1808 Gate C1 |
|---|---|---|---|
| BCLK/BCK | GPIO4, ra | SCK vào | BCK chân 8 vào |
| WS/LRCK | GPIO5, ra | WS vào | LRCK chân 7 vào |
| SD/DOUT | GPIO6, vào | SD ra | DOUT chân 9 ra |
| MCLK/SCKI | GPIO8, ra ở cấu hình analog | Để hở phía mic | SCKI chân 6 vào, 4,096 MHz |
| Nguồn và mass | Chung mốc GND I²S 3,3 V | VDD 3,3 V, L/R nối GND | VDD logic 3,3 V, VCC analog 5 V, AGND/DGND theo mạch tham chiếu |
| UART1 audio | GPIO17 TX, 3,3 V | USB–TTL RX và GND | USB–TTL RX và GND |
| UART0 log | GPIO43 TX, GPIO44 RX | Console, reset reason | Console, reset reason |

I²S Philips 24 bit signed, MSB trước và trễ một BCLK sau cạnh WS. ESP32-S3 làm master, 16.000 WS/s, 2 slot × 32 bit, BCLK 1,024 MHz. Firmware lấy một slot trước khi phát UART. INMP441 lấy slot trái, bỏ 32 block đầu (512 ms danh định). D-V2-08/09 dùng PCM1808 với MD1 = MD0 = FMT = thấp, AFE nối qua C7 tới VINL, thu slot trái. VINR ghép AC xuống GND qua C8 để giữ bias DC nội. Ghi chiều dài dây thực tế và xác minh cạnh xung trên LA. Ngắt nguồn, tháo cartridge đang gắn, lắp cartridge tiếp theo rồi cấp điện. Gắn một nguồn SD vào GPIO6 mỗi lần. [Review clock/data và connector](review_clock_data.md)

Trong ESP-IDF v6.1.1, chọn **Bench capture → Capture backend** tại `idf.py menuconfig` hoặc dùng hai preset cùng `sdkconfig.defaults` với build và `SDKCONFIG` riêng. Kconfig của PCM1808 cố định MCLK GPIO8, BCLK/WS/DIN GPIO4/5/6 và slot 0. `CONFIG_CAPTURE_PCM1808_GAIN_MDB` mặc định 20000 milli-dB (10× danh định), có thể ghi đè theo gain đo. `CONFIG_CAPTURE_CALIBRATION_ID` mặc định 0, cần ID hồ sơ khác 0 để so sánh tuyệt đối. Đối chiếu `sdkconfig` đã sinh và metadata mỗi lần thu. [Kconfig](../../../firmware/capture_i2s/main/Kconfig.projbuild) · [Build hai profile](../../../firmware/capture_i2s/tests/build_gate_d.ps1)

Driver ESP-IDF đưa MCLK ra từ lúc khởi tạo STD I²S, sau đó firmware đợi hai tick ở cấu hình mặc định 100 Hz rồi bật RX để phát BCLK/LRCK. Thời gian đợi theo tick xấp xỉ 10–20 ms trước jitter lập lịch. PCM1808 cần 1024 chu kỳ SCKI (0,25 ms), 8960/Fs (560 ms) đến dữ liệu hợp lệ và thời gian fade-in. Sau khi SCKI chạy lại, BCLK/LRCK cần đồng bộ trong 4480/Fs (280 ms). Hai rail phải ổn định trước cửa sổ bỏ mẫu. Firmware chưa có tín hiệu power-good PCM1808. [SLES177B tr. 8–9, 16–18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

`CONFIG_CAPTURE_PCM1808_SETTLING_MS` cho 3500–60000 ms, tính từ lúc bật RX và làm tròn lên theo block DMA 256 mẫu. Mặc định bỏ 219 block đọc đủ (56.064 mẫu, 3,504 s danh định), bao gồm reset/khởi tạo/fade-in và khoảng ổn định AFE. Mức 3,5 s là giả định bench của Gate C1. Firmware vẫn giám sát VBAT trong lúc bỏ block. Block đọc lỗi đi vào counter lỗi, còn `settling_discarded_samples` đếm mẫu trong các block startup đọc đủ. [Thiết kế AFE](../afe/design.md)

Khi bắt đầu capture trước lúc cấp nguồn và tăng thời gian bỏ mẫu, đặt `--timeout-s` đủ cho thời gian khởi động, cửa sổ thu và biên truyền UART.

VBAT theo D31/D32/D35/D36. GPIO1/ADC1_CH0 dùng cầu 160 kΩ/51 kΩ và chờ 30 ms. Firmware dừng ở <4,0 V theo máy trạng thái, cảnh báo đến 4,1 V và hồi ở ≥4,15 V. EN dùng RC 10 kΩ/1 µF, brownout nội 2,98 V danh định. Firmware mở phiên thu khi bật nguồn hoặc reset ngoài. Supervisor rời thuộc lịch sử thiết kế. [Quyết định](../../../decisions/DECISIONS.md)

Theo D-V2-17, build `sdkconfig.defaults.bench_ft2r` cùng `sdkconfig.defaults` riêng cho FT-2R cấp 3,30 V giới hạn dòng vào MAIN.TP2 sau khi cách ly pin/VOUT U2. Preset bật `CONFIG_CAPTURE_VBAT_BENCH_BYPASS`, giữ đo VBAT và brownout, phát cảnh báo trên UART0 và bỏ lockout VBAT. Hai preset chuẩn `inmp441` và `pcm1808` áp dụng lockout. [Build và điều kiện FT-2R](../../../hardware/breadboard/fixture_two_rail.md#firmware-thu-cho-ft-2r) · [D-V2-17](../../../decisions/DECISIONS.md)

## Header I2S2–I2S4 trên UART

Các trường số little-endian. Offset tính từ đầu frame.

| Offset | Kiểu | Giá trị hoặc ý nghĩa |
|---:|---|---|
| 0 | 4 byte | ASCII `I2S2` (INMP441 và capture analog cũ), `I2S3` (PCM1808 chuẩn), `I2S4` (FT-2R) |
| 4, 6 | u16, u16 | Version 2/3/4, header 60/64/72 byte tương ứng |
| 8, 12, 16 | u32 × 3 | Sequence modulo 2³², 256 mẫu, Fs danh định 16000 Hz |
| 20, 21, 22, 23 | u8 × 4 | Backend 1 `INMP441_I2S` hoặc 2 `ICS40730_ADC_I2S`, format 1 `philips_s24_slot32_stereo`, slot 0 trái/1 phải, representation 1 `dma_i32le` |
| 24 | ASCII 8 byte | `INMP441\0` hoặc `PCM1808\0` |
| 32, 36 | i32, u32 | Gain milli-dB (INMP441 0, PCM1808 mặc định 20000, −100001 khi chưa biết), ID calibration (0 khi chưa hiệu chuẩn). Các giá trị chưa biết thành `null` trong JSON. |
| 40, 44, 48, 52 | u32 × 4 | Từ lúc boot, theo thứ tự overflow hàng đợi DMA, timeout DMA, block bỏ tại nguồn, short-read |
| 56 (I2S3/I2S4) | u32 | `settling_discarded_samples`, lặp trong mỗi frame. Capture I2S1/I2S2 có giá trị `null` trong JSON. |
| 60 (I2S4) | u32 | `vbat_bypass`, bằng 1 với FT-2R |
| 64 (I2S4) | u32 | `vbat_mv`, số đo sense trước LDO. `0xFFFFFFFF` khi đọc lỗi, chuyển thành `null` trong JSON. |
| 56 / 60 / 68 | u32 | CRC32 zlib qua toàn bộ header trước CRC rồi payload |
| 60 / 64 / 72 | 256 × 4 byte | Từ DMA mono chưa unpack, giữ cả byte đệm |

Kích thước frame I2S2/I2S3/I2S4 là 1084/1088/1096 byte. Sequence bắt đầu sau startup và tăng cả khi nguồn bỏ block trong phiên. Timeout có thể đồng thời là short-read. Overflow là số sự kiện hàng đợi, số mẫu bị mất cần đối chiếu thêm. Counter trong frame hợp lệ cuối có thể thiếu lỗi xảy ra sau frame đó. Sequence gap và counter drop có thể cùng chỉ một block. Parser đọc I2S1–I2S4 và ghi lỗi CRC/header, byte bỏ sau sync, gap, frame thiếu cuối, counter, metadata đổi và `PWR1` boot/STOP. Cửa sổ thu tính từ frame hợp lệ đầu tiên. `PWR1` là record 20 byte, mang trạng thái pin, mV và sequence tiếp theo.

Raw mono = 16.000 × 4 = 64.000 byte/s. Có header, I2S2/I2S3/I2S4 dùng 67.750/68.000/68.500 byte/s. 8N1 tại 921600 baud có ngân sách danh định 92.160 byte/s, dư 24.160 byte/s cho I2S3 hoặc 23.660 byte/s cho I2S4 trước các record PWR1. 115200 baud cho 11.520 byte/s. Firmware dùng UART1. USB CDC và phép đo throughput 30 s liên tục còn `PENDING_HARDWARE`. Đối chiếu thực tế trên đúng USB–TTL, cáp và máy host bằng 480.000 mẫu, 1.875 frame và toàn bộ bộ đếm lỗi bằng 0.

Sau khi đối chiếu LA, giải mã từ DMA thành signed 24 bit, vị trí dự kiến [31:8]. Biên mã −8.388.608 đến 8.388.607, một LSB = 2⁻²³ FS. Giữ từ DMA gốc và xuất WAV mono PCM24 little-endian chứa đúng mẫu đã giải mã. Dùng bản PCM24 hoặc raw để đo noise và dynamic range. Các bản WAV nghe PCM16 dùng hàm lượng tử hóa của DSP, làm tròn đến mã gần nhất (điểm giữa về mã chẵn), bão hòa về [−32768,32767], hệ số 32768 phía âm và 32767 phía dương. Sidecar ghi định dạng, mục đích, lượng tử hóa và loại dither. Mặc định dither là `none`. Thêm `--pcm16-dither-seed 31` vào `inspect` hoặc `bench_v2.py` để dùng TPDF có seed và biên độ 2⁻¹⁵ FS cho PCM16. WAV khai báo 16 kHz danh định. Phân tích tone/PSD dùng Fs đo và mẫu raw trước lượng tử hóa PCM16.

`tone_peak_dbfs` tính theo biên độ đỉnh của sine đã fit, `20 log10(√2 × tone_rms_fs)`. So chỉ số này với độ nhạy danh định **−26 dBFS peak** của INMP441 tại 1 kHz và 94 dB SPL (1 Pa rms). `tone_rms_dbfs` quy chiếu RMS về 1 FS đỉnh, nên cùng sine đó cho xấp xỉ −29,01 dBFS rms. Noise floor dùng quy ước RMS và SNR dùng tỷ số công suất cùng dải. [INMP441 DS-INMP441-00 Rev. 1.1 tr. 10, 12](../../../reports/handoff/v2_w1-fw.md)

## Capture và hồ sơ đầu vào

Với FT-2R, lưu luồng `.wire` và cảnh báo UART0, rồi kiểm sidecar JSON của `capture` có `wire_version=4` và `vbat_bypass=1`. Sidecar giữ `vbat_mv` của frame hợp lệ cuối. Giá trị có thể gần 0 mV vì CH1 cấp sau LDO. Dùng `.wire` để truy các số đo trong phiên.

Ví dụ PowerShell tại gốc worktree, thực hiện với serial và fixture thật. Mỗi ca nguồn/tần số/lần lắp cần một capture mới. Giữ file đã ghi và hash. Đối với A-B03, lượt tone 1 kHz dùng 480.000 mẫu. Cửa sổ khác dùng bội của 256 và đủ chu kỳ tại tần số thấp nhất.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/bench.py capture --test-id A-B03 --case mic1000 --port COM7 --setup setup.json --stem 20261129_A-B03_mic1000_run01
py -3.10 experiments/tools/bench.py inspect --test-id A-B03 --case mic1000_packing --metadata "<capture-run>/20261129_A-B03_mic1000_run01.json" --packing-shift 8 --packing-proof proof.json
py -3.10 experiments/tools/bench_v2.py --test-id A-B03 --case mic_check --plan mic-plan.json
```

- `setup.json` điền đủ `sensor_id`, `mic_lot`, `pcb_rev`, `firmware_commit`, `gain`, `mode`, `adapter_id`, `tube_length_mm`, `source_id`, `reference_level`, `environment`, `power_source`, `fixture_id`, `contact_force_n`, `contact_point`, `source_distance_mm`. Với ca điện, ghi rõ trường cơ khí nào không áp dụng. Với G2/G3 thêm `geometry_id` dùng chung. `adapter_id` có thể khác giữa cartridge. Lưu ảnh fixture, điều kiện ghép, lực và kiểm tra kín/rò mỗi lần lắp.
- Điền `source_state` là `SHORT`/`TERMINATED` cho noise điện, `TONE` cho sweep, hoặc `ON`/`OFF`/`HANDLING` cho G3. Với bench, đo WS của đúng cửa sổ và điền `measured_fs_hz` (số) và `clock_trace_file` (đường dẫn tuyệt đối). Ghi clock, rail, coupling và mức kích scope trong hồ sơ phép đo. Khi chưa thể biết Fs hoặc trace trước capture, lưu bản sao sidecar dùng cho `inspect` cùng thư mục với sidecar gốc, bổ sung hai trường đo và giữ nguyên file gốc.
- `capture` ghi `.wire`, `.bin`, JSON chứa các trường setup, metadata header, `run_id`, `test_id`, `evidence_level`, SHA256, sample count dự kiến/thực, sequence đầu/cuối, counter, `transport_status`. Khi thu serial, raw và sidecar cũng được lưu dưới `experiments/raw/` của repo chính. `--wire-file` ở các ID Wave 3 sinh `SYNTHETIC_TEST` cho fixture kiểm thử.
- `inspect` dùng `proof.json` gồm `firmware_commit`, `capture_run_id`, `raw_sha256`, `trace_file`, `trace_sha256` và `pairs`. Mỗi cặp có `raw_byte_offset`, `sequence`, `dma_word_hex`, `la_signed24`. Dùng trace của slot được khai báo, ít nhất một mẫu âm và một mẫu dương, đủ phân biệt duy nhất shift. Ghi kênh vật lý vào hồ sơ setup, đối chiếu LA/routing và kích riêng từng ngõ khi xác minh slot analog. Sidecar của `inspect` có `packing_shift`, `packing_verified`, proof và hash. Plan trỏ đến sidecar này.

### Checklist trace LA trước khi phân tích bench

| Chip phát I²S | Kiểm slot và trễ bit trên trace | Đối chiếu với DMA |
|---|---|---|
| INMP441 | Ghi WS/SCK/SD cùng cửa sổ, đếm 64 SCK/frame và 32 SCK/slot, đo WS gần 16 kHz. Xác nhận L/R nối GND, WS thấp là slot trái, MSB đến sau cạnh WS một SCK, rồi đọc đủ 24 bit MSB trước. | Giải mã bù hai từ slot trái theo trace. Ghép ít nhất một mẫu dương và một mẫu âm với sequence, offset byte và từ DMA tương ứng. Xác nhận duy nhất shift 0–8. [DS-INMP441-00 tr. 11–12, Fig. 8–10](../../../reports/handoff/v2_w1-fw.md) |
| PCM1808 (nhánh ICS-40730) | Ghi LRCK/BCK/DOUT cùng cửa sổ, kiểm SCKI đồng bộ, 64 BCK/frame, 32 BCK/slot, LRCK gần 16 kHz. Kiểm MD1/MD0/FORMAT thấp. Kích riêng VINL và VINR để xác nhận LRCK thấp/trái, cao/phải và slot cấu hình. MSB đến sau cạnh LRCK một BCK. | Giải mã 24 bit bù hai, MSB trước, của đúng slot. Ghép mẫu dương và âm với sequence, offset và từ DMA, rồi xác nhận duy nhất shift 0–8 cho cấu hình PCM1808. [SLES177B tr. 16, Bảng 2–3 và tr. 17, Fig. 24](../../../reports/handoff/v2_w1-fw.md) |

Ghi số BCK, cực tính WS, kênh đã kích và vị trí MSB trong hồ sơ phép đo. Lưu trace gốc cùng SHA256, proof, metadata và raw của đúng lượt. Nếu chưa đối chiếu duy nhất shift hoặc thấy sai slot/trễ, kiểm lại strap, routing và cấu hình capture trước G2/G3. Kết quả timing vật lý đang `PENDING_HARDWARE`.

## Kế hoạch phân tích JSON

Mọi đường dẫn trong plan tuyệt đối hoặc tương đối với plan. Mỗi mục capture có `metadata`. Thêm `analog_channel` = `left` hoặc `right` theo ngõ đã kích. Các phép đo tự chặn khi mất frame, header/Fs sai, sai kênh, counter lỗi, rail PCM24 hoặc DC vượt limit. `fs_tolerance_ppm` mặc định 1000 là dung sai kiểm dữ liệu của công cụ. `max_abs_dc_fs` bắt buộc ở A-B03, mặc định 1 ở các ca khác. Chọn limit trước khi thu.

| ID | Trường bắt buộc bên cạnh `analog_channel` | Chỉ số và cách thực hiện |
|---|---|---|
| A-B01 | `noise[]` mỗi mục thêm `source_state`. `tones[]` mỗi mục thêm `frequency_hz`, `source_vrms`, `reference_file`. Điền `full_scale_frequency_hz` và `max_linearity_error_db`. | ADC riêng, nguồn AC coupled. Đo một hoặc cả hai cấu hình SHORT/TERMINATED ở phía nguồn của mạch coupling, giữ bias PCM1808. Sweep ≥2 tần số và ≥3 mức khác nhau tại tần số dùng ngoại suy full scale. Nhập Vrms thực đến ADC sau coupling. Dùng hồi quy qua gốc và xuất sai lệch dB lớn nhất. Ngoại suy Vpp/Vrms khi đạt ngưỡng tuyến tính. Noise RMS bỏ DC, báo FS, dBFS và µV ước lượng từ cùng slope. |
| A-B02 | `noise[]` dùng TERMINATED. `tones[]` đủ 8 điểm, gồm các trường tone A-B01 và `attenuator_ratio`, `attenuator_calibration_file`. Điền `adc_fs_peak_v` và `adc_calibration_file`. | ADC đóng vai trò đo ngõ ra AFE, ghi ADC scale đã đo ở cùng cấu hình. Mỗi tone dùng mức nguồn trước attenuator và tỷ số **Vout/Vin** đã hiệu chuẩn dưới tải, kể cả trở kháng mô phỏng mic. Tính gain và relative 100 Hz. Noise input-referred suy từ RMS ngõ ra và gain tại 100 Hz/1 kHz. Ghi generator noise, băng thông scope, rail, setup termination. Có thể gửi `scope_file`, `bias_v`, `settle_s` để đưa kết quả scope vào bảng. |
| A-B03 | `tones[]` tại 20/30/40/60/1000 Hz với `frequency_hz`. Điền `max_abs_dc_fs`. | ICS-40730 + AFE + PCM1808. Đo mean PCM, clipping, tone và xuất WAV 30 s từ capture 1 kHz. Đo bias tại test point bằng scope vì PCM1808 có HPF loại DC. Kiểm port, cực tính, nguồn và headroom riêng. |
| G2 | `reference_unit` = `relative_drive` hoặc `Pa_rms`. `repeats[]` mỗi mục có `id`, `analog[]`, `digital[]`. Mỗi mục tone có `frequency_hz`, `reference_rms`, `reference_file`. Điền `uncertainty_file` và `systematic_delta_u95_db`. | Mỗi nhánh mỗi lần lặp đủ 20/30/40/60/100/500/1000/2000 Hz. Chia tone PCM rms cho mức tham chiếu đo riêng mỗi lần, rồi quy chiếu tại 100 Hz của cùng nhánh và lần lặp. Ghi nguồn LF, lực, geometry, môi trường và mức drive. Khi thiếu transducer tham chiếu, dùng drive giám sát để báo tương đối trong fixture. Với `Pa_rms`, áp dụng điều kiện hiệu chuẩn bên dưới. |
| G3 | `repeats[]` mỗi mục có `id`, `analog` và `digital`, mỗi nhánh có `on` và `off` với `metadata`. Điền `uncertainty_file` và `systematic_delta_u95_db`. | Cùng nội dung playback, drive, geometry, thời lượng và gain của mỗi chuỗi giữa ON/OFF. Dùng `reference_level` để ghi mức cài đặt, kể cả khi tắt nguồn phát. Tùy chọn `include_handling` bằng `true` yêu cầu thêm `handling` cho từng nhánh mỗi lần lặp. PSD Hann toàn cửa sổ, bỏ DC, tích phân các bin tâm trong dải heart 20–500 Hz và lung 50–2000 Hz. Xuất năng lượng FS²·s, công suất FS², SNR = 10 log10((P_on−P_off)/P_off) khi P_on > P_off > 0. Xuất WAV ON raw PCM24 và hai WAV nghe PCM16 sau BPF Butterworth causal, kèm số mẫu vượt thang DSP. |

Để G2 xuất `absolute_and_relative`, dùng `Pa_rms` với transducer đã hiệu chuẩn và lưu hồ sơ áp suất, thiết bị, điều kiện và độ không đảm bảo trong các `reference_file`. Trước khi thu, đặt `CONFIG_CAPTURE_PCM1808_GAIN_MDB` theo gain AFE đã đo và `CONFIG_CAPTURE_CALIBRATION_ID` theo ID dương của hồ sơ. Plan trỏ `analog_calibration_file` tới JSON có `gain_mdb` và `calibration_id` khớp header mọi capture analog, `adc_fs_peak_v` đã đo và `evidence_level` khớp capture. Giữ log gain/scale, điều kiện và phiên bản fixture cùng hồ sơ. Run ghi SHA256 của file JSON vào manifest. Mức gain và thang ADC xác định chuỗi đo đã thu.

Thiếu gain, ID hoặc hồ sơ khớp thì G2 ghi `comparison_scope: "relative_only"`, lý do trong `scope_reason` và trạng thái `CONDITIONAL`. Khi đủ đầu vào, đơn vị transfer toàn chuỗi là `dB(FS rms/Pa rms)`. G3 hiện báo `relative_only` với delta SNR theo dải và mức FS trên từng chuỗi. Muốn kết luận G3 theo đơn vị vật lý chung, cần gain và ID như G2 cùng phép quy đổi hiệu chuẩn riêng cho cả hai chuỗi.

Tone dùng fit sin/cos + DC tại tần số đã khai báo (≥5 chu kỳ) và yêu cầu peak trong ±1 bin Hann. Khi có tần số kích đo chính xác hơn, điền `measured_tone_hz` và `tone_trace_file` cho fit trong ±1 bin quanh tần số yêu cầu. THD+N cần ≥10 chu kỳ và phần dư khác 0, tính 20 log10(RMS phần dư/RMS tone) trong băng thông lấy mẫu. Ghi biên độ và băng thông thực tế. PCM1808 tr. 6 dùng điều kiện 48/96 kHz và bộ lọc thiết bị đo 400 Hz–20 kHz cho chỉ số hãng. Full-scale điển hình 3 Vpp tại VCC 5 V (tr. 4), nên so số ngoại suy với rail và hồ sơ hiệu chuẩn của đúng fixture. Kiểm tra mã cực trị để phát hiện clipping số, đồng thời dùng scope và THD+N để phát hiện AFE/generator bão hòa trước ADC.

Ví dụ cấu trúc plan A-B03, thay các đường dẫn bằng sidecar thực của từng capture.

```json
{
  "analog_channel": "left",
  "fs_tolerance_ppm": 1000,
  "max_abs_dc_fs": 0.05,
  "tones": [
    {"frequency_hz": 20, "metadata": "mic20.json"},
    {"frequency_hz": 30, "metadata": "mic30.json"},
    {"frequency_hz": 40, "metadata": "mic40.json"},
    {"frequency_hz": 60, "metadata": "mic60.json"},
    {"frequency_hz": 1000, "metadata": "mic1000.json"}
  ]
}
```

Ngưỡng 0,05 FS ở ví dụ là giá trị minh họa cấu hình. G2/G3 cần ít nhất 3 cặp lặp độc lập có ID duy nhất để ghi trung bình, độ lệch chuẩn mỗi nhánh và delta analog − digital. G2 tính một delta mỗi tần số và trung bình dB đồng trọng số cho 20/30/40/60 Hz. Mốc −12 dB của V1 ở 20–60 Hz xuất như checkpoint provisional cho digital. G3 so delta SNR mỗi dải. Các mức FS²·s giữ scale gốc từng chuỗi. Khi so năng lượng giữa hai chuỗi, quy về cùng đơn vị vật lý bằng hiệu chuẩn.

File uncertainty lưu thiết bị/trace, error budget, thành phần tương quan giữa hai nhánh và độ không đảm bảo mở rộng của phần hệ thống cho **delta**. Điền `systematic_delta_u95_db` theo key `relative` (G2), thêm `absolute` cho G2 đã hiệu chuẩn, hoặc `heart_snr` và `lung_snr` (G3). Script ghép theo `id`, tính thành phần lặp `t(0.975,n−1) × sd(delta)/√n`, rồi ghép RSS với thành phần hệ thống đã mở rộng, giả định hai thành phần độc lập. Nếu |delta| ≤ U95 thì `comparison.json` ghi `inconclusive` và run `CONDITIONAL`. Khi U95 bị chi phối bởi phân bố hoặc tương quan phức tạp, lưu cách tính chi tiết trong hồ sơ uncertainty.

Kết quả nằm trong `runs/<UTC>_<ID>_<case>/` của repo chính, gồm manifest hash input/output, metrics CSV, log và WAV/so sánh tùy test. Exit 0 ứng với PASS tính toán hoặc CONDITIONAL, 1 ứng với FAIL tiêu chí hoặc capture, 2 ứng với BLOCKED vì dữ liệu/điều kiện thiếu. Dùng `outcome` trong manifest khi đọc tự động. Phép đo bench/phantom vật lý vẫn `PENDING_HARDWARE`.

Đối chiếu theo INMP441 DS-INMP441-00 Rev. 1.1 tr. 10–12, ICS-40730 DS-000139 Rev. 1.1 tr. 1, 4, 9 và PCM1808 SLES177B tr. 4, 6, 14, 16–17, 19. [Handoff firmware và manifest datasheet](../../../reports/handoff/v2_w1-fw.md) · [Quy cách đầu ra](../../02_output_contract.md)
