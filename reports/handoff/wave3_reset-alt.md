# Bàn giao Wave 3 · reset-alt

Ngày 28/11/2026, worktree `E:/PROJECTS/ong_nghe_wt/reset-alt`, branch `wave3/reset-alt`. Baseline khảo sát `809d30e`. **Chốt BOM reset thay MAX809T đang BLOCKED.** Mẫu thử chính là **TI TL431ACDR + TI LM393DR** với chỉnh ngưỡng. Mẫu dự phòng là **TI LM385B-1.2 + TI LM393DR** sau khi xác nhận đúng grade B từ listing LM385B12. Hai cấu hình ở trạng thái **PROVISIONAL** cho fixture/SIM02. TPS389001DSER là đối chứng điện có margin tính được, cần nguồn D29 và quyết định về WSON nếu muốn đưa vào BOM. [Bảng chọn và link mua](../../hardware/handoff/reset_alt_selection.md) · [Mô hình và cách nối EN](../../hardware/handoff/reset_alt_model_params.md)

## Kết quả

| ID | Giá trị | Đơn vị | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| RA-01 | WROOM tối thiểu 3,000, đáy rail 3,135. MAX809T có max 3,150 ở −40…+85 °C | V | `SOURCE_REPORTED`, WROOM v1.8 tr.27, ADI Rev.11 tr.2 và PWR-02 | MAX809T **FAIL**, thiếu 15 mV ở biên trên |
| RA-02 | 124 truy vấn/3 shop, 0 kết quả tên trùng các họ supervisor đã tra. Shopee không trả listing kiểm được | truy vấn, mã | `SOURCE_REPORTED / TOOL_CHECK`, `shop_queries.json` và `listings.json` hai run | Supervisor mua theo D29 **BLOCKED**. Shopee **MANUAL_CHECK** |
| RA-03 | TL431ACDR 3.000, shop báo còn hàng. LM393DR TI tại Thế Giới IC 5.130, còn 390. LM385B12 8.000, shop báo còn hàng | đ/cái, cái | `SOURCE_REPORTED`, trang sản phẩm và nguồn tồn tương ứng | Nguồn thử có listing, grade B/MPN đầy đủ cần xác nhận. Giá/tồn theo ngày tra |
| RA-04 | Nhánh chính chưa chỉnh ở 25 °C có ngưỡng rơi 2,9078–3,1912, tăng 2,9299–3,2195. Nhánh dự phòng có ngưỡng rơi 2,9316–3,1679, tăng 2,9542–3,1964 | V | `DERIVED`, 4.096 corner mỗi cấu hình | **FAIL** với R cố định |
| RA-05 | Cả hai chỉnh lý tưởng Vfall=3,045. Vrise max 3,0737/3,0738. Dòng tĩnh ước tính typ 4,38/2,09 | V, mA | `DERIVED`, `metrics.csv` | **PROVISIONAL**. Thiếu corner nhiệt sau trim, sụt trace, sai số đo và dòng ở 3V3 |
| RA-06 | Giữ reset 8,64–17,71 khi TD ban đầu 0,13 V. Còn 1,29–4,53 khi TD còn 0,70 V | ms | `DERIVED`, RC tại plateau | Cold start **PROVISIONAL**. Đối chứng tụ còn điện có min <3 ms. Assert sau sụt ngắn và reset vùng VCC thấp **BLOCKED** |
| RA-07 | TPS389001DSER rơi 3,0230–3,0951, tăng max 3,1206. Biên rơi 23,0, biên nhả 14,4 | V, mV | `DERIVED`, TI SLVSD65A tr.3, 5, 11, 13 | So điện có điều kiện. BOM **BLOCKED** vì WSON và kênh mua |
| RA-08 | 34 PNG có cùng SHA256 theo từng trang qua hai run. `metrics.csv` đồng nhất byte và giá/tồn dùng trong bảng trùng nhau | trang, tệp | `TOOL_CHECK`, `replay_audit.json` | **PASS** tái lập. T01 và mô phỏng động của hai cấu hình **NOT_RUN** |

## Tái lập

- Run sàng lọc trước chỉnh `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T135532Z_RESETALT_screen/` giữ kết quả dung sai FAIL.
- Run bàn giao `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T140037Z_RESETALT_final/`.
- Run sạch thứ hai `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T140100Z_RESETALT_replay/`.
- Đọc `manifest.json`, `shop_queries.json` (URL từng truy vấn, danh sách kết quả), `listings.json`, `raw/` (HTML và phản hồi tồn kho), `metrics.csv`, `passives/listings.json`, `passives/manifest.json`, `pages/` và `replay_audit.json`. Mục `visual_review/` trong run bàn giao có bảng ảnh đọc từng trang và hình tr.7 của LM385B. Lưu run mới cho mỗi lần hỏi lại để truy vết giá và tồn theo thời điểm.

Chạy trong PowerShell tại worktree này. Dùng Python 3.10, NumPy, requests và MiKTeX `pdftoppm`.

```powershell
$root = 'E:/PROJECTS/ong_nghe_dien_tu'
$sample = Join-Path $root 'runs/20261128T140037Z_RESETALT_final'
$new = Join-Path $root ('runs/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '_RESETALT_check')
New-Item -ItemType Directory -Path $new | Out-Null
Copy-Item -LiteralPath "$sample/verify_reset_alt.py","$sample/verify_passives.py" -Destination $new
$baseline = git rev-parse 809d30e
python "$new/verify_reset_alt.py" $new --datasheets "$root/references/datasheets" --baseline $baseline --render
if ($LASTEXITCODE -ne 0) { throw 'Verify reset alt failed' }
python "$new/verify_passives.py" $new
if ($LASTEXITCODE -ne 0) { throw 'Verify passives failed' }
Get-FileHash "$sample/metrics.csv","$new/metrics.csv"
```

SHA256 chung của `metrics.csv` là `9a1e55e161133bc515346695adfdd28203bf6f335e0af20f7afaadf4a31b2746`. Mỗi nhánh R được đối chiếu công thức KCL với nghiệm ma trận tại GOOD/S cho mọi corner. Dữ liệu cửa hàng được đọc qua GET công khai. Công cụ ghi giá/tồn tại thời điểm truy cập và giữ nguyên payload để coordinator kiểm chéo.

## Datasheet và provenance

Tệp đặt tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Tất cả bên dưới có chữ ký `%PDF` và SHA256 được kiểm ở cả hai run. Bảy tệp có hậu tố hãng trong nhóm “mới” được tải từ URL ghi ở dòng tương ứng. Dùng datasheet làm nguồn tham chiếu thông số, không tái sử dụng code hay symbol upstream.

| Tệp, trạng thái | Trang đã kiểm | SHA256 và nguồn |
|---|---|---|
| ESP32-S3-WROOM-1.pdf, có sẵn v1.8 | 27–28 | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` · [Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| MAX803-MAX810Z_Rev11_ADI.pdf, có sẵn 19-0344 Rev.11 | 2–3, 5–7 | `10caf212e77acdb6741e1c40c65af1e5b370ad682e6fcbfd05d1919a069253be` · [ADI](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf) · [Nguồn tệp đã lưu](wave3_bom-vn.md) |
| TLV803E.pdf, có sẵn SLVSES2J | 4, 8–9, 26 | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` · [TI](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) |
| MCP120-MCP130.pdf, có sẵn DS11184D | 2–3 | `4a71b5087051894f5b8a696c039152071bf6f1419520dbb93e55caf7390fece8` · [Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf) |
| TPS3839_TI.pdf, mới SBVS193D | 4–5, 7–8 | `a18940237afc63cf6d1a0bb5e1c8c0b2c3274e01c47fa5f27e470a005072621b` · [TI](https://www.ti.com/lit/ds/symlink/tps3839.pdf) |
| TPS3808_TI.pdf, mới SBVS050N | 4, 6–7 | `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83` · [TI](https://www.ti.com/lit/ds/symlink/tps3808.pdf) |
| TL431_TI.pdf, mới SLVS543S | 4, 9 | `ed2e90697de4e2c553195514adf1ee59cda42863716b6ef702b8304a5b921d22` · [TI](https://www.ti.com/lit/ds/symlink/tl431.pdf) |
| LM385B-1.2_TI.pdf, mới SLVS075J | 3–5, 7 | `97e20d3ada7f59b2cd3a2886b0096d17df29cc5c38d53f8021b0848d33ab8dda` · [TI](https://www.ti.com/lit/ds/symlink/lm385-1.2.pdf) |
| LM393_TI.pdf, mới SLCS005AH | 3, 8, 10 | `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` · [TI](https://www.ti.com/lit/ds/symlink/lm393.pdf) |
| BAT54S_Diodes.pdf, mới DS11005 Rev.35-2 | 1–2 | `60fc13d1c6e1086759bfbb91871c1a4648db7464461d3904a539d5c52a668bfa` · [Diodes](https://www.diodes.com/datasheet/download/BAT54S.pdf) |
| TPS3890_TI.pdf, mới SLVSD65A | 3, 5, 11, 13 | `ee79599730e7606ba9718d9820b411020e3dcd9ff7d44572f8ee63fead15b9d0` · [TI](https://www.ti.com/lit/ds/symlink/tps3890.pdf) |

## Tự kiểm

| Yêu cầu của brief | Kiểm tra và bằng chứng | Trạng thái |
|---|---|---|
| 1. Ba shop, họ IC, giá/tồn và ngày | Tra theo mã/họ, xác minh route tìm kiếm riêng của từng shop. Dùng đối chứng tìm ra LM393 tại Hshop, TL431 tại IC Đây Rồi và LM393DT tại Thế Giới IC để loại nguy cơ ô tìm sai. `raw/` lưu phản hồi, `replay_audit.json` không ghi hit tên ứng viên. [Sourcing](../../hardware/handoff/reset_alt_selection.md#tra-cửa-hàng-ngày-28112026) | Đã kiểm. Tồn là trạng thái hiển thị, giao thực tế và Shopee mở |
| 2. So ngưỡng, thời gian, ngõ ra, package và trang hãng | So WROOM tr.27–28, PWR-02/RST-02, ADI tr.2, TI tr.8–9 và tiêu chí từng mã bên trên. Thử thêm biên chiều tăng, giữ các mã 2,93 V ở FAIL và ghi rõ package SC70/WSON. Chuẩn hóa nguồn PDF và hash. [Đối chiếu từng mã](../../hardware/handoff/reset_alt_selection.md#tiêu-chí-và-ứng-viên-ic) | Không có mã đạt đồng thời toàn bộ tiêu chí và D29 |
| 3. Nhánh rời khi thiếu IC phù hợp | Hai cấu hình so với ba điều kiện ngưỡng, xả/nạp RC, dòng shunt và dòng tĩnh. Tra từng R/C và trimmer qua `passives/`. Chỉnh 25 °C làm điều kiện thử, thiếu bao trôi và reset nguồn thấp. [Tham số và công thức](../../hardware/handoff/reset_alt_model_params.md#ngưỡng-hysteresis-và-dòng) | Đủ đầu vào để thử, chốt thiết kế **BLOCKED** |
| 4. Một chính, một dự phòng, tham số và EN | Hai tệp reset_alt trong phạm vi. Đã mô tả 10 kΩ EN, jumper R1 0 Ω, R13 DNP, bypass 100 nF, C_EN DNP, RESET tay và phép kiểm nạp USB. [Đấu nối](../../hardware/handoff/reset_alt_model_params.md#đấu-nối-mẫu-thử) | Đủ đầu vào mô hình. Nối trên PCB chờ review |
| Xem đầu ra trực quan và chạy lại sạch | Mở và đọc 34 PNG của các trang trích dẫn trong `pages/` qua 9 bảng ảnh, thêm LM385B tr.7 để kiểm chiều shunt. Một số trang TI báo font fallback khi render. Đã đọc các số, ký hiệu liên quan và sơ đồ chân rồi đối chiếu với `pdftotext -layout`. Thư mục replay sạch cho cùng 34 hash PNG. Báo cáo dùng Markdown. | Đã đọc render, đã đối chiếu run |

**Phản biện và kết quả kiểm**

1. **Sai chiều hysteresis.** OUT A Hi-Z làm GOOD tăng, hồi tiếp dương đẩy S lên, nên Vfall < Vrise. Nghiệm trực tiếp và ma trận KCL trùng nhau trên cả góc cực trị. Lấy 3,08 V danh định để chốt TLV803EA30DBZR sẽ bỏ sót max chiều rơi 3,1416 V và max chiều tăng 3,1887 V.
2. **Nhầm chân/ký hiệu hoặc nhầm grade.** Đọc trực tiếp top view LM393 TI tr.3 và TL431 TI tr.4, kiểm BAT54S theo phía anode/cathode trước khi dùng một diode trong cặp. LM385 tr.3 có cột mô tả chức năng gây nhầm chiều, đã đối chiếu chế độ shunt tr.7 và ghi fixture giới hạn dòng để nhận mẫu. Listing LM385B12 chưa chứng thực grade, không lấy bảng LM385 thường thay vào.
3. **Dùng thời gian RC danh định cho mọi sụt nguồn.** Tăng điện áp dư TD từ 0,13 V lên 0,70 V làm cận dưới delay từ 8,64 còn 1,29 ms. Tại VOL_A cao và Vf của diode, đoạn xả nhanh có thể dừng phía trên ngưỡng B. Điểm này vẫn mở ở bench và mô hình động.
4. **Sai common-mode hoặc gộp dòng tĩnh và dòng sink.** So VREF khoảng 0,83 V với giới hạn bảo thủ VCC−2 V của LM393. Không có trạng thái RESET bảo đảm lúc mới cấp nguồn. Tách I_Rbias, dòng cầu chia, dòng cấp comparator và 0,33 mA pull-up EN khi assert. Đối chiếu thông số VOH/VOL/propagation đúng điều kiện nguồn hãng.
5. **Tưởng có nút giỏ là còn hàng.** Kiểm trực tiếp nguồn tồn trên trang. 10 kΩ 0603 và 1/4 W lẻ báo hết hàng thật, 1206 ±1% có trạng thái còn hàng. Cả hai lượt tra cho cùng giá/tồn trong các dòng đã chọn.

## Đề xuất D30 và bước tiếp theo

- **D30 đề xuất cho coordinator.** Giữ ràng buộc D29. Dừng chốt MAX809T do thiếu biên ngưỡng ở rail 3,135 V. Ghi TL431ACDR + LM393DR là nhánh mẫu chính có trim và LM385B-1.2 + LM393DR là nhánh mẫu dự phòng có điều kiện. Duyệt BOM khi xác nhận linh kiện và các góc reset bằng đo. TPS389001DSER dùng đối chứng nếu cần so mạch đơn giản hơn, xét riêng nguồn và package.
- **STATUS/SESSION_STATE đề xuất.** RA-01–08 hoàn tất sàng lọc và hai lượt tái lập. SIM02 phương án mới, C01 procurement cho IC nguyên khối và T01 còn mở. Giữ kết quả FAIL của các run trước.
- **Codex-C.** Chạy SIM02 với cold start, plateau ngay dưới 3,0 V, ramp dài, sụt và phục hồi trong thời gian xả, nhiễu, nhiệt và tải EN. Chốt quy tắc clamp và thời gian reset tối thiểu dựa trên waveform. Nếu mạch rời bỏ lỡ sụt nguồn thuộc cửa sổ yêu cầu, nâng lên review trước mọi thay đổi phần cứng. [Yêu cầu sweep](../../hardware/handoff/reset_alt_model_params.md#thời-gian-giữ-và-các-tình-huống-codex-c-cần-quét)
- **Codex-B/kỹ sư phần cứng.** Chờ quyết định D30 trước khi dùng một trong hai mạch. Trên fixture, xác minh nhãn/lô, pinout, chỉnh Vfall ở 25 °C, đo Vrise và nhiệt ở 3V3 thật, kiểm EN tại pad MCU, reset tay và nạp. Sau đó mới dùng T01 với rail và tải thực để quyết định có cập nhật schematic/BOM hay giữ draft hiện tại.
