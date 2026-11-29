# Bàn giao review bench và cơ khí V2

## Task ID / Branch / Commit

`W5-REVIEW-BENCH` · `v2w/w5-review-bench` · baseline review `23ae29c`. Revision bàn giao là commit chứa tệp này, tra bằng `git log -1 -- reports/handoff/v2_w5-review-bench.md`.

## Goal

Review chéo vai trò A về provenance, MPN và an toàn của gói D-B01/02, A-B01/02/03, P-B01/02, G1–G4 và hai cartridge cơ khí. Ghi phát hiện trên bản merge, kiểm tình trạng từng mục ở nhánh sửa của E.

## Inputs and source revisions

- [Master §1–3, §9.2, §10.3, §11.1, §15–16](../../docs/design/MASTER_PROMPT_V2.md) · [D15–D36, D-V2-08–11](../../decisions/DECISIONS.md) · [Hợp đồng bằng chứng](../../docs/02_output_contract.md).
- Bench tại merge `a456b0e`, [ICD 08](../../hardware/handoff/08_pin_map_icd.md), [KiCad A1](../../hardware/schematic/cartridge_a1/cartridge_a1.net), [BOM A1](../../docs/design/afe/bom_analog.csv), [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md), [review F01/F02/F05–F07 của D](../review/v2_hw_review_by_D.md). Nhánh E kiểm theo commit `a91c7ecbfc0512d751a7064294acb42bceb875d6`.
- PDF hãng ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Dùng DS-INMP441-00 Rev. 1.1, DS-000139 Rev. 1.1, TI SLES177B, Microchip DS20001685F, Diodes DS39724 Rev. 2-2, Espressif WROOM v1.8, JST eXH, Matsuyoshi FT-801, AOS AO3401A và Energizer E91. Bản cục bộ và SHA256 từng nguồn được pin trong `checks.json`. JST có provenance URL/ngày truy cập trong `JST_XH_eXH.v2-w2-cad-connector.json`. Dùng các bản đã lưu.

## Commands executed / tool versions

- PowerShell, Python 3.10.11 với `PYTHONIOENCODING=utf-8`. Chạy `py -3.10 <run>/review.py <run>` ở gốc worktree. Runner trong run gọi `py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net`, kiểm dãy chân J1, tập chân IC nhận 5 V và strap từ XML, rồi render các trang nguồn bằng PyMuPDF 1.28.2. Chép runner sang run mới và chạy lại cùng lệnh.
- Đọc nhánh E bằng `git show v2w/w5-doc-fixes:reports/handoff/v2_w5-doc-fixes.md` và `git diff HEAD...v2w/w5-doc-fixes -- hardware/breadboard`. Tra nhánh và tìm tham chiếu cũ bằng `git log`, `git rev-parse` và `rg`.
- Dùng Python của FreeCAD 1.1.4 chạy `mechanical/adapter_v2_build.py --run <run>`, sau đó `py -3.10 mechanical/adapter_v2_build.py --render <run>`, hai thư mục độc lập. Dùng Markdown 3.8.2, Playwright, Edge và PyMuPDF render báo cáo/handoff để soát trình bày.

## Artifacts and evidence paths

- [Báo cáo review có bảng phát hiện](../../docs/design/sourcing/review_bench_mech.md).
- Run cục bộ dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

| Run UTC | Bằng chứng |
|---|---|
| `20261128T184214Z_W5-REVIEW-BENCH_primary` và `20261128T184230Z_W5-REVIEW-BENCH_repeat` | Runner, manifest, SHA256 PDF/đầu vào, `checks.json`, `a1.log`, PNG và text từng nhóm PDF. |
| `20261128T184124Z_W5-REVIEW-BENCH_cad` và `20261128T184310Z_W5-REVIEW-BENCH_cad-repeat` | Manifest, FreeCAD, bốn PNG, STEP/STL tham chiếu, `results.json` và `cad_render_data.json`. |
| `20261128T184942Z_W5-REVIEW-BENCH_exports` | FreeCAD nhập lại ba cặp STEP/STL, ảnh sáu góc nhìn và manifest. |
| `*_W5-REVIEW-BENCH_render-final` | Lệnh render, manifest, PDF và PNG từng trang báo cáo. |

## Results

**CONDITIONAL**. Chín phát hiện RB01–RB09. Đầu nối JST và kích thước danh nghĩa ICS-40730 khớp PDF. Dãy chân J1 khớp bảng bench và bảng ICD. 5 V ở chân 8 chỉ cấp chân nguồn PCM1808 U3.3 và MCP6022 U2.8. Baseline còn văn xuôi sai về dây chuyển, mô tả thiếu phân biệt ngưỡng bench/analog và các điểm mở về fixture/MPN. Nhánh E đã sửa phần F01 thuộc bench/ICD, F05–F07 và làm rõ F02. Power tree còn dẫn pinout cũ.

Chạy kiểm A1 được 17 net có kết nối, 87 chân nối, một NC và 38/38 mục BOM/footprint khớp. Hai lượt có `checks.json` trùng SHA256 `6a8a3119682c52758c9bc746801199bf7779a652b3ce7fa475ddba454e03f7f4`. Hai lượt CAD có `results.json`, `cad_render_data.json` và bốn PNG trùng byte.

## Scope of evidence

Đối chiếu tài liệu hãng, netlist và **DESIGN_ASSUMPTION** cơ khí. D-V2-11 được dẫn ở mức **FIRMWARE_BUILD** đã có. A-B03 **BLOCKED / PENDING_PROCUREMENT**. Phép đo điện, phantom và fit **PENDING_HARDWARE**.

## Limitations / assumptions

Chưa có ảnh/trace mẫu cho HS1271V, PCM1808 module tùy chọn, carrier ICS, dây và thiết bị lab đã chọn. Thiếu tài liệu hãng đã pin cho đúng breakout HS1271V và MTS-103 trong tập PDF đã đọc. MPN R/C thụ động còn mở, cần đối chiếu C hiệu dụng tại bias với mã cụ thể và dung sai. Khoảng hở CAD là danh nghĩa. Đối chiếu nhánh E chỉ áp dụng commit `a91c7ec`. Review không thay thế phiếu nghiệm thu hoặc trace của owner.

## Impact on V1 and shared interface

Gói chỉ thêm báo cáo. J2 sáu chân V1 dùng bảng pin V1 trong ICD 08, D31/D32/D35/D36 áp dụng cho baseline nguồn V1. J_CART V2 dùng thứ tự tám circuit của A1 đã merge. P-B02 giữ ca FAIL ramp 50 ms, analog pin theo D-V2-10 còn mở.

## Open decisions / next step

**Đề xuất D-V2-15, số tạm để coordinator xác nhận.** Hồ sơ fixture bench phải gắn revision ICD, sơ đồ nguồn và hướng cắm. Lấy J_CART↔J1 1:1 làm sơ đồ duy nhất, kiểm continuity/cách ly khi tắt nguồn và ghi điện áp từng hốc khi cartridge rời, sau đó tắt nguồn trước lắp. Ghi giới hạn dòng theo từng rail, fixture và ca đo. Ghi rõ 4,0 V là chính sách D31 cho digital và là mặc định firmware trong thử bench hiện tại. Chốt ngưỡng pin analog sau trace. Đồng bộ power tree cùng đợt merge F01 và giao C/E xử lý lựa chọn strap F02.

## Tự kiểm

| Điểm có thể sai / điều khoản | Cách kiểm và kết quả |
|---|---|
| §3, D-V2-09/10 · Đảo mặt JST hoặc áp header lịch sử | Đối chiếu bản vẽ số circuit JST tr. 3–5, từng dòng ICD và đích netlist. Chân 1/8 là hai rail, 3 là BCLK, 2/5 chung GND tại A1. Chẩn đoán hậu quả đấu lịch sử ở RB01. |
| §6, §11.1, D-V2-08/11 · Nhầm strap, rail, cực tụ, mức ADC và cửa sổ | So TI tr. 3–4, 8, 16–17, 19/21, Microchip tr. 1/3/15/19/51 và TDK tr. 3/6/9. Đối chiếu cấu hình 000, 2 Vpp so 3 Vpp, C7 không phân cực và 219 × 256. Đi qua từng ca trong bảng review, giữ model noise/clipping tách khỏi đo. |
| D31–D36 · Nhầm ngưỡng analog/digital hoặc chân EN | Tính lại VADC ở 5,5 V với 160/51 kΩ và dung sai 1%, đối chiếu P-B02, ICD và D-V2-10. Sai phạm vi ở RB06. Phân biệt RC EN MCU với chân EN AP2112, giữ mốc 30 ms và BOR danh định. |
| §9.2 · Nhầm thân mic với kích thước carrier hoặc chấp nhận fit từ hình | Đọc DS-000139 tr. 11/13 và JST tr. 1–5, so bảng G0 và tham số CAD. Xác nhận port, gối/gioăng, tuyến dây và bao connector ở hai nhánh. Fit thực phụ thuộc mẫu. |
| §11.1–2 · Thu nhầm bench thật hoặc so A/B khi reference thiếu | So D-B01/02, A-B01–03, P-B01/02 và G1–G4 giữa README, wiring, BOM, phiếu và protocol. Giữ chỉ phantom, chứng cứ reference, raw/PCM16/packing, trạng thái chưa đo. |
| §15–16 · Thiếu tái lập hoặc trang render khó đọc | Hai lượt review và CAD đối chiếu như mục Results. So từng trang PDF nguồn/A1 đã render, bốn hình CAD và từng trang của hai báo cáo. Kiểm bảng, chữ, chú thích, số chân và đường âm. |
