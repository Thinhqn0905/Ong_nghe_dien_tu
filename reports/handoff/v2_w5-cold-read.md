# Bàn giao W5 · Đọc nguội hồ sơ phần cứng V2

## Task ID / Branch / Commit

- Task `V2_W5E / w5-cold-read`, profile Codex-E, branch `v2w/w5-cold-read`.
- Commit đầu vào `9ea169b0a96dbbfd80f80f3c53708f1e0bfd91b7`. Commit bàn giao là commit chứa hai báo cáo trên branch này.

## Goal

Đi từ trang bàn giao như kỹ sư điện mới nhận hồ sơ. Đánh giá khả năng bắt đầu review schematic, chuẩn bị bố trí PCB và lắp đồ gá. Ghi các chỗ vướng quan trọng cùng owner và cách xử lý.

## Inputs and source revisions

- [Trang vào V2](../../hardware/HANDOFF_V2.md) ghi mốc `6fe5d89`. [Chỉ mục](../../hardware/handoff/README.md) và [checklist](../../hardware/handoff/15_release_checklist.md) ghi baseline `1cdbc6f`. Đối chiếu artifact thực tế ở commit đầu vào, kể cả đổi refdes sang J7 từ `1621954`.
- Theo liên kết đến hai project KiCad, PDF, BOM V2 và BOM A1, ICD, bố trí PCB, power tree, FT-2R r1, wiring, hướng dẫn bench và bản xem trước CAD V2. Đọc thêm spec §1–3, §13, §15–16, D15–D36, D-V2-08–16 và quy tắc bằng chứng theo brief. Các báo cáo cũ được mở khi có liên kết từ hồ sơ.
- Tài liệu hãng dùng bản cục bộ trong `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets`. Manifest ghi URL, SHA-256, giờ truy cập và đã kiểm magic `%PDF`. Hướng dẫn RF đối chiếu thêm mục bố trí module trên base board của Espressif. [Espressif · PCB Layout Design](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#general-principles-of-pcb-layout-for-modules-positioning-a-module-on-a-base-board)

## Commands executed / tool versions

Python 3.10.11, KiCad CLI 10.0.8 và PyMuPDF 1.28.2. Chạy từ gốc worktree với `PYTHONIOENCODING=utf-8`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 -B hardware/breadboard/check_fixture_netlist.py

$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$script = Join-Path $runs '20261128T195047Z_V2_W5E_cold_read/cold_read.py'
$run = Join-Path $runs (([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')) + '_V2_W5E_cold_read')
New-Item -ItemType Directory $run | Out-Null
Copy-Item -LiteralPath $script -Destination $run
py -3.10 -B (Join-Path $run 'cold_read.py') $run
```

Script độc lập gọi `kicad-cli sch export netlist --format kicadxml` cho cả hai schematic, đọc XML/CSV/Markdown, trích text và render PDF bằng PyMuPDF. So SHA-256 của 20 đầu ra xác định giữa hai lần chạy và so trạng thái. XML raw có trường timestamp export. Kết xuất đã chuẩn hóa trong `checks.json` khớp giữa hai run.

## Artifacts and evidence paths

| Artifact | Vị trí |
|---|---|
| Bảng 16 phát hiện, vị trí và owner | [v2_cold_read_by_E.md](../review/v2_cold_read_by_E.md) |
| Đối chiếu độc lập và lặp lại | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T195047Z_V2_W5E_cold_read/` và `20261128T195125Z_V2_W5E_cold_read/`. Mỗi run có `manifest.json`, `cold_read.py`, `checks.json`, XML, text PDF và ảnh từng trang. |
| Lỗi script fixture tái lập | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T194750Z_V2_W5_FIXTURE_netlist/` và `20261128T194826Z_V2_W5_FIXTURE_netlist/`. Manifest FAIL và netlist export còn giữ nguyên. |
| Các lượt dựng script | `20261128T194932Z_V2_W5E_cold_read/` dừng do sai header CSV trong script đọc, `20261128T195003Z_V2_W5E_cold_read/` dừng do chưa chuẩn hóa tên net phân cấp. Cả hai có manifest và được giữ. |

## Results

- **CONDITIONAL.** Hồ sơ đủ mở review schematic và chuẩn bị danh sách kiểm layout. Đóng vấn đề R5 và ghim biến thể nguồn trước khi giao cấu hình lắp analog. Nguồn standalone, footprint/cơ khí theo mẫu và các ràng buộc bố trí còn mở.
- **FAIL** ở entry point fixture hiện hành do tra J_CART như refdes. Cả hai lần chạy, kiểm main 30 net và A1 20 net đã qua trước khi script fixture dừng. Phép so độc lập theo J7 xác nhận 8/8 hốc khớp.
- **BLOCKED** cho capture main cấp TP2 tại snapshot này. Bench bypass đang sửa bởi default. F1 theo D-V2-16 đang sửa bởi D. **PENDING_PROCUREMENT** cho ICS-40730/carrier và **PENDING_HARDWARE** cho đo mẫu.

## Scope of evidence

`DESIGN_ASSUMPTION` dựa trên đối chiếu file và chạy công cụ. Những kết quả build, mô hình, bench và phantom trong hồ sơ giữ mức bằng chứng gốc. Audit xác nhận những gì PDF, netlist, BOM và tài liệu mô tả tại commit đầu vào.

## Limitations / assumptions

Gán refdes BOM không có tiền tố vào main. So MPN theo chuỗi chính xác rồi đối chiếu khác biệt do hậu tố, mô tả hoặc trường bỏ trống. So PDF ở mức trang, refdes và nhãn có chọn, kèm kiểm trực quan. Kiểm layout theo ràng buộc hồ sơ và datasheet. Kiểm cơ khí từ hình xem trước, số đo G0 và kiểm fit thực tế còn chờ. Trạng thái công việc song song của F1 và bench bypass lấy theo brief và tài liệu tại snapshot được giao.

## Impact on V1 and shared interface

Hai file được thêm là báo cáo. Tại snapshot, J2 và pin map digital GPIO4/5/6 giữ theo V1. D31, D32, D35 và D36 áp dụng cho cấu hình pin. Đề xuất đổi phân loại R5 trong BOM liên quan rail dùng chung của cả hai cartridge.

## Open decisions / next step

**Đề xuất D-V2-xx · coordinator cấp số.** Trước khi mời kỹ sư xác nhận tiếp nhận, ghim một SHA kèm manifest cho source/PDF/netlist, BOM theo biến thể và đồ gá. Ghi rõ R5 là bắt buộc khi cấp J7.1. Chạy lại fixture theo refdes J7 và đối chiếu F1 cùng preset TP2 sau khi tích hợp các sửa đổi đang chạy.

## Tự kiểm

| Tiêu chí | Đã kiểm và căn cứ |
|---|---|
| §1–3 · hai nhánh và giao diện chung | Chỉ INMP441 và ICS-40730. Source và ICD giữ GPIO4/5/6 và thêm GPIO8 analog. Xem INMP441 DS-INMP441-00 Rev.1.1 tr. 8–12, WROOM v1.8 Bảng 3-1, PCM1808 SLES177B tr. 3–4, 7 và 16. |
| §13 · mục 01/02/03 · yêu cầu, kiến trúc, lựa chọn | Trace từ yêu cầu V2 đến hai nhánh và BOM. A1 có ICS-40730/MCP6022-I/SN/PCM1808PWR. Kiểm cơ sở pinout DS-000139 tr. 6 Bảng 4 và tr. 8, MCP6022 DS20001685F tr. 15 Bảng 3-1, SLES177B tr. 3. Carrier còn chờ procurement. |
| §13 · mục 04/05/06 · source, tính toán, mô phỏng | Mở PDF main/A1 và xuất netlist. So gain 10× với R2/R3, kiểm strap 000 qua 10 kΩ theo SLES177B Bảng 2–3. Giữ các FAIL ripple/slow ramp theo tài liệu, mô phỏng ở mức bằng chứng gốc. |
| §13 · mục 07/08 · BOM, pin và test point | So 49 component main và 41 component A1, đối chiếu MPN chính, nhóm pad và R5. So 8 circuit theo ICD và bản vẽ JST XH tr. 3–5. Kiểm MCLK, 5 V ở chân 8, DIN, GPIO và alias test point, CR01/05/12/14/15. |
| §13 · mục 09 · nguồn và reset | So đường J6 → F1/Q2 và TP2 → R5 với XML và FT-2R. Tra AP2112 DS39724 tr. 2, 8, PCM1808 §6.3/§9, Bourns MF-NSMF tr. 1–2. So D31/D32/D35/D36 với PDF main tr. 3, 7, fixture và nguồn. Xác nhận 160 kΩ/51 kΩ, 30 ms, dừng dưới 4,0 V, RC 10 kΩ/1 µF và BOR 2,98 V. Supervisor rời là HISTORY. |
| §13 · mục 10 · bố trí PCB | So SLES177B tr. 21–22 cho AGND/DGND và các tụ nguồn/VREF, DS20001685F tr. 19 §4.7 cho MCP6022 và hướng dẫn anten Espressif. Kiểm MCLK/DOUT theo schematic, CR07–10. |
| §13 · mục 11 · cơ khí | So bốn hình CAD của hai cartridge với phiếu G0, kiểm hướng lỗ âm, gioăng, khe và đầu dây theo hình. So ICS-40730 DS-000139 tr. 11–13 Hình 8–11 và INMP441 tr. 17 Hình 14–15. Các bao hình đang ở mức tham chiếu. |
| §13 · mục 12/13 · firmware, bench, phantom | So preset MCLK/slot/settling trong handoff với ICD và điều kiện cấp hai rail của fixture. SLES177B tr. 16 §7.3.4 cho POR, WROOM Bảng 4-6 cho timing EN. Ghi capture TP2 còn chặn, CR03. |
| §13 · mục 14/15 và §16 · điểm mở và tiếp nhận | So trạng thái baseline, các mục F02/F04, blocker standalone và gate đo G0–G4/T01–T07. Kết luận có thể bắt đầu schematic review. Tiếp nhận chính thức và chốt PCB vẫn theo gate của coordinator/kỹ sư. |
| §15 và yêu cầu gói · kết quả trực quan, báo cáo và tái lập | Đã render và xem từng tờ PDF main 1–9, A1 1–4. Xem bốn hình phối cảnh/mặt cắt CAD được dẫn ở hồ sơ cơ khí. Kiểm lại raster của lần lặp bằng SHA-256. Báo cáo 16 mục đủ ID, vị trí, mức, đề xuất và owner. |

Các cách kết quả có thể sai đã kiểm riêng

1. **Nhầm Value với refdes.** Kiểm trường Value J_CART và ref J7 trong XML mới, so với ICD và PDF main tr. 9. Chạy entry point fixture hai lần để tái hiện map rỗng, rồi so với 8/8 hốc từ J7.
2. **Nhầm refdes giữa board hoặc coi test pad là linh kiện mua.** So nhóm MAIN/A1 tách biệt và dò đủ 14 TP A1 trong BOM chi tiết. Kiểm FT801 theo BOM cơ khí. Xác nhận MAIN.TP2 và A1.TP2 mang hai net khác nhau.
3. **So đúng tên net nhưng sai chân, sai rail hoặc sai biến thể lắp.** So số pin theo ICD và hai đầu XML, theo đường cấp từ TP2 và J6 đến chân tải. Xem PDF main tr. 5/9 để xác nhận R5. So điều kiện AP2112 cách ly khi cấp TP2 với mô tả nguồn trong FT-2R.
4. **Dùng PDF cũ hoặc đọc nhầm ghi chú cũ thành dữ liệu mới.** Kiểm trang 9 có J7 và F1 100 mA, trang 4 A1 có strap 10 kΩ, rồi đối chiếu D-V2-16 và ghi rõ F1 đang sửa. Hai lần export độc lập cho cùng nội dung so sánh đã chuẩn hóa.
