# Bàn giao sửa hình V2 · QA06–QA14

## Task ID / Branch / Commit

`V2_FIG_FIX / w5-fig-fix` · `v2w/w5-fig-fix` · commit hình và script `9a2d61a1e34437f10d8f28b86140f6240e584cb8` · baseline `47a1daac59cfdbee6e8bc7bc4f255e067ce506cc`.

## Goal

Sửa trình bày 14 đầu ra thuộc chín phát hiện QA06–QA14 từ các script sinh hình. Giữ dữ liệu đầu vào, kết quả mô phỏng và hình học CAD của bản tham chiếu. [Bảng QA](../review/v2_visual_qa_by_E.md)

## Inputs and source revisions

- Master Prompt §1–3, §6.2–6.4, §7, §9.2, §13, §15–16, hợp đồng đầu ra, D15–D36 và D-V2-08. [Master Prompt](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md)
- ICS-40730 DS-000139 Rev. 1.1, tr. 6 Hình 2/Bảng 4, tr. 7 Hình 3, tr. 11 Hình 8–9, tr. 13 Hình 10–11. INMP441 DS-INMP441-00 Rev. 1.1, tr. 17 Hình 14 và tr. 18. PCM1808 SLES177B, tr. 4 mục 6.3 và tr. 19 Hình 26/Bảng 4. FT-801 Matsuyoshi tr. 1, mục ống Y bằng PVC. Dùng bản PDF local vừa kiểm chữ ký và SHA256, lưu đường dẫn và hash trong manifest. [Nguồn AFE](../../docs/design/afe/sources.json) · [Nguồn cơ khí](v2_w2-cad-connector.md)
- Baseline ảnh từ run `20261128T190959Z_V2_VISUAL_QA_review`. Dữ liệu AFE so với `20261128T173812Z_ANA_SIM_release2`. CAD so với `20261128T161533Z_ADAPTERV1_barb5` và `20261128T174618Z_W2-CAD_nominal`. Footprint KiCad ICS-40730 vẽ theo land pattern PROVISIONAL của repository.

## Commands executed / tool versions

Chạy từ gốc worktree, đặt `PYTHONIOENCODING=utf-8`. Dùng `$run` và `$repeat` là hai thư mục lượt chạy mới dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Tên `$label` của hai lượt AFE lần lượt là `w5_fig_fix_verified_a` và `w5_fig_fix_verified_b`. Lượt chính đặt tên đầu ra footprint là `footprint_final.png`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
py -3.10 docs/design/afe/render_mic_footprint.py "$run/mic-footprint.png"
& $fc mechanical/adapter_v1_build.py --run "$run/cad1"
py -3.10 mechanical/adapter_v1_build.py --render "$run/cad1"
& $fc mechanical/adapter_v2_build.py --run "$run/cad2"
py -3.10 mechanical/adapter_v2_build.py --render "$run/cad2"
py -3.10 simulation/python/ana_dsp/digitize.py --output-dir "$run/dsp"
py -3.10 simulation/python/afe/run.py --label $label
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/regress.ps1
py -3.10 simulation/python/xcheck_afe/compare_c1.py --case replay
py -3.10 "$run/audit_figures.py" $repeat --verify-package
```

Python 3.10.11, Matplotlib 3.10.8, KiCad 10.0.8, FreeCAD 1.1.4. Phiên bản LTspice, thư viện và lệnh thực thi chi tiết có trong manifest run con. Dùng PyMuPDF render trang PDF ở 180 dpi. Script đối chiếu trong run chính đọc log của hai lượt để tìm manifest con.

## Artifacts and evidence paths

- [Manifest chính](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191750Z_V2_FIG_FIX/manifest.json) · [manifest lặp](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191958Z_V2_FIG_FIX_repeat/manifest.json). Mỗi run có 14 cặp crop trong `crop/before/` và `crop/after/`, kèm SHA256 và đường dẫn tới render đầy đủ.
- [Preview footprint QA06](../../docs/design/afe/mic-footprint.png) · [mặt cắt V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/cross_section.png) · [V2 ICS-40730](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_ics40730_section.png) · [V2 INMP441](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_inmp441_section.png) · [Fig. 3 PNG](../../docs/design/dsp/ics40730_fig3.png) · [Fig. 3 PDF](../../docs/design/dsp/ics40730_fig3.pdf) · [manifest đóng gói AFE](../../simulation/ltspice/analog/evidence/package_manifest.json).

## Results

- **PASS về trình bày và đối chiếu SHA256.** 14/14 hình/PDF trùng byte giữa hai lượt. 103/103 tệp dữ liệu SIM (CSV và JSON ca/timing/budget), 5/5 tệp dữ liệu CAD và CSV Fig. 3 trùng byte với baseline. Sáu PNG ngoài nhóm phát hiện sinh từ cùng entry point cũng trùng byte. Ảnh AFE trong gói dùng SHA256 mới ở `package_manifest.json`. Manifest và SHA của run lịch sử tiếp tục ghi bản render lịch sử.
- **CONDITIONAL về mô phỏng AFE.** `ANA_SIM04_045` và `ANA_SIM04_046` vẫn FAIL tại 110 dB SPL, 1 kHz, lần lượt G = 20 và G = 40. Mốc 1,5 V đỉnh theo 3 Vpp ở VCC = 5 V. Các mốc settling vẽ theo đúng mẫu cuối vượt ±10 mV trong CSV.
- **PASS đối chiếu Gate C1.** 59/59 mục trong manifest đóng gói khớp SHA256. `compare_c1.py` báo 0 sai lệch trên 8.492 dòng. [Manifest C1 replay](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T192709Z_V2_W2_C1_replay/manifest.json)
- **PASS regression V2.** `scripts/regress.ps1` thoát 0 với 11/11 bước đạt. Hai bài kiểm pin đều 54/54. Hai ảnh mặt cắt V2 sinh trong chính lượt regression khớp SHA256 với hai ảnh bàn giao. [Manifest regression](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191909Z_REGRESS_V2/manifest.json)

## Scope of evidence

`TOOL_CHECK` cho kiểm bản vẽ, tái lập và toàn vẹn đầu ra. Mức của nội dung nguồn là `DESIGN_ASSUMPTION` cho CAD/footprint và `MODEL_SIM` cho AFE/HPF. Đường ICS-40730 số hóa dùng đường typical của datasheet. Kiểm kích thước và đáp ứng phần cứng ở mức `PENDING_HARDWARE`.

## Limitations / assumptions

- QA06 sử dụng bản preview tài liệu sinh từ file KiCad ở chế độ đọc. QA01–QA05 thuộc gói schematic của Codex-D. Thứ tự pad được đối chiếu với datasheet khi xoay hình 90° theo chiều kim đồng hồ. Marking, dung sai lắp và hướng footprint trên mẫu thật chờ kiểm.
- Ảnh mô phỏng dùng biên độ, tải và offset theo ma trận ca gốc. Dải settling ±10 mV là mục tiêu mô hình. Full-scale ADC là mốc danh định từ datasheet trong điều kiện VCC = 5 V.

## Impact on V1 and shared interface

Mặt cắt V1 dùng cùng dữ liệu FreeCAD và thông số lắp. Gói sửa hình giữ nguyên hình học, chân kết nối, sơ đồ, cấu hình firmware và ma trận ca của hai nhánh. Áp dụng D31/D32/D35/D36 khi đọc bằng chứng regression.

## Open decisions / next step

Đề xuất **D-V2-xx** dùng bộ hình QA06–QA14 cho tài liệu bàn giao, nhận preview footprint có chú thích tại `docs/design/afe/mic-footprint.png` và truy vết SHA hình AFE hiện hành qua trường `presentation` của package manifest. Giữ các trạng thái `CONDITIONAL` và `PENDING_HARDWARE` ở các gate tương ứng. Coordinator chốt số quyết định và hợp nhất sau review.

## Tự kiểm

| ID | Mục đặc tả / nguồn đối chiếu | Điểm đã xem và kiểm |
|---|---|---|
| QA06 | §9.2, §13 mục 10, DS-000139 tr. 6 Hình 2/Bảng 4, tr. 11 Hình 8–9, tr. 13 Hình 11 | PROVISIONAL, hướng nhìn F.Cu, pad 1 VDD / 2 OUT+ / 3 OUT− / 4 GND, dấu 1 và lỗ âm tách biệt. |
| QA07 | §9.2, DS-000139 tr. 11/13 và DS-INMP441-00 tr. 17 Hình 14, tr. 18 | Cả hai panel có PROVISIONAL, hộp chữ nền trắng và nét viền mũi tên. Kiểm điểm đích bằng tam giác mặt cắt CAD cho gioăng, lỗ PCB và cổng âm mic. |
| QA08 | §9.2, FT-801 tr. 1 mục ống Y bằng PVC và lát cắt FreeCAD V1 | Mũi tên chạm thành PVC xám, kiểm điểm đích nằm trong vật liệu và tâm nằm ngoài tiết diện PVC. |
| QA09 | §7 ANA_DSP01/AB_DSP02, DS-000139 tr. 7 Hình 3 | Vùng 20–60 Hz có nhãn và hai tick biên ở cả PNG và PDF một trang. Đường số hóa giữ chuẩn 100 Hz khi vẽ và điểm CSV giữ nguyên. |
| QA10 | §6.4 ANA_SIM01/05, SLES177B tr. 4 mục 6.3, `cases.json` | SIM01 có ba tick VCC 4,5/5/5,5 V. SIM05 ghi đủ nhiệt độ, Cin = Cout và offset theo từng cột của 12 ca khảo sát. |
| QA11 | §6.2/§6.4 ANA_SIM04, SLES177B tr. 4 mục 6.3 và tr. 19 Hình 26/Bảng 4 | Dạng sóng điện áp vào ADC quanh 2,5 V. Gain, kích thích và tần số truy vết theo legend và panel đỉnh. Hai ca vượt ngưỡng ghi chung một nhãn. |
| QA12 | §6.4 ANA_SIM04, SLES177B tr. 19 chú thích Hình 26, `settle_10mv_absolute_time` | Hai mức đích 0 V và 2,5 V, xem toàn dải và lát phóng theo mV. Mẫu cuối ngoài dải ±10 mV của mô hình lần lượt ở 0,2986 s và 2,2909 s. |
| QA13 | §6.4 ANA_SIM06/07, `cases.json` | Legend đặt trên waveform, đơn vị của tải nF/µF và nguồn/Vref mVpk. SIM07 có tám tần số, gain và đơn vị trục. |
| QA14 | §6.2, SLES177B tr. 19 chú thích Hình 26, `budget_summary.json` | Panel dưới ghi G = 10, vạch 20 Hz và tiêu chí phần điện ≥ −1 dB so 100 Hz. |

Các sai lệch có thể xảy ra đã kiểm gồm đảo hướng nhìn hoặc tráo pad 1/2 (đối chiếu Hình 2/Bảng 4), mũi tên trúng tâm ống hoặc nhầm lớp trong V2 (kiểm tam giác mặt cắt), nhầm Vpp với V đỉnh (đối chiếu SLES177B và ca FAIL), cùng khả năng đổi số liệu hoặc đổi trạng thái khi render lại (đối chiếu SHA dữ liệu và đọc các hàng FAIL). Lượt xem đầu còn nhãn hai đỉnh SIM04 chồng nhau. Lượt cập nhật tiếp theo gặp khóa riêng của hình tải bước và được giữ trong run lỗi. Hai lượt xác nhận dùng lối xử lý đã sửa, xem lại từng hình và trang PDF trước khi bàn giao.
