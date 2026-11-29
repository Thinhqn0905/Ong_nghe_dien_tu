# Bàn giao W4-SCH-QA

## Task ID / Branch / Commit

**W4-SCH-QA**, Codex-D, nhánh `v2w/w4-sch-qa`. Baseline `1020ff453f5c76e935eed7b1648e72ac4705771f` đã có báo cáo QA và bản sửa QA01–QA02 tại `1621954`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-sch-qa.md`.

## Goal

Sửa ba lỗi trình bày QA03–QA05, xuất lại PDF main và analog, kiểm kết nối CAD và cập nhật trạng thái QA01–QA05.

## Inputs and source revisions

- Master §1–3, §12, §15–16, D15–D36, D-V2-08/09/12/15, quy cách đầu ra, quy tắc bằng chứng, handoff V1 và baseline PDF, netlist, ICD, BOM. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [QA](../review/v2_visual_qa_by_E.md) · [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)
- Datasheet cục bộ gồm GCT USB4105 tr. 1, ST DS4260 Rev. 7 tr. 1, ESP32-S3-WROOM-1/1U v1.8 tr. 11–12 Bảng 3-1, Microchip DS20001685F tr. 15 Bảng 3-1 và TI SLES177B tr. 3 bảng chân. Đã kiểm đầu tệp `%PDF` và ghi SHA-256 trong manifest kiểm source.

## Commands executed / tool versions

Python 3.10.11, KiCad 10.0.8, Poppler 24.04.0, PyMuPDF 1.28.2. Các verifier tạo run mới và lưu lệnh con, báo cáo ERC, netlist xuất lại, ca lỗi cố ý, PDF và PNG 150 dpi.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/main/verify.py --case v2_main
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/main/verify.py --case v2_main --repeat-of "$runs/20261128T192453Z_HW_SCH_v2_main"
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of "$runs/20261128T191847Z_V2-W2C_schematic"
py -3.10 hardware/schematic/main/verify.py --case rc_reset
```

`visual.py` so PDF với baseline ở 180 dpi và tạo ảnh vùng chi tiết ở tỷ lệ A4. `source_check.py` đối chiếu bản source đã chép với kết quả generator, chạy `kicad-cli sch erc --severity-all --exit-code-violations`, xuất netlist rồi gọi `check_netlist.py` cho baseline và bản xuất mới. Lệnh đầy đủ nằm trong manifest từng run.

## Artifacts and evidence paths

- Hai PDF mới, ba sheet đã sửa, ký hiệu KiCad cục bộ và generator tương ứng nằm trong source. [PDF main](../../hardware/schematic/main/main.pdf) · [PDF analog](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf) · [Bảng QA](../review/v2_visual_qa_by_E.md)
- Main V2 [lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192453Z_HW_SCH_v2_main/manifest.json>) và [lượt lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192515Z_HW_SCH_v2_main/manifest.json>). Analog [lượt đầu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191847Z_V2-W2C_schematic/manifest.json>) và [lượt lặp](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191923Z_V2-W2C_schematic/manifest.json>).
- Ảnh toàn trang, chi tiết trước/sau và ảnh tỷ lệ A4 nằm cùng manifest hình. [So PDF và ảnh](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192514Z_W4_SCH_QA_visual/manifest.json>) · [Kiểm source](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192529Z_W4_SCH_QA_source/manifest.json>) · [Hồi quy V1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191922Z_HW_SCH_rc_reset/manifest.json>)

## Results

| Hạng mục | Kết quả |
|---|---|
| QA01–QA02 | **PASS** tại `1621954`, đã kiểm lại. `ADC_L` nằm trong khung analog trang 3. Main trang 9 hiển thị reference `J7` và value `J_CART`, khớp BOM và ICD. |
| QA03, main trang 6 | **PASS**. Dây ngang từ J3 tới U5 rồi từ U5 tới cổng sheet. VBUS vào phía trên U5, GND đi xuống từ chân 2. Nhãn cục bộ ở đầu J3 giữ đồng nhất net qua hai phía của linh kiện trong KiCad. |
| QA04, analog trang 1 | **PASS**. Nhánh TP1–TP14 tăng từ 7,62 mm lên 17,78 mm trên trang A3. Dây đứng cách đầu các nhãn, gồm `AMP_OUT` và `ADC_VREF`. |
| QA05, main trang 4 | **PASS**. Kéo dài 25 chân NC của U1 thêm 3,81 mm mỗi chân, tương đương khoảng 2,69 mm sau khi thu A3 vừa A4. Đổi đường vòng `I2S_SD` để có chỗ cho cụm bên trái. Đọc được số pad và dấu NC riêng khi soi ảnh tỷ lệ A4. |
| ERC, netlist và lặp | **PASS**. ERC 0 lỗi, 0 cảnh báo cho cả hai. Main 30 net, 136 đầu chân nối, 28 NC. Analog 20 net, 93 đầu chân nối, 1 NC, 41/41 dòng BOM/footprint. Kiểm đối chiếu baseline và hai bản xuất mới đều đạt. Source tái sinh và SHA-256 của 13 PNG trang giữa hai lượt khớp. |

## Scope of evidence

`DESIGN_ASSUMPTION`. PASS áp dụng cho trình bày PDF và kiểm CAD tĩnh. Kiểm điện, ESD và phép đo phần cứng vẫn `PENDING_HARDWARE`.

## Limitations / assumptions

- Đã xem đủ 13 trang mới ở bản render 180 dpi và chi tiết ở tỷ lệ vừa A4 ngang, raster 150 dpi. Chưa in giấy. Chỉ main trang 4, 6 và analog trang 1 đổi pixel so với baseline.
- U1 trong source main V2 dùng bản sao cục bộ `Stetho:ESP32-S3-WROOM-1` từ symbol KiCad. Netlist main xuất mới đổi thư viện tham chiếu U1 và thứ tự liệt kê vài chân. Các mục kết nối, số và loại chân, value, MPN, footprint và NC khớp baseline. Hai snapshot `.net` trong Git giữ nguyên byte.

## Impact on V1 and shared interface

Hồi quy main với `--case rc_reset` đạt ERC và checker V1 (25 net). Chân J7/J1 theo ICD, MCLK GPIO8 và ngưỡng/settling/reset theo D31, D32, D35, D36 giữ nguyên. QA01–QA02 chỉ cập nhật trạng thái trong bảng review.

## Open decisions / next step

Đề xuất **D-V2-xx** (coordinator cấp số) ghi nhận bộ PDF mới làm bản tham chiếu V2 từ vòng review này, dùng bản sao ký hiệu U1 cục bộ cho trình bày và giữ ICD, BOM, pin map đang hiệu lực. Kết quả áp dụng cho schematic ở mức `DESIGN_ASSUMPTION`.

## Tự kiểm

| Cách kết quả có thể sai | Kiểm đã thực hiện |
|---|---|
| D+/D− chập, đảo cặp hoặc tách thành net khác ở U5 | Dò từng đường qua J3 và U5 trên render. Đối chiếu J3 A6/B6 và A7/B7 theo bản vẽ GCT tr. 1. Kiểm U5 1/6, 3/4, 2 GND và 5 VBUS theo sơ đồ chức năng DS4260 tr. 1. Phần net và node của main trùng baseline. |
| TP2 và TP3 đổi net, hoặc nhãn dài lấn dây/khuôn tên | Đối chiếu đường OUTA của MCP6022 tại tr. 15 Bảng 3-1 và VREF chân 1 của PCM1808 tại tr. 3 với sơ đồ con và netlist TP2/TP3. So cả 14 nhãn với dây đứng và khung trên ảnh. |
| Kéo chân NC làm sai mapping, hoặc một dấu NC chạm đường tín hiệu | Dò GPIO8/chân 12, D−/D+ chân 13/14 và GND chân 1/40/41 theo Bảng 3-1 tr. 11–12. Kiểm lại đủ số, tên, loại chân từ netlist, 25 dấu NC U1 và đường `I2S_SD` trên crop A4. |
| PDF đã cập nhật nhưng source không tái sinh hoặc ảnh các sheet khác bị đổi | Chạy lại hai verifier vào run riêng, so hash source và PNG. Kiểm PDF trong source đúng hash bản đã xem, so raster từng trang với baseline và xác nhận lại QA01–QA02. |

Các run FAIL trung gian được giữ tại `runs/`. Lượt main đầu phát hiện xung đột neo dây `I2S_SD`. Lượt kế tiếp phát hiện lệch ký hiệu thư viện khi sửa trực tiếp bản nhúng. Hai lượt kiểm source đầu dừng ở hàm đọc danh sách chân trong netlist. Các lỗi đều được xử lý trước các lượt PASS kê trên.
