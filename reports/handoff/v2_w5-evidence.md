# Bàn giao V2-W5-EVIDENCE

## Task ID / Branch / Commit

V2-W5-EVIDENCE · v2w/w5-evidence · baseline worktree 862c3ae43b5ce4432fb78984f7fbea66516d8cd7. Commit bàn giao là commit thêm tệp này.

## Goal

Chuẩn bị bộ bằng chứng nhẹ V2 cho kỹ sư trên nhánh hardware, có chỉ mục gate, trạng thái, xuất xứ và SHA256.

## Inputs and source revisions

- Master §1–3, §6, §10, §13, §15–16, quy cách đầu ra, Evidence_Integrity và quyết định D15–D36/D-V2-01–22. Đối chiếu cấu trúc từ cây origin/hardware ở hardware/evidence.
- Kiểm tổ tiên theo v2/dual-path tại 4fd410a00d230aa71fc25bda79c96fbe59341ff3. INDEX ghi commit từng manifest. Hai lượt ANA_XCHECK01 lúc 17:31:07 và 17:31:30 UTC dùng c02b8ba6e ngoài lịch sử và đã bị loại.
- Dùng PDF hãng local lưu trong repo chính. Manifest kiểm staging ghi trang và SHA256. Không tải thêm PDF.

## Commands executed / tool versions

Từ gốc worktree, PYTHONIOENCODING=utf-8. Python 3.10.11, PyMuPDF 1.28.2, Pillow dùng cho ảnh review. KiCad 10.0.8 và ESP-IDF 6.1.1 theo manifest nguồn.

- git ls-tree -r origin/hardware -- hardware/evidence và git rev-list 4fd410a để xác lập cấu trúc và commit hợp lệ.
- py -3.10 simulation/python/regress_all.py để chạy lại DSP.
- py -3.10 <audit>/select_evidence.py <đích mới> 4fd410a cho staging và thư mục replay riêng.
- py -3.10 <audit>/render_review.py <audit> và py -3.10 <audit>/verify_staging.py <run replay> để đọc ảnh, đối chiếu netlist, CSV và byte staging. Lệnh và kết quả nằm trong manifest audit.

## Artifacts and evidence paths

- [Staging và INDEX.md](<E:/PROJECTS/ong_nghe_dien_tu/runs/_hw_evidence_v2/INDEX.md>), gồm 12 thư mục run theo cấu trúc runs/<run>/ và [mục chờ 5V_ANA](<E:/PROJECTS/ong_nghe_dien_tu/runs/_hw_evidence_v2/PENDING_5V_ANA.md>).
- [Manifest audit, lệnh, đầu vào và SHA256 của INDEX.md](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223634Z_V2_W5_EVIDENCE_selection/manifest.json>) · [Manifest replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T224206Z_V2_W5_EVIDENCE_replay/manifest.json>).
- [Log DSP ghi 24 ca](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223634Z_V2_W5_EVIDENCE_selection/dsp-replay.log>) · [Ảnh hậu kiểm 150 dpi và các bảng ảnh](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223634Z_V2_W5_EVIDENCE_selection/visual/>).

## Results

- PASS kiểm gói. 100 tệp, 5.916.566 byte. Tệp lớn nhất 952.305 byte. Hai lượt đóng gói khớp 100/100 SHA256. Bản gốc và bản sao đều khớp byte.
- Gate C1 8.492/8.492 dòng, ANA_SIM01–07 và budget giữ hai ca clipping. xcheck_5v giữ ca xung 4,48370 V dưới 4,50 V. power_v2 5V_ANA PENDING lượt Codex-C.
- Main và A1 ERC 0 lỗi/0 cảnh báo, lần lượt 31 và 21 net theo checker. Fixture 8/8 circuit. Giữ manifest FAIL CR05 của checker dùng sai refdes. Gate D build 3/3, VBAT 54/54 từng preset, bypass thêm 14/14. DSP smoke 6/6, pytest 24/24.
- Lượt hồi quy sạch đã hoàn tất gần nhất lúc chọn là 20261128T220304Z_REGRESS_V2, PASS 11/11. Lượt 22:06:07 và 22:21:51 UTC ghi thay đổi trong worktree. Các lượt mới hơn còn thiếu manifest ở thời điểm chọn.

## Scope of evidence

MODEL_SIM cho AFE và các phép đối chứng độc lập. FIRMWARE_BUILD cho các preset. SYNTHETIC_TEST cho host VBAT, bypass và DSP. DESIGN_ASSUMPTION cho kiểm tính nhất quán của schematic, fixture, CAD và tài liệu. Mức bench, phantom và G0 vẫn PENDING_HARDWARE.

## Limitations / assumptions

Các manifest sao nguyên byte, gồm cả đường dẫn về dữ liệu đầy đủ ở repo chính. INDEX chỉ hash tệp được đưa vào staging. comparison.json của Gate D có SHA256 đối chiếu trực tiếp với bản gốc. Các ảnh crop của Fig fix là trích đoạn, ảnh đầy đủ của các mục liên quan truy từ manifest hoặc bộ ANA_SIM. AFE mô phỏng trên baseline trước thay MPN tụ D-V2-22. Run A1 và Gate D ghi HEAD trước khi commit phần đang kiểm. Netlist A1 đối chiếu theo tập chân với bản fixture sau merge, và đầu vào firmware đối chiếu theo SHA256 với commit 06ad078.

## Impact on V1 and shared interface

Giữ D31 ngưỡng dừng digital dưới 4,0 V, D32 chia áp 160 kΩ/51 kΩ, D35 EN RC 10 kΩ/1 µF và brownout 2,98 V, D36 chờ VBAT 30 ms. Supervisor rời thuộc HISTORY. Bộ main verify đối chiếu 25 net V1. J7 ↔ J1 theo 1:1, 5V_ANA ở hốc 8 và clock analog theo D-V2-09.

## Open decisions / next step

Đề xuất D-V2-xx, coordinator cấp số. Công bố INDEX và bộ tệp nhẹ cho nhánh hardware theo đúng trạng thái từng manifest. Chỉ bổ sung power_v2 5V_ANA sau khi Codex-C chốt lượt chạy và coordinator kiểm commit, outcome, SHA256 và ngân sách dung lượng. Staging nằm trong runs bị gitignore tại repo chính.

## Tự kiểm

| Hàng kiểm | Kết quả đối chiếu |
|---|---|
| §1–3 và D-V2-01/02/03, hai cảm biến và raw → mono 16 kHz | Schematic và preset đúng INMP441 / ICS-40730 qua PCM1808. Đối chiếu INMP441 Rev. 1.1 tr. 10 phần I²S, DS-000139 Rev. 1.1 tr. 3 Bảng 1 và tr. 8 phần single-ended, PCM1808 SLES177B tr. 16 Bảng 2–3 phần slave/I²S. |
| §6, D-V2-08/09 | ANA_SIM đủ 7 nhóm và budget, 78 ca. CSV Gate C1 có 8.492 dòng PASS. PCM1808 tr. 6 và tr. 19 Hình 26/Bảng 4 cho 3 Vpp tại VCC 5 V. Ngưỡng 1,5 V đỉnh và hai ca clipping hiện trong metrics và hình. |
| §10 và D-V2-10/12/16 | Kiểm 4,50–5,50 V PCM1808 tr. 4 §6.3, 2,50–5,50 V MCP6022 DS20001685F tr. 3 §1 và chân AO3401A tr. 1–2. Đồ thị xcheck giữ mốc 4,50 V, bảng giữ ca dưới mốc. power_v2 để PENDING. |
| §13 và D-V2-12/15/20/22 | So từng cặp ref/pin trong netlist main/A1 với fixture. JST XH eXH tr. 1, 3–5 cho bước và hướng đầu nối. Main dùng 31 net, A1 có 21 net mắc nối và một net NC trong XML. Đã xem 9 trang main, 4 trang A1, 1 trang xcheck và 25 PNG, gồm 14 crop kiểm bố cục. |
| §15–16, tính toàn vẹn | SHA staging/replay/bản gốc và nguồn Git đều đạt. Gate D VBAT kiểm theo D31/32/35/36 và ESP32-S3-WROOM-1 tr. 16, 27 về thông số module. DSP chạy lại 24/24, results.csv khớp SHA256 với lượt 22:37:13 UTC. |

Ba rủi ro chính đã kiểm bằng dữ liệu đầu ra gồm nhầm HEAD với nội dung build (24 đầu vào firmware và công cụ khớp commit đã merge khi tính CRLF), nhầm tên J_CART với refdes J7 (so tám chân thực tế, giữ run FAIL), và nhầm PASS tổng hợp với PASS điện áp/clipping (đếm dòng và kiểm dấu FAIL trực tiếp từ CSV). Kiểm thêm bản sao sai byte và vượt hạn mức bằng SHA256, kích thước và so cây tệp của hai lượt.
