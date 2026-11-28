# Bench V2 · thử từng khối

Chuẩn bị [sơ đồ đấu dây](wiring.md), [BOM thử](bom_thu.md) và [phiếu đo](phieu_do.md). Dùng nhãn in và continuity trên mẫu thật. Tên pad IC và tên header phải được đối chiếu riêng. Lắp DevKit ESP32-S3 chỉ khi giảng viên cho phép. Phương án kế tiếp là WROOM-1-N8R8 trên fixture 2,54 mm đã hàn, có nguồn và tụ, EN/BOOT và đường nạp đã kiểm. Dùng carrier đã hàn cho mọi IC SMD. AFE, PCM1808 và dây analog ưu tiên fixture hàn gọn thay vì dây nhảy dài.

## Chuẩn bị lab

1. G0 ghi MPN/lô, ảnh hai mặt có thước, nhãn/continuity, rail và kích thước theo [checklist cơ khí](../../mechanical/measurement_checklist.md). Chụp pin map thật của DevKit/fixture, HS1271V, PCM1808 và carrier trước khi đấu. Nếu nhãn khác sơ đồ, dừng hàng đó để truy mạch.
2. Trải thảm/vòng ESD, tắt nguồn trước khi đổi dây hoặc cartridge. Rút nhánh đối diện. Đặt giới hạn dòng theo tải và khả năng fixture. Soi package/pin 1, đo short giữa rail và GND, xác nhận rail riêng trước khi nối module. Dùng DMM, scope và logic analyzer mức 3,3 V. Đầu probe mass ngắn. Kiểm mass nối đất của scope, generator và nguồn trước khi nối, dùng điểm GND đã định, tránh tạo vòng mass hoặc kẹp mass vào rail.
3. Tách cấp điện USB và nguồn lab bằng cấu hình được fixture hỗ trợ. Chỉ nối các tín hiệu USB–UART cần dùng và GND, bỏ VCC. Trong thử ADC, 5 V cấp **riêng** vào VCC analog PCM1808, 3,3 V vào rail số và các mạch 3,3 V đã xác minh. Không lái clock hoặc data vào mạch mất nguồn. Giữ dây clock ngắn và dây analog sát đường hồi mass.
4. Chỉ đặt đầu nghe lên phantom khi có USB, generator, scope hoặc nguồn lab nối mạch. Thử người nằm ngoài protocol này. Nếu làm sau, cần pin độc lập không dây nối thiết bị lưới, cách ly được đánh giá và quy trình giảng viên/lab phê duyệt.

## Trình tự và điều kiện

| Ca | Setup và phép đo | Kết quả dự kiến hoặc điểm dừng |
|---|---|---|
| D-B01 | INMP441 đơn lẻ từ rail 3,3 V đã kiểm, dùng tone acoustic 1 kHz. Đo VDD tại mic và LA cả SCK/WS/SD | 1,024 MHz, 16 kHz, 64 BCLK/frame, slot trái, Philips trễ 1 bit. Bus và rail sạch trong giới hạn tài liệu. WAV có tone 1 kHz trong độ phân giải FFT và sai số nguồn/clock đã ghi |
| D-B02 | Ở setup D-B01, thu 30 s. Lưu LA, UART raw, DMA raw, console và proof packing. Đo tần số tone và kiểm header WAV | 480.000 mẫu PCM16 mono 16 kHz, CRC/sequence/DMA overflow có đối chiếu, số mẫu rơi và clipping báo rõ. Giữ capture lỗi. Dùng ca không rơi mẫu để đối chiếu âm học |
| A-B01 | PCM1808 riêng, tụ AC ở VINL/R, terminator phía generator, ADC ở slave I²S bench. Scope rail, VREF và clock tại chân. LA DOUT. Đo noise khi đầu vào terminate. Dùng sine 1 kHz từ mức nhỏ, rồi sweep tần số 20–2000 Hz và sweep mức tới vùng sát full scale | VREF xấp xỉ VCC/2. 24-bit I²S, slot L/R đúng, tone lên đúng bin, đo VAC tại VINL và onset clipping. 3 Vpp là full scale danh nghĩa tại VCC 5 V. Bắt đầu 0,10 Vpp thực tại đầu vào, chỉ tăng khi scope và PCM đều ổn. Chờ bias/clocks ổn định rồi thu |
| A-B02 | AFE riêng, nguồn giới hạn dòng. Dùng nguồn sine mV qua attenuator đo trước và trở nguồn giả lập cho cấu hình Codex-C. Measure DC bias, gain và pha, sweep 20–2000 Hz, bước đầu vào/power-up, clipping, noise terminated với BW đã ghi | So đường cong và headroom với revision AFE đã duyệt. Ước lượng input-referred bằng transfer đo theo tần số, báo floor của nguồn/probe và ảnh hưởng breadboard. BLOCKED đến khi có topology, rail, gain và fixture đã duyệt |
| A-B03 | Lắp carrier ICS-40730 có port thông, AFE và ADC riêng từng khối đã đạt. Đo rail, offset mic hai nhánh/AFE/ADC và clock. Thu tone 1 kHz và 20/30/40/60 Hz đã kiểm reference, PCM raw + WAV 30 s | Ứng xử phù hợp chuỗi AFE/ADC đã hiệu chuẩn, tone đúng, không clip/mất mẫu trong ca dùng để A/B. BLOCKED theo Codex-C, carrier/procurement và backend analog. Chỉ chuyển G1/G2 sau khi kiểm cả hai nhánh |
| P-B01 | AP2112K-3.3 độc lập theo sơ đồ. Giữ 4,3 V để có mốc bảng hãng ở 10 mA. Kiểm thêm 3,8/4,0/4,1/4,5/4,95 V với tải 10/33/100/150 mA. Bắt đầu từ tải thấp, lấy tải thấp làm mốc trước mỗi bước. Ghi VIN tại chân, VOUT, ripple, dòng, ambient và nhiệt theo thời gian | 3,3 V danh nghĩa, đối chiếu ±1,5% ở điều kiện bảng phù hợp, tr. 8. Khi dropout ghi VIN−VOUT và biên dự tính trước. Chờ nhiệt ổn hoặc dừng khi nhiệt tăng bất thường, rail bất ổn hay chạm giới hạn fixture đã duyệt. Kiểm tải đỉnh riêng trên fixture có đo nhiệt. Mức 600 mA của IC chưa là giới hạn cụm |
| P-B02 | Nguồn + EN/BOR theo D31–D36. Scope đồng thời VIN sau chọn nguồn, 3V3 tại module, EN tại module. Ghi log reset reason. Ramp nhanh/chậm (gồm ca 50 ms từng FAIL mô phỏng), dips với các độ sâu/thời gian được fixture cho phép, power cycle và hồi pin. Ghi GPIO1/VBAT bằng kênh scope bổ sung hoặc lượt lặp riêng. Soi EN giữ thấp/nhả và xác minh boot/đếm lần reset | Xác minh RC/chuỗi reset trên trace. Nếu dip bao trùm vùng BOR danh nghĩa 2,98 V và đủ dài, đối chiếu log reset và min rail. Ca mất log ghi thiếu bằng chứng. Thử pin giảm từ >4,1 V qua cảnh báo đến <4,0 V theo số đọc hiệu chuẩn, chờ ≥30 ms trước lượt đọc đầu. Khi STOP, tăng lại VIN khi MCU chưa reset để kiểm không tự thu lại. Sau reset kiểm quy tắc khởi động theo D26 |
| G1 | FT-801 diaphragm trên phantom, L30 kín, giữ lực/điểm đặt. Reference xác minh dải thấp | Ảnh, trace, độ lặp sau ≥3 lần lắp nếu khả thi. Kiểm kín, vùng rò đối chứng và drift nguồn |
| G2 | A/B hai cartridge, ba chiều dài, 8 tone, từng đoạn lấy mốc 100 Hz, gain đã hiệu chuẩn | Transfer, band 20–60 Hz, delta và uncertainty. Chênh trong uncertainty ghi chưa phân biệt được |
| G3 | Phát mẫu tim/phổi hợp pháp hoặc tổng hợp, paired ON/OFF và handling | Raw/PCM16/DSP WAV, SNR theo band, clipping/dropout, độ lặp âm đặc trưng |
| G4 | Đọc số đo, procurement, fit, điện và noise của mỗi nhánh | Chốt đề xuất chỉ khi có dữ liệu thực. Ghi cấu hình còn mở và lý do |

[Quy trình G1–G4 chi tiết](../../mechanical/acoustic_test_protocol.md)

## Thu và giữ dữ liệu

Nhánh digital có thể dùng [pipeline V1](../../experiments/README.md) cho D-B01/02. Build và flash theo [hướng dẫn firmware](../../firmware/README.md), giữ log, commit và các tùy chọn capture. Firmware này đọc VIN ở GPIO1 để quyết định thu, vì vậy đấu mạch sense trong [sơ đồ D-B01](wiring.md#d-b01d-b02--inmp441) nếu chạy firmware V1. Nối GPIO17 TX → RX của USB–UART mức 3,3 V và GND chung. Ghi console riêng. Cổng capture đặt 921600 baud 8N1. Chọn COM và metadata thực.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 experiments/tools/bench.py capture --test-id T03 --case v2_DB02 --port $capturePort --setup $setupJson --stem $stem --samples 480000
py -3.10 experiments/tools/bench.py inspect --test-id T03 --case v2_DB02_packing --metadata $captureMetadata --packing-shift $verifiedShift --packing-proof $packingProof
```

`T03` là ID công cụ V1. Ghi `D-B02` hoặc `D-B01` trong sổ bench và nối tới run đó. Lấy shift từ LA đối chiếu mẫu âm/dương của cùng capture theo README pipeline. Nhánh analog dùng entry point của Codex-D sau khi giao backend/firmware tương thích. Với các khối chưa có backend V2, dùng LA/oscilloscope làm artifact A-B01/A-B02, giữ trạng thái phần PCM hoặc WAV là BLOCKED theo thiếu hụt cụ thể.

Mỗi ca lưu file gốc scope/LA, PNG trace, log, raw/WAV nếu có, ảnh setup, phiếu và SHA256 vào run mới dưới repo chính, theo [output contract](../../docs/02_output_contract.md). Ghi tempo/drive, nominal và measured Fs, channel, scale int24/int32, điều kiện drop/clipping, revision capture và nhật ký lỗi. Kết quả bench thật hiện PENDING_HARDWARE. Các phép liên quan carrier analog còn PENDING_PROCUREMENT và topology/backend BLOCKED.
