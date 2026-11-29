# Audit trích dẫn và provenance V2

**V2-W5A · CONDITIONAL.** Phạm vi là cây Git `fdecd1317e01452eb8f92458110736be4aece64c`. Kiểm mọi file đã merge trong `docs/design/`, `hardware/handoff/`, hai file chỉ mục/review phần cứng, `mechanical/*.md`, `reports/handoff/v2_*.md` và các dòng `D-V2-*` trong `decisions/DECISIONS.md`. Các quyết định D15–D36 được dùng để phân xử số liệu cũ. Hồ sơ `mechanical/references/ft801_verified_specs.md` là nguồn đối chiếu bổ sung.

## Cách đọc kết quả

Chạy trong worktree bằng Python 3.10 và PyMuPDF.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 docs/design/sourcing/audit_citations.py --revision fdecd13 --provenance E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T160043Z_CAD_REUSE_sources/manifest.json
```

`citations.json` giữ URL, đường dẫn, chỉ mục trang/bảng/hình, ngữ cảnh và dòng (hoặc trang PDF). `local.json` ghi từng lượt dẫn. `pinned_refs.json` kiểm các file trong `references/` có SHA256 từ manifest được đọc, kể cả khi tài liệu V2 chỉ dẫn URL. `MATCH` yêu cầu SHA256 trùng mọi bản ghi cho cùng đường dẫn. `UNPINNED` là file có mặt, có SHA256 tính được và thiếu bản ghi đối chiếu trong các manifest đã đọc. `MISSING` bao gồm tên rút gọn, tên đầu ra mẫu và con trỏ file, nên cần đọc ngữ cảnh trước khi xác nhận lỗi. Kết quả `BASENAME_CANDIDATE` trong trường `resolution` là file gợi ý dựa trên tên duy nhất trong `references/`. Script đọc text và liên kết nhúng của PDF, các ảnh raster được liệt kê trong manifest. Các URL nối từ hằng chuỗi trong Python được ghi ở dòng `:url`.

`http.json` ghi GET, redirect cuối, HTTP code, content type và chữ ký `%PDF` đối với phản hồi đọc được. `HTTP_NOT_FOUND` chỉ dành cho 404/410 quan sát được. 403, timeout, TLS và URL `.pdf` trả nội dung thiếu chữ ký được ghi `UNVERIFIED`. HTTP truy cập được chỉ xác nhận phản hồi mạng, còn nội dung và revision được kiểm theo file bên dưới. `old_values.json` giữ cả kết quả trùng từ khóa thuộc lịch sử và linh kiện khác để review ngữ cảnh.

Hai lượt `20261128T180017Z_V2-W5A_citations` và `20261128T180231Z_V2-W5A_citations` cùng đọc 83 file, thu 1.127 dòng/bản ghi citation và 49 dòng cần rà số cũ. Cả hai kiểm 201 đích HTTP, gồm 153 `HTTP_OK`, 40 `UNVERIFIED`, 8 phản hồi 404. Một URL tiền tố CloudFront thay đổi từ timeout sang 403 và giữ `UNVERIFIED`. Có 29 file nguồn theo manifest trùng SHA256. Theo từng lượt dẫn đường dẫn, có 67 `MATCH`, 634 `UNPINNED`, 279 `MISSING` và 35 thư mục. Đọc danh sách chi tiết cùng ngữ cảnh, đặc biệt với tên đầu ra bench còn pending. Run `20261128T180505Z_V2-W5A_spotcheck` dưới cùng thư mục `runs/` lưu text các trang, bản render FT-801 và SHA256 của PDF dùng đối chiếu.

## Kết quả chạy lại sau audit-fix

Cả hai lượt dùng cùng lệnh ở trên với `--revision 4c8c32c`. Snapshot này gồm các sửa sourcing và bảng đề xuất. Mỗi lượt đọc 93 file, ghi 1.490 citation, 62 hit giá trị cũ và kiểm 206 đích HTTP. `pinned_refs.json` ghi 30 `MATCH`, trong đó có AN-000012. Bốn file `citations.json`, `local.json`, `old_values.json`, `pinned_refs.json` trùng SHA256 giữa hai lượt.

| Run trong repo chính | `HTTP_OK` | `UNVERIFIED` | HTTP 404 |
|---|---:|---:|---:|
| `20261128T181419Z_V2-W5A_citations` | 163 | 39 | 4 |
| `20261128T181442Z_V2-W5A_citations` | 162 | 40 | 4 |

Hai lượt cùng nhận 206 có `%PDF` từ mirror AN-000012 và 200 từ trang Shopee của MCP6002 cùng URL combo cân được đề xuất. Link điện trở 160 kΩ trong `g0_shopping_list.csv` đổi từ `HTTP_OK` sang `UNVERIFIED` do TLS. Chi tiết toàn bộ URL chưa xác minh nằm trong `http.json` của từng lượt.

| Đích 404 trong cả hai lượt | Vị trí tại `4c8c32c` |
|---|---|
| Kit cân TR-LC1, Hshop | `mechanical/phantom_bom_vn.md:13` (F11) |
| Seed MCP6002, domain cũ Linh Kiện Đây Rồi | `docs/design/MASTER_PROMPT_V2.md:95` (F11) |
| AN-1165 legacy | `docs/design/afe/sources.json:22`, `docs/design/sourcing/audit_sources.py:30`. PDF Rev. 1.0 trích hiện hành trả 206, có `%PDF` (F08/F10). |
| Tiền tố URL TI `/lit/ds/symlink/` | `docs/design/sourcing/audit_sources.py:22`. Đây là hằng dùng để nối tên PDF. Các URL PDF đã ghép có bản ghi riêng. |

## Kết quả chạy lại sau w5-audit-open

Hai lượt quét commit `62b38f9`, gồm cả hồ sơ FT-801 dưới `mechanical/references/`. Cả hai đọc 106 file, ghi 1.681 citation, 64 hit cần rà ngữ cảnh và 31 tham chiếu đã pin đều `MATCH`. SHA256 của `citations.json`, `local.json`, `old_values.json` và `pinned_refs.json` trùng nhau.

| Run trong repo chính | HTTP_OK | UNVERIFIED | HTTP 404 |
|---|---:|---:|---:|
| `runs/20261128T182301Z_V2-W5A_citations` | 162 | 42 | 3 |
| `runs/20261128T182349Z_V2-W5A_citations` | 163 | 41 | 3 |

Cả hai lượt trả HTTP 200 cho listing kit Đức Huy và 206 có chữ ký `%PDF` cho mirror AN-000012. Ba đích 404 là AN-1165 legacy, seed MCP6002 cũ và tiền tố URL TI. Tệp tải lỗi `USBLC6-2.pdf` xuất hiện trong lịch sử audit với `INVALID_PDF`; bản datasheet ST dùng cho handoff có SHA256 `MATCH`. [Lệnh chạy và đối chiếu nguồn](../../../reports/handoff/v2_w5-audit-open.md)

## Finding và mức độ

Vị trí dòng theo baseline `fdecd13`. Mức **cao** dành cho thông tin có thể làm lắp sai hoặc áp sai ngưỡng. Mức **vừa** dành cho thiếu nguồn, phạm vi thông số hoặc truy xuất không rõ. Mức **thấp** dành cho link và chỉ mục có đường dẫn đối chiếu. Coordinator xử lý F01–F03 ở `474e445`. Trạng thái các mục thuộc sourcing được cập nhật bên dưới.

| ID | Mức | Vị trí và quan sát | Xử lý / trạng thái |
|---|---|---|---|
| F01 | Cao | `docs/design/MASTER_PROMPT_V2.md:270,272` vẫn hướng dẫn VBAT 120/47 kΩ, 20 ms và dừng 3,9 V. Đầu tài liệu đã đính chính. D31/D32/D36 hiện hành là 160/51 kΩ + 100 nF, 30 ms, dừng `<4,0 V`, cảnh báo 4,0–4,1 V. | **FAIL** nội dung §10.2. Đề xuất coordinator thay hai đoạn bằng thông số D31/D32/D36 và dẫn ngân sách mới. |
| F02 | Cao | `reports/handoff/v2_w1-afe.md:91,101` còn GPIO7 MCLK trong phần giao tiếp/đề xuất. `hardware/handoff/08_pin_map_icd.md:31` còn mô tả A1 theo GPIO7; `docs/design/afe/design.md:67` dùng GPIO8 nhưng còn ghi “đề xuất chưa freeze”. D-V2-09 chốt GPIO8/pad 12 cho thử analog có điều kiện; GPIO7 là LED tùy chọn V1. | Thêm chú thích D-V2-09 tại hồ sơ Wave 1 và ICD; cập nhật câu về GPIO8 ở design. Giữ log/test cũ cùng revision. |
| F03 | Cao | `docs/design/MASTER_PROMPT_V2.md:5` gắn barb Ø5 mm với “ống binaural FT-801”. PDF FT-801 tr. 1 ghi 5 mm ở ống kim loại gọng tai và ID 4 mm ở ống PVC Y. Bản nguồn thiếu OD ống PVC và kích thước shaft. | Ghi barb Ø5 mm là `DESIGN_ASSUMPTION` theo D-V2-07. Đo OD/ID, shaft, fit và độ kín ở G0. |
| F04 | Vừa | `mechanical/references/ft801_verified_specs.md:12` gộp website ALPK2 và PDF vào cùng nguồn kích thước. Website xác nhận No.Y-05; số 4 mm và 600 mm nằm trên PDF tr. 1. | Đề xuất ghi vị trí nguồn riêng cho từng trường. [ALPK2 FT-801](https://alpk2.jp/en/product/double-head-stethoscope-standard-no-ft-801/) · [Hướng dẫn FT-801](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf) |
| F05 | Vừa | `docs/design/sourcing/procurement_decision.md:27`, `docs/design/sourcing/provenance_review.md:21`, `reports/handoff/v2_w2-procurement.md:60,75` dẫn AN-000012 Rev. 1.4. GET trước đây trả 404 hoặc `UNVERIFIED`. | Đã đóng ở sourcing bằng PDF TDK InvenSense tải từ Mouser, có `%PDF`, SHA256 và ngày truy cập. Tr. 1 Hình 1/5, Bảng 1–2 và tr. 2 Hình 9 đối chiếu đúng flex. [Hồ sơ nguồn](source_audit.md#nguồn-flex-ev_ics-40730-fx) |
| F06 | Vừa | `hardware/HANDOFF_V1.md:31` từng ghi PDF ST chưa tải. Trang 1 của `USBLC6-2_ST.pdf` là datasheet ST. Bản tải lỗi `USBLC6-2.pdf` chứa HTML chặn truy cập và thiếu chữ ký `%PDF`. | Handoff V1 đã dẫn bản ST DS4260 Rev. 7 và SHA256. Pinout tr. 1 khớp symbol U5. Bản tải lỗi được giữ để truy nguyên. |
| F07 | Thấp | `docs/design/sourcing/g0_shopping_list.md:19` dẫn DevKitC-1 `user_guide.html` trả 404. | Đã sửa sang bảng ordering của guide v1.0, có hàng N8R8. [Espressif DevKitC-1 v1.0](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html#ordering-information) |
| F08 | Thấp | `docs/design/sourcing/sensor_specs.md:82` gắn nhãn AN-1165 vào trang sản phẩm ICS-40730. | Đã sửa sang PDF Rev. 1.0 được pin trong `source_audit.md`; giữ nguyên số liệu. |
| F09 | Thấp | `docs/design/sourcing/provenance_review.md:12` và `reports/handoff/v2_w2-procurement.md:51` ghi phát hiện PCM186x 28 chân từ revision trước. `docs/design/afe/design.md:14` hiện ghi TSSOP-30. | Review sourcing đã gắn mốc sửa `40abf84`. TI SLAS831D, PDF tr. 136 xác nhận DBT 30 chân. |
| F10 | Thấp | `docs/design/sourcing/source_audit.md:28` ghi nhận lỗi GET của brief ICS-40730 và AN-1165 legacy. | Đã làm rõ phạm vi brief Rev. 0.1 và dùng DS-000139 Rev. 1.1 cùng AN-1165 Rev. 1.0 đã pin cho trích dẫn kỹ thuật. URL lỗi tra theo baseline và `http.json` của run gốc. |
| F11 | Vừa | Link kit cân Hshop ở `mechanical/phantom_bom_vn.md:13` và MCP6002 ở hai domain tại `docs/design/sourcing/sourcing_v2.csv:15–16` trả 404. | CSV đã bỏ hai listing lỗi và ghi đầu mối Shopee nhiều biến thể. MCP6002T-E/SN SOIC-8 giữ `PENDING_PROCUREMENT` đến khi xác nhận đúng SKU, giá, số lượng và giao hàng. |

## Còn mở

Trạng thái sau gói `w5-audit-open`. Các mục còn mở được chuyển cho worker phụ trách hoặc coordinator.

| ID | File | Trạng thái và căn cứ |
|---|---|---|
| F04 | [Thông số FT-801](../../../mechanical/references/ft801_verified_specs.md) | **Đã đóng.** ALPK2 xác nhận No.Y-05. PDF tr. 1, dòng Yチューブ, xác nhận ID 4 mm và chiều dài 60 cm. |
| F05 | [Handoff Wave 2](../../../reports/handoff/v2_w2-procurement.md) | **Đã đóng.** Gắn ngày bổ sung AN-000012 Rev. 1.4 đã pin, tr. 1 Hình 1/5 và Bảng 1–2, tr. 2 Hình 9. Giữ lỗi tải Wave 2 trong lịch sử run. [Hồ sơ nguồn](source_audit.md#nguồn-flex-ev_ics-40730-fx) |
| F06 | [Handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) | **Đã đóng.** Pin `references/datasheets/USBLC6-2_ST.pdf`, DS4260 Rev. 7 và SHA256. Tr. 1 khớp cả sáu chân symbol U5. Mẫu thật `PENDING_HARDWARE`. |
| F09 | [Handoff Wave 2](../../../reports/handoff/v2_w2-procurement.md) | **Đã đóng.** Ghi finding 28 chân thuộc snapshot cũ, mốc sửa `40abf84` và TI SLAS831D bản lưu tr. PDF 136 cho DBT TSSOP-30. |
| F10 | `docs/design/afe/sources.json:22` | **Còn mở, Codex-C.** Đánh dấu URL AN-1165 cũ là lịch sử nếu schema cho phép. Dẫn bản Rev. 1.0 đã pin tại `source_audit.md:8`. |
| F11 | [BOM phantom](../../../mechanical/phantom_bom_vn.md) | **Đã đóng lỗi link kit cân.** GET ngày 29/11/2026 (ICT) trả 200 cho listing đúng combo load cell 1 kg + HX711 + gá mica. Tồn kho và giao hàng `PENDING_PROCUREMENT`. [Linh Kiện Điện Tử Đức Huy](https://dientuduchuy.com/products/combo-loadcell-1kg-hx711-loadcell-khung-mica) |
| F11 | `docs/design/MASTER_PROMPT_V2.md:95` | **Còn mở, coordinator/owner.** Cập nhật seed MCP6002 từ CSV hiện hành khi owner duyệt, cùng trạng thái `PENDING_PROCUREMENT`. [CSV nguồn mua](sourcing_v2.csv) |
| #34 | `hardware/handoff/08_pin_map_icd.md:44` | **Còn mở.** Dẫn Kconfig ESP-IDF 6.1.1 và mức cấu hình firmware cho 2,98 V danh định theo D35. Giữ `PENDING_HARDWARE` cho ngưỡng silicon ở T01. |

## Đối chiếu nội dung

Tên file dưới đây tương đối với `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Các trang ghi theo số PDF đếm từ 1. Với bảng này, **Đúng** nghĩa giá trị và điều kiện trùng nguồn trong phạm vi hàng, **Sai** là gán nhầm giá trị/nguồn, **Không tìm thấy** là trang/bản đang kiểm thiếu thông số được hỏi.

| Ký hiệu | PDF cục bộ / revision |
|---|---|
| ICS | `ICS-40730_DS-000139_Rev1.1.pdf`, DS-000139 Rev. 1.1 |
| PCN | `ICS-40730_PCN-000772.pdf`, PCN-000772 |
| PCM | `PCM1808_SLES177B.pdf`, SLES177B |
| PCM186x | `PCM186x_SLAS831D.pdf`, SLAS831D và addendum trong bản lưu |
| MCP | `MCP6022_DS20001685F.pdf`, DS20001685F |
| AP | `AP2112.pdf`, DS39724 Rev. 2-2 |
| WROOM | `ESP32-S3-WROOM-1.pdf`, v1.8 |
| TRM | `ESP32-S3_TRM.pdf`, v1.8 |
| INMP | `INMP441.pdf`, DS-INMP441-00 Rev. 1.1 |
| FT | `FT-801_Matsuyoshi_att_00115788.pdf`, bản 5 ngày 17/05/2008 |

`S` là `docs/design/sourcing/sensor_specs.md`, `ICD` là `hardware/handoff/08_pin_map_icd.md`, `PWR` là `hardware/handoff/09_power_budget.md`.

| # | Dòng dẫn | Trang/bảng/hình đã đọc | Kết quả |
|---|---|---|---|
| 01 | S:10 · ICS sensitivity vi sai | ICS tr. 3 Bảng 1 | Đúng. −34/−32/−30 dBV tại 1 kHz, 94 dB SPL. |
| 02 | S:10 · ICS sensitivity một ngõ | ICS tr. 3 Bảng 1 | Đúng. −40/−38/−36 dBV cùng mức kích. |
| 03 | S:11 · ICS SNR | ICS tr. 3 Bảng 1 | Đúng. 74 dBA typ, vi sai và một ngõ, 20 Hz–20 kHz. |
| 04 | S:13 · ICS LFRO | ICS tr. 3 Bảng 1, tr. 7 Hình 3 | Đúng. 20 Hz typ tại −3 dB; Hình 3 là đáp tuyến điển hình. |
| 05 | S:15, ICD:30 · ICS VDD | ICS tr. 3 Bảng 1 | Đúng. 1,50–3,63 V, bảng mặc định 25 °C. |
| 06 | S:16 · ICS dòng | ICS tr. 3 Bảng 1 | Đúng. 285 µA typ / 350 µA max ở 1,8 V; 375 µA max ở 3,3 V. |
| 07 | S:34, ICD:30 · ICS pinout | ICS tr. 6 Hình 2/Bảng 4, tr. 8, tr. 14 | Đúng. Top view, pin 1 VDD, 2 OUT+, 3 OUT−, 4 GND. Ngõ còn lại để hở khi dùng một ngõ. |
| 08 | S:21 · ICS Zout | ICS tr. 3 Bảng 1 | Đúng. OUT+ 180 Ω, OUT− 250 Ω, vi sai 430 Ω typ. |
| 09 | S:22 · ICS bias | ICS tr. 3 Bảng 1 | Đúng. OUT+ 0,72 V, OUT− 0,66 V typ. |
| 10 | S:20 · ICS AOP | ICS tr. 3 Bảng 1 | Đúng. 123 dB SPL typ tại 10% THD. |
| 11 | `source_audit.md:26` · EOL | PCN tr. 1–2 | Đúng. Bare và flex đều được liệt kê; LTB 15/06/2026, LTS 15/01/2027. |
| 12 | S:44, ICD:29 · PCM rail | PCM tr. 4 §6.3, tr. 19 Hình 26 | Đúng. VCC analog 4,5/5/5,5 V, VDD số 2,7/3,3/3,6 V. |
| 13 | S:46 · PCM Fs | PCM tr. 4 §6.3 | Đúng. 8–96 kHz, danh định bảng 48 kHz. |
| 14 | S:46, ICD:29 · PCM SCKI | PCM tr. 4–5, tr. 14–15 Bảng 1 | Đúng. 256/384/512 Fs; 2,048–49,152 MHz là biên gộp. Tại 16 kHz, 256 Fs = 4,096 MHz. |
| 15 | S:47, ICD:29 · PCM mode | PCM tr. 3 §5, tr. 16 Bảng 2 | Đúng. MD1:MD0 = 00 slave; 01/10/11 master 512/384/256 Fs. |
| 16 | S:47 · PCM clock frame | PCM tr. 16 §7.3.5.1 | Đúng. Master 64 BCK/frame; slave 64 hoặc 48 với SCKI 384 Fs. |
| 17 | S:48 · PCM FMT | PCM tr. 3 §5, tr. 16–17 Bảng 3/Hình 24 | Đúng. FMT chân 12, thấp I²S, cao left-justified, 24 bit bù hai. |
| 18 | S:49, `docs/design/afe/design.md:29` · PCM full scale | PCM tr. 6 §6.5, tr. 19 Hình 26 | Đúng. 0,6×VCC Vpp; 3 Vpp ≈ 1,061 Vrms sine tại VCC 5 V, tâm 0,5×VCC. |
| 19 | S:50 · PCM Zin/AAF | PCM tr. 6 §6.5 | Đúng. 60 kΩ và 1,3 MHz tại −3 dB, typ. |
| 20 | S:52 · PCM HPF | PCM tr. 6 §6.5 | Đúng. 0,019×Fs/1000 Hz; 0,304 Hz tại 16 kHz là số tính. |
| 21 | `docs/design/afe/design.md:14` · PCM186x | PCM186x tr. 136, Package Option Addendum | Đúng. PCM1860DBT và PCM1861DBT là TSSOP 30 chân. |
| 22 | S:75 · MCP eₙ | MCP tr. 4 Bảng 1-2, tr. 8 Hình 2-8 | Đúng. 8,7 nV/√Hz typ ở 10 kHz; Hình 2-8 cho biến thiên theo tần số. |
| 23 | S:78 · MCP GBW | MCP tr. 4 Bảng 1-2 | Đúng. 10 MHz typ. |
| 24 | S:77 · MCP noise LF | MCP tr. 4 Bảng 1-2 | Đúng. 2,9 µVpp typ, 0,1–10 Hz. |
| 25 | S:74 · MCP supply | MCP tr. 3 Bảng 1-1 | Đúng. 2,5–5,5 V. |
| 26 | PWR:6 · AP dropout 300 mA | AP tr. 8 bảng AP2112-3.3 | Đúng. 125 mV typ, 200 mV max. |
| 27 | PWR:6 · AP dropout 600 mA | AP tr. 8 bảng AP2112-3.3 | Đúng. 250 mV typ, 400 mV max. |
| 28 | PWR:6 · AP θJA | AP tr. 3 bảng Absolute Maximum Ratings | Đúng. 184 °C/W cho SOT25; 191 mA của dự án là giới hạn tính theo điều kiện PWR. |
| 29 | ICD:43 · GPIO1/ADC | WROOM tr. 12 Bảng 3-1 | Đúng. Pad 39 / GPIO1 / ADC1_CH0. |
| 30 | ICD:35 · GPIO8 | WROOM tr. 11 Bảng 3-1 | Đúng. Pad 12 / GPIO8 / TOUCH8 / ADC1_CH7 / SUBSPICS1. |
| 31 | ICD:35,39 · strap ESP | WROOM tr. 13 Bảng 4-1 | Đúng. GPIO0/3/45/46. |
| 32 | ICD:40 · PSRAM | WROOM tr. 12 Bảng 3-1 chú thích b | Đúng. IO35–37 chiếm dụng ở module có Octal PSRAM. |
| 33 | `hardware/handoff/requirements.md:30` · ADC startup | WROOM tr. 12 cho mapping; Espressif Schematic Checklist mục ADC cho cửa sổ | Đúng với nhánh điện áp thấp D32. Check hãng yêu cầu ≤1,4 V hoặc >2,0 V trong 5 ms từ CHIP_PU đạt 0,75×VDD. [Espressif ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc) |
| 34 | ICD:44 · brownout 2,98 V | TRM tr. 574 §10.3.4.4; ESP-IDF 6.1.1 `components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power:33–34` | Không tìm thấy 2,98 V ở trang TRM; TRM mô tả bộ dò với mặc định 2,7 V. Kconfig ghi mức 3 danh định 2,98 V và `firmware/capture_i2s/sdkconfig.defaults:8` chọn mức đó. Ngưỡng silicon chờ T01. |
| 35 | S:10 · INMP sensitivity | INMP tr. 4 Bảng 1 chú thích 1, tr. 10 | Đúng. −29/−26/−23 dBFS tại 1 kHz, quy chiếu 94 dB SPL; kích thử 104 dB SPL. |
| 36 | S:9 · INMP serial | INMP tr. 11–12 Hình 8–10 | Đúng. 24 bit bù hai, MSB trước, trễ 1 SCK, 64 SCK/frame. |
| 37 | S:17 · INMP clock | INMP tr. 5 Bảng 3 | Đúng. SCK 0,5–3,2 MHz, WS 7,8–50 kHz. |
| 38 | S:13,28 · INMP LF và HPF số | INMP tr. 4 Bảng 1, tr. 9 Hình 4–5, tr. 13 Bảng 7 | Đúng về các mốc. 60 Hz là LF −3 dB typical của đáp tuyến; 3,7 Hz là mốc −3 dB của HPF số tại 48 kHz. |
| 39 | `mechanical/ft801_inmp441.md:18` · INMP port | INMP tr. 17 Hình 14 và PCB Land Pattern | Đúng. Port package Ø0,25 mm; lỗ PCB khuyến nghị Ø0,5–1 mm. |
| 40 | `mechanical/measurement_checklist.md:8` · FT ID và chiều dài | FT tr. 1, dòng Yチューブ | Đúng. ID 4 mm, dài 60 cm; kích thước thuộc ống Y. |
| 41 | `reports/handoff/v2_w1-mech.md:86` · FT Ø5 | FT tr. 1, mục 耳金具 | Đúng. 5 mm thuộc ống đồng thau của gọng tai. |
| 42 | `docs/design/MASTER_PROMPT_V2.md:5` · FT/adapter | FT tr. 1, mục 耳金具 và Yチューブ | Sai nếu dùng số 5 mm của PDF làm kích thước ghép barb với ống PVC. Không tìm thấy OD ống PVC hoặc kích thước shaft trong PDF. |

## Rà số liệu cũ

| Mẫu | Chỗ cần cập nhật | Ngữ cảnh đã đối chiếu |
|---|---|---|
| 120 kΩ/47 kΩ · 3,9 V | F01 | D23/D24 lịch sử, chú thích đầu master và bảng thay thế `docs/design/02_decision_register.md:21–22` được giữ. Các giá trị 47 kΩ trong `docs/design/xcheck/tinh_doi_chung_afe.md` là bias/thermal noise của AFE. |
| MAX809T · TL431 | Không phát hiện phương án hiện hành trong phạm vi | `hardware/handoff/{max809t_model_params,reset_alt_model_params,reset_alt_selection}.md` có ghi D35 ngay đầu và giữ đối chứng lịch sử; 47 kΩ tại đây là linh kiện mạch reset cũ. |
| GPIO7 MCLK | F02 | GPIO7 cho LED tại ICD:44. Các chỗ ghi sự khác biệt lịch sử với GPIO7 ở `v2_w2-icd.md:58,74` cần giữ ngữ cảnh so sánh. |
| PCM186x 28 chân | F09 | `28 pin` ở `v2_w0-audit.md:79` là phần khớp từ cụm “D28 pin map”. Thiết kế A3 hiện ghi 30 chân. |

## Lần chạy cuối

**V2-W5A · CONDITIONAL**, cây tích hợp `d4d21f19239bd8114e146358da748dd889483b8d`, 29/11/2026 ICT. Phạm vi bổ sung source/PDF schematic main và A1, breadboard, review trước release và HANDOFF_V2. Đối chiếu OWNER_DECISIONS, changelog và D-V2-08…22 với revision thực tế. Các mục 01/03/04 dùng mapping trong index 01–15. Hai lượt đọc cùng cây Git, trước khi cập nhật hồ sơ sourcing của gói này. [Index bàn giao](../../../hardware/handoff/README.md) · [Sổ quyết định](../../../decisions/DECISIONS.md)

| Run trong repo chính | File / dòng trích dẫn | Nguồn local khớp SHA256 | Manifest run khớp SHA256 | HTTP OK / chưa xác minh / 404 |
|---|---:|---:|---:|---:|
| [20261128T222041Z_V2-W5A_citations](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222041Z_V2-W5A_citations/manifest.json>) | 210 / 3.384 | 41/41 | 481/481 | 196 / 48 / 3 |
| [20261128T222101Z_V2-W5A_citations](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222101Z_V2-W5A_citations/manifest.json>) | 210 / 3.384 | 41/41 | 481/481 | 196 / 48 / 3 |

Bảy JSON đầu ra trùng SHA256 giữa hai lượt. Theo từng lượt dẫn path có 247 `MATCH`, 2.571 `UNPINNED`, 897 `MISSING`, 137 thư mục, 5 glob khớp và 3 lượt trỏ cùng bản tải lỗi `USBLC6-2.pdf` thuộc lịch sử F06. Kết quả thô gồm tên đầu ra mẫu, shorthand và file tracked định danh bằng commit. Trong 48 URL chưa xác minh có 23 HTTP 403 và 15 lỗi TLS. URL PCN-000772 trả 206 nhưng thiếu chữ ký PDF ở phản hồi, trong khi bản lưu có `%PDF` và đúng SHA256. HTTP 200/206 của trang mua chỉ xác nhận phản hồi tại thời điểm chạy.

| 404 lặp lại | Vị trí và xử lý |
|---|---|
| AN-1165 legacy | `docs/design/afe/sources.json:31`, `docs/design/sourcing/audit_sources.py:30`. Bản Rev. 1.0 ưu tiên trả 206 có `%PDF`; PDF local khớp SHA256. [Danh mục nguồn](source_audit.md) |
| Seed MCP6002 | `docs/design/MASTER_PROMPT_V2.md:96`. Nguồn thay vẫn `PENDING_PROCUREMENT`; owner xác nhận đúng biến thể và giao hàng. [CSV nguồn mua](sourcing_v2.csv) |
| Tiền tố TI `/lit/ds/symlink/` | `docs/design/sourcing/audit_sources.py:22`. Đây là hằng để ghép tên tệp; URL PCM1808 ghép trả 206 có `%PDF`. [TI SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |

### Đối chiếu trích dẫn mới

| Dòng kiểm theo spec | Nguồn và kết quả |
|---|---|
| §1–3, D-V2-08/09 · A1, rail và clock | ICS DS-000139 Rev. 1.1 tr. 3 Bảng 1, tr. 6 Bảng 4 và tr. 8 khớp offset, OUT+ và để hở OUT−. MCP6022 DS20001685F tr. 3 và 15 Bảng 3-1 khớp rail/pin; gain 10× do R2/R3. PCM1808 SLES177B tr. 3–4, 7, 14–17 Bảng 1–3 cho pin, rail và slave I²S. WROOM v1.8 tr. 11–12 Bảng 3-1 khớp GPIO4/5/6 và GPIO8 pad 12. [Nguồn đã pin](source_audit.md) · [A1](../afe/reference_netlist.md) |
| §11/13, D-V2-10/11 · bench | SLES177B tr. 16 §7.3.4 cho 1024 SCKI rồi 8.960/Fs và fade-in. Hai phần đầu là 560,25 ms ở 16 kHz/4,096 MHz. Preset bỏ 56.064 mẫu (3,504 s) do làm tròn theo block, chờ đo settling thật. SLES177B tr. 19–21 cho decouple, strap 10 kΩ và AGND/DGND. [FT-2R](../../../hardware/breadboard/fixture_two_rail.md) |
| D-V2-12/13/14/15/18 · main | AO3401A Rev. 3.1 tr. 1, JST eXH tr. 1, 3–5 và CAD/BOM khớp Q2, JST XH 2,50 mm, MAIN.J7 Value J_CART ↔ A1.J1 1:1, 5 V chỉ hốc 8. MAIN.J1/J6 đúng `B2B-XH-A(LF)(SN)`. Chống cắm chéo chờ CR15. [ICD](../../../hardware/handoff/08_pin_map_icd.md) · [BOM](../../../hardware/handoff/07_bom.csv) |
| D-V2-16 · F1 | Bourns MF-NSMF Rev. AF tr. 1–3, 6–8, 10 khớp MF-NSMF020X-2, hold 200 mA tại 23 °C và R1max 3,3 Ω. Hold 100 mA tại 85 °C thuộc derating. R ≤3,5 Ω tại 25 °C và ≤5 Ω tại 60 °C là tiêu chí thiết kế. RXEF050 chỉ dự phòng fixture rời. Hai PDF local `MATCH`; Bourns và mirror DigiKey gặp TLS, Littelfuse trả 403. LCSC C210358 trả 200, chờ nguồn mua và R nóng. [F1 và SHA256](../power/f1_selection.md) |
| D-V2-17/19 · firmware và điểm vào | FT-2R dùng preset riêng, I2S4 72 byte và cờ bypass, vẫn đọc VBAT và giữ brownout. Preset PCM1808 chuẩn giữ I2S3 và D31. OWNER_DECISIONS dẫn F1, nguồn lab, ngưỡng pin analog conditional và hồ sơ EOL. Trang HANDOFF_V2 và changelog dẫn đến ICD, schematic và gói 01–15. [Handoff firmware](../../../hardware/handoff/12_firmware_handoff.md) · [Changelog](../../../CHANGELOG.md) · [Trang vào](../../../hardware/HANDOFF.md) |
| D-V2-20 · R nối tiếp | MAIN.R27/MCLK và A1.R28/DOUT có trong CAD, netlist và BOM, mặc định 0 Ω; 22–33 Ω là giả định thử theo trace. SLES177B tr. 7 dùng tải DOUT 20 pF trong phép đo timing. [ICD](../../../hardware/handoff/08_pin_map_icd.md#L73) · [Review R](../../../reports/handoff/v2_w4-series-r.md) |
| D-V2-21/22 · tụ A1 | TDK tr. 1–2, Nichicon UWT tr. 1–2 và land tr. 1 khớp mã C2/C7 và C10/C12/C14 đã áp trong CAD/BOM; ba PDF local `MATCH`. Nichicon trả 206 có `%PDF`, TDK/mirror chưa xác minh trực tuyến. Ceff ≈1,60 µF là sàng lọc trên đường điển hình; Ceff/pad/stencil còn chờ duyệt hoặc đo. [Chọn tụ](../afe/cap_selection.md) · [Áp mã](../../../reports/handoff/v2_w4-cap-apply.md) |
| §16 · V1 và mức bằng chứng | Main PDF tr. 3, 7, ICD và firmware khớp D31/32/35/36. Hai sensor giữ nguyên. G0, rail, LA/raw và phantom còn pending; checklist mục 10 `BLOCKED`. [Checklist 15](../../../hardware/handoff/15_release_checklist.md) |

### Rà superseded trên cây tích hợp

Grep toàn cây tracked ngoài `reports/` và hai file audit tự chứa mẫu. `old_values.json` giữ 273 hit thô, kể cả chuỗi lịch sử, slug, tọa độ CAD và ca đối chứng.

| Mẫu | Phân loại |
|---|---|
| 120/47 kΩ, dừng 3,9 V, chờ 20 ms | D23/D24, Rev.B và bảng superseded. C07 có một câu còn gọi D23/D24 là hiện hành, xem AF02. Main sheet đo pin và preset hiện hành theo D31/32/36. |
| MAX809T/TL431 | Mô hình/so sánh lịch sử. Main dùng RC EN + brownout mức 3; giữ FAIL ramp 50 ms. |
| GPIO7, PCM186x 28 chân, discard 1,12 s | GPIO7 dành LED, ca mutation hoặc đề xuất cũ; MCLK GPIO8. PCM1860/61DBT 30 chân; 28 chân thuộc phát hiện lịch sử. Discard 1,12 s ở changelog cũ, preset 3,5 s. |
| Dây chuyển và J_CART như refdes | Dây cũ trong RB01. J_CART là tên/Value; CAD, netlist và PDF main tr. 9 ghi J7. Harness 1:1 theo D-V2-15. |
| F1 100 mA, thiếu suffix J1/J6 | 100 mA thuộc PTC cũ, derating 85 °C hoặc dòng thử/tải không liên quan. MPN CAD/BOM V2 có suffix; footprint, slug và trường Value BOM V1 có tên ngắn. |
| MCLK/DIN “chưa có R” | KiCad và BOM có R27/R28. Phát hiện thiếu R nằm trong cold-read trước D-V2-20. |

### Finding còn mở

| ID / mức | Vị trí tại `d4d21f1` | Hành động đề xuất |
|---|---|---|
| AF01 / cao · BLOCKED mục 10 | `hardware/breadboard/README.md:34`, `hardware/breadboard/fixture_two_rail.md:40,43–61`, `docs/design/fw/capture_contract.md:27–46` | Đồng bộ hướng dẫn FT-2R theo D-V2-17/PR01. Preset bench đã có; trình tự vẫn ghi TP2 BLOCKED và wire contract dừng ở I2S3. Mô tả cách ly VOUT, giữ ngưỡng preset chuẩn và bổ sung I2S4. |
| AF02 / vừa | `hardware/schematic/reset_power_notes/C07_battery_reference.md:3`, `docs/design/03_task_graph.md:54` | Gắn HISTORY tại câu gọi D23/D24/D28 “hiện hành”. Dẫn D31/32/36 và ghi chú trang 7 đã là 30 ms. Giữ số và FAIL lịch sử. |
| AF03 / vừa | `hardware/breadboard/fixture_two_rail.md:31`, `hardware/handoff/08_pin_map_icd.md:46` | Đồng bộ kỳ vọng DIN theo MAIN.R4 đã lắp hay DNP (PR02). Với DNP, kiểm high-Z/nguồn phát trong trạng thái EN thấp. |
| AF04 / vừa | `hardware/handoff/15_release_checklist.md:11–12,18`, `CHANGELOG.md:10–14` | Dẫn audit cuối và D-V2-22 khi chốt SHA release. Ghi xác nhận tiếp nhận của kỹ sư sau khi đóng hướng dẫn FT-2R. |
| AF05 / thấp | `docs/design/MASTER_PROMPT_V2.md:96,272,274`, `docs/design/afe/sources.json:31` | Gắn nhãn lịch sử tại chỗ và dùng nguồn hiện hành làm đường dẫn đọc đầu tiên. AN-1165 đã có URL ưu tiên, seed MCP6002 chờ owner. |
| AF06 / vừa | `docs/design/OWNER_DECISIONS.md:46`, `hardware/schematic/main/01_Power_Input.kicad_sch:774` | Cập nhật trạng thái main/fixture đã có và phân biệt mốc VIN ≥3,8 V của phép thử dropout với ngưỡng dừng firmware 4,0 V. Gate C1/T01 thật chờ mẫu. |

Đã cập nhật review sourcing theo revision cho strap/fixture, tụ, R nối tiếp và wire metadata. Đã xem từng trang main 1–9 và A1 1–4, kiểm khung, nhãn J7, F1, R27/R28 và chú thích hốc 3/8. [Review sourcing](review_bench_mech.md) · [Run render](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222134Z_V2-W5A_final_visual/manifest.json>) · [Handoff audit](../../../reports/handoff/v2_w5-audit-final.md)
