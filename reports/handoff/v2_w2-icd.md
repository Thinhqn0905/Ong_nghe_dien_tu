# Handoff V2 · ICD và connector cartridge

## Task ID / Branch / Commit

**w2-icd** · **v2w/w2-icd** · baseline 6e89bced5b6013dda6d336ea030d153a7502d31e. Tra commit bàn giao bằng lệnh git log -1 --format=%H -- reports/handoff/v2_w2-icd.md.

## Goal · Mục tiêu

Định nghĩa đầu nối main ↔ cartridge dùng lần lượt cho INMP441 và ICS-40730 + AFE + PCM1808. Audit GPIO theo WROOM N8R8, quy định lắp, cấp nguồn và đo. [Master V2 §3, §13 mục 08, §15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions · Nguồn

- D28/D31–D36, netlist V1 và firmware hai backend từ 31f1265cefdf55f6a07a1e9d4da9dba2abd1cf13. Kết quả build w1-fw dùng ESP-IDF v6.1.1. [Quyết định](../../decisions/DECISIONS.md) · [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [w1-fw](v2_w1-fw.md)
- Datasheet local ở references/datasheets/ của repo chính. Manifest ghi SHA256 của WROOM v1.8, INMP441 DS-INMP441-00 Rev. 1.1, ICS-40730 DS-000139 Rev. 1.1, PCM1808 SLES177B và JST XH. [URL và trang datasheet trong ICD](../../hardware/handoff/08_pin_map_icd.md)
- Bản nháp Codex-C trong worktree w1-afe, tệp docs/design/afe/{design,reference_netlist}.md. Đối chiếu theo SHA256 trong run vì nguồn đang được cập nhật tại worktree C. Tham số ConnectorW=7 mm từ CAD w1-mech. [w1-mech](v2_w1-mech.md)

## Commands executed / tool versions · Lệnh và công cụ

~~~powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 reports/handoff/check_w2_icd.py initial
$initial = Get-ChildItem E:/PROJECTS/ong_nghe_dien_tu/runs -Directory -Filter '*_W2_ICD_initial' |
    Sort-Object Name -Descending | Select-Object -First 1
py -3.10 reports/handoff/check_w2_icd.py replay --compare (Join-Path $initial.FullName 'checks.json')
git diff --check
~~~

Python 3.10, Markdown, Edge Chromium qua Playwright và PyMuPDF. Phiên bản đầy đủ và lệnh thực thi trong manifest từng lượt.

## Artifacts and evidence paths · Tệp bàn giao

- Bảng J_CART, pin map và trình tự lắp ở [ICD mục 08](../../hardware/handoff/08_pin_map_icd.md). Tên [pinmap.md](../../hardware/handoff/pinmap.md) dẫn về mục 08.
- Kích thước đầu nối và hướng bố trí khe ở [ghi chú cơ khí PROVISIONAL](../../hardware/handoff/11_connector_mechanical.md), dẫn từ [mục 11](../../hardware/handoff/README.md).
- Hai run ở repo chính có hậu tố _W2_ICD_initial và _W2_ICD_replay, kèm manifest.json, checks.json, snapshot A1, PDF/PNG tài liệu và PNG trang datasheet đối chiếu. [Entry point](check_w2_icd.py)

## Results · Kết quả

| Hạng mục | Kết quả |
|---|---|
| Pin, mode và xung đột | PASS phạm vi tài liệu và config. GPIO4/5/6 digital, thêm GPIO8 cho PCM1808 theo preset. GPIO8/pad 12 qua audit với strap, PSRAM, USB, UART, VBAT và GPIO7 LED. |
| Connector và cáp | CONDITIONAL. JST XH 8 chân có vỏ định hướng và gờ giữ ma sát. Thử bó dây 50 mm trước, tối đa ban đầu 100 mm. Đầu cắm ngoài khe CAD 7 mm. |
| A1 và nguồn | CONDITIONAL. Đã tích hợp thông tin từ reference netlist A1. PENDING_C1 cho review C/D và schematic/ERC. PENDING_HARDWARE cho 5 V, module/fixture thực, G0 và LA/scope. |

## Scope of evidence · Phạm vi bằng chứng

DESIGN_ASSUMPTION cho J_CART, dây và hình học. FIRMWARE_BUILD dẫn từ w1-fw cho preset, cộng kiểm tài liệu và cấu hình trong hai run ICD. Các mục đo điện/phantom ở PENDING_HARDWARE.

## Limitations / assumptions · Giới hạn

Pin IC đối chiếu theo datasheet. Thứ tự breakout HS1271V và module ADC cần mẫu thật. Cần đo rail, tải DOUT, chất lượng cạnh clock, timing và startup với dây thật. Đầu cắm đặt ngoài gá PROVISIONAL. Ghi chú cơ khí nằm trong hardware/handoff/ theo phạm vi ghi của gói. G0 xác nhận khe dây, bán kính uốn, clearance và lực giữ.

## Impact on V1 and shared interface · Ảnh hưởng V1

Tra J2 sáu chân và TP1–7 trong mục 08 khi lắp fixture V1. D28 dẫn GPIO4/5/6 và L/R xuống GND. Mốc V1 gồm VBAT 160 kΩ/51 kΩ, 30 ms, dừng dưới 4,0 V, EN RC 10 kΩ/1 µF và brownout 2,98 V theo D31/D32/D35/D36. Supervisor rời thuộc hồ sơ HISTORY.

## Open decisions / next step · Đề xuất

**D-V2-10 đề xuất, coordinator cấp số chính thức.** Dùng J_CART JST XH 8 chân cho thử từng cartridge khi tắt nguồn. Chọn GPIO8 làm MCLK thử theo preset, ghi riêng khác biệt với A1 (GPIO7, thứ tự chân header, discard AFE 3,5 s). C/D duyệt mapping theo tên net, rail và mode. E/owner kiểm G0 và đo dây. Gate C1/I²S cần trace A-B01–03 với fixture thật trước khi freeze.

## Tự kiểm

Lượt 20261128T173630Z_W2_ICD_initial báo FAIL vì script tìm IO43/IO44 trong cột tên pad. Bảng 3-1 ghi TXD0/RXD0 ở cột này và GPIO43/GPIO44 ở cột chức năng. Đã sửa phép đối chiếu hai cột và giữ nguyên run FAIL. Bản render đầu tách tên net trong ô hẹp. Đã chỉnh độ rộng cột và kiểm từng trang render cuối.

| Dòng yêu cầu | Đối chiếu |
|---|---|
| §3 · Digital, NC và slot | INMP441 tr. 4–5, 8, 10–12, Bảng 1–3/6 và Hình 7–10. J_CART 1–6 đủ nguồn/hồi/clock/SD, L/R và CHIPEN đặt cục bộ, hốc 7/8 trống. |
| §3 · Analog, rail và strap | PCM1808 tr. 3–4, 7, 14–17, 19, 21, Bảng 1–3/Hình 24/26. ICS-40730 tr. 3, 6, 8. So từng net với A1 và preset w1-fw. |
| §3 · Cáp và đổi cartridge | Kiểm phương án hồi GND, tối đa 100 mm cho fixture ban đầu, ngắt AA/USB/nguồn bench và tránh hai DIN chung. Điểm đo và tiêu chí trace ở mục 08. |
| §13.08 · GPIO và TP | WROOM v1.8 tr. 3, 11–15, Bảng 1-1/3-1 và §4. Audit các chân cartridge, giữ TP V1 và liệt kê TP V2 theo A1. |
| Connector/khe | JST XH tr. 1, 3–5 và tham số CAD ConnectorW. Đối chiếu chiều rộng XHP-8 với khe và khoảng thao tác đầu cắm. |
| §15–16 · Bằng chứng | Ghi baseline, nguồn, manifest, giới hạn, đề xuất và mục chờ đo. |

- **Có thể đảo pin hoặc đưa 5 V vào breakout.** Đối chiếu số hốc JST, pin 8 NC ở digital, thứ tự J2 V1 và header A1. Ghi phép đo continuity và cách ly trước cấp điện.
- **Có thể xung đột strap/PSRAM hoặc lấy nhầm GPIO7.** Đối chiếu Bảng 3-1 với preset và netlist V1. Lưu audit trong checks.json.
- **Có thể nhầm master/slot hoặc startup.** Đối chiếu FMT/MD0/MD1, 64 BCK/frame, 256 Fs, slot trái và thời lượng discard của firmware/A1. Timing thực ở gate LA/scope.
- **Có thể phích hoặc bó dây vướng khe/vít.** So 22,3 mm với 7 mm và ghi điều kiện kiểm G0. Hai kích thước thuộc đầu cắm và khe danh nghĩa, cần đo bó dây thực.
