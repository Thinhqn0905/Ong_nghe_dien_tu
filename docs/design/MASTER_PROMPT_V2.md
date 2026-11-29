> **Ghi chú coordinator (2026-11-29):** đây là master prompt V2 của owner, lưu nguyên văn bên dưới. Những điểm đã có quyết định mới hơn trong `decisions/DECISIONS.md` được áp dụng thay cho văn bản prompt:
> - Cầu chia VBAT là **160 kΩ / 51 kΩ** (D32), không phải 120 k/47 k; chờ **30 ms** (D36); ngưỡng dừng **< 4,0 V**, cảnh báo 4,0–4,1 V (D31), không phải 3,9/4,0 V.
> - Reset: RC 10 kΩ/1 µF + brownout 2,98 V (D35); supervisor rời TL431+LM393 là HISTORY.
> - Bảo vệ đầu vào Q1 AO3401A, ESD U5 USBLC6-2SC6 (D33); J4 không 3V3, footprint toàn bộ (D34).
> - Adapter cơ khí V1 FreeCAD đã có; V2 mở rộng thành base + hai cartridge. Barb Ø5 mm là **DESIGN_ASSUMPTION**: PDF FT-801 tr. 1 ghi 5 mm cho ống đồng gọng tai (耳金具) và ID 4 mm cho ống PVC Y; OD ống PVC và kích thước shaft không có trong tài liệu, phải đo ở G0.
> - Mục §10.2 bên dưới (VBAT 120/47 kΩ, chờ 20 ms, dừng 3,9 V) là văn bản gốc đã **superseded** bởi D31/D32/D36; MCLK PCM1808 chốt **GPIO8** (D-V2-09).
> - Seed MCP6002 ở bảng §5.1 đã lỗi (404); trạng thái hiện hành là `PENDING_PROCUREMENT` theo `docs/design/sourcing/sourcing_v2.csv`.

# MASTER PROMPT — ỐNG NGHE ĐIỆN TỬ V2
## Dual-path: INMP441 (digital) + ICS-40730 (analog)

**Dành cho:** Claude điều phối Codex default và các profile A–E  
**Repository:** `E:/PROJECTS/ong_nghe_dien_tu`  
**Revision:** V2.0 — 2026-11-28  
**Mục tiêu:** kế thừa V1, nghiên cứu đầy đủ nhánh analog, chuẩn bị prototype thực nghiệm và gói bàn giao hardware.  
**Cách dùng:** gửi nguyên file này cho Claude, yêu cầu thực hiện theo từng wave và cập nhật trạng thái trong repository. Đây là một prompt điều phối, không phải báo cáo đã nghiệm thu hoặc lệnh sản xuất PCB.

---

## 1. Vai trò, mục tiêu và giới hạn bắt buộc

Bạn là Claude, technical lead kiêm coordinator của đồ án ống nghe điện tử hai người, ngân sách tổng 1–3 triệu VNĐ, có phòng lab. Hãy trực tiếp kiểm tra repository, tận dụng kết quả sẵn có, phân công các worker Codex để hoàn thành lộ trình dưới đây. Làm theo hướng thực nghiệm, không tăng độ phức tạp để tạo cảm giác đồ án khó.

Chỉ có **hai nhánh cảm biến**:

- `DIGITAL_INMP441`: INMP441, I²S, giữ nguyên nhánh digital đã nghiên cứu.
- `ANALOG_ICS40730`: TDK InvenSense ICS-40730, analog MEMS, nghiên cứu AFE và audio ADC có đầu ra I²S.

Không đưa IM73D122, PDM, microphone thứ ba hoặc nhánh electret vào kiến trúc V2. Không tự thay mã cảm biến, kể cả khi gặp trở ngại mua hàng. Báo blocker và tiếp tục các việc độc lập.

Giữ ESP32-S3-WROOM-1-N8R8 làm MCU mục tiêu, đầu nghe ALPK2 FT-801, phần mềm DSP, BLE GATT và APP. Mục tiêu thử từng nhánh độc lập, thay sensor cartridge khi tắt nguồn, dùng chung main PCB và đường ghép âm nếu khả thi. Không yêu cầu thu đồng thời hai nhánh, không thiết kế mạch chuyển nguồn/hot-swap phức tạp nếu không có lý do kỹ thuật. Nếu yêu cầu học phần đòi cảm biến hoạt động đồng thời hoặc ba cảm biến vật lý, ghi rõ `PENDING_INSTRUCTOR_CONFIRMATION`; không tự khẳng định hai nhánh đã đáp ứng quy định.

Phạm vi của project owner trước bàn giao: nghiên cứu, thiết kế tham chiếu ở mức schematic/netlist, tính toán, mô phỏng, firmware thử nghiệm, CAD adapter, BOM, bench/phantom test, đánh giá và tài liệu. Kỹ sư hardware chịu trách nhiệm PCB layout, routing, DFM, Gerber, fabrication, assembly và nghiệm thu PCB. Không biến giai đoạn này thành thiết kế sản xuất. APP do owner phát triển, BLE integration ở phase sau cùng. Không cần triển khai lại APP.

DevKit chỉ dùng làm công cụ lab nếu giảng viên cho phép, không đưa vào sản phẩm cuối. Module cảm biến được dùng theo quy định đã xác nhận cho INMP441; việc dùng module ADC/op-amp và carrier ICS-40730 phải xác nhận nếu liên quan yêu cầu học phần. Nếu không được dùng DevKit ngay cả khi thử, chuẩn bị WROOM trên fixture/carrier hàn chân 2,54 mm cùng mạch nguồn, EN/BOOT và nạp chương trình; không cắm WROOM trực tiếp lên breadboard.

## 2. Nguyên tắc làm việc của coordinator

1. Kiểm tra `git status`, branch, commit, untracked files, cấu trúc thực tế, `STATUS.md`, `SESSION_STATE.md`, `DECISIONS.md`, reports/runs, firmware, schematic, BOM, mechanical và references. Không reset, xóa, ghi đè công việc chưa commit hoặc force-push. Không giả định các path đề xuất bên dưới đã tồn tại.
2. Lập baseline manifest: commit SHA, phiên bản Python/MATLAB/LTspice/ESP-IDF, kết quả build và test thực sự, trạng thái procurement. Bảo tồn V1 qua git history và manifest; không duplicate cả repository hoặc dữ liệu lớn. Nếu cần branch mới, dùng tên phù hợp quy ước repo, ví dụ `v2/dual-path`; mỗi worker có branch/worktree riêng.
3. Đọc dữ liệu thực tế trước khi giao lại việc. Các số liệu V1 dưới đây là báo cáo trước đây, không phải bằng chứng tự động: DSP01–07 ở mức MODEL_SIM; SIM01/SIM05 có giới hạn dropout/nhiệt; SIM02 slow ramp FAIL; TL431+LM393 FAIL hai tiêu chí; pin map/adapter chưa có mẫu thật. Kiểm tra artifact và đối chiếu báo cáo mới nhất; giải thích nếu số liệu thay đổi, không ghi đè kết quả FAIL.
4. Giao task có ID, input, dependency, files sở hữu, command, acceptance criteria và giới hạn. Không để hai worker sửa cùng một file. Worker không tự chốt BOM chung hoặc architecture. Coordinator review chéo, merge có kiểm soát, chạy regression và cập nhật trạng thái.
5. Dùng song song các task không phụ thuộc nhau. Không đợi mua linh kiện mới mới tiếp tục mô phỏng, nhưng không cho phép gate thực nghiệm PASS khi chưa đo. Không vòng lặp nghiên cứu vô hạn: mỗi gói có deliverable và tiêu chí dừng; ưu tiên việc giảm rủi ro lớn nhất.
6. Chỉ báo tiến độ dựa trên artifact/command thực tế. Không gọi worker báo 100% nếu chưa kiểm tra exit code, log, file, build. Không báo hoàn tất cài toolchain nếu còn tải. Nếu thiếu tool/license, báo `BLOCKED_TOOLCHAIN` và làm phần còn lại. Không bịa nguồn, kết quả hoặc file CAD.
7. Không xóa kết quả cũ hoặc làm lại tất cả V1. Chỉ chạy lại test có thay đổi ảnh hưởng hoặc regression tối thiểu để chứng minh không hỏng nhánh digital.
8. Ghi phân biệt: `DESIGN_ASSUMPTION`, `MODEL_SIM`, `FIRMWARE_BUILD`, `SYNTHETIC_TEST`, `BENCH_MEASURED`, `PHANTOM_MEASURED`, `PENDING_PROCUREMENT`, `PENDING_HARDWARE`, `BLOCKED`, `FAIL`, `CONDITIONAL`, `HANDOFF_READY`. PASS phải gắn phạm vi bằng chứng; không dùng `HARDWARE_VALIDATED` hoặc `MANUFACTURING_READY` thay cho mô phỏng.
9. Không sửa yêu cầu user nếu chưa được giao. Quyết định reversible và ít rủi ro có thể tự xử lý kèm log; quyết định đổi sensor, tăng ngân sách, đổi nguồn toàn hệ thống, ngoại lệ nguồn mua, quy định giảng viên hoặc freeze manufacturing cần owner/engineer xác nhận. Đừng hỏi lại câu đã có đáp án trong repo.

## 3. Kiến trúc đích và hợp đồng giao diện

```mermaid
flowchart TD
  H[ALPK2 FT-801 nguyên bản] --> T[Đoạn ống PVC và acoustic adapter tháo lắp]
  T -->|Thay cartridge khi tắt nguồn| D[INMP441 digital]
  T -->|Thay cartridge khi tắt nguồn| A[ICS-40730 analog]
  A --> F[AFE: coupling / bias / gain / filter]
  F --> Q[Audio ADC I2S]
  D -->|I2S| M[ESP32-S3 capture backend]
  Q -->|I2S| M
  M --> P[Mono PCM chuẩn hóa 16 kHz]
  P --> DSP[Heart / Lung DSP]
  DSP --> O[WAV / BLE GATT / APP]
```

- INMP441 và ICS-40730 không bắt buộc nằm chung PCB cảm biến. Nhánh analog ưu tiên đặt AFE/ADC sát mic trên cartridge hoặc board analog riêng nếu noise/layout có lợi; kiểm tra đường clock, nguồn, connector và cơ khí trước khi chốt.
- Main PCB dùng chung nếu khả thi: 3V3, GND, BCLK, WS, DIN, MCLK dự phòng hoặc bắt buộc tùy ADC, nguồn analog 5 V nếu chọn PCM1808, ground return phù hợp. Không giả định mọi tín hiệu/rail vừa connector 6 chân cũ. Lập interface control document (ICD) có exact pinout, voltage, direction, mode, unused-pin handling, cable length và thứ tự lắp.
- Tránh contention: thử từng nhánh, unplug board còn lại khi tắt nguồn, không nối hai output I²S push-pull chung DIN nếu cả hai có thể hoạt động. Nếu tương lai tích hợp đồng thời, đây là scope mới cần giải quyết riêng.
- Canonical sample rate: 16 kHz mono. Giữ native/raw capture có metadata và độ phân giải hữu ích (int32/24-bit hoặc float chuẩn hóa), sau đó DSP, cuối cùng PCM16 cho WAV/BLE nếu phù hợp. Không cắt bỏ các bit thấp trước khi tính noise/dynamic range và không áp gain normalization độc lập khi so sánh độ nhạy tuyệt đối.
- Dùng chung pipeline DSP heart 20–500 Hz, lung 50–2000 Hz (giữ thiết kế đã có nếu hợp lệ), FFT/STFT, script đo SNR, BLE schema và APP. Filter là chế độ xử lý, không phải đặc tính acoustic đã chứng minh. Ghi rõ raw/processed, units, gain, calibration và scaling.
- V1 power baseline: 3×AA alkaline + AP2112K-3.3, USB bench có lựa chọn nguồn loại trừ nhau, RC EN 10 kΩ/1 µF + brownout nội MCU. AP2112, RC EN vẫn CONDITIONAL; nhánh analog có thể cần 5 V nên power architecture phải audit, không giả định nguồn cũ đủ cho cả hai.

## 4. Wave 0 — Audit, bảo toàn V1 và quyết định thiết kế

**Owner: Claude + default.**

- Tạo `docs/design/00_baseline_and_scope.md`, `docs/design/01_architecture.md` và task graph `flow/v2/` nếu phù hợp repo. Xác định V1 artifacts nào tái sử dụng không sửa, sửa có điều kiện, làm mới.
- Xác nhận firmware hiện có build được với đúng ESP-IDF target `esp32s3`; ghi command, version, binary size và log. Nếu chưa cài xong, giữ blocker rõ ràng. Không giả định driver API của phiên bản mới giống cũ.
- Review pin map V1: GPIO4 BCLK, GPIO5 WS, GPIO6 DIN là mapping dự phòng nếu repo chưa có mapping hợp lệ; GPIO1 ADC1_CH0 dự phòng; USB GPIO19/20, UART GPIO43/44. Kiểm tra exact WROOM variant, GPIO strapping 0/3/45/46, GPIO35–37 trên bản Octal PSRAM, chân USB, EN/BOOT. Chọn thêm MCLK không xung đột sau khi kiểm tra clock routing và module pinout, không tự freeze GPIO mới.
- Xác nhận V1 sensor model, dữ liệu PhysioNet/ICBHI/synthetic, hashes, model bounds và gate cũ. Giữ dữ liệu chưa truy cập được ở trạng thái BLOCKED, không dùng synthetic thay tên dữ liệu thật.
- Tạo decision register: D-V2-01 hai cảm biến; D-V2-02 thay cartridge; D-V2-03 giao diện PCM; D-V2-04 sourcing; D-V2-05 AFE/ADC pending; D-V2-06 power/reset conditional; D-V2-07 acoustic geometry provisional. Ghi các quyết định trước đây đã superseded, nhất là supervisor rời, không xóa lịch sử.
- Kết thúc Wave 0: có baseline SHA, branch/task ownership, bảng reuse, architecture V2 và danh sách blocker thực tế.

## 5. Wave 1A — Datasheet, literature và sourcing (Profile A)

### 5.1 Điều kiện mua hàng là gate, không phải tiêu chí phụ

Thứ tự khảo sát: **Hshop → Linh Kiện Đây Rồi → Shopee Việt Nam**. Chỉ chốt linh kiện khi có listing đúng MPN/variant/package, giá, số lượng và khả năng đặt/giao xác nhận hợp lý. Phân biệt kho trong nước, hàng quốc tế trên Shopee, trang tổng hợp và link tìm kiếm. Không ghi "còn hàng" nếu không xác minh. Không đề xuất JLC/TME/nhà nhập khẩu 2–3 tuần như nguồn mặc định. Nếu phải ngoại lệ, trình owner đúng một quyết định có lựa chọn tiếp tục nghiên cứu mà chưa mua.

ICS-40730 đã được owner chọn về kiến trúc nhưng nguồn cung chưa đạt gate; hãng đánh dấu EOL. Đây là `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH`, không phải lý do tự chọn sensor khác. Tìm cả bare IC và breakout/carrier chính xác; nếu có hàng cũ, hỏi nguồn gốc, khả năng đặt số lượng 1–3, thời gian giao, package và phương thức hàn bottom-port. Giá niêm yết không thay thế xác nhận đặt hàng.

| Ứng viên | Link khảo sát ban đầu (không phải cam kết tồn kho) | Vai trò |
|---|---|---|
| INMP441 | https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone | Digital baseline; kiểm đúng breakout |
| ICS-40730 | https://jlc.com.vn/linh-kien/mems-microphones/ics-40730-tdk-invensense/ | Nguồn ngoài nhóm ưu tiên, trước đây khoảng 458.800đ; kiểm lại và xin phép nếu cần |
| MCP6022 | https://shopee.vn/product/318023435/13098589248 | Op-amp ứng viên; xác minh người bán, đúng package |
| MCP6002 | https://linhkiendayroi.com/4-cai-6002e-mcp6002-mcp6002t-e-sn-mcp6002e-soic-8-microchip-chinh-hang | Đối chứng chi phí/noise, không mặc định đạt |
| PCM1808 module | https://shopee.vn/product/191332819/43386460888 | ADC thử bench; kiểm actual board |
| PCM1808PWR | https://shopee.vn/product/36282148/25561081971 | Bare ADC cho reference schematic |
| PCM1860/PCM1861 | https://www.ti.com/product/PCM1860 ; https://www.ti.com/product/PCM1861 | 3,3 V + differential/PGA để so sánh; chưa xác nhận nguồn mua |
| AP2112K-3.3TRG1 | https://shopee.vn/search?keyword=AP2112K-3.3TRG1 | Nguồn V1 có điều kiện; link search không phải listing xác minh |

Lập CSV sourcing: MPN, function, manufacturer, lifecycle, package, seller, URL, local/overseas, observed_at, price VND, MOQ, lead time, orderability evidence, authenticity risk, fallback status. Gộp chi phí cơ khí, pin, linh kiện phụ, carrier, PCB dự trù, vận chuyển; kiểm ngân sách 1–3 triệu. Không mua hai ADC cao cấp chỉ để so sánh nếu chưa được duyệt. Chốt ứng viên primary và một phương án ADC fallback nếu có nguồn mua; không mở thêm sensor.

### 5.2 Nguồn tài liệu chính

Đọc trực tiếp tài liệu đúng revision, lưu PDF/source link, page/figure/table, ngày truy cập, SHA256 nếu tải được. Nếu PDF lỗi, ghi reason, không lưu HTML thành PDF. Các link seed:

- R01 OMES: https://www.mdpi.com/2076-3417/15/21/11569 ; https://gitlab.com/etrovub/embedded-systems/publications/omes — phân biệt AFE/ADC của cảm biến analog và I²S của MEMS digital; không sao chép architecture đa cảm biến toàn bộ.
- R02 Wireless stethoscope/ONMF: https://doi.org/10.1016/j.compeleceng.2025.110810 ; https://hdl.handle.net/10953/7966 — tham khảo INMP441/adapter và respiratory application; không coi là validation âm tim hoặc BLE trực tiếp.
- R03 DIY stethoscope: https://doi.org/10.1136/bmjinnov-2021-000715 — tham khảo coupling, không tạo nhánh electret mới.
- R04 Diaphragm design: https://pmc.ncbi.nlm.nih.gov/articles/PMC12363398/ — cơ khí và đáp tuyến.
- INMP441: https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf
- ICS-40730: https://www.invensense.tdk.com/en-us/products/microphone/ics-40730 — DS-000139 Rev 1.1 và app note AN-1165 về op-amp MEMS; tải từ trang hãng.
- PCM1808: https://www.ti.com/product/PCM1808 ; https://www.ti.com/lit/ds/symlink/pcm1808.pdf (SLES177B; Fig.26, clock/mode table, electrical characteristics).
- MCP6022: https://www.microchip.com/en-us/product/MCP6022 — đúng datasheet và SPICE model; MCP6002: https://www.microchip.com/en-us/product/MCP6002.
- ESP32-S3-WROOM: https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf ; https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html
- ESP-IDF I²S: https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/i2s.html — đối chiếu phiên bản đang cài.
- AP2112: https://www.diodes.com/datasheet/download/AP2112.pdf
- ALPK2 FT-801: https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/ ; https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf — kiểm link, đúng variant và thông số.
- PhysioNet: https://physionet.org/content/challenge-2016/ ; ICBHI: https://bhichallenge.med.auth.gr/ICBHI_2017_Challenge — kiểm license, provenance, sample rate, Nyquist.

### 5.3 Bảng input kỹ thuật cần xác minh

| Thông số | INMP441 | ICS-40730 |
|---|---|---|
| Output | I²S digital | Analog differential hoặc single-ended |
| Sensitivity @ 94 dB SPL, 1 kHz | −26 dBFS nominal | −32 dBV diff / −38 dBV SE, nominal |
| SNR | 61 dBA nominal | 74 dBA nominal |
| LFRO (−3 dB) | 60 Hz typical | 20 Hz typical |
| Port | Bottom | Bottom |
| Package | Breakout hiện dùng, đo thực tế | Bare SMD 4,72 × 3,76 × 3,50 mm |
| Lifecycle | Xác minh | EOL theo hãng |

ICS-40730: xác minh supply 1,5–3,63 V, current min/typ/max, DC bias từng output, output impedance, capacitive loading, supply rejection, LF curve, overload, output swing, pinout, footprint, solder/reflow và quy định acoustic port bằng đúng DS-000139 Rev 1.1. Nếu product brief, trang sản phẩm và datasheet khác nhau, ghi discrepancy và dùng điều kiện đúng revision; không coi một số typical là guaranteed. SNR A-weighted không đồng nghĩa noise trong 20–60 Hz. dBV không so trực tiếp với dBFS.

**Gate A:** bảng tài liệu có trích trang/hình, source audit, BOM candidates, blockers. Mô hình có thể bắt đầu với dữ liệu verified; hardware procurement gate vẫn độc lập.

## 6. Wave 1C — Thiết kế analog front end và ADC (Profile C, phối hợp A)

### 6.1 So sánh ba topology, chỉ triển khai sâu topology được chọn

- A1: ICS-40730 OUT+ single-ended → AC coupling/bias → gain stage → ADC single-ended I²S. OUT− để hở chỉ sau khi đối chiếu khuyến nghị hãng; không short OUT− xuống GND. Dễ bring-up nhưng độ nhạy điện áp thấp hơn 6 dB so với differential và cần kiểm noise toàn chuỗi.
- A2: dùng cả OUT+/OUT− → AC coupling/bias đối xứng → differential-to-single-ended gain → ADC. So sánh CMRR, offset, mismatch R/C, loading, swing, nhiễu và số linh kiện. Không đơn giản nối hai đầu ra vi sai vào hai kênh ADC rồi mặc định thu được SNR tối ưu; nếu khảo sát trừ số, phân tích phase/gain mismatch, noise và clock/channel alignment.
- A3: ADC nhận differential có PGA tích hợp, ưu tiên 3,3 V nếu có thể mua. Kiểm common-mode, coupling, input impedance, PGA steps, noise, sample rate, HPF, control và MCLK. PCM1860/61 là tham chiếu, không chốt khi chưa qua sourcing gate.

Ứng viên ban đầu để test nhanh: MCP6022 + PCM1808, A1. MCP6022 nominal noise density khoảng 8,7 nV/√Hz theo tài liệu hãng (điều kiện tần số cần xác minh), RRIO, 2,5–5,5 V, GBW 10 MHz. MCP6002 dùng đối chứng khi cần; không lấy giá rẻ làm lý do bỏ qua noise 1/f. Xem xét A2 là phương án analog final nếu noise budget hoặc nhiễu common-mode yêu cầu. Không mặc định op-amp/ADC nào đã pass. Nếu A3 qua sourcing và giảm tổng complexity, coordinator có thể chọn sau review.

### 6.2 Tính toán bắt buộc

- Áp suất: `p_rms = 20e-6 * 10^(SPL/20)` Pa. Sensitivity diff `10^(-32/20) ≈ 25.12 mV/Pa`; SE `10^(-38/20) ≈ 12.59 mV/Pa`, tại 1 kHz. `Vmic = p_rms * sensitivity * H_mic(f)`. Dùng dải SPL giả định, ghi rõ chưa biết SPL trong cavity FT-801. Sweep 30–110 dB SPL để quan sát headroom, thêm transient/handling case hợp lý; không coi SPL này là đo thật.
- Sweep gain 1×, 10×, 20×, 40× (0/20/26/32 dB xấp xỉ), chọn gain và gain staging theo noise/clipping. Gain tối đa không phải mục tiêu. Kiểm rail, input/output common-mode, output load, ADC full scale, bias offset, power-on settling, capacitor charging, overload recovery và THD nếu có model phù hợp.
- PCM1808 full-scale 3 Vpp single-ended, khoảng 1,06 Vrms sinusoidal, 24-bit danh định, SNR 99 dB typical tại điều kiện datasheet; không coi 24-bit là ENOB 24. Xác minh noise floor tại gain và Fs dùng thực tế. Không dùng ESP ADC nội làm đường analog cuối để tuyên bố tận dụng SNR 74 dBA; có thể dùng riêng cho smoke test có giới hạn.
- Low-frequency coupling: tính tất cả RC input/output, ADC input impedance/bias, internal HPF, op-amp feedback HPF. Ví dụ Fig.26 PCM1808: 1 µF với 60 kΩ cho khoảng 2,65 Hz danh định. Xác minh actual impedance và tụ hiệu dụng, leakage/tolerance. Đề xuất mục tiêu phần điện AFE+ADC thêm suy hao ≤1 dB tại 20 Hz so với 100 Hz, không tính suy hao riêng của mic; kiểm cả nhiều pole cascaded, không chỉ từng pole. Nếu không đạt, giải thích và sửa hoặc ghi deviation.
- Anti-alias: xác định Fs, passband đến 2 kHz, stopband và khả năng lọc của ADC; không tự thêm RC cutoff quá thấp phá lung band. Kiểm source impedance, ADC loading, bandwidth/noise, ADC settling; nếu thêm filter, tính tương tác và stability. Đề xuất ripple/variation điện tử 100–2000 Hz ≤1 dB sau khi trừ gain danh định; đây là target sơ bộ, không phải thông số hãng.
- Noise budget: dùng spectral density e_n(f), i_n(f), thermal noise `sqrt(4*k*T*R)`, noise gain, source impedance, bias reference noise, regulator ripple, ADC noise quy về input, cả correlated/uncorrelated contributions nếu biết. Tích phân PSD theo 20–60, 20–500, 50–2000 Hz, báo RMS µV và equivalent SPL khi đủ calibration. Không dùng dBA SNR để suy ra chính xác unweighted low-band noise; nếu thiếu PSD thực, ghi estimate và sweep 1/f. Mục tiêu đề xuất noise AFE+ADC thấp hơn mic trong band mục tiêu, hoặc <~0,4 lần mic RMS khi muốn penalty dưới ~0,65 dB với nguồn nhiễu độc lập; chỉ đánh giá khi có cơ sở noise mic cùng band.
- Kiểm resistor ratio, CMRR, matching (1% hoặc 0,1% tùy kết quả), input bias current, offset drift, capacitance và op-amp stability. Thiết kế Vref/bias không dùng chân reference ADC làm nguồn tải tùy ý; theo datasheet. Tách nguồn sạch khỏi boost switching noise nhưng không tùy tiện split ground gây mất return path.

### 6.3 Clock, pinout, supply và schematic PCM1808 nếu chọn

PCM1808 dùng 5 V analog và 3,3 V digital; không cấp VCC 3,3 V để né việc thêm rail. Datasheet hỗ trợ 8–96 kHz, I²S 24-bit, MCLK/SCKI 256/384/512 Fs. Ưu tiên khảo sát ESP32 master + ADC slave ở Fs 16 kHz, hai slot 32 bit, LRCK 16 kHz, BCLK 1,024 MHz, MCLK 4,096 MHz (256 Fs) nếu mode tương ứng cho phép. Nếu mode/module buộc Fs 48 kHz, MCLK 12,288 MHz, BCLK 3,072 MHz ở 64 clocks/frame; thiết kế decimation 48→16 kHz có anti-alias, benchmark thực tế. Không dùng BCLK thay MCLK; không nhầm SCKI với BCK. Nếu module có oscillator riêng/master fixed, không cho hai phía cùng drive BCLK/LRCK. Xác minh thực bằng schematic module hoặc continuity và scope.

Đọc SLES177B mode/format, timing, power reset, startup/mute, VREF, input AC-coupling, AGND/DGND. Ghi exact FMT/MD0/MD1 straps và pinout 14 chân sau review datasheet; không để strap floating. Kiểm BCLK ratio, 1-bit delay Philips, valid data alignment, unused channel, dummy/right channel termination theo datasheet. Với 24-bit data width và 32-bit slot, kiểm ESP-IDF clock/slot macros; nếu dùng slot 24 bit, MCLK multiple 384 thường cần để BCLK chia đúng. Đừng thay V1 config nếu chưa cần.

Deliverable schematic tham chiếu: source, annotated PDF/PNG nếu tool cho phép, netlist, pin table, BOM, gain setting, nguồn/decoupling, ADC mode/MCLK, test points. Schematic ERC 0 không thay thế electrical review; review tất cả custom symbols đối chiếu pin từng chân. Không PCB layout/Gerber.

### 6.4 LTspice test matrix cho analog

Tạo ID mới `ANA_SIM01`… để không trùng SIM V1. Model mic behavioral gồm sensitivity, source impedance, DC offsets, LF response, noise estimate có giới hạn; chỉ dùng macromodel vendor xác minh version nếu có. Không giả định macromodel mô phỏng noise/saturation chính xác nếu không hỗ trợ; ghi limitation, bổ sung calculation/bench. ADC có thể model input loading, bias, clip, noise và filter ở mức system, không tuyên bố transistor-level ADC.

| ID | Nội dung | Acceptance / artifact |
|---|---|---|
| ANA_SIM01 | DC operating point, bias, rails | Không vượt recommended common-mode/swing; table min/typ/max |
| ANA_SIM02 | AC transfer 1 Hz–100 kHz | Bode gain/phase, actual LF/HF corners, passband target và deviation |
| ANA_SIM03 | Noise/in-band integration | µVrms từng band, input-referred, contributors, assumption ranges |
| ANA_SIM04 | Transient, gain sweep, overload | Waveform, clipping/headroom, settling, 20/30/40/60/100/500/1000/2000 Hz |
| ANA_SIM05 | Tolerance, offset, temp | R/C/offset sweeps; mismatch/CMRR A2; no false guarantee from typical model |
| ANA_SIM06 | Stability / load / supply ripple | Capacitive load, reference noise, PSRR/transient, boost ripple scenario |
| ANA_SIM07 | End-to-end electrical | Mic→AFE→ADC behavioral, timing/scale metadata, compare A1/A2 or A3 if applicable |

Xuất `.asc`/`.cir`, `.log`, `.raw` khi phù hợp, CSV, plots PNG, manifest, exact run command. Nếu LTspice không có model, dùng analytic Python cross-check; ghi MODEL_SIM. Không bỏ case FAIL. Mỗi gate có evidence path và next action.

**Gate C1:** topology decision + noise/gain budget + procurement status + reference schematic. Nếu ADC chưa mua được vẫn có thể hoàn thành conditional reference; không chốt BOM sản xuất.

## 7. Wave 1B — DSP và so sánh sensor (Profile B + default)

Giữ nguyên DSP01–07 của INMP441. Đặt các run mới dưới ID `ANA_DSPxx` và `AB_DSPxx`, không đổi dữ liệu baseline chỉ để đạt kết quả mong muốn.

| ID | Công việc | Kết quả cần kiểm |
|---|---|---|
| ANA_DSP01 | Số hóa đáp tuyến ICS-40730 đúng datasheet | CSV frequency/gain, source page, digitization uncertainty; quy chiếu 100 Hz và kiểm gain absolute tại 1 kHz nếu có |
| ANA_DSP02 | Mô hình mic đơn giản | HPF bậc một fc20 Hz nominal để sanity-check; nếu hãng không cho tolerance fc thì sweep giả định có nhãn, không gọi đó là spec |
| ANA_DSP03 | Ghép AFE/ADC model | Dùng complex transfer hoặc filter tương đương, noise/scaling từ C; tránh tính hai lần LF response và ADC HPF |
| AB_DSP01 | Replay tone và âm tim/phổi | Cùng input, cùng Fs, amplitude/seed/metadata; mô hình riêng của hai nhánh |
| AB_DSP02 | Đo suy hao và energy | 20/30/40/60/100/500/1000/2000 Hz, normalize relative 100 Hz khi đánh giá đáp tuyến, band energies 20–60, 20–500, 50–2000 Hz |
| AB_DSP03 | Noise, SNR, gain, clipping | So sánh in-band; tách normalized listening demo khỏi absolute calibrated comparison; báo noise assumptions |
| AB_DSP04 | Pipeline regression | Filter/FFT/STFT, block processing, sample count, clipping, dropped samples, WAV header, native Nyquist |

Mô hình HPF bậc một: `|H(f)| = f / sqrt(f² + fc²)`; `gain_dB = 20*log10(|H|)`. Checkpoint tính lý tưởng (relative passband, chưa quy chiếu 100 Hz): fc60 Hz ở 20 Hz ≈ −10 dB; fc20 Hz ở 20 Hz ≈ −3,01 dB. Tính các giá trị bằng Python và MATLAB nếu toolchain có sẵn. So sánh hai cách triển khai cùng model, không coi sự trùng khớp là independent validation của mic thật. Nếu datasheet digitized curve khác HPF model, báo sai số; chỉ chọn một response model cho mỗi run, không cascade hai model của cùng mic.

- V1 đã có PhysioNet heart record a0001 hoặc sample khác: kiểm actual native sample rate và dữ liệu trước khi resample 16 kHz. Nếu bản gốc Fs 2 kHz thì nội dung thật chỉ đến 1 kHz; không dùng nó chứng minh lung band đến 2 kHz. Dữ liệu ICBHI chưa tải được phải ghi BLOCKED, synthetic lung thay thế phải gắn nhãn SYNTHETIC.
- So sánh năng lượng theo band bằng PSD tích phân hoặc filter bandpass có thiết kế nhất quán; báo sample duration, window, normalization, alignment và Nyquist. Báo cả phần mất đi và phần còn lại; không nói "mất 80% âm tim" khi chỉ nói band 20–60 Hz trong một model/sample.
- Mô hình noise broadband chỉ có SNR A-weighted không đủ biết shape 20–60 Hz; nếu tạo noise synthetic, khai báo PSD assumptions, seed và sensitivity analysis. Không tạo fake measurement.
- Xuất WAV/plots/CSV có metadata cho trước/sau DSP; cùng reference gain cho so sánh, level-matched WAV riêng để nghe. Với tín hiệu yếu, không ép PCM16 trước khi tính noise metrics; thử cả high-resolution raw và PCM16 final để đánh giá quantization. Không ghi dữ liệu âm tim/phổi cá nhân không được phép.
- Hợp đồng DSP: input native → scale/offset calibration → optional resample → mono PCM/float → heart/lung filter → output WAV/BLE; có unit tests cho DC, impulse, tone, block boundary, saturation và sample discontinuity.

**Gate B:** regression V1 không hỏng; báo cáo A/B mức MODEL_SIM; dữ liệu thô, plot, manifest; không tuyên bố ICS-40730 thắng thực tế trước phantom/bench.

## 8. Wave 1D — Firmware hai backend (Profile D)

Tận dụng `firmware/capture_i2s/` hoặc cấu trúc thực tế. Không tạo firmware hoàn toàn mới nếu có thể mở rộng backend. Chỉ hai backend: `INMP441_I2S` và `ICS40730_ADC_I2S`. ADC-specific config chỉ freeze sau Gate C1.

### 8.1 Capture contract

- INMP441: Fs16 kHz, Philips I²S, 24-bit signed meaningful, 32-bit slot, 2 slots/64 BCLK mỗi frame, chọn left nếu L/R=GND. BCLK 1,024 MHz, WS16 kHz; MCLK không cần cho INMP441. Kiểm slot mask/mono mode thực tế để không vô tình phát 32 BCLK/frame. Giữ pin map đang hợp lệ.
- Analog ADC: chọn đúng role master/slave, MCLK, mode, data bit width, stereo frame, channel mapping và startup delay của ADC. Nếu ADC trả 24-bit trong 32-bit slot, kiểm sign extension, alignment/endian bằng test tone và logic analyzer; không copy offset bit của INMP441 khi ADC dùng format khác. Nếu PCM1808 chạy Fs16 kHz hợp lệ thì ưu tiên, nếu Fs48 kHz thì anti-alias rồi resample 16 kHz.
- Tạo config chọn backend bằng Kconfig/build-time; runtime select chỉ khi cần và đảm bảo power-off cartridge swap. Tạo capture metadata gồm backend ID, ADC MPN, native Fs, frame format, channel, gain setting, sample counts, sample representation, calibration ID.
- Driver phải cấp chung API hoặc data structure rõ ràng: init/start/read/stop/deinit; lỗi DMA timeout, overflow, queue drop, short-read đều có counter, timestamp/sequence khi cần. Không đưa log text vào binary audio stream. Tách raw transport khỏi DSP và BLE.
- Chuẩn hóa sang PCM16 ở tầng output chung; saturation thay vì wrap, ghi conversion scale; nếu cần dither đánh giá riêng. Không hardcode gain compensation như một phần của raw capture.

### 8.2 Build và test

- Tạo host unit tests dữ liệu giả lập: signed min/max, zero, −1, endian, 24-bit alignment, left/right interleave, saturation, sample count, stream framing, corrupt frame, drop counter.
- Build cả hai config `idf.py set-target esp32s3`, `idf.py build` theo đúng version; không thay đổi SDK global của user tùy tiện. Nếu ADC chưa có thật, chỉ báo `FIRMWARE_BUILD`/`SYNTHETIC_TEST`.
- Chuẩn bị script thu raw binary sang WAV 16-bit/24-bit hoặc raw int32 + metadata. 30 s ở 16 kHz mono = 480.000 sample sau chuẩn hóa. Không chấp nhận sample count bị mất mà không báo. Raw 32-bit mono 16 kHz = 64 kB/s, UART 8N1 115200 không đủ; USB CDC hoặc UART tốc độ cao đã kiểm bandwidth/buffer, không mặc định tốc độ danh định đạt liên tục.
- Giữ BLE phase cuối. PCM16 mono16 kHz = 32 kB/s trước overhead; nếu cần tối ưu sau này, đo MTU/DLE/connection interval/throughput và packet loss. Nếu hạ 8 kHz, anti-alias và đánh giá lung band trước. Không thay APP hoặc BLE schema nếu có thể giữ tương thích; dùng versioning cho metadata nếu mở rộng.
- Brownout bật theo đúng ESP-IDF version; kiểm reset reason, battery warning và lockout, không tự record lại sau reboot. Firmware không thay thế supervisor/UVLO khi rail sụt dưới vùng hoạt động.

**Gate D:** hai backend build được hoặc có blocker cụ thể, host tests pass, digital regression, scripts bench ready. Hardware bring-up vẫn pending.

## 9. Wave 1E — Cơ khí, adapter và CAD reuse (Profile E)

Giữ nguyên ALPK2 FT-801, không in lại toàn bộ chestpiece/màng nghe. Đầu nghe thương mại chỉ là ứng viên có cơ sở, chưa validation acoustic với hai MEMS. Hình tham khảo cũ có trục đứng là conceptual; FT-801 dùng shaft xoay chọn Bell/Diaphragm và đầu ra bên cạnh. Giữ đoạn PVC gốc giúp giảm phụ thuộc hình dạng shaft.

Các thông số FT-801 đã được báo cáo trước: chestpiece No.801C bằng nhôm, Bell Ø30 mm, diaphragm side Ø47 mm, màng Ø44 mm, PVC Y-tube No.Y-05 ID4 mm dài 600 mm. Đọc lại tài liệu hãng đúng model và ghi verified. Không lấy ID4 mm làm OD shaft, không coi 600 mm là chiều dài phải dùng trong prototype.

### 9.1 Open-source CAD reuse first

- M01 Stethogram: https://github.com/ccteng/Stethogram — kiểm các file STEP/Fusion/STL của Inline Mic Capped và Mic Insert, cơ cấu ren và đường âm.
- M02 Fioscope: https://github.com/Fioscopeco/Fioscope_3d_print_v1 — kiểm `Microphone_case.stl`, `Microphone_lid.stl`, nguyên lý tube-to-mic; kích thước gốc không mặc định vừa FT-801.
- M03 Digital Stethoscope: https://github.com/Hxpnot1c/Digital-Stethoscope — kiểm chi tiết TPU nối ống, cơ cấu friction fit, actual path trong repo.
- M04 INMP441 holder: https://www.thingiverse.com/thing:6069614 — gá breakout, không coi holder là acoustic adapter kín.
- R02 article: xem cấu trúc INMP441 + chestpiece thương mại + adapter in 3D; ghi rõ nếu không tìm được CAD public.

Tải source hợp lệ, kiểm license/attribution và quyền sửa/phân phối, ghi commit/version, không gọi STL public là open-source khi chưa kiểm license. Mở file thật bằng FreeCAD hoặc công cụ tương đương, đo bbox, mặt cắt, geometry và printability; không chỉ nhìn README. Bảng `REUSE / MODIFY / REDESIGN` cho từng chi tiết. Ưu tiên source editable/STEP; nếu sửa mesh phức tạp hơn dựng adapter parametric đơn giản, được phép dựng mới và ghi rationale.

### 9.2 Thiết kế adapter chung + hai gá cảm biến

- Đầu nối FT-801 qua đoạn PVC gốc, không gắn cứng trực tiếp shaft. Đường âm kín, thể tích nhỏ hợp lý, không có blind cavity không cần thiết, giữ sound port thông. Không đặt keo, solder paste, bụi, gioăng hoặc chi tiết in lên lỗ mic.
- Common base + cartridge mount riêng INMP441 breakout và ICS-40730 carrier. Có gasket mềm quanh sound port, vị trí pin/connector, strain relief và cơ cấu kẹp tháo lắp. ICS-40730 là bare bottom-port SMD: cần carrier PCB có acoustic via/hole và footprint theo datasheet, không dán mic thẳng vào ống. Nếu nhờ kỹ sư hoặc xưởng làm carrier, chuyển reference net/pad geometry và assembly constraints; không layout carrier trong phase này.
- So sánh đoạn ống 15/30/60 mm, giữ ID và cavity geometry có kiểm soát. Đo OD, độ dày, insertion length, hardness/gasket compression, kích thước module, thickness, port position, connector clearance, shaft output orientation. Lập measurement checklist và ảnh hai mặt có thước/thước kẹp. Nếu chưa đo, mọi dimension là PROVISIONAL; file CAD tham số có tên biến/placeholder, không xuất model "print-ready" dựa trên kích thước bịa.
- Kiểm rò âm, lỗ nghẽn, resonance, handling noise, strain relief, khả năng tháo lắp nhiều lần. Có thể thử ghép ống + gioăng tạm trước khi in. Không cần COMSOL nếu không giúp quyết định; mô hình acoustic lumped chỉ khi có geometry/assumptions hợp lý. Không tuyên bố giảm nhiễu theo CAD hình ảnh.
- Ưu tiên FreeCAD nếu cần STEP và STL; nếu OpenSCAD, ghi rõ workflow chuyển đổi/giới hạn STEP. Sau G0 kích thước thật mới export `adapter_v2_base`, `mount_inmp441`, `mount_ics40730` ở STL/STEP nếu toolchain cho phép; kiểm mesh watertight và mặt lắp. Đề xuất PETG/PLA cứng + silicone mềm, thông số in do xưởng xác nhận; FDM có thể rò khí, kiểm và xử lý sau in. Không dùng bản in chưa đánh giá tiếp xúc sinh học trực tiếp lên da; giữ mặt chestpiece thương mại tiếp xúc nếu được phép thử.

Deliverables: `mechanical/references/`, `cad_reuse_analysis.md`, `measurement_checklist.md`, parametric source, exploded view, cross-section, assembly guide, print specification, acoustic test protocol. Có thể thuê xưởng đo/dựng/in nếu cần; yêu cầu bàn giao source/STEP/STL. Không gọi `PRINT_READY` trước khi xác minh kích thước.

**Gate E:** CAD concept có reference và đo kiểm; G0 hardware pending nếu chưa có mẫu thật. Không cần hoàn tất CAD mới được test mic điện tử.

## 10. Wave 2 — Power, reset, pin monitor và integration review (C + A + D + Claude)

Không mở lại nghiên cứu supervisor rời TL431+LM393 đã FAIL trừ khi owner yêu cầu. V1 dùng RC 10 kΩ/1 µF + internal brownout, `CONDITIONAL_PENDING_HARDWARE`. Giữ mọi slow ramp FAIL trong SIM02; test rail rise, EN timing theo datasheet, R/C tolerance, power cycle, capacitor discharge, short sag. Brownout không bảo đảm EN giữ thấp khi nguồn lên chậm, không bắt mọi transient hoặc chặn reset loop.

### 10.1 Hai cấu hình nguồn cần so sánh

- Digital: 3×AA + AP2112K 3.3 V, conditional. Kiểm actual loaded VIN, dropout, current transient, effective C, regulator stability, peak/average current, 3,3 V ripple và nhiệt. ESP32 power source phải có khả năng đáp ứng dòng đỉnh theo khuyến nghị Espressif; không nhầm khả năng cấp đỉnh với dòng liên tục.
- Analog với PCM1808: cần thêm 5 V analog và 3,3 V digital. Bench dùng nguồn lab hai rail hoặc cấu hình USB/nguồn lab thích hợp, common reference đúng schematic, current limit và sequencing. Không đưa 5 V vào mic hoặc ESP GPIO. 3×AA không trực tiếp cung cấp 5 V ổn định; nếu final chọn PCM1808, khảo sát boost 5 V mua được trong ba nguồn ưu tiên hoặc power architecture khác, ripple/filter, EMI/PSRR, input current ở pin yếu, load/thermal và hiệu suất. Không tự chốt boost module vào sản phẩm cuối nếu quy định không cho phép. Không cấp nguồn song song USB và battery gây backfeed. Không nhầm module PCM1808 nhận 5 V input có regulator với chip chỉ cần một rail.
- Analog nếu ADC 3,3 V differential/PGA qua sourcing: tính lại current/noise, có thể giảm complexity; đây là candidate, không giữ 5 V nếu không cần. So sánh tổng BOM, pin life và source reuse trước chọn.

### 10.2 Audit AP2112 và pin

`P_D ≈ (VIN−VOUT)*Iavg + VIN*Iq` và `Tj ≈ Ta + θJA*P_D` cho steady-state. θJA phụ thuộc PCB/fixture, không lấy thermal shutdown hoặc absolute max làm điều kiện thường. Datasheet AP2112 đã được tham khảo với θJA khoảng 184°C/W cho SOT-25 trong điều kiện ghi rõ; kiểm revision/test board. Mục tiêu Tj ≤110°C là target đề xuất; giữ 7 thermal FAIL đã báo cáo nếu thực sự có trong run. Dùng actual rail currents và nhiệt độ ambient, đo case/PCB và suy luận Tj có giới hạn; short peaks cần transient evaluation. Nếu tải nằm ngoài envelope, regulator selection là blocking manufacturing, không ép pass bằng cách giả định copper area.

Battery divider dự kiến 120 kΩ/47 kΩ +100 nF, ADC1 attenuation 6 dB, calibration curve fitting nếu version hỗ trợ. Tính VADC=VIN*47/167, Rth≈33,77 kΩ, τ≈3,38 ms, chờ khoảng 20 ms rồi đọc là starting point; kiểm settling, ADC acquisition, R tolerance, leakage và backfeed khi MCU unpowered. D01 phải đồng bộ schematic/BOM/code. Nếu analog dùng nguồn khác, ngưỡng battery phải tính lại.

V1 digital loaded VIN minimum provisional 3,8 V, warning measured 4,0 V, stop measured 3,9 V; không gọi là guaranteed. Tính total error, margin 0,1 V có đủ không, debounce/averaging, hysteresis. Stop acquisition, kiểm lại pin mỗi boot, không tự record lại; firmware không ngăn mọi brownout reset loop. C07 `PENDING_HARDWARE`, yêu cầu hardware UVLO/latch nếu cần ngắt nguồn tuyệt đối. Không tự thêm supervisor phải chờ nhập hàng.

### 10.3 Integration gate

Lập power tree từng mode, peak/avg current budget và rail limits; cập nhật SIM01/02/05 có ảnh hưởng và bổ sung analog rail tests. Đối chiếu ICD, GPIO/clock, connector, gain, supply và datasheet. Review chéo A kiểm provenance/MPN; C kiểm schematic; D kiểm clock/data; B kiểm DSP scaling; E kiểm mechanical/assembly. Chốt một topology AFE + ADC làm primary conditional. Nếu nguồn mua ICS-40730 chưa đạt, giữ analog bench blocked nhưng tiếp tục digital và handoff draft; không buộc owner chờ vô hạn.

## 11. Wave 3 — Bench & phantom validation (owner thực hiện, agent chuẩn bị)

Mục tiêu lớn nhất là có dữ liệu thật, không phải thêm mô phỏng. Tạo một `hardware/breadboard/` (hoặc path repo hiện có) với sơ đồ đấu dây, BOM thử, setup lab, script capture, phiếu đo và expected result. Dùng DevKit chỉ khi được phép thử nghiệm. Bare SMD cần fixture/carrier và hàn đúng hướng. Dùng ESD protection, current limit, kiểm continuity/short trước cấp điện. Không hot swap.

### 11.1 Trình tự test, không lắp tất cả ngay

| Gate/ID | Test | Điều kiện / evidence |
|---|---|---|
| G0 | Mua/đo mẫu thật | Ảnh 2 mặt, MPN, breakout/carrier, pinout, port, kích thước FT-801, tube và mic; hóa đơn/listing nếu có |
| D-B01 | INMP441 + ESP32 đơn lẻ | 3,3 V, decoupling 100 nF, SD pulldown 100 kΩ nếu breakout thiếu, BCLK/WS đúng, thu WAV 1 kHz |
| D-B02 | Digital raw capture | 30 s PCM16 đúng 480.000 mono samples sau chuẩn hóa; no unreported drop, tone peak phù hợp FFT bin |
| A-B01 | ADC riêng | Cấp 5 V/3,3 V nếu PCM1808, clock đúng, dùng function generator mức an toàn có AC coupling; sweep tone, noise, full scale |
| A-B02 | AFE riêng | Inject mV-level tương đương mic qua source impedance thích hợp; bias, gain, band response, clipping, settle, noise floor |
| A-B03 | ICS-40730 + AFE + ADC | Kiểm port, nguồn, DC offsets, raw PCM, tone 1 kHz và các tần số thấp; thu WAV 30 s |
| P-B01 | AP2112 độc lập | VIN sweep, tải 10/33/100/150 mA ban đầu, VOUT/thermal; tải đỉnh chỉ với fixture và kiểm nhiệt phù hợp |
| P-B02 | Power + EN/BOR | Scope đồng thời VIN/3V3/EN, fast/slow ramp, dips, power cycle, battery recovery, log reset reason |
| G1 | Acoustic fixture | Cùng FT-801, diaphragm mode cố định, đoạn ống/gasket, port seal, reference source, repeatability |
| G2 | A/B acoustic response | 20–2000 Hz; tone 20/30/40/60/100/500/1000/2000, gain calibrated, cùng nguồn/force/geometry |
| G3 | A/B heart/lung playback | Raw + DSP WAV, SNR từng band, handling noise, clipping/dropout, repeatability; synthetic hoặc recording hợp pháp |
| G4 | Chọn configuration final | Từ measurement thực, procurement, noise, power, complexity, budget; báo rõ nếu chưa đủ dữ liệu |

D-B01 không cần AP2112 hoặc supervisor rời trước. Wiring INMP441 dự phòng: VCC→3V3, GND→GND, SCK→GPIO4, WS→GPIO5, SD→GPIO6, L/R→GND. Đấu theo nhãn thật, không theo thứ tự pin minh họa. 5 V tuyệt đối không vào INMP441. Dùng scope/logic analyzer verify 1,024 MHz và16 kHz, 64 BCLK/frame. D-B01 chỉ chứng minh microphone hoạt động, chưa chứng minh âm tim/phổi.

A-B01/A-B02: đo ADC short/terminated theo datasheet để có noise baseline; đo AFE input-referred bằng nguồn kích nhỏ, kiểm generator noise và scope bandwidth, không vượt rail/ADC full-scale. Function generator có thể không tạo mức µV chính xác, dùng attenuator đã hiệu chuẩn. Breadboard analog có thể nhiễu hơn PCB, ghi limitation; ưu tiên dây ngắn, shielding/grounding và fixture soldered nếu cần, không gọi noise đo trên breadboard là noise IC nội tại.

### 11.2 Phantom và A/B công bằng

- Dùng acoustic phantom hoặc fixture loa/bộ kích rung đã kiểm chứng, nguồn reference có khả năng tạo dải 20–60 Hz. Loa/điện thoại thông thường không bảo đảm phát tốt tại 20 Hz. Nếu không có reference transducer, chỉ báo relative repeatability/so sánh trong điều kiện setup, không gọi là absolute frequency response hay calibrated SPL.
- Cùng FT-801, chọn đúng Bell/Diaphragm, geometry/độ kín, vị trí, lực ép, source drive, ambient noise, sample rate và duration; mỗi điều kiện ít nhất 3 lần lặp nếu khả thi. Hoán đổi cartridge khi tắt nguồn, kiểm rò âm mỗi lần. Nếu hai mount khác cavity, ghi chênh và không quy hết cho mic.
- Dùng reference microphone/accelerometer/coupler phù hợp nếu có; ghi thiết bị, calibration, uncertainty. So sánh gain điện tử, absolute calibrated transfer (nếu đủ reference), relative transfer tại 100 Hz, band energy, input-referred noise và SNR. Không independently normalize rồi tuyên bố absolute sensitivity tốt hơn.
- Gate G2 V1 đã từng đề cập suy hao >12 dB so với 100 Hz là điều kiện cân nhắc fallback; giữ như checkpoint provisional cho digital nếu repo xác nhận. V2 không tự chuyển sang sensor thứ ba. Đặt target analog tốt hơn ở band 20–60 Hz sau calibration, không tự đặt con số thắng tuyệt đối khi chưa biết measurement uncertainty. Báo measured delta và uncertainty; nếu không vượt uncertainty, kết luận inconclusive.
- So sánh gain 1×/10×/20×/40× khi phù hợp, chọn mức không clipping ở handling và noise floor đủ tốt. Xuất raw high-resolution và PCM16 processed. Bảo lưu mọi run lỗi, calibration log, ảnh setup, SHA256 data và script version.
- An toàn: chỉ dùng mạch đang nối USB, nguồn lab, function generator hoặc oscilloscope trên phantom. Không áp đầu nghe lên người khi chưa có cách ly an toàn được đánh giá. Nếu sau này thử trên người, dùng thiết kế pin độc lập không dây nối thiết bị lưới điện và quy trình được giảng viên/lab phê duyệt; pin độc lập không tự chứng minh medical safety. Không tuyên bố thiết bị chẩn đoán y tế, IEC compliance hoặc clinical validation. Bảo vệ privacy và consent nếu thu tín hiệu người thật.

**Gate Bench:** từng test có `PASS/FAIL/BLOCKED/PENDING` + artifact, không tạo file WAV giả làm kết quả đo. Nếu owner chưa mua linh kiện, agent chỉ chuẩn bị test package, không giả vờ thực hiện phần vật lý.

## 12. Wave 4 — Review kết quả, freeze có điều kiện và lựa chọn thiết kế

Sau bench, tổng hợp bảng A/B gồm: availability, cost, LF response, noise, in-band SNR, gain, clipping, data integrity, power/thermal, coupling repeatability, build complexity và số giờ làm lại. Tách model vs measured; không gán điểm chủ quan 9/10 thay measurement. Giữ cả hai nhánh source/reference ngay cả khi chỉ chọn một nhánh cho demo, không loại bỏ ICS-40730 hoặc INMP441 khỏi phạm vi nghiên cứu đã giao.

Các quyết định cần owner review: analog topology/ADC đã qua sourcing, power supply nếu thay đổi, lựa chọn cartridge/adapter từ test, configuration demo/PCB, ngoại lệ procurement ICS-40730. Nếu chưa có measurement, ghi `CONDITIONAL` và chuyển giao rõ risk; không gọi freeze final. Phân biệt `HANDOFF_READY` (tài liệu đủ để kỹ sư tiếp tục) và `BLOCKING_MANUFACTURING` (chưa được sản xuất/chốt linh kiện vì thiếu bằng chứng).

## 13. Wave 5 — Hardware Handoff Package (Profile E + Claude)

Dùng `hardware/handoff/` hiện có nếu repo đã tạo; không tạo thư mục trùng `hardware_handoff/` chỉ để đổi tên. Mỗi file có version, owner, input evidence, open issue, date. Kỹ sư hardware phải có đủ thông tin để thiết kế PCB mà không đọc toàn bộ transcript.

| File hoặc mục | Nội dung bắt buộc |
|---|---|
| README.md | Scope V2, baseline commit, trạng thái, thứ tự đọc, người chịu trách nhiệm |
| 01_requirements.md | Functional, supply, performance targets, safety, course constraints, exclusions |
| 02_architecture.md | Dual-path diagram, common interface, branch selection, no hot-swap |
| 03_component_selection.md | INMP441, ICS-40730, AFE/ADC rationale, sourcing & lifecycle, alternatives conditional |
| 04_reference_schematic/ | Digital và analog, power/reset, connector, exact pinout/netlist, ERC và independent review |
| 05_calculations.md | Sensitivity, gain, coupling, noise, common-mode, ADC timing/clock, power/thermal |
| 06_simulation_summary.md | Run manifests, results, model limits, FAIL cases, reproduction commands |
| 07_bom.csv | Exact MPN/package/qty/branch, manufacturer, supplier URL/status, cost, procurement blocker |
| 08_pin_map_icd.md | GPIO, direction, voltage, MCLK, strap, connectors, unused pins, test points |
| 09_power_budget.md | Digital/analog power tree, peak/avg, 5 V if required, AP2112 thermal envelope, battery thresholds |
| 10_pcb_constraints.md | Analog mic hole/keep-out/footprint reference, grounding/return, decoupling, separation from RF/clock/boost, antenna clearance, thermal/ESD, engineer review; no layout |
| 11_mechanical_interface/ | CAD reuse, G0 dimensions or pending, drawings, acoustic adapter/cartridges, print guide |
| 12_firmware_handoff.md | Build steps, SDK version, both configs, clock format, raw capture, regression, DSP/APP contract |
| 13_bench_phantom_test.md | Setup, test matrix, measurement records/links, acceptance, safety |
| 14_OPEN_ISSUES.md | Procurement, pending hardware, manufacturing blockers, next action, owner |
| 15_release_checklist.md | Handoff acceptance, cross-review, what is not validated, no fabricated approvals |

Nếu tên file hiện có khác, cập nhật chúng thay vì duplicate; cung cấp index mapping. Có thể xuất PDF schematic hoặc ảnh minh họa khi cần, nhưng repo source và versioned markdown là source of truth. Không triển khai PCB placement/routing/Gerber/BOM production release trong wave này.

### OPEN_ISSUES minimum

- ICS-40730 availability/EOL + carrier assembly: `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH` cho đến khi có hàng.
- ADC/AFE exact MPN, topology, supply và noise: `CONDITIONAL` đến khi review/bench.
- 5 V rail nếu PCM1808: `BLOCKING_MANUFACTURING` nếu chưa có source/power design đủ.
- AP2112 thermal/dropout; SIM02 slow ramp; C07 reset loop: preserve FAIL/conditional, engineer owns final solution.
- Mechanical G0, seal, port alignment, actual tube length: `PENDING_HARDWARE`.
- Digital/analog raw capture và G2/G3 A/B: `PENDING_HARDWARE` nếu chưa có run.
- Course rules về số sensor/module/DevKit: `PENDING_INSTRUCTOR_CONFIRMATION` nếu chưa có xác nhận.

## 14. Wave plan và phân công song song

| Wave | Default | A | B | C | D | E | Coordinator gate |
|---|---|---|---|---|---|---|---|
| 0 | Audit V1 | Source inventory | DSP baseline | Power/reset baseline | Build audit | CAD/handoff inventory | Freeze scope + SHA |
| 1 | Cross-check calculations | Sourcing/datasheet/literature | ANA_DSP, AB_DSP scaffold | AFE/ADC topology & SIM | Backend abstraction | CAD reuse + fixture | A/C selection gate |
| 2 | Independent regression | MPN + review | Integrate AFE/ADC response | Power/thermal, schematic | ADC-specific config, host tests | ICD, bench package | Review chéo |
| 3 | Analysis scripts | Procurement assist | A/B evaluation | Bench troubleshoot | Capture troubleshoot | Mechanical measurements | Owner runs hardware |
| 4 | Regression | Evidence review | Compare | Revise conditional design | Verify stream | Update CAD | Decision report |
| 5 | Final audit | Source audit | DSP evidence | Electrical handoff | Firmware handoff | Package owner | HANDOFF_READY |
| 6 (ngoài scope hiện tại) | — | — | — | Engineer PCB | BLE integration later | Mechanical assembly | Owner + hardware engineer |

Dependencies: A sourcing + C topology trước khi freeze ADC pin/clock; C transfer/noise model trước AB_DSP03; D canonical contract có thể làm sớm; G0 kích thước thật trước CAD freeze; ADC/AFE/mic hardware độc lập trước G2/G3; owner lab data trước measured verdict. Nếu không có dữ liệu hardware, hoàn thiện wave tài liệu trước rồi dừng ở gate chờ thực nghiệm. Không tự chạy vòng nghiên cứu thêm.

## 15. Định dạng báo cáo của mỗi worker và Claude

Mỗi worker khi giao kết quả phải có:

```text
Task ID / Branch / Commit:
Goal:
Inputs and source revisions:
Commands executed / tool versions:
Artifacts and evidence paths:
Results: PASS / FAIL / BLOCKED / CONDITIONAL / PENDING
Scope of evidence: MODEL_SIM / FIRMWARE_BUILD / SYNTHETIC_TEST / BENCH_MEASURED / PHANTOM_MEASURED
Limitations / assumptions:
Impact on V1 and shared interface:
Open decisions / next step:
```

Claude chỉ merge khi kiểm diff, log, input dependencies, provenance và run reproduction tối thiểu. Báo cáo owner sau mỗi wave bằng bảng ngắn: work package, status, 1–3 keypoints kiểm được, blockers và đúng những quyết định cần owner. Không dump mọi log dài vào chat; chi tiết nằm trong repo. `STATUS.md`, `SESSION_STATE.md`, `DECISIONS.md` phải nhất quán với manifest và git commit. Push nếu đã có workflow/quyền phù hợp, không tự thay remote hoặc force-push.

## 16. Definition of Done

Hoàn thành giai đoạn nghiên cứu V2 khi:

- [ ] Đúng hai cảm biến INMP441 và ICS-40730, không phát sinh PDM/sensor thứ ba.
- [ ] V1 baseline được lưu, các regression quan trọng không hỏng hoặc blocker được ghi.
- [ ] Datasheet, sourcing và EOL ICS-40730 có evidence; ngoại lệ nguồn mua cần owner xác nhận.
- [ ] Có topology analog được lựa chọn có điều kiện, reference schematic, noise/gain/bandwidth/headroom/clock/power budget và simulation có thể tái lập.
- [ ] Hai backend capture có interface chung và build/host-test evidence hoặc blocker cụ thể.
- [ ] DSP A/B model rõ assumptions, không nhầm data synthetic/mô phỏng với đo thật.
- [ ] Acoustic CAD reuse đã kiểm file/license, adapter concept + G0 measurement checklist, file print-ready chỉ sau đo mẫu thật.
- [ ] Có breadboard/phantom package đủ để owner tự lắp và đo từng khối.
- [ ] Có kết quả đo nếu owner cung cấp; nếu chưa, tất cả gate tương ứng là pending, không bịa PASS.
- [ ] Handoff đầy đủ, mọi issue manufacturing còn mở được nêu rõ, kỹ sư nhận được file source và hướng dẫn.
- [ ] Không làm PCB layout hoặc APP/BLE integration ngoài phạm vi; không mua hàng tự động.

**Mục tiêu release:** `HANDOFF_READY` chỉ khi tài liệu và review đủ để tiếp tục; nếu vẫn thiếu artifact quan trọng, dùng `HANDOFF_DRAFT`. Không gọi bất kỳ trạng thái nào là `HARDWARE_VALIDATED` trước phép đo thật. Nếu analog procurement bị block, có thể bàn giao digital + analog conditional, ghi rõ tình trạng và không giả định hoàn thành analog hardware.

## 17. Lệnh bắt đầu cho Claude

Bắt đầu Wave 0 ngay: audit repository và báo cáo baseline ngắn, xác nhận những task nào đã xong thật sự. Sau đó phân công A–E và default cho các gói Wave 1 độc lập. Ưu tiên A xác minh nguồn mua ICS-40730/ADC/op-amp; C nghiên cứu A1/A2/A3, B dựng model analog và A/B, D giữ firmware cũ và tạo backend abstraction, E kiểm CAD public và chuẩn bị fixture. Không chờ quyết định procurement mới chạy các task độc lập. Khi A và C đủ dữ liệu, review lựa chọn AFE/ADC trước khi freeze ICD và cấu hình firmware. Hãy chủ động hoàn thành các task reversible, chỉ trình owner những quyết định thực sự chặn tiến độ.

**Điểm dừng:** không tiếp tục nghiên cứu supervisor, không tự chọn IM73D122, không mở rộng sang PCB sản xuất. Tập trung giảm rủi ro nguồn cung, thu âm thực tế, so sánh hai nhánh và bàn giao kỹ thuật.
