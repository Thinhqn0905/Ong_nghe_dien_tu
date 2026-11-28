# Bàn giao Wave 3 · bom-fix

Đã cập nhật gói mua và tài liệu phần cứng V1 theo D31–D35, đối chiếu với schematic ở commit `61d581f`. D35 lắp R14 10 kΩ ±1%, C6 1 µF và SW2 trên EN, firmware bật brownout nội ESP32-S3 mức danh định 2,98 V. Các phương án reset trước D35 nằm trong hồ sơ HISTORY. Hai README tại schematic và decisions được cập nhật theo yêu cầu. Schematic, firmware và các quyết định dùng dữ liệu ở revision của coordinator.

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| BOM-D35 | 42 designator / 42 footprint, 0 thiếu, 0 thừa, 0 trùng | Vị trí | TOOL_CHECK | PASS, `crosswalk.csv` trong hai run |
| BOM-PAD | 7 pad TP1–TP7, 0 linh kiện mua | Pad | TOOL_CHECK | PASS, kích thước CAD Ø1,5 mm |
| BOM-1 / BOM-3 | 631.019 + 0,36 / 1.893.057 + 1,08 | VND + USD phân bổ theo số dùng | DERIVED từ SOURCE_REPORTED | PROVISIONAL, 25 nhóm có giá |
| BUY-1 / BUY-3 | 669.102 + 0,36 / 1.923.586 + 1,08 | VND + USD theo gói và MOQ | DERIVED từ SOURCE_REPORTED | PROVISIONAL, chưa cộng phí giao, VAT bổ sung và công lắp |
| RST-D35 | 10 / 1 / 2,98 | kΩ / µF / V | TOOL_CHECK và BUILD_PASS theo D35 | Net EN đúng, T01 NOT_RUN. SIM02 RC-only FAIL ramp 50 ms |
| ADC-D31/32 | 160/51 ±1%, 100, 1,34965 tại VIN 5,5, biên thu 4,0/4,1 | kΩ, nF, V, V | SOURCE_REPORTED, DERIVED và TOOL_CHECK | PASS cho đối chiếu CAD và config. C07 PENDING_HARDWARE |
| SIM05 Rev.B | 117 PASS_IN_ENVELOPE / 7 FAIL_IN_ENVELOPE / 168 OUT_OF_ENVELOPE | Case | CIRCUIT_SIM | AP2112 CONDITIONAL. 7 FAIL do ước lượng nhiệt, T01 NOT_RUN |

[BOM tổng](../../hardware/handoff/bom_v1_summary.csv) · [Nguồn và quy cách](../../hardware/handoff/bom_sourcing_vn.csv) · [Tóm tắt chi phí](../../hardware/handoff/sourcing_vn.md) · [Quyết định D35](../../decisions/DECISIONS.md#L38)

## Tái lập và dữ liệu gốc

Chạy từ gốc worktree bằng PowerShell. Checker gọi KiCad 10.0.8, xuất BOM và XML netlist vào run mới, kiểm danh sách mua, công thức, link nội bộ và GET các URL hiện hành. Tuỳ chọn `--repeat-of` buộc BOM export và crosswalk có SHA-256 trùng. HTTP và HTML giữ snapshot theo lần kiểm vì nội dung cửa hàng có thể đổi.

```powershell
python reports/handoff/check_wave3_bom.py
python reports/handoff/check_wave3_bom.py --repeat-of 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T153030Z_BOM_FIX_d35'
```

| Run tại `E:/PROJECTS/ong_nghe_dien_tu/runs/` | Dữ liệu |
|---|---|
| `20261128T150914Z_BOM_FIX_baseline` | BOM nền, XML, 8 PNG, PNG phóng lớn C6, bản HTML nguồn đầu tiên |
| `20261128T153030Z_BOM_FIX_d35` | `bom_raw.csv`, `crosswalk.csv`, `netlist.xml`, `http_status.csv`, `http/`, log và manifest SHA-256 |
| `20261128T153104Z_BOM_FIX_d35` | Xuất lại từ đầu, kết quả đối chiếu và GET lần hai |
| `20261128T153231Z_BOM_FIX_d35` | Lặp với bản checker đưa vào commit. SHA-256 BOM và crosswalk tiếp tục trùng run đầu |
| `20261128T152415Z_BOM_FIX_d35` | Tra cứu bổ sung trước khi chốt giá, gồm HTML trực tiếp của R12, Q1, SW1, SW2/SW3, C7, J3 và JLC |

SIM05 Rev.B đọc lại `metrics.csv` dòng `case_classification` tại `20261128T125736Z_SIM05_revb` (93/7/164) và `20261128T130646Z_SIM05_revb_boundary` (24/0/4). Bảy case nhiệt cho Tj ước lượng 126,675–168,081 °C, hai case vượt 150 °C. Model AP2112 sử dụng cho DC/dropout/nhiệt theo D31. Fixture T01 cần đo quá độ tải, ổn định vòng và nhiệt với copper/vỏ thực. Các kết quả cũ giữ theo điều kiện của từng run. [Handoff SIM05](wave3_power-reset.md) · [Giới hạn nhiệt](wave3_power-budget.md)

Datasheet JST mới tại `references/datasheets/JST_XH_eXH.pdf` trong repo chính. Đã kiểm chữ ký `%PDF`, SHA-256 `9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90`. Tr.1 ghi pitch 2,50 mm, tr.5 ghi mã B2B-XH-A top entry. Manifest ghi thêm SHA-256 các PDF AO3401A, AP2112, USBLC6-2, GCT, WROOM và INMP441 có sẵn. [PDF JST](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)

Bản lưu `references/datasheets/USBLC6-2.pdf` có từ trước chứa HTML. Bản ST DS4260 Rev.7 được lưu riêng tại `references/datasheets/USBLC6-2_ST.pdf`, có chữ ký `%PDF`, SHA-256 `bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068`. Đối chiếu package và sơ đồ chân tr.1–2. [Trang ST](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) · [URL đã tải bản PDF ST](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2025/02/en.CD00050750.pdf)

## Tự kiểm theo brief, quyết định và review

| Mục | Bằng chứng và đối chiếu | Kết quả |
|---|---|---|
| Brief §0/5/7/8 | README và pinmap giữ FT-801, HS1271V/INMP441, WROOM-1-N8R8, 16 kHz, PCB tự thiết kế. Dải tim 20–500 Hz, phổi 50–2000 Hz và BLE/app phase sau. Requirements theo khối, mạch tham khảo, BOM, bring-up, câu hỏi mở và manifest đều có. | PASS bàn giao dữ liệu. T01–T06 còn mở |
| BOM-01, BOM-06 | KiCad xuất 42/42 footprint, netlist có 0 DNP ở các vị trí BOM. C6 lắp 1 µF/0603 theo PDF tr.3. R4 100 kΩ ở tr.5, kiểm có sẵn trên breakout trước khi chốt. | PASS đối chiếu. Fit và giá trị hiệu dụng PROVISIONAL |
| BOM-02/03/04 và D32/D35 | `bom_sourcing_vn.csv` có riêng R11, R12, R14, C6, R25, Q1 và U5. Tr.7 có R11/R12 160/51 kΩ ±1%, C10 100 nF. R12 mã RTT035102FTP, 60 đ/cái, bậc tối thiểu 100 và bội 100. Rd CC là 5,1 kΩ. Kiểm config 160/51 và ngưỡng D31 trong Kconfig. | PASS dữ liệu. Đo startup ≤1,4 V/5 ms, hiệu chuẩn và log pin yếu chờ T01 |
| BOM-05, D35 | EN có R14, C6, SW2, U1 pad 3 và TP3. Đầu còn lại của C6/SW2 nằm trên GND. WROOM tr.16, 27–28 và mục reset Espressif quy định timing. `sdkconfig.defaults` dòng 6–8 và ESP-IDF 6.1.1 `esp32s3/Kconfig.power` dòng 33–34 khớp mức 2,98 V. | PASS kết nối, grep lịch sử và config. Timing, brownout/recovery chờ T01 |
| BOM-07, D33 | Tr.2 Q1 gate pin 1 qua R25, source pin 2 về AA_PLUS, drain pin 3 về BAT_RAW. Đối chiếu AO3401A tr.1–2. Tr.6 U5 pin 1/6 và 3/4 trên D+/D−, pin 2 GND, pin 5 VBUS theo ST tr.1–2. GCT tr.1 và XML xác nhận shield S1 về GND theo D34. | PASS kết nối. Ghi chú shield trong PDF còn cần coordinator sửa. Inrush, ESD layout và backfeed chờ mẫu |
| BOM-08, D34 | J1 đúng JST B2B-XH-A 2P, cáp mating riêng 2P. SW1 đúng MTS-103 ON-OFF-ON nối ba pad. J4 chỉ GND/TX/RX, J5 TX/GND. J2/J4/J5 dùng 11 chân/bộ và 33 chân/3 bộ từ thanh 40. | PASS số chân và quy cách. Xác minh cực tính, mating và MTS-103 break-before-make, rating DC |
| BOM-09 | Tr.8 có đủ TP1–TP7. BAT_RAW, 3V3_MIC, VBUS, VSENSE cần đường tiếp cận trên board/fixture. | PASS 7 pad, tiếp cận bổ sung PROVISIONAL |
| BOM-10, D31 | Yêu cầu, mạch tham khảo, README và điểm mở đã dùng SIM05 117/7/168. Khi chạy AA, dừng dưới 4,0 V, cảnh báo 4,0–4,1 V, bình thường trên 4,1 V khi khởi động. | PASS đồng bộ tài liệu. Giữ AP2112 CONDITIONAL và C07/T01 mở |
| BOM-11 | GET lần đầu và lần lặp giữ URL cuối, HTTP, title, raw và SHA-256. Đối chiếu nội dung trang, trị số/MPN, quy cách gói và MOQ, kể cả link trả HTTP 200 nhưng chỉ có khung. | 42 URL mỗi run, 36/42 có HTML/PDF trực tiếp ở ít nhất một lần, 0 HTTP 404/410. Mọi giá là PROVISIONAL |

Sáu URL qua GET còn 403 hoặc timeout ở cả hai run. Dùng HTML trực tiếp đã lưu ở run nền cho CXT, bản trang hiển thị giá cho J1/U2 và các PDF có chữ ký hợp lệ từ kho datasheet cho Diodes/JST/ST. CXT có điểm chưa rõ giữa tiêu đề gói 10 và nhãn giá theo cái, nên giá J1 dùng bậc từ một cái của TME. Cả hai run có cùng SHA-256 của BOM và crosswalk. [J1 TME](https://www.tme.com/vn/vi/details/b2b-xh-a/bo-noi-tin-hieu-raster-2-50mm/jst/b2b-xh-a-lf-sn/) · [U2 DigiKey](https://www.digikey.com/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4470746?s=N4IgTCBcDaIIYAcwEZlgNYFoDMA6bIAugL5A)

### Kiểm trực quan PDF schematic tham chiếu

Đã mở từng PNG của `stethoscope_v1.pdf`, render `pdftoppm -r 95 -png`, phóng vùng C6 ở 300 dpi. Gói này tạo CSV, Markdown và bằng chứng kiểm, sử dụng PDF schematic của coordinator làm đầu vào. File BOM SHA-256 `b5c10f7f601f668afae0004124a46fe500257bde84eb800415168bcaa310ece9`, crosswalk SHA-256 `18afea04c300207eb4d40342e6511cc12e11313b0484f260bae5b20e53937a7f`.

| Trang | Đối chiếu |
|---|---|
| 1 | Bảy khối có nhãn, EN và VBAT nối qua sheet phân cấp |
| 2 | J1, Q1/R25, SW1, AP2112, CIN/COUT và GND |
| 3 | R14 10 kΩ ±1%, C6 1 µF, SW2 và ghi chú D35. Hình phóng lớn xác nhận hai cực tụ và các nút nối |
| 4 | Module, USB/UART, decoupling và J4 ba chân. J5 hai chân |
| 5 | Breakout 6 chân, nguồn mic, C9/C11, kéo SD và L/R |
| 6 | USB-C, hai Rd, U5, shield S1 nối GND. Ghi chú “Shield chờ review layout” cần cập nhật cho khớp kết nối D34 |
| 7 | R11/R12/C10, GPIO1, giới hạn ADC và ghi chú D31 |
| 8 | Bảy TP có tên, TP1 là VIN sau SW1, TP3 là EN |

### Phản biện và kiểm chéo

1. **Sai phiên bản hoặc nhầm chân.** Checker so 42 designator với BOM KiCad, không DNP và đủ footprint. XML xác minh R14/C6/SW2 ở EN, nhánh gate/source/drain Q1, chân U5, shield và J4. Kiểm footprint XH/USB/nút trên mẫu vẫn mở.
2. **Nhầm trị số hoặc nhầm đơn vị.** R12 là 51 kΩ, độc lập với 5,1 kΩ Rd. Tính lại biên 5,5 × 51,51/(158,4+51,51) = 1,34965 V với giả định tĩnh, tải/rò ADC bằng 0. Xác nhận R14 10 kΩ ±1% và C6 1 µF cho RC danh định 10 ms. T01 đo biên thực.
3. **Nhầm giá theo chiếc/gói hoặc trộn biến thể.** Kiểm heading và mô tả IC Đây Rồi cho R14/R25 100 chiếc/gói, C6 10 chiếc/gói, SW2/SW3 bội 10 và mua tối thiểu 20. Khay đổi sang listing riêng 3×AA. Dùng cùng một gói trở 10 kΩ cho R10/R14/R25 và cùng một thanh cho ba header. Kiểm lại câu trả lời HTTP, giá và quy cách khi đặt.
4. **Coi ERC hoặc số PASS của mô phỏng là nghiệm thu.** Giữ SIM02 RC-only FAIL và bảy case nhiệt SIM05. D35 BUILD_PASS dùng nguồn quyết định và config, phép đo ramp VIN/3V3/EN, nhiệt, backfeed và brownout trên mẫu ở T01.
5. **Link đúng trang nhưng sai giá.** Rà SKU N8R8, suffix Diodes, GCT USB4105-GF-A và JST 2P. Bảng dùng giá bậc nhỏ, bỏ listing 3P, 1206 sai footprint và các mục mua đã hết hiệu lực. URL thiếu xác nhận trực tiếp giữ bằng chứng thay thế và PROVISIONAL.

## Điểm mở và đề xuất coordinator

- STATUS/SESSION_STATE ghi BOM D35 TOOL_CHECK PASS 42 vị trí, 7 pad và dự toán có giá 25 nhóm. Cụm nối mic, PCB, adapter/gioăng và vỏ/bộ lắp chờ giá. Ghi SIM05 117/7/168, T01 NOT_RUN.
- DECISIONS có thể ghi thêm D34/D35 xuất 42 footprint với J1 JST-XH 2P, J4 ba chân và nối shield S1 về GND. Sửa chú thích shield trong sheet USB khi phát hành schematic kế tiếp, kiểm GCT và 6×6 trên mẫu.
- Xác nhận giá, số lượng tối thiểu, tồn và phí giao tại checkout. Đo break-before-make của selector, rating DC và backfeed hai chiều. Dùng T01 đóng ramp VIN/3V3/EN, brownout, quá độ AP2112, nhiệt và ngân sách ADC C07.
