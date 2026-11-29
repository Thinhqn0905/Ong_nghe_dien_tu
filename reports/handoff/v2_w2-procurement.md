# Bàn giao V2 · Ngoại lệ mua và provenance

## Task ID / Branch / Commit

`V2-W2A / w2-procurement` · `v2w/w2-procurement` · commit giao là commit chứa tệp này. Baseline `3f546ba` (merge Gate A).

## Goal · Mục tiêu

Trình owner một quyết định về việc mua ICS-40730 ngoài kênh ưu tiên hoặc tiếp tục nghiên cứu khi chưa có mẫu. Kèm điều khoản PCM1861DBT nếu PCM1808 không đạt. Rà MPN, variant, package và provenance của AFE và adapter V2.

## Inputs and source revisions · Đầu vào

- Master §§1–3, 5.1, 6, 9, 10, 15–16, D15–D36, D-V2-01…07, hợp đồng đầu ra, handoff V1, Gate A và CAD Wave 1E. [Master](../../docs/design/MASTER_PROMPT_V2.md) · [Gate A](v2_w1-sourcing.md) · [Wave 1E](v2_w1-mech.md)
- DS-000139 Rev. 1.1, PCN-000772, DS-INMP441-00 Rev. 1.1, DS20001685F, SLES177B, SLAS831D, AN-1165 Rev. 1.0 và ZIP model MCP6021 Rev. B. [Kiểm kê nguồn](../../docs/design/sourcing/source_audit.md)
- **Cập nhật provenance ngày 29/11/2026 (ICT).** AN-000012 Rev. 1.4 (17/07/2020) đã lưu tại `references/datasheets/AN-000012_Rev1.4.pdf`, SHA256 `73e50b5509409381b11e808d680bf4707f77cf24d2a4dc8e71a281fee857978c`. Tr. 1 Hình 1 và Bảng 1 xác nhận bốn dây và tụ bypass 0,1 µF, Hình 5 xác nhận bao flex 13,5 × 5,0 mm, Bảng 2 xác nhận mic ICS-40730 có cổng đáy. Tr. 2 Hình 9 chụp đúng EV_ICS-40730-FX. [PDF TDK qua Mouser](https://www.mouser.cn/datasheet/2/400/AN_000012_v1_4-2307930.pdf) · [Hồ sơ tải và SHA256](../../docs/design/sourcing/source_audit.md#nguồn-flex-ev_ics-40730-fx)
- AFE worktree Codex-C tại HEAD `4d4ab228670fd5f9d9f0939013f9f76e0811011b`. Review snapshot gồm `sources.json`, `design.md` và `reference_netlist.md` chưa track lúc đọc. Lưu bản sao và SHA256 trong run AFE/procurement. CAD nguồn `3d115ba700ba8402e817d88cbceb35d4557c93dd`.
- Bằng chứng web ngày 29/11/2026 ICT. Trang JLC VN chi tiết và chính sách có GET 200. Dữ liệu quốc tế đến từ snapshot theo vùng và các trang giao hàng công khai. [Tờ trình và link nguồn](../../docs/design/sourcing/procurement_decision.md)

## Commands executed / tool versions · Lệnh và công cụ

Python 3.10.11, thư viện Markdown 3.8.2, Poppler 24.04.0, FreeCAD 1.1.4, Git và tra cứu web. Chạy từ gốc worktree.

~~~powershell
$env:PYTHONIOENCODING='utf-8'
$runs='E:/PROJECTS/ong_nghe_dien_tu/runs'
$entry=Join-Path $runs '20261128T173607Z_W2A-PROC_check/audit.py'
py -3.10 $entry check_again
$fc='C:/Users/ADMIN/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe'
$cad=Join-Path $runs "$([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))_W2A-CAD_reproduce"
& $fc mechanical/adapter_v2_build.py --run $cad
py -3.10 mechanical/adapter_v2_build.py --render $cad
git diff --check
~~~

Đã chạy hai lượt `check` và `replay` bằng cùng entry point. Entry point dùng GET HTTPS, `pdftotext -layout`, `pdftoppm`, SHA256 và render Markdown. URL và phiên bản chính xác nằm trong `web.json` và `manifest.json`. Lượt thăm dò `20261128T173423Z_W2A-PROC_review` giữ nguyên; lúc đó AFE mới có inventory và sau đó xuất hiện hai tài liệu thiết kế.

## Artifacts and evidence paths · Bằng chứng

| Đầu ra | Đường dẫn |
|---|---|
| Tờ trình A–D và điều khoản ADC | [procurement_decision.md](../../docs/design/sourcing/procurement_decision.md) |
| Finding MPN/variant/package | [provenance_review.md](../../docs/design/sourcing/provenance_review.md) |
| GET, snapshot giá và AFE, tính tổng, đối chiếu SHA256 và Markdown | Repo chính `runs/20261128T173607Z_W2A-PROC_check`, `runs/20261128T173618Z_W2A-PROC_replay` và `runs/20261128T173741Z_W2A-PROC_check_again` có render handoff. Xem `manifest.json`, `web.json`, `results.json` và `audit.py`. |
| Dựng CAD độc lập | Repo chính `runs/20261128T172857Z_W2A-CAD_reproduce`. Xem bốn PNG, `results.json` và `manifest.json`. |

## Results · Kết quả

| Hạng mục | Trạng thái và kết quả |
|---|---|
| Ngoại lệ ICS-40730 | `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH`. Đề xuất **C, hoãn mua**. JLC hiển thị 889, 462.000 đ từ 1 chiếc, 2–3 tuần và 50.000 đ/đơn. Khả năng cung cấp đúng lô, nhận hàng và lắp carrier còn chờ xác nhận. |
| Fallback ADC | `CONDITIONAL / PENDING_PROCUREMENT`. PCM1861DBT từ Mouser nếu có bằng chứng PCM1808 không đạt. Giá US tham khảo 6,02 USD, cước và ETA theo địa chỉ VN còn thiếu. |
| AFE provenance | `CONDITIONAL`. MPN/package và pin của ba linh kiện A1 trong netlist tham chiếu khớp datasheet. Finding A3 ghi 28 chân thuộc snapshot AFE cũ trên nền `4d4ab22`. Commit `40abf84` đã sửa A3 thành TSSOP-30. Bản lưu `references/datasheets/PCM186x_SLAS831D.pdf`, Package Option Addendum tr. PDF 136, ghi DBT 30 chân cho PCM1860DBT và PCM1861DBT. Schematic KiCad và footprint chờ Wave 2. [TI SLAS831D](https://www.ti.com/lit/ds/symlink/pcm1861.pdf#page=136) |
| CAD provenance | `CONDITIONAL`. Kích thước package/cổng danh nghĩa khớp, 12 đầu ra tái dựng khớp bản giao ở phạm vi nêu dưới đây. G0 và khả năng lắp nhận `PENDING_HARDWARE`. |

## Scope of evidence · Phạm vi bằng chứng

Đối chiếu tài liệu hãng, listing theo thị trường và kiểm tra công cụ. Lượt lặp kiểm phép tính, hash, nguồn và hình học danh nghĩa. Kết quả AFE được đọc từ snapshot; không chạy lại mô phỏng mạch trong gói này. Chưa có mẫu, phép đo bench hay phantom trong gói.

## Limitations / assumptions · Giới hạn

Tỷ giá dự trù 26.000 đ/USD. Dự toán PCB nhỏ, stencil, lắp và gá flex chờ báo giá. HTTP 403, lỗi chứng chỉ và phản hồi không hiện SKU làm hạn chế GET trực tiếp của các listing quốc tế. Trong run Wave 2, AN-000012 đọc được trên web, URL hãng trả 404 và mirror timeout. Các lỗi đó nằm trong `web.json` của run gốc. Bản PDF tải thành công từ Mouser được bổ sung ngày 29/11/2026 (ICT) như ghi ở mục đầu vào. Giá/cước/ETA checkout VN và thông tin lô chưa xác minh. Xưởng công bố có reflow và làm mẫu, chưa xác nhận nhận 1–3 mic từ khách.

## Impact on V1 and shared interface · Tác động lên V1

Worktree chỉ thêm tài liệu sourcing và handoff. Nhánh INMP441 và hợp đồng capture giữ theo baseline. Bench tiếp tục áp dụng VBAT 160 kΩ/51 kΩ, chờ 30 ms, dừng dưới 4,0 V và RC EN + brownout 2,98 V theo D31–D36. Việc mua ADC fallback sẽ cần review pin, rail, clock và fixture analog riêng.

## Open decisions / next step · Điểm cần chốt

**Đề xuất D-V2-10, coordinator cấp số chính thức.** Owner chọn C đợt này, giữ ICS-40730 cho analog. Mở lại cùng hồ sơ khi cần bench và có bằng chứng lô/marking, tổng giao VN, ETA và kế hoạch lắp. PCM1861DBT là ứng viên duy nhất theo điều khoản dự phòng của tờ trình. Nếu triển khai PCM1861DBT, Codex-C đối chiếu symbol và footprint với package DBT 30 chân đã sửa ở `40abf84`. Nếu chọn flex EVB, gói cơ khí kiểm gá riêng khi có mẫu.

## Tự kiểm

| Checklist | Đã kiểm |
|---|---|
| Master §§1–3, 5.1 và 16 | Đúng hai cảm biến, bốn lựa chọn trong một tờ trình, C cho phép tiếp tục nghiên cứu. Analog bench còn gate mua và lắp. |
| PCN-000772 tr. 1–2, DS-000139 tr. 6, 11–13, AN-000012 Bảng 1–2/Hình 5 | Kiểm EOL cho cả bare/flex, phân biệt điều kiện last-time-buy với listing. Kiểm mã, phân cực, port, stencil, xử lý và bao flex. |
| SLES177B tr. 3/trang PDF 24, SLAS831D tr. 1–2/trang PDF 136, DS20001685F tr. 15/51 | Đối chiếu chân PCM1808, TSSOP-14/30 và SOIC-8, hậu tố đóng gói, model Microchip đơn kênh. Báo sai số chân của bảng A3 trong revision cũ, đã sửa ở `40abf84`. |
| DS-INMP441-00 tr. 17/19 và DS-000139 tr. 11/13 | Kiểm mã, bao chip, đường cổng đáy, lỗ PCB và giả định cần đo lại. Đã xem cả bốn hình CAD tách lớp/mặt cắt và trang 13 của hai PDF ICS đã render. Poppler báo font thay thế trên trích xuất, kích thước và marking trên ảnh vẫn đọc được. |
| Chạy lại và so đầu ra | Kết quả ngân sách và hash nguồn ổn định qua hai lượt. CAD so 12 đầu ra với Wave 1E gồm 4 PNG, 3 STL, 2 JSON và phần DATA của 3 STEP. |
| Sai do kho cũ hoặc nhầm khu vực | GET trang chi tiết JLC và chính sách, so với bản chỉ mục cũ. Đọc riêng DigiKey US/UK và điều khoản VN. MPN xuất hiện trong trang quốc tế chưa xác nhận giao VN. |
| Sai do đếm trùng carrier, ship hoặc thiếu thuế | Tách baseline, tính lại từ tham số một lần cho mỗi phương án. Thuế/phí thực, cước chưa có và chi phí sunk PCM1808 được nêu trong công thức. |
| Sai do trộn bare, flex hoặc package ADC | Kiểm ký hiệu lô/marking và đường cổng riêng. So package DBT và PW bằng phụ lục TI. Gá rigid chờ G0 nếu dùng flex. |
| Master §15 và Evidence Integrity | Có lệnh, bàn giao, đường dẫn run, input/hash và giới hạn. Kiểm nội dung Markdown và liên kết tương đối, giữ các case FAIL của worker nguồn. |
