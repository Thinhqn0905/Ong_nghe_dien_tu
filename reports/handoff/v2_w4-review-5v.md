# Bàn giao V2 · w4-review-5v

## Task ID / Branch / Commit

`w4-review-5v` · profile `codex-D` · branch `v2w/w4-review-5v` · baseline `86d2d5838d7c2b8e546b7678cf0e9d0d9d1c076f`. Deck của C được merge tại `248ce00`. Lấy SHA commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w4-review-5v.md`.

## Goal

Review độc lập PWR_SIM05V_01–04 về topology J6/F1/Q2 và A1, giá trị và giới hạn mô hình, cùng ba kết luận về F1 mới, F1 cũ và cắm ngược khi tụ còn điện.

## Inputs and source revisions

- Master §1–3, §10, §12, §15–16, quy cách đầu ra và hồ sơ C. Quyết định liên quan D-V2-10/12/15/16/18/21/22/24/25, đối chiếu V1 theo D15–D36. Đọc quy tắc phiên và evidence từ repo chính. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Quyết định](../../decisions/DECISIONS.md) · [Output contract](../../docs/02_output_contract.md) · [Bàn giao C](v2_w2-pwr-5v-sim.md)
- Source KiCad Main V2 và A1 tại baseline, BOM A1 và MAIN_F1, deck/model và runner của C. D-V2-22 đã áp C10 10 µF/16 V qua `8525bf3`. [Main V2](../../hardware/schematic/main/main.kicad_sch) · [A1](../../hardware/schematic/cartridge_a1/cartridge_a1.kicad_sch) · [BOM](../../hardware/handoff/07_bom.csv) · [Model](../../simulation/ltspice/power_v2/j6_5v_behavioral.inc)
- Năm PDF hãng dùng bản lưu tại `references/datasheets/` trong repo chính. Kiểm chữ ký `%PDF-`, SHA256, revision và trang. URL, hash và ngày đọc lưu trong manifest. [AOS Rev. 3.1 tr. 1–4](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) · [Bourns Rev. AF tr. 1, 3](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf) · [TI SLES177B tr. 4, 6, 19](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Microchip DS20001685F tr. 3](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf) · [Nichicon CAT.8100N tr. 1–2](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uwt.pdf)

## Commands executed / tool versions

Chạy từ gốc worktree. KiCad 10.0.8, LTspice 24.0.12.0, Python 3.10.11, PyMuPDF 1.28.2. Phiên bản NumPy và Matplotlib ghi trong manifest. Các script review lưu trong run, `review-confirm.py` gọi LTspice trực tiếp với `-b -ascii`.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$run = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent'
$k = "$env:LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"
$main = 'hardware/schematic/main/main.kicad_sch'
$a1 = 'hardware/schematic/cartridge_a1/cartridge_a1.kicad_sch'
& $k sch export netlist --format kicadxml -o "$run/main.xml" $main
& $k sch export netlist --format kicadxml -o "$run/a1.xml" $a1
& $k sch export pdf -o "$run/main.pdf" $main
& $k sch export pdf -o "$run/a1.pdf" $a1
py -3.10 simulation/python/power_v2/j6_5v.py --case replay
py -3.10 "$run/replay.py"
py -3.10 "$run/review.py"
py -3.10 "$run/review-confirm.py"
py -3.10 "$run/render.py"
py -3.10 "$run/compare.py"
py -3.10 "$run/manifest.py"
```

Entry point chính trả exit 1 ở guard C10. `replay.py` lưu stderr và xác nhận exit 1, rồi dùng bản sao runner chỉnh duy nhất nhãn kỳ vọng, định vị đúng worktree bằng `__file__` gốc. Manifest review băm riêng bản sao này và liên kết bốn manifest con. `review.py` giữ raw và log của lần khảo sát đầu, trong đó 35 mA vẫn ở trên 4,50 V. `review-confirm.py` dùng góc cao hơn khoảng 45 mA để kiểm xem tiêu chí có phát hiện sụt dưới ngưỡng.

## Artifacts and evidence paths

- [Báo cáo review](../review/v2_5v_review_by_D.md) · [Manifest độc lập](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent/manifest.json>) · [Kiểm ref/giá trị](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent/topology.csv>) · [Case độ nhạy và phép tính](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent/sensitivity.json>) · [So sánh replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230146Z_V2_W4_REVIEW_5V_independent/replay-comparison.json>)
- Manifest mới theo thứ tự test [01 DC/xung](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230151Z_PWR_SIM05V_01_replay/manifest.json>) · [02 inrush](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230339Z_PWR_SIM05V_02_replay/manifest.json>) · [03 ngược nguội](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230438Z_PWR_SIM05V_03_replay/manifest.json>) · [04 tụ còn điện](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T230449Z_PWR_SIM05V_04_replay/manifest.json>)

## Results

| Hạng mục | Kết quả |
|---|---|
| Topology và giá trị | PASS 63 phép đối chiếu KiCad/deck/BOM, gồm chân D/S/G, chiều diode, nối 1:1, C tổng 11,2 µF và nhánh C3 riêng. |
| Entry point nguyên trạng | **BLOCKED** vì nhãn C10. Replay đối chứng hoàn tất 32/21/8/14 ca, giữ 21 chỉ tiêu FAIL, đầu vào `.cir/.inc` trùng SHA256 ở cả 75 ca. |
| F1 mới | **CONDITIONAL · MODEL_SIM**. Xung 1 ms đáy 4,62772 V tại cọc nguồn 4,75 V, dây 1 Ω, F1 5 Ω, RON 120 mΩ. |
| F1 cũ | **FAIL · MODEL_SIM**. Xung 1 ms đáy 4,42969 V tại cọc nguồn 4,75 V, dây 1 Ω, F1 15 Ω, RON 60 mΩ. |
| Cắm ngược, tụ còn điện | **FAIL · MODEL_SIM**. Dòng kênh ngược 1,673 A ở ca nguồn lý tưởng −5,25 V, rail còn 4,889 V, F1 5 Ω. |

## Scope of evidence

Mức kết luận điện **MODEL_SIM**. RON nóng, tải bước, ESR bằng 0, ramp, tiếp điểm, nguồn áp lý tưởng và cửa sổ đóng lại là **DESIGN_ASSUMPTION**. Thông số hãng đi kèm điều kiện thử trong báo cáo. Linh kiện **PENDING_PROCUREMENT**, kết quả thực nghiệm **PENDING_HARDWARE**.

## Limitations / assumptions

Q2 dùng conductance tuyến tính theo VSG và diode xấp xỉ. Thử độ nhạy ESR sử dụng một điểm giả định; F1 là R cố định. Mô hình giản lược bỏ tải khởi động nội VREF, tương tác với 3V3/I²S, CC nguồn, parasitic của dây, nhiệt/trip và SOA. Đỉnh 1,673 A ứng với nguồn áp cứng và khoảng hở 20 µs. Hiệu lực bench của CC và thời gian xả vẫn chờ đo.

## Impact on V1 and shared interface

Review áp dụng cho nguồn J6 và A1 trên cặp MAIN.J7/A1.J1, với 5V_ANA tại chân 8 và GND tại chân 2/5. Gói chỉ gồm hai tài liệu review V2. D31/D32/D35/D36 và baseline V1 được đối chiếu từ hồ sơ hiện hành. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md)

## Open decisions / next step

- **Đề xuất D-V2-26, chờ coordinator cấp số.** Giữ D-V2-24 ở mức **CONDITIONAL · MODEL_SIM** và D-V2-25 mở cho kỹ sư. Sửa guard C10 trong gói sở hữu runner và lưu replay nguyên trạng trên baseline merge. Kỹ sư/Codex-C bổ sung bằng chứng về dòng ngược với nguồn CC/tụ đầu ra, backfeed khi rail 3V3 còn cấp và giới hạn xả trước khi chốt bảo vệ J6.
- Đo F1 sau reflow tại 25/60 °C, áp tại cọc nguồn và chân PCM1808, tải thực của A1 khi khởi động và hoạt động. Giữ ca FAIL cũ làm đối chứng.

## Tự kiểm

1. Xuất mới và xem đủ 9 trang Main, 4 trang A1 và 4 trang PDF đồ thị. Đọc lại Main tr. 9 và A1 tr. 1/3/4 tại vùng chân/rail; nhãn, trục và legend đồ thị nằm trong khung trang. So các trang datasheet dùng trong checklist.
2. Kiểm từng dòng schematic/deck và thông số hãng theo bảng trong báo cáo, gồm điều kiện Vth, RON, diode, Ihold, VCC, IQ và C10. So trực tiếp XML A1 xuất mới với netlist A1 đã lưu.
3. Chạy entry point nguyên trạng và lưu lỗi C10. Chạy lại toàn bộ trong bốn run mới bằng bản sao cục bộ. Hash 150 file deck/include, CSV và PNG khớp với run C. Pixel từng trang PDF trùng. Kiểm lại hash output từ bốn manifest mới.
4. Kiểm các cách kết quả có thể sai. Chân D/S đảo được loại bằng netlist, symbol hãng và control đảo diode/ép mở. ESR/tải bị lý tưởng hóa được kiểm bằng ESR 5 Ω, nửa C và xung khoảng 45 mA. Nhầm dòng điện dung với dòng dẫn được kiểm bằng raw `I(BQ2)`, `I(DBODY)` và control ép tắt. Suy kết quả ra rail đã xả được kiểm bằng hai khoảng hở 1/5 ms và đối chiếu hàm conductance với Vth hãng.
