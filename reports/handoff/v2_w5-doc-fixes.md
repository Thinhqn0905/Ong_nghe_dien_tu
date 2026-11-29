# Bàn giao w5-doc-fixes

## Task ID / Branch / Commit

`V2-W5DOCFIX` · `v2w/w5-doc-fixes` · baseline `a456b0e`. Revision bàn giao là commit chứa báo cáo này (`git log -1 -- reports/handoff/v2_w5-doc-fixes.md`).

## Mục tiêu

Đồng bộ hướng dẫn lắp J_CART↔J1, BOM và trạng thái schematic A1 theo F01/F05–F07. Truy nguồn preset brownout danh định trong ICD theo audit #34.

## Đầu vào và revision nguồn

- [Master §1–3, §13, §15–16](../../docs/design/MASTER_PROMPT_V2.md), [D15–D36 và D-V2-08–11](../../decisions/DECISIONS.md), [review D, baseline `a153f2b`](../review/v2_hw_review_by_D.md).
- A1 đã merge, source sửa dây `2194f65`. Đối chiếu [bảng J1](../../docs/design/afe/reference_netlist.md#giao-diện-j1-theo-icd-08-và-d-v2-09), [netlist KiCad](../../hardware/schematic/cartridge_a1/cartridge_a1.net), [BOM A1](../../docs/design/afe/bom_analog.csv) và [kết quả ERC](../../hardware/schematic/cartridge_a1/verification.json).
- Datasheet ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Dùng `PCM1808_SLES177B.pdf`, `ICS-40730_DS-000139_Rev1.1.pdf` và `JST_XH_eXH.pdf`. SDK cài tại `E:/Espressif/esp-idf-v6.1.1`. `components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power` dòng 33–34 định nghĩa mức 3 là 2,98 V. [sdkconfig.defaults, dòng 6–8](../../firmware/capture_i2s/sdkconfig.defaults#L6-L8)

## Lệnh và phiên bản công cụ

- `py -3.10 reports/handoff/check_w5_handoff.py doc_fixes` và `py -3.10 reports/handoff/check_w5_handoff.py doc_fixes_replay`, với `PYTHONIOENCODING=utf-8`. Công cụ Python 3.10.11, kết quả trong `checks.json` và `manifest.json` ở hai run `*_W5_HANDOFF_doc_fixes*` trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`.
- Quét `rg -ni 'dây chuyển|khác J_CART|PENDING_SCH|ong_nghe_wt' hardware/handoff hardware/breadboard` và `git diff --check`. Đọc nhánh của C bằng `git log -1 v2w/w2-main-v2 --oneline`.
- Bản render và lệnh Python lưu cùng `manifest.json` ở run `*_V2-W5DOCFIX_render`. Dùng Markdown 3.8.2, Playwright 1.65.2, PyMuPDF 1.28.2, Edge và PNG 130 dpi.

## Hiện vật và bằng chứng

- [ICD 08](../../hardware/handoff/08_pin_map_icd.md), [kiến trúc](../../hardware/handoff/02_architecture.md), [mạch tham khảo](../../hardware/handoff/reference_circuits.md), [chỉ mục](../../hardware/handoff/README.md) và [BOM 07](../../hardware/handoff/07_bom.csv).
- [Đấu dây bench](../../hardware/breadboard/wiring.md), [BOM thử](../../hardware/breadboard/bom_thu.md), [điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) và [checklist phát hành](../../hardware/handoff/15_release_checklist.md).

## Kết quả và tự kiểm

| Mục | Đối chiếu | Kết quả và sai lệch đã kiểm |
|---|---|---|
| F01 · Master §3, §13, D-V2-09 | ICD, bảng J1, sơ đồ A1 tr. 1 và XML đủ chân 1–8. JST eXH tr. 3–5 ghi số circuit và dấu chân 1. PCM1808 SLES177B tr. 4 §6.1 giới hạn BCK ở VDD + 0,3 V và dưới 4 V. | 1–8 là 3V3_CART, GND_PWR, BCLK, WS, GND_IO, DIN, MCLK, 5V_ANA. Kiểm nguy cơ soi phích ngược, nhầm hai rail và nhầm tên DIN/ADC_DOUT. ICD và wiring có khung cảnh báo continuity/cách ly khi tắt nguồn, đo cả 8 hốc ở fixture khi cartridge rời, rồi tắt lại trước khi lắp. Phần nguồn ngoài phạm vi còn chờ đồng bộ theo đề xuất bên dưới. |
| F05 · Master §13, D-V2-08 | DS-000139 Rev. 1.1 tr. 9 về ghép AC. SLES177B tr. 19 Hình 26 và tr. 21 §10.1.4 về bypass nguồn/VREF. Kiểm footprint và pin C10/C12/C14 trong BOM và XML A1. | C2/C7 không phân cực và có tiêu chí C hiệu dụng tại bias. Kiểm nguy cơ lấy trị số danh định thay C hiệu dụng hoặc lắp ngược C10/C12/C14. C6 0603 C0G theo baseline, film cần footprint phù hợp. |
| F06 · Master §13 | JST eXH tr. 1, 3–5 và BOM A1 J1. | Kiểm nguy cơ thiếu một đầu dây. Hàn trực tiếp phía A1 cần 1 header, 1 housing, 8 terminal. Header hai đầu tổng 2 header, 2 housing, 16 terminal. |
| F07 / F04 · Master §13, §16 | [PDF A1](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf), XML và ERC trong repo. | Kiểm nguy cơ nhầm source cartridge với main. A1 `CONDITIONAL`, ERC 0 lỗi/0 cảnh báo, 17 net có kết nối và 1 chân NC. Main V2 schematic đang làm (F04). |
| #34 · D35 | ESP32-S3 Kconfig power dòng 33–34 và `sdkconfig.defaults` dòng 6–8. | Kiểm nhầm mức cấu hình với ngưỡng silicon. Mức 3 tương ứng 2,98 V danh định, ngưỡng mẫu `PENDING_HARDWARE`. |

Hai lượt kiểm tự động trả kết quả giống nhau, gồm 313 liên kết nội bộ và tám đối chiếu. Quét từ khóa cũ trong hai thư mục tài liệu phần cứng không có kết quả. Đã xem từng trang render của Markdown sửa đổi, các dòng BOM analog/J_CART và bốn trang PDF KiCad A1. Đối chiếu khung cảnh báo, đủ tám hàng pinout, cực tụ, sơ đồ chữ và độ đọc của các bảng.

## Phạm vi bằng chứng và giới hạn

`CONDITIONAL`. Kiểm tài liệu, cấu hình nguồn và file KiCad đã có. Procurement tụ/harness, kiểm vật lý continuity/rail, threshold brownout silicon, controller nguồn analog và capture thật giữ các gate tương ứng. Điện dung tại bias cần đường cong của MPN thực. F02 vẫn mở vì netlist bare nối cứng 000, còn phương án 10 kΩ chờ quyết định C/E. Giữ ca FAIL ramp 50 ms và các ca clipping theo hồ sơ đang có.

## Ảnh hưởng V1 và giao diện chung

J2 sáu chân của digital V1 dùng bảng riêng trong ICD. Thứ tự tám circuit V2 lấy theo netlist A1 đã merge. D31/D32/D35/D36 tiếp tục áp dụng cho baseline V1 với 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V và RC EN + brownout nội. Supervisor rời là HISTORY.

## Quyết định mở và bước kế tiếp

**Đề xuất D-V2-14 (số tạm, coordinator cấp khi ghi).** Áp dụng duy nhất bảng circuit 1:1 ICD 08 cho J_CART/J1 hiện hành. Duyệt BOM harness theo đúng biến thể đang lắp. Trước khi cho cartridge nhận điện, ghi kết quả continuity, cách ly rail và điện áp từng hốc vào phiếu bench. Giữ nguồn pin analog, ngưỡng silicon và kết quả đo phần cứng ở `PENDING_HARDWARE`.

**Đề xuất cho default tại [power_tree.md](../../docs/design/power/power_tree.md).** Thay đoạn dẫn `4913e8d` bằng nội dung sau: “J_CART main và J1 A1 nối 1:1 theo số circuit của ICD 08. Chân 1 là 3V3_CART, 2/5 là GND, 3 là BCLK, 4 là WS, 6 là DIN từ ADC_DOUT, 7 là MCLK (GPIO8), 8 là 5V_ANA cấp PCM1808 VCC chân 3 và MCP6022 VDD chân 8. Digital bỏ cos tại 7/8. Kiểm continuity và cách ly khi tắt nguồn, kiểm điện áp từng hốc khi cartridge rời. 5 V chỉ ở chân 8. Dùng bảng J2 riêng cho fixture digital V1.” Dẫn bảng J1 và netlist KiCad đã merge. Giữ F01 ở cấp tích hợp đến khi đoạn nguồn được đồng bộ.

**F04.** Kiểm nhánh `v2w/w2-main-v2` tại `a9b17cd`. Schematic main V2 đang làm (F04). Khi C bàn giao source, cập nhật link rồi kiểm pin và rail ở fixture thực tế.
