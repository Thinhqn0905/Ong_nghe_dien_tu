# Fixture lab hai rail

**FT-2R · ICD 08.** Áp dụng D-V2-10/12/15/16/17/25 cho A-B01–03. Thứ tự bật/tắt là **DESIGN_ASSUMPTION**. Kiểm điện thực tế **PENDING_HARDWARE**. Gắn bản [ICD 08](../handoff/08_pin_map_icd.md) đúng revision vào hồ sơ mỗi bó dây, kèm SHA-256 và ảnh đánh dấu hốc 1 ở cả hai đầu.

Các điểm MAIN.TP2, MAIN.J6 và J_ANA dưới đây mô tả đường nguồn/kiểm điện trên main V3. Các lệnh firmware FT-2R dành cho fixture một nhánh dùng DevKit/WROOM rời với DIN GPIO6. Main V3 nhận A1 ở GPIO21 và preset `dual` yêu cầu sense VBAT hợp lệ. Khi cấp thẳng TP2 và VIN sense không hợp lệ, có thể kiểm nguồn/continuity theo quy trình dưới đây; thu I2S5 chờ cấu hình cấp nguồn được kỹ sư duyệt. [Firmware main](../handoff/12_firmware_handoff.md)

## Cấu hình nguồn và hồi dòng

- **CH1 3,30 V** vào MAIN.TP2/`3V3_SYS` và GND main trên mẫu bench đã cô lập **U2 AP2112 chân 5 (VOUT)** khỏi `3V3_SYS`. Ví dụ dùng mẫu bench bỏ lắp U2, giữ tụ trên rail hệ thống và giữ MAIN.R5 (0 Ω) từ `3V3_SYS` đến `3V3_MIC` tại J_ANA.1. Xác nhận bằng ảnh và DMM giữa nhánh VOUT đã tách (nếu còn U2) và rail hệ thống. Tắt SW1 và rút pack AA, USB cấp nguồn/programmer, mọi nguồn 3,3 V onboard khác. Với fixture WROOM rời, dùng điểm 3V3 đã đối chiếu schematic của mẫu. Nếu chưa chứng minh cách ly, dừng trước khi cấp CH1. [Main KiCad](../schematic/main/main.kicad_sch) · [AP2112 DS39724 tr. 2](https://www.diodes.com/datasheet/download/AP2112.pdf)
- **CH2 5,00 V / 30 mA** vào MAIN.J6.1 (+) và MAIN.J6.2 (GND). MAIN.J6.1 → F1 Bourns MF-NSMF020X-2 (1206, giữ 200 mA tại 23 °C) → Q2 AO3401A chống ngược cực → `5V_ANA` → J_ANA.8. CH2 giới hạn dòng khi chập. Đo MAIN.TP9 sau Q2 và VCC ngay tại PCM1808. Cấp CH2 qua MAIN.J6, bỏ các dây cấp trực tiếp vào MAIN.TP9, J_ANA.8 hoặc module ADC. Xác nhận nhãn và cực tính đầu dây trước khi cấp. MAIN.J1 dành cho pack AA có cùng kiểu giắc JST XH 2P. [Sheet 08](../schematic/main/08_Cartridge_V2.kicad_sch)
- Trước A-B01, kiểm CH2 ≥4,75 V dưới tải tại cọc nguồn trước dây, R vòng ngoài F1/Q2 ≤1 Ω và điện trở F1 ≤3,5 Ω ở 25 °C / ≤5 Ω ở 60 °C. Littelfuse RXEF050 THT là dự phòng cho fixture rời sau xác minh hãng/lô và đo lại R vòng. Mỗi cấu hình dùng một PTC trên đường cấp. [Tiêu chí D-V2-16](../../docs/design/power/f1_selection.md)
- Chọn **một điểm nối chung bên ngoài tại GND main** cho hai cực âm nguồn (hồi CH2 qua J6.2 cùng net GND). Giữ cả hai dây hồi J_ANA.2/5 về J1.2/5. Trên cartridge, AGND và DGND nối trở kháng thấp ngay dưới/gần PCM1808. Kiểm mass thiết bị nối đất trước khi đấu, tránh thêm cầu nối đất từ nguồn/scope/generator/USB–UART qua điểm khác. Với phép đo ở các điểm mass khác nhau, dùng probe vi sai/cách ly phù hợp khi cần. Chỉ nối UART tín hiệu 3,3 V và GND sau khi xác minh adapter không drive vào MCU mất nguồn. [TI SLES177B tr. 21 §10.1.2](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

| Rail | Tải tham chiếu | Giới hạn dòng đề xuất khi lắp tải |
|---|---|---|
| CH1 3,30 V, WROOM + cartridge analog | 108,275 mA typ, 113,6 mA DC stress; 513,6 mA ở kịch bản nguồn dành 500 mA cho WROOM + 13,6 mA phụ tải | 550 mA, làm tròn lên theo tải 513,6 mA. Xác nhận nguồn và dây/đầu cấp chịu được giá trị này, giữ Wi-Fi tắt; 550 mA là giới hạn cài nguồn |
| CH2 5,00 V qua J6 | 10,85 mA typ, 14,2 mA DC stress, bước tải giả định đến 20 mA | 30 mA, dành 10 mA trên bước tải 20 mA để khởi kiểm; kiểm inrush trước khi điều chỉnh |

Tải trên là ngân sách A1 đầy đủ, dùng làm biên khi A-B01 chỉ lắp ADC. Khi đo hốc rời, CH1 vẫn cấp main với EN giữ thấp và giới hạn đã kiểm khả năng dây, CH2 bắt đầu ở 30 mA. Ghi dòng DC, đỉnh, thời gian, trạng thái CV/CC và sụt áp dưới tải ở từng rail. Nếu có CC ngoài dự kiến, overshoot, điện áp ngoài dải, nóng bất thường hoặc dấu hiệu backfeed, tắt cả hai rail và tìm nguyên nhân trước lần bật sau. Chưa có số đo inrush. [Ngân sách tải §2–3](../../docs/design/power/power_tree.md) · [ESP32-S3, Bảng 3-2 ghi chú 4](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf)

## Kiểm trước khi gắn cartridge

1. Tắt nguồn, rút cartridge và xác nhận các rail đã xả. Đo từng dây của bó rời J_ANA ↔ J1 từ 1→1 đến 8→8 theo dấu circuit JST; khi bó rời cả hai board, kiểm cách ly mọi cặp chân kể cả các chân kề và dây 2 với 5. Đo trừ điện trở que đo, lắc nhẹ dây và ghi trị số. Sau khi nối bó vào main, kiểm rail–rail, rail–GND, rail–tín hiệu và chân kề theo sơ đồ. Trên board 2/5 thông nhau theo thiết kế, tụ có thể cho số đọc thay đổi lúc nạp và bán dẫn có thể dẫn theo một chiều; kiểm hai chiều để phân biệt với chập bền. Xác minh R7–R9 mỗi chân strap có đường kéo xuống 10 kΩ. Dừng nếu continuity/cách ly khác kỳ vọng.
2. Giữ EN thấp, cách ly các nguồn phát ngoài và giữ cartridge rời. Đo mỗi rail riêng trên **main chưa gắn cartridge** để kiểm backfeed. Chỉ bật CH1 rồi chỉ bật CH2, đo tại pad phía tải của rail đang tắt. Tháo dây dương của kênh đang tắt khi mọi nguồn đã xả để đầu ra nguồn không kẹp điện áp cần đo, giữ GND chung. Tắt/xả giữa hai ca. Nếu thấy rail tắt dâng áp, ghi vết và dừng. Sau đó nối lại hai kênh khi nguồn đã xả, bật theo thứ tự bên dưới và đo đủ từng hốc J_ANA và đầu dây ghép vào J1 khi còn rời. Tham chiếu GND main, dùng đầu đo cách điện tránh chạm hai hốc.

| Hốc J_ANA/J1 | Kỳ vọng lúc EN thấp, cartridge rời |
|---:|---|
| 1 | Xấp xỉ 3,30 V; đo thêm tại chân VDD dưới tải sau khi lắp |
| 2 | 0 V, GND_PWR |
| 3 | BCLK tĩnh thấp hoặc high-Z; xác nhận không xung |
| 4 | WS tĩnh thấp hoặc high-Z; xác nhận không xung |
| 5 | 0 V, GND_IO |
| 6 | DIN_ANA không có nguồn phát khi A1 rời. MAIN.R4 chỉ kéo xuống DIN_DIG ở J2.5. Xác nhận high-Z hoặc không có xung ở J7.6; ghi kết quả scope. |
| 7 | MCLK tĩnh thấp hoặc high-Z; xác nhận không xung |
| 8 | Xấp xỉ 5,00 V sau F1/Q2; duy nhất hốc 8 được có 5 V |

Nút high-Z có thể trôi khi đo DMM; xác nhận bằng scope và kiểm nguồn drive nếu mức bất thường. Tắt CH2 rồi CH1, đo hai rail về 0 V, sau đó mới gắn cartridge đúng chiều. **Cấm hot-swap.** [Wiring và bảng ánh xạ](wiring.md) · [ICD 08](../handoff/08_pin_map_icd.md)

## Bật, thu và tắt

**D-V2-25.** Dùng nguồn lab với CH2 đặt CC 30 mA và dây J6 JST XH có khóa, dán nhãn `5 V LAB` và dùng màu dây khác J1 `AA`. Trước mỗi lần rút hoặc cắm lại MAIN.J6, tắt cả hai đầu ra nguồn, chờ tụ xả và dùng DMM đo **MAIN.TP9 < 0,5 V so với GND**. Nếu TP9 còn ≥ 0,5 V, giữ J6 nguyên vị trí và kiểm đường cấp ngược nếu rail chưa xả. Kiểm đúng cổng và cực trước khi bật lại. Mô hình cho thấy Q2 có thể dẫn ngược khi J6 bị đảo cực lúc tụ còn điện. Ngưỡng TP9 là tiêu chí thao tác bench, chờ kiểm trên mẫu. [D-V2-18/25](../../decisions/DECISIONS.md) · [Mô phỏng tụ còn điện](../../reports/handoff/v2_w2-pwr-5v-sim.md#results)

1. Từ trạng thái nguội, giữ EN thấp, generator tắt và các ngõ drive ngoài cách ly. **Bật 3,30 V trước**, kiểm VDD ở ADC/MCU; sau đó bật 5,00 V, kiểm VCC ADC và VDD MCP6022 nếu đã lắp. Đo cả hai rail tại chân tải, xác nhận VDD PCM1808 2,7–3,6 V, VCC 4,5–5,5 V và MCU 3,0–3,6 V cho WROOM-1-N8R8. Chỉ nhả EN sau khi cả hai rail hợp lệ và 3V3 đã ổn định ít nhất 50 µs. Scope xác nhận SCKI/BCK/LRCK thấp hoặc high-Z trước khi ADC có đủ nguồn. SLES177B mô tả POR theo VDD (2,2 V typ), yêu cầu SCKI để thoát reset và không quy định 3V3 phải trước hay đồng thời 5 V trong §7.3.4/§9. 3V3 trước là trình tự fixture để kiểm riêng từng bước; WROOM quy định thời gian ổn định trước EN. [SLES177B tr. 4 §6.3, tr. 16 §7.3.4, tr. 21 §9](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [WROOM v1.8 tr. 16 Bảng 4-6, tr. 27 Bảng 6-2](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
2. Khi thu trên fixture một nhánh với CH1 cấp rail MCU đã cách ly, build và nạp preset `bench_ft2r` theo D-V2-17 trước ca thu. Khi clock chạy, TI nêu 1024 chu kỳ SCKI rồi 8960/Fs đến dữ liệu hợp lệ (khoảng 560,25 ms ở 16 kHz/4,096 MHz), sau đó có fade-in. Giữ cửa sổ bỏ mẫu 3,5 s từ RX và kiểm bias/trace trước khi bật stimulus. Lưu luồng I2S4 và kiểm sidecar JSON có `wire_version=4` và `vbat_bypass=1`. Sense VBAT vẫn đọc tại GPIO1 và có thể gần 0 mV vì CH1 cấp sau LDO. Giữ CH2 riêng cho 5V_ANA. [Build FT-2R](#firmware-thu-cho-ft-2r) · [Trình tự thu](README.md#thu-analog) · [D-V2-17](../../decisions/DECISIONS.md) · [SLES177B tr. 16–17](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)
3. Tắt stimulus, dừng capture/clock, giữ EN thấp và xác nhận các GPIO/thiết bị ngoài không drive khi tắt. Tắt **5,00 V trước rồi 3,30 V**; ghi trace tại rail và clock, kiểm rail đã tắt không dâng lại. Xác nhận hai rail về 0 V và rút nguồn trước khi tháo dây. Với INMP441 cấp riêng, giữ WS/SCK không drive đến khi mic có VDD và dừng WS/SCK trước khi tắt VDD mic. [INMP441 Rev. 1.1 tr. 10](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)

## Firmware thu cho FT-2R

Chỉ dùng cấu hình dưới đây cho fixture một nhánh DIN GPIO6 khi đã cách ly pin và VOUT LDO, cấp rail MCU bằng CH1 3,30 V có giới hạn dòng và kiểm hai rail theo trình tự trên. Preset PCM1808 chuẩn vẫn áp dụng lockout D31. Chạy từ gốc worktree, mỗi lần build dùng thư mục mới.

```powershell
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
. E:/Espressif/esp-idf-v6.1.1/export.ps1
$fw = (Resolve-Path firmware/capture_i2s).Path.Replace('\', '/')
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_FW_FT2R_build'
New-Item -ItemType Directory -Path $run | Out-Null
$idfArgs = @('-C', $fw, '-B', "$run/build", '-D', "SDKCONFIG=$run/sdkconfig",
    '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.bench_ft2r")
idf.py @idfArgs set-target esp32s3
if ($LASTEXITCODE -ne 0) { throw 'set-target thất bại' }
idf.py @idfArgs build
```

Khi thu, lưu cảnh báo VBAT BYPASS trên UART0 và kiểm JSON có `wire_version=4`, `vbat_bypass=1`. `vbat_mv` ghi ngõ sense trước LDO và có thể gần 0 mV. Nạp lại preset chuẩn trước khi dùng nguồn pin.

## Hồ sơ lưu mỗi ca

Ghi ID fixture/revision, snapshot ICD và SHA-256, commit main/A1/FW, loại board/module và lô, nguồn lab/DMM/scope, tải đã lắp, mức CV/CC, thời gian và phép đo hốc 1–8. Ghi thêm điện áp MAIN.TP9 so với GND trước khi rút/cắm J6. Chụp hai mặt bó dây và cos, dấu pin 1 ở hai đầu, điểm tách U2/VOUT và đường cấp TP2/J6, điểm nối mass, dây và probe. Lưu bảng continuity/cách ly, trace bật/tắt từng rail và kiểm backfeed, dòng inrush/DC, rail tại IC cùng EN/clock, ảnh sau lắp và log capture nếu có. Dùng [phiếu đo](phieu_do.md) và manifest trong run mới; giữ cả kết quả FAIL, triệu chứng và hành động trước lần thử lại.
