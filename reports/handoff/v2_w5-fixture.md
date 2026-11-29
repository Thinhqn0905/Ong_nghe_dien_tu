# Bàn giao V2-W5-FIXTURE

**Task ID / Branch / Commit** — V2-W5-FIXTURE · `v2w/w5-fixture` · commit chứa báo cáo này. Baseline `6beab20e3b8b541e69536cf376c7633923ceb9fd`.

## Goal

Đồng bộ wiring và reference netlist theo D-V2-12/15, lập hồ sơ fixture hai rail theo D-V2-10 và cập nhật điều kiện phát hành sau khi kiểm trên source KiCad đã merge.

## Inputs and source revisions

- Master §1–3, §13, §15–16; D15–D36, D-V2-10/12/15; review A `61b0db6` và review D trên snapshot cũ `982b253`.
- KiCad main và A1 `6f008fa`, merge `72f3a93`; ICD 08 V2 draft 5 tại `a7da93c`. Fixture FT-2R r1 dùng tải từ [power tree §2–3](../../docs/design/power/power_tree.md).
- SLES177B, WROOM v1.8 và các PDF hãng xem tại `references/datasheets/` ở repo chính. Manifest ghi URL, SHA-256 và thời gian đọc bản local.

## Commands executed / tool versions

Chạy tại gốc worktree, PowerShell, Python 3.10 và KiCad CLI 10.0.8.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 hardware/breadboard/check_fixture_netlist.py
git diff --check
```

Script xuất KiCad S-expression cho main và XML cho A1, chạy hai checker schematic hiện có, so tập net/chân và NC với các netlist đã merge, rồi so tám circuit với ICD 08 và hai bảng tài liệu. Chạy thêm `kicad-cli sch erc --exit-code-violations` cho hai schematic. Render Markdown bằng Edge headless, raster PDF bằng PyMuPDF. Manifest lưu argv, phiên bản, hash và kết quả.

## Artifacts and evidence paths

- [Wiring](../../hardware/breadboard/wiring.md) · [Reference netlist](../../docs/design/afe/reference_netlist.md) · [Script đối chiếu](../../hardware/breadboard/check_fixture_netlist.py).
- [Fixture hai rail FT-2R r1](../../hardware/breadboard/fixture_two_rail.md) · [BOM thử](../../hardware/breadboard/bom_thu.md) · [Checklist phát hành](../../hardware/handoff/15_release_checklist.md).
- Repo chính, `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Các run netlist có tiền tố UTC `20261128T190054Z`, `20261128T190129Z` và `20261128T190401Z`, cùng hậu tố `_V2_W5_FIXTURE_netlist`. Mỗi run có manifest, netlist xuất trực tiếp, log checker và các bảng JSON.
- Run `20261128T190239Z_V2_W5_FIXTURE_render` có hai báo cáo ERC. Run `20261128T190430Z_V2_W5_FIXTURE_visual_review` lưu PDF/PNG tự kiểm, `checks.log` đối chiếu SHA-256 và ba bản sao netlist thử lỗi.

## Results

- **PASS** ở mức đối chiếu tài liệu/CAD. J_CART ↔ J1 khớp 8/8 circuit. Main có 30 net/136 đầu chân nối và 28 NC, gồm J6 → F1 100 mA → Q2 AO3401A → J_CART.8. A1 có 20 net/93 đầu chân nối, 1 NC, BOM/footprint 41/41 và R7/R8/R9 10 kΩ.
- ERC main/A1 đều 0 lỗi/0 cảnh báo theo rule set hiện tại. Lệnh xuất netlist main vẫn in cảnh báo chú thích như run main V2 `20261128T183750Z_HW_SCH_v2_main`. Lệnh trả 0 và đầu chân/net khớp bản merge. Đưa cảnh báo vào review D.
- **CONDITIONAL** cho fixture FT-2R r1. Đã ghi giới hạn dòng đề xuất 550 mA ở 3,30 V cho cả cụm WROOM + A1, 30 mA ở 5,00 V, bật 3V3 trước khi bật 5V, nhả EN sau khi hai rail hợp lệ và tắt theo thứ tự ngược sau khi dừng clock.
- Đã đánh dấu hai mục tài liệu trong checklist. Release **HANDOFF_DRAFT** chờ review độc lập D. Kiểm điện, nhiễu và trace trên mẫu **PENDING_HARDWARE**. A-B03 chờ mic/carrier.

## Scope of evidence

**DESIGN_ASSUMPTION** cho cấu hình và ngưỡng giới hạn danh định. PASS bao phủ checker KiCad và nội dung đối chiếu tài liệu. Ba lỗi thử trên bản sao netlist là **SYNTHETIC_TEST**. Kiểm trên mẫu **PENDING_HARDWARE**.

## Limitations / assumptions

EN giữ thấp và mọi nguồn drive ngoài được cách ly trong quá trình kiểm rail. Inrush, khả năng dây/nguồn giới hạn dòng, cách ly AP2112, vận hành từng module và chống cấp ngược phải kiểm trên mẫu. Khi cấp thẳng TP2, preset hiện tại **BLOCKED** cho thu vì thiếu sense nguồn MCU trước LDO. Chọn cấu hình bench có sense hợp lệ trước khi chạy capture. Mức 4,0 V vẫn là D31 digital và là mặc định firmware bench với sense phù hợp. Pin analog tiếp tục theo D-V2-10.

## Impact on V1 and shared interface

Ánh xạ J_CART 1:1 dùng ICD 08; J2 của V1 dùng cùng pin map cũ. Diff gói chỉ gồm bench, reference netlist, checklist và handoff.

## Open decisions / next step

**Đề xuất D-V2-16 (số tạm, coordinator xác nhận).** Dùng FT-2R r1 làm phương án kiểm điện A1 có điều kiện theo D-V2-10/12/15. Ghi cách ly LDO, giới hạn dòng theo tải, đo tám hốc và trace rail–clock khi bật/tắt vào hồ sơ fixture. Trước khi chạy preset, xác nhận cấu hình bench/capture có sense VBAT đại diện nguồn MCU. Owner/C thực hiện kiểm trên mẫu, D ghi review độc lập và coordinator xét trạng thái release.

## Tự kiểm

| Mục | Đối chiếu và kết quả |
|---|---|
| §3/§13 và D-V2-12/15, khả năng lộn hốc hoặc đưa 5 V vào clock | Checker so cả tám circuit, kiểm J6/F1/Q2 và tập chân từng net. Datasheet JST XH tr. 1, 3–5 cho bước 2,50 mm và định hướng đầu nối; SLES177B tr. 3–4 cho BCK và giới hạn input. |
| Strap có thể bị ghi nối cứng hoặc tráo MD1/FMT | Đối chiếu U3.10/11/12, R7/R8/R9, hai phía mỗi R và giá trị 10 kΩ 1% bằng checker A1; SLES177B tr. 3 và tr. 16 Bảng 2–3 cho chân, slave và Philips I²S. |
| Hai rail có thể bị đánh đồng hoặc MCU chạy clock quá sớm | Đối chiếu SLES177B tr. 4, 16, 21, WROOM v1.8 tr. 16 Bảng 4-6 và tr. 27 Bảng 6-2; INMP441 Rev. 1.1 tr. 10 cho WS/SCK khi mất VDD. Ghi kiểm EN/clock và tách phép kiểm backfeed từng rail. |
| Nhầm ngõ 5 V, sai hồi dòng hoặc cấp ngược LDO | So chân Q2 của AO3401A tr. 1, chân 5 VOUT của AP2112 DS39724 tr. 2 và sheet main. SLES177B tr. 21 §10.1.2 cho điểm nối AGND/DGND. MCP6022 DS20001685F tr. 3, 15 và ICS-40730 DS-000139 Rev. 1.1 tr. 3, 6 cho miền cấp và chân VDD/GND. |
| Giới hạn nguồn có thể quá sát tải | So 550 mA với 513,6 mA và 30 mA với bước tải 20 mA (power tree §2–3). WROOM v1.8 tr. 27 Bảng 6-2 ghi nguồn ngoài 500 mA cho module; inrush chờ trace. |
| Điều kiện §16, bằng chứng và khả năng tái lập | Kết quả thuần dữ liệu của lần đầu và lần kiểm lại trùng SHA-256. Ba bản sao lỗi giả lập (J1.8 vào BCLK, MD0 nối cứng, VDD ADC sang GND) đều bị checker từ chối. |
| Trình bày | Xem từng trang preview Markdown và PDF KiCad, gồm 9 trang main và 4 trang A1. Rà riêng bảng J_CART, cảnh báo 5 V, sheet J6/F1/Q2 và R7/R8/R9 trên sheet PCM1808. |
