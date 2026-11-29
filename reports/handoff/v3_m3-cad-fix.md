# M-W3 · Chốt CAD preview B2 và hình bàn giao

**Task ID** `M3_CAD_FIX / codex-E` · **Branch** `m3w/m3-cad-fix` · **Commit đầu vào** `6f3c21e` · **Commit nguồn dựng** `59e79c0`. Tra commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v3_m3-cad-fix.md`.

## Mục tiêu

Kiểm lại hai biên hình học M-W1, chốt B2 mặc định và giao CAD preview cùng hình dùng cho slide. Ba cấu hình thay phiên dùng một bộ có 01 INMP441 + 01 ICS-40730, một A1 và một main.

## Đầu vào

Spec §0–3, §5, §7, §13, baseline M-W0, D15–D36, D-V2-01…26, D-V3M-01…09, CAD M-W2 nominal, checker A và mô hình âm học M-W2. Tài liệu hãng và SHA-256 nằm trong manifest của từng lượt dựng. D-V3M-01 chỉ mở dual trên main revision V3. Ràng buộc D-V2-02/14 về một cartridge tiếp tục áp dụng cho main V2. Theo D-V3M-09, G0 cần số đo mẫu thật trước khi phát hành gói in. File meta nằm ở repo chính và phiên này ghi bằng chứng tại handoff. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Audit](../../mechanical/adapter/audit_baseline.md) · [Quyết định](../../decisions/DECISIONS.md) · [Chỉ mục nguồn](../../mechanical/adapter/source_references.md) · [Kiểm A](v3_m2-print-prep.md) · [Âm học](v3_m2-acoustic.md)

## Lệnh và hiện vật

Dùng FreeCAD 1.1.4/Python đi kèm cho `adapter_v3_build.py --run <run>` và `tools/independent_check.py --run <run> --out <run kiểm>`. Dùng Python 3.10 cho `adapter_v3_build.py --render <run>`. Đường dẫn lệnh và SHA-256 của đầu vào/đầu ra nằm trong các manifest dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. [Lệnh đầy đủ](../../mechanical/adapter/README.md) · [Manifest bàn giao](../../mechanical/adapter/manifest.json)

- Lượt dựng `20261129T024152Z_M3_CAD_FIX_nominal` và `20261129T024150Z_M3_CAD_FIX_repeat`, mỗi lượt có run checker hậu tố `_independent`. Lượt so sánh và đóng gói `20261129T024327Z_M3_CAD_FIX_compare`.
- [FCStd](../../mechanical/adapter/adapter.FCStd), [STEP/STL](../../mechanical/adapter/exports/preview/), [coupon](../../mechanical/adapter/coupons/), [ma trận kiểm](../../mechanical/adapter/verification_matrix.csv), [L/A/V](../../mechanical/adapter/results.json).
- Slide nền trắng 180 dpi gồm [A-D](../../mechanical/adapter/drawings/slides/ad_assembly.png), [A-A](../../mechanical/adapter/drawings/slides/aa_assembly.png), [B2](../../mechanical/adapter/drawings/slides/b2_assembly.png), [hình tách](../../mechanical/adapter/drawings/slides/b2_exploded.png), [mặt cắt hai cổng](../../mechanical/adapter/drawings/slides/b2_section.png), [kích thước](../../mechanical/adapter/drawings/slides/b2_dimensions.png) và [một main, hai bó dây](../../mechanical/adapter/drawings/slides/system_overview.png).

## Kết quả

| Hạng mục | Kết quả và điều kiện |
|---|---|
| Analog · DERIVED | M-W1: (1,90 − 1,60)/2 − 0,20 = −0,050 mm **FAIL**. Giữ sửa đổi M-W2 với lỗ carrier Ø2,05 nominal, Ø2,04 min theo CSV. Port package Ø1,60 max từ Hình 10. Dư bán kính theo biên là (2,04 − 1,60)/2 − 0,20 = **+0,020 mm**. G0 đo sau hàn và xác nhận sai số đo nằm trong dư biên. |
| Nén · DERIVED | M-W1: 100 × [1 − (0,85 + 0,25)/1,20] = **8,33% FAIL**. Giữ cữ 0,79–0,81, hốc 0,18–0,22 và gioăng dày tự do 1,23–1,27 mm. Gioăng mic: **16,26–23,62%**. Gioăng mặt ghép với khe 0,96–1,04 mm: **15,45–24,41%**. Cả hai trong cửa sổ 15–25% trên CAD. |
| Dải nhựa tại rãnh kín | 0,30 mm chỉ ở B1 revision cũ có `FaceSealID = 4,00 mm`. Dùng B1 đối chứng. Với ID 4,90 mm của revision này, nominal B1 0,75 mm, B2 1,05 mm. B2 tại góc CSV mỏng nhất 0,925 mm, chờ slicer và coupon. |
| B2 · MODEL_SIM | Giữ B2 176,107 mm³ toàn đường, B1 227,449 mm³. B2 giảm 51,342 mm³. Suy hao chung tại 100 Hz B2 −0,22…−1,65 dB và B1 −0,33…−2,30 dB. Đỉnh B2 trong mô hình cao hơn khoảng 150 Hz. |
| Dựng, export và kiểm độc lập · TOOL_CHECK | Mỗi lượt có 512 PASS, 0 FAIL, 0 BLOCKED trong checker A. 7 tổ hợp biên và 11 đối chứng lỗi được phát hiện đúng. Ma trận bàn giao có 454 PASS, giữ 20 dòng FAIL dự kiến, 1 BLOCKED và 1 PENDING_COUPON. 18 cặp STEP/STL, ΔV mesh lớn nhất 0,1652% khi làm tròn lên, sai khác bbox tối đa 0,00250 mm. |
| Lặp lại · TOOL_CHECK | Hai lượt cùng tham số, L/A/V và kết quả mở lại 120 đối tượng hình học. 18 STEP trùng phần DATA, 18 STL và 12 PNG trùng SHA-256. FCStd khác byte ở định danh tài liệu, đối tượng và bản đồ shape. Payload B-rep trong archive trùng. L/A/V và số liệu hình học nominal khớp với CAD M-W2 đã dùng trong model. |
| Biến thể B2 · CONDITIONAL | Thử rãnh 2,05 × 1,35 mm qua `--nominal-only --set B2Width=2.05 --set B2Depth=1.35`. 512 PASS kiểm độc lập nominal. Thể tích toàn đường 168,387 mm³, giảm 7,720 mm³. Cản trở in ở trần/lỗ và âm học vẫn chờ kiểm. |

Hình học biến thể ở `20261129T023816Z_M3_CAD_FIX_b2_reduced/results.json`, bằng chứng A ở run hậu tố `_independent`. Nhánh D/A có cùng L/A/V hình học nhựa. Theo đơn vị mm/mm²/mm³, vùng giao chung là 1,350 / 5,930 / 8,006. Rãnh thẳng mỗi nhánh 9,650 / 2,7675 / 26,706, khuỷu 1,975 / 3,841 / 7,587 và lỗ đứng 3,450 / 5,309 / 18,317. Coordinator có thể chạy `py -3.10 mechanical/adapter/acoustic_model/run.py --geometry <run biến thể>` và so B2 nominal. B2 mặc định giữ rãnh 2,15 × 1,45 mm theo kết quả âm học hiện có.

Giữ `20261129T014101Z_M1_CONCEPT_committed` làm baseline W1, run `20261129T013818Z_M1_CONCEPT_compression-edge` cho nén thiếu và phép tính đối chứng tại `20261129T021829Z_M2_PRINT_PREP_controls`. Ma trận hiện tại chạy lại các guard `W1_port_A`, `W1_port_A_datasheet`, `W1_low_compression`. Lượt STL miền khí lỗi ở `20261129T021241Z_M2_CAD_integration` vẫn lưu riêng.

## Phạm vi bằng chứng và giới hạn

MG2 **CAD_PREVIEW_READY** cho hình học mô hình và file export. MG4 **PENDING_HARDWARE**, MG5 **PENDING_COUPON**, MG6 **BLOCKED**. G0 đo riêng mối package→carrier và carrier→hốc, mặt tỳ 360°, độ phẳng, chiều dày silicone theo lô, độ sâu hốc và chiều cao cữ. Kiểm nén và rò từng port qua ≥3 lượt ép–nhả với coupon seat/clamp. Nếu nén thiếu, đo khe khi cữ chạm, hiệu chỉnh cữ/hốc hoặc chọn dải dày gioăng dựa trên số đo rồi thử lại. Các dải CSV hẹp là tiêu chí thử PROVISIONAL. Fit PVC, thao tác phích, độ bền và độ kín còn phụ thuộc mẫu thật. Hình hệ thống dùng đường dây minh họa, bao main PROVISIONAL và A1 chờ outline thật.

## Ảnh hưởng V2

Legacy V2 tiếp tục dùng quy trình một cartridge, ngắt nguồn và chờ xả khi thay. Main revision V3 dùng hai DIN riêng theo ICD. Giữ hồi quy single qua UART và dual raw qua USB theo quyết định owner. Gói này chỉ cập nhật CAD preview V3 và hình.

## Câu hỏi cho owner

Chưa phát sinh quyết định chi phí, đổi linh kiện chính hoặc đổi phạm vi.

## Đề xuất quyết định D-V3M-xx

Coordinator cấp ID nếu ghi vào sổ quyết định. Ghi B2 chữ T là cấu hình B mặc định của CAD preview, giữ B1 làm đối chứng. Dùng các biên analog và nén làm tiêu chí theo dõi G0/coupon. Biến thể rãnh hẹp là dữ liệu cho mô hình.

## Tự kiểm

| Đối chiếu | Phép kiểm |
|---|---|
| §0–3, §5 · sai số lượng mic hoặc thêm main | Kiểm ba nhóm lắp thay thế dùng App::Link tới đúng hai nguồn mic và hai gá, một main minh họa, hai bó riêng theo ICD. |
| §3, §7 · nhầm khẩu độ hãng | DS-000139 Rev.1.1 tr.11 Hình 8 lỗ PCB khuyến nghị Ø2 và tr.13 Hình 10 port Ø1,50 với dung sai chung ±0,10. DS-INMP441-00 Rev.1.1 tr.17 Hình 14 lỗ PCB Ø0,5–1,0 và tr.19 Hình 16 package Ø0,225–0,275. Kiểm biên từng cặp, kết nối port trong B-rep và negative control lệch. |
| §7 · nhầm cữ và hốc gây sai nén | Cộng chiều cao cữ và độ sâu hốc để lấy khe gioăng mic. Khe mặt ghép lấy riêng theo độ sâu rãnh. Dùng các góc `csv_extrema` và hai đối chứng nén thiếu/quá nén. |
| §3, §7 · dùng nhầm shaft hoặc kích thước phích | IFU FT-801 tr.1 chỉ nêu ID PVC 4 mm. JST eXH tr.1/4/5 cho pitch 2,50 và bề rộng housing/header 6P và 8P. Sweep và đối chứng cấn hai bó, cản hành trình rút. |
| §7 · nhầm STL kín là kín khí hoặc mm bị scale | Builder import lại FCStd và STEP, kiểm bbox, thể tích, topo và tự giao STL. Checker A đọc riêng STEP/STL. Hai gate vật lý vẫn chờ mẫu. |
| §7, §13 · hình bị cắt, biên biến đổi giữa hai lần dựng | Lượt hình đầu bị sai thứ tự che khuất giữa các mặt tam giác. Đã sửa phép chiếu theo chiều sâu và xem từng PNG bản cuối, gồm bản cắt toàn B2, hai hình phóng cổng và hình main. Kiểm SHA-256 12 PNG với bản đã xem, khoảng đệm mép và dpi. Đối chiếu hình học, STEP, STL và kết quả checker giữa hai run. |
