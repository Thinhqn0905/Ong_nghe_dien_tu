# M-W2 · CAD và kiểm hình học FT-801 V3

**Task ID** `M2_CAD / m2-cad` · **Branch** `m3w/m2-cad` · **Commit nguồn CAD** `b5b77d9463a8a2cfbbe9052cf8b8c9d8429133b1` · **Baseline** `1acc26e`.

## Mục tiêu

Dựng A-D, A-A và B từ M-W1 cho cùng một main PCB revision. Dùng B2 theo D-V3M-04, giữ B1 để W3 đối chứng. Tái dùng hai gá và chính 01 INMP441 + 01 ICS-40730 theo D-V3M-05.

## Đầu vào

- Spec §0–3, §7, §13; [audit M-W0](../../mechanical/adapter/audit_baseline.md), [task graph](../../mechanical/adapter/task_graph.md), [quyết định V3](../../mechanical/adapter/design_decisions.md) và [D15–D36, D-V2-01…26, D-V3M-01…09](../../decisions/DECISIONS.md). M-W1 chọn B1 trước D-V3M-04. Gói này theo quyết định owner trong repo.
- Đế barb, hai kẹp, proxy carrier, ê-cu/vít và các guard từ M-W1/V2. Dùng [dual ICD](../../docs/design/electrical/dual_icd.md) cho phân bổ JST XH. Kích thước thật, G0, outline main và A1 đang chờ.
- Đọc tám trang PDF local, kiểm chữ ký `%PDF`. SHA-256, link phiên bản gốc và ảnh từng trang ở `runs/20261129T021130Z_M2_CAD_source_review/`. INMP441 DS-INMP441-00 Rev.1.1 tr.17/19; ICS-40730 DS-000139 Rev.1.1 tr.11/13; FT-801 IFU tr.1; JST eXH tr.1/4/5. [FT-801](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf) · [INMP441](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [ICS-40730](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf) · [JST eXH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf)

## Lệnh

Chạy từ worktree theo [README](../../mechanical/adapter/README.md). FreeCAD 1.1.4 / Python 3.11 dựng bằng `adapter_v3_build.py --run <run>`. Python 3.10 / Matplotlib dựng hình bằng `adapter_v3_build.py --render <run>`. Run gốc và lặp là `20261129T022008Z_M2_CAD_nominal` và `20261129T022008Z_M2_CAD_repeat` dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Cross-check dùng Python 3.10, chạy `crosscheck.py <run gốc> <run lặp> <worktree>` trong `20261129T022114Z_M2_CAD_crosscheck`. Bước đóng gói thêm 40 dòng DERIVED cho thành/độ nén từ kết quả hai run vào ma trận.

## Hiện vật

- [FCStd](../../mechanical/adapter/adapter.FCStd) và [tham số](../../mechanical/adapter/parameters.csv). Trong `Configurations`, bật một assembly. B1 có nhóm đối chứng. Hai gá dùng App::Link tới cùng chi tiết nguồn ở A và B.
- [STEP/STL preview](../../mechanical/adapter/exports/preview/), [coupon](../../mechanical/adapter/coupons/), [hình](../../mechanical/adapter/drawings/), [hướng dẫn lắp](../../mechanical/adapter/assembly_guide.md).
- [Ma trận kiểm](../../mechanical/adapter/verification_matrix.csv), [manifest và SHA-256](../../mechanical/adapter/manifest.json), [L/A/V cho codex-B](../../mechanical/adapter/results.json) và [bảng B1/B2](../../mechanical/adapter/concept_tradeoff.md).

## Kết quả

| Hạng mục | Kết quả |
|---|---|
| B2 | Tại mặt ghép, đế đóng hai rãnh mở 2,15 × 1,45 mm. Mỗi lỗ đứng Ø2,60 × 3,35 mm tới đáy seat. Hai nhánh nhựa nominal cùng L/A 4,225 mm⁻¹, với carrier/package lần lượt thành khoảng 12,66/5,01 mm⁻¹. |
| Thể tích CAD, DERIVED | A-D 68,766 mm³; A-A 73,672 mm³; B1/B2 toàn đường 227,449/176,107 mm³. Riêng manifold B2 giảm từ 172,287 xuống 120,945 mm³ (29,8%). |
| Sửa biên W1 | Lỗ carrier A Ø2,05 danh định, min Ø2,04. Với package Ø1,60 max, ngân sách lệch 0,20 mm cho dư +0,020 mm. Gioăng mic ở biên mới 16,26–23,62%; vòng ghép 15,45–24,41%. Thành barb biên 0,850 mm với hai đường đùn tổng 0,840 mm. |
| Chặn nhánh | Blank ở hai vị trí, mỗi nhánh cụt 23,944 mm³ đến mặt bịt. Giữ hai mic lắp trong B khi chỉ đổi stream. Guard phân biệt inlet còn thông D và A bị chắn trong ca cố ý bịt A. |
| Geometry và export | 120 đối tượng B-rep kiểm lại sau mở FCStd, 18 cặp STEP/STL. Tất cả STL kín, manifold và qua kiểm tự giao. Cross-check độc lập cho sai khác thể tích lớn nhất 0,166% và bbox 0,00250 mm. |
| Sweep và lỗi cố ý | 7 tổ hợp biên qua guard. Phát hiện cả 11 ca lỗi/chạy lại ca W1. Ma trận có 448 dòng PASS, giữ 20 dòng FAIL dự kiến, 1 BLOCKED và 1 PENDING_COUPON. |
| Rerun và gate | `results.json`, ma trận đầu ra của builder, dữ liệu render và 5 PNG trùng SHA-256. 18 STL trùng byte, 18 STEP trùng phần DATA. Hai FCStd khác byte, B-rep đọc lại có cùng thể tích, bbox và số solid. MG2 **CAD_PREVIEW_READY**. |

## Phạm vi bằng chứng

TOOL_CHECK kiểm B-rep, sự thông ở bao dịch tâm, giao chi tiết, vùng rút phích proxy, và in/export hình học. DERIVED cho L/A/V và các phép tính biên. Dung sai là cửa sổ PROVISIONAL để thử. W3 dùng dữ liệu cho quyết định âm học; G0 và các gate vật lý giữ PENDING_HARDWARE/PENDING_COUPON. Bố trí thật A1, main và housing hệ thống BLOCKED do thiếu outline/tọa độ.

## Giới hạn

- Sweep dịch tâm theo hai hướng X và đường chéo, với các tổ hợp biên theo chức năng; công thức biên cho khẩu độ tròn đối xứng. Sai góc, độ cong, nhám, pad/hàn, nở ngang theo lực và lão hóa gioăng cần đo. Kẹp có cữ cứng; mô-men, độ bền, độ dịch khi siết và lực trên PCB cần coupon. Dùng dấu hoặc jig căn theo carrier thật.
- Bao dây, bán kính và đoạn rút là vùng hình học dự trù. Contour pin, terminal, lò xo/dây thật và vị trí main chưa có. Hai bao A1/connector chỉ giữ chỗ, đoạn analog thực và chất lượng tín hiệu chờ kỹ sư xác nhận.
- Rãnh mở cho phép soi và gỡ ba via. Khả năng bắc cầu, oval bore, kín khí và cắm/rút PVC chờ slicer và coupon. Miền khí lý tưởng bỏ khe quanh seal, PVC tự do, tải màng/shaft và khoang package.

## Ảnh hưởng V2

Giữ top/cartridge V2 và dây V2 nguyên đường dẫn. D-V3M-01 mở hai DIN riêng trên main revision V3. D-V2-02/14 vẫn áp dụng với main V2 và cấm ghép SD/DOUT hoặc thay cartridge đang cấp nguồn. BCLK/WS và MCLK GPIO8 theo D-V3M-07; thao tác cấp nguồn và ngắt nguồn theo D-V2-15/25/26. CAD dùng một main, USB/UART theo D-V3M-08 và không đổi sơ đồ điện, chestpiece hay PCB.

## Câu hỏi cho owner

Chưa phát sinh quyết định chi phí, đổi linh kiện chính hoặc đổi phạm vi theo D-V3M-09. Tiếp tục B2 PROVISIONAL và giữ B1 để W3 so sánh.

## Đề xuất quyết định D-V3M-xx

Coordinator cấp ID nếu cần ghi cửa sổ nghiệm thu mẫu. Giữ T rãnh mở và cặp gá chung trong preview. Chờ W3, G0 và coupon để chốt B1/B2, bore barb, công nghệ in và dung sai lắp.

## Tự kiểm

| Dòng đối chiếu | Cách kiểm và khả năng sai |
|---|---|
| §0–3, §7 · đúng hai mic và cùng gá | Đối chiếu App::Link và mã nguồn trong ba cấu hình. PCB/package proxy là cùng hai reference. Xem cả ba hình tách. |
| §3, §7 · nhầm kích thước/dung sai port | INMP441 tr.17, Hình 14 và tr.19, Hình 16, port Ø0,225–0,275 và khuyến nghị lỗ PCB Ø0,5–1,0. Analog tr.11, Hình 8 và tr.13, Hình 10, port Ø1,5 và dung sai chung ±0,10; khuyến nghị lỗ PCB Ø2. Giữ FAIL W1 −0,025 mm theo giả định cũ, đồng thời lưu FAIL −0,050 mm khi dùng Ø1,60 và lỗ cũ. |
| §7 · bị che/mất nén ở biên | Tính trực tiếp biên 1 − khe/dày và đối chiếu ca B-rep dịch tâm. Giữ nén thiếu W1 8,33%, quá nén, gasket che, lệch port và chặn nhánh B. Cắt Boolean từ hình học lắp, kiểm điểm đến ở mỗi port. |
| §7 · lỗ/thành mỏng hoặc sai lượng khí | IFU tr.1 cho PVC danh nghĩa Ø4 trong. Thành tip (3,80 − 2,10)/2 = 0,850 mm. Coupon Ø2,60 là đối chứng FAIL thành. Kiểm lại A-D/A-A bằng thể tích trụ, B1 bằng công thức obround, B2 bằng mặt cắt 2,15 × 1,45. Đối chiếu tổng V từng lát với V B-rep. |
| §7 · hai bó dây, hở phích và lẫn fit | JST eXH tr.1 và bảng housing/header tr.4/5. Kiểm keep-out của cả hai bó trong B và ca cùng một đường bị cấn; chặn giả lập hành trình rút. Trừ vùng ren pilot chủ ý, giữ guard giao thể tích. |
| §7 · mesh sai đơn vị, hở hoặc tự giao | So STEP import lại theo thể tích, bbox và số solid. So STL theo bbox mm, thể tích, manifold, self-intersection. Cross-check độc lập bằng cặp cạnh có hướng và tích phân thể tích trên facet. |
| §7, §13 · hình bị cắt hoặc kết quả đổi qua lần chạy | Mở năm hình, rà các port, hình chiếu kích thước và từng coupon. Bản thử có hình tách cắt mất mép đế, hình khí B cắt port D. Đã nới khung và render lại. Hai run cuối cùng và đối chiếu nằm trong manifest. |

Các run phát triển trong `runs/` được giữ nguyên. `20261129T021241Z_M2_CAD_integration` giữ FAIL mesh miền khí ở bước góc 0,10 rad và ca lệch cố ý chưa đủ lớn. `20261129T021623Z_M2_CAD_integration2` đã qua geometry; lần render dùng script đang sửa, thiếu trường hình B1. Hai run gói cuối dùng cùng commit nguồn và cùng entry point.
