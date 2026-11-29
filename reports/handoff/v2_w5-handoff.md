# Bàn giao Wave 5 · Phần cứng V2

## Task ID / Branch / Commit

`w5-handoff` · `v2w/w5-handoff` · baseline `c93f479e10afb9eaa66988c9e9bdda90e88a005a`. SHA của commit giao tài liệu tra bằng `git log -1 --format=%H -- reports/handoff/v2_w5-handoff.md`.

## Goal · Mục tiêu

Giao bộ hồ sơ theo §13, đủ đường dẫn từ yêu cầu đến nguồn và việc còn mở. Dùng lại file V1, ghi rõ revision digital, điều kiện thử analog và tiêu chí phát hành §16. [Chỉ mục](../../hardware/handoff/README.md) · [Master](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions · Đầu vào

- V1 `42378ba969256e5a70ddf48c8a8b28420fd80c0c`, [D15–D36](../../decisions/DECISIONS.md), [output contract](../../docs/02_output_contract.md), [bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) và [checklist kỹ sư](../../hardware/REVIEW_CHECKLIST.md). Đã đọc meta và Evidence Integrity local ở repo chính.
- w1-mech `5bf8069` trong baseline V2, firmware w1-fw `31f1265cefdf55f6a07a1e9d4da9dba2abd1cf13` và báo cáo ở worktree D. Sourcing dùng handoff w1-sourcing `85e9ec9b296ed1c32faf5d61cb4be2ba95a2e97f`, với PCN local và manifest nguồn. [Cơ khí](v2_w1-mech.md) · [Firmware](../../hardware/handoff/12_firmware_handoff.md) · [Sourcing](../../hardware/handoff/sourcing_vn.md)
- Datasheet local INMP441 Rev.1.1, WROOM v1.8, AP2112 Rev.2-2, USBLC6-2 Rev.7, ICS-40730 Rev.1.1/PCN-000772, PCM1808 SLES177B. Hash PDF, đường dẫn và trang render ghi trong manifest W5_VISUAL; hồ sơ nguồn ban đầu ở repo chính. `PENDING_C1` cho phần thiết kế analog.

## Commands executed / tool versions · Lệnh và công cụ

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 reports/handoff/check_w5_handoff.py initial
py -3.10 reports/handoff/check_w5_handoff.py replay
py -3.10 hardware/schematic/main/verify.py --case rc_reset
py -3.10 hardware/schematic/main/verify.py --case rc_reset --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T172346Z_HW_SCH_rc_reset
git diff --cached --check
```

Python 3.10.11, KiCad 10.0.8, PyMuPDF 1.28.2 và Pillow 12.3.0 cho contact sheet. Script audit gọi hàm C07 trong bộ tính V1 với tham số D36 là 30 ms. Lệnh tái lập LTspice, ESP-IDF và scope các run gốc ở mục 06/12; các suite này được kế thừa từ handoff worker.

## Artifacts and evidence paths · Tệp và bằng chứng

| Đầu ra | Đường dẫn |
|---|---|
| Gói bàn giao | [Chỉ mục 01–15](../../hardware/handoff/README.md), [điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md), [checklist phát hành](../../hardware/handoff/15_release_checklist.md) |
| Audit có thể chạy lại | [Script](check_w5_handoff.py), `checks.json` và `manifest.json` trong hai run `*_W5_HANDOFF_initial` và `*_W5_HANDOFF_replay` dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. |
| Schematic | `20261128T172346Z_HW_SCH_rc_reset`, `20261128T172521Z_HW_SCH_rc_reset`: manifest, native source, ERC, netlist, metrics, PDF, PNG từng trang. |
| Review trực quan | `20261128T172546Z_W5_VISUAL_review`: contact sheet 8 trang schematic, bốn hình adapter, các trang datasheet trích dẫn, SHA256. |
| Kết quả nguồn | [Run SIM01–05 và các revision](../../hardware/handoff/06_simulation_summary.md), [BUILD_PASS và host-test theo revision](../../hardware/handoff/12_firmware_handoff.md), [bench package](../../hardware/breadboard/README.md). |

## Results · Kết quả

- PASS ở phạm vi cấu trúc hồ sơ, liên kết tương đối, BOM và kiểm giá trị D36. Hai lượt audit cho cùng kết quả.
- KiCad PASS ở phạm vi TOOL_CHECK. ERC 0 lỗi/0 cảnh báo, 25 net/116 đầu chân, 29 NC và PNG lặp khớp 8/8 trang. SIM02 RC ramp 50 ms và các ca FAIL của SIM05/Rev.B và SIM02 Rev.D vẫn có nguồn và trạng thái. Lượt audit `20261128T172721Z_W5_HANDOFF_initial` phát hiện đường dẫn HISTORY trùng mẫu quét và một lượt Rev.D thiếu manifest. Đã sửa kiểm tra nội dung hiển thị và ghi rõ bộ raw/log thiếu manifest trong mục 06.
- **HANDOFF_DRAFT.** Digital có baseline và quy trình đo. Analog còn `PENDING_C1`, `PENDING_SOURCING` và `PENDING_FW` tích hợp. PCN-000772 xác nhận vòng đời EOL; vẫn PENDING_PROCUREMENT / `BLOCKING_ANALOG_BENCH`. T01–T07 và G0–G4 chờ phép đo.

## Scope of evidence · Phạm vi bằng chứng

W5 thực hiện TOOL_CHECK cho gói bàn giao/KiCad và đối chiếu DERIVED cho C07. Digital có MODEL_SIM và FIRMWARE_BUILD kế thừa. Build hai preset V2 và replay 30 s là FIRMWARE_BUILD/SYNTHETIC_TEST của revision D. CAD và fit còn PROVISIONAL; các thông số danh định và EOL là SOURCE_REPORTED. Chưa có BENCH_MEASURED hoặc PHANTOM_MEASURED.

## Limitations / assumptions · Giới hạn

- Mục 07 dùng ba CSV V1 để giữ schema và phép đối chiếu CAD/giá. Dòng analog trong BOM là ứng viên chờ review. Chi phí đọc từ snapshot sourcing, số lượng analog là giả định bench hoặc pending theo C1.
- Phát hiện chú thích settling cũ trên sheet 06 và mặc định script C07 ngoài phạm vi ghi. Giá trị áp dụng 30 ms đã ghi cạnh liên kết source, trong yêu cầu/bring-up và Q11. Coordinator cập nhật hai nguồn đó khi có revision thích hợp.
- W5 kiểm bố cục schematic tái xuất và các preview adapter hiện có. Fit, noise, source/switch transients, reset loop và kết quả A/B cần phần cứng, fixture và dữ liệu từ owner.

## Impact on V1 and shared interface · Ảnh hưởng V1

Giữ baseline V1 tại SHA đã nêu. Gói sử dụng D28 cho digital, D31 dừng <4,0 V, D32 160 kΩ/51 kΩ, D35 RC 10 kΩ/1 µF + BOR 2,98 V và D36 30 ms. ICD dùng J2 theo netlist V1; pinout carrier theo G0. PCM1808/GPIO8/5 V vẫn là ứng viên bench, chờ chốt giao diện.

## Open decisions / next step · Điểm mở và đề xuất

**Đề xuất D-V2-10** (coordinator cấp số). Dùng chỉ mục §13 hiện tại làm đầu mối duyệt phần cứng, cập nhật chú thích D36 ở revision schematic kế tiếp. Giữ HANDOFF_DRAFT tới khi có hồ sơ C1, đồng bộ ICD/firmware, xác định đường sourcing/carrier và review kỹ sư. Khi procurement còn blocked, coordinator có thể nhận digital và analog CONDITIONAL theo §16 nếu tài liệu analog đủ để tiếp tục và các gate đo giữ pending. [Điểm mở và owner](../../hardware/handoff/14_OPEN_ISSUES.md)

## Tự kiểm

| Mục spec | Đối chiếu từng dòng |
|---|---|
| README | SHA V1, V2, worktree, thứ tự đọc và owner từng mục. |
| 01 | §1/3/13, đề bài §1.1/1.2, performance và an toàn phantom; điều kiện học phần vẫn mở. |
| 02 | Hai nhánh độc lập qua FT-801, main PCB chung có điều kiện, power-off khi thay và raw → DSP. |
| 03 | D27 HS1271V, DS-000139 Rev.1.1 tr.3/10–12, PCN-000772 tr.1 và C1/sourcing. |
| 04 | Từng sheet 1–8, netlist/ERC, review độc lập V1; đối chiếu ST tr.1 và Q11. Analog source/independent review còn chờ. |
| 05 | INMP441 tr.4 Bảng 1 và tr.10–12, WROOM tr.16 Bảng 4-6 và tr.27–28, phép tính D32/D36; gain/noise/clock analog có owner. |
| 06 | 5 manifest Wave 1 và các revision, đối chiếu SIM02 ramp FAIL và SIM05 dưới tải/đổi nguồn. |
| 07 | Đọc BOM đủ cột, ID duy nhất, ứng viên theo nhánh cùng số lượng/giá hoặc trạng thái thiếu đầu vào. |
| 08 | So GPIO/pad theo WROOM tr.11–12 Bảng 3-1, J2/J4/J5/TP theo netlist, MCLK ứng viên theo SLES177B Bảng 1–3. |
| 09 | AP2112 tr.3/8, công suất/nhiệt, ngưỡng D31, D36, C07 và điều kiện 5 V. |
| 10 | WROOM §7.1, USBLC6-2 tr.1, lỗ âm/footprint ICS DS-000139 H.8–10 và checklist kỹ sư. |
| 11 | Mở 4 preview; kiểm hướng, legend, port, gioăng, bộ phận trong hình nổ và mặt cắt; có nguồn/license review và G0. |
| 12 | SDK, hai preset, I²S, raw/transport và regression; tách revision đang build từ preset ứng viên và bằng chứng vật lý. |
| 13 | D-B/P-B/A-B/G1–G4, điều kiện đo, an toàn, wiring/phiếu đo/raw/hash. |
| 14 | Đủ bảy nhóm §13 và sáu vấn đề của HANDOFF_V1; Q01–Q11 có owner và việc đóng. |
| 15/16 | Mỗi ý §16 có trạng thái hoặc chủ sở hữu. Giữ HANDOFF_DRAFT và chờ review có tên/ngày/SHA. |

Các cách kết quả có thể sai đã kiểm

1. **Đổi tên làm lỗi đường dẫn.** Giữ alias open_questions.md, kiểm mọi link tương đối trong tài liệu đích và báo cáo bằng hai run audit.
2. **Dùng nhầm ngưỡng/cầu chia/thời gian hoặc reset cũ.** So D31–D36, quét tài liệu hiện hành, đối chiếu C07 tại 30 ms (117,1 mV) và xem lại page 7. Ghi Q11 khi hình V1 còn chú thích cũ.
3. **Đảo chân connector hoặc hiểu lầm ERC là đo.** So thứ tự 1–6 của J2, J4 ba chân, U5 và TP với netlist tái xuất và WROOM Bảng 3-1/ST tr.1. Giữ G0/T01 mở cho mẫu.
4. **Nâng mức evidence analog hoặc che FAIL.** Đối chiếu PCN, revision D và manifest gốc. Sourcing chỉ xác thực snapshot, firmware chỉ build/replay host, rail và topology còn điều kiện. Giữ SIM02 RC-only/Rev.D và SIM05 có FAIL.
5. **Bỏ sót trang hoặc hình bị cắt.** Đã render và mở lại 8 trang schematic, 4 ảnh adapter. Chữ, hình, mép bản vẽ và nhãn đọc được ở ảnh gốc; chú thích revision cũ được ghi tại Q11.
