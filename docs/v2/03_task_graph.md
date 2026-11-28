# Đồ thị công việc V2 và điều kiện mở gate

Phân công theo Master §5–9, §14 và brief local `E:/PROJECTS/ong_nghe_dien_tu/flow/v2/`. W0 dùng `v2w/w0-audit` tại `E:/PROJECTS/ong_nghe_wt/w0-audit`, baseline `v2/dual-path`. Các gói kế tiếp dùng branch `v2w/<gói>` và worktree `E:/PROJECTS/ong_nghe_wt/<gói>` khi coordinator giao. Mỗi worker giữ file theo brief của gói. [Master](MASTER_PROMPT_V2.md) · [Baseline](00_baseline_and_scope.md).

```mermaid
flowchart TD
    W0["W0 · Audit, kiến trúc, đề xuất quyết định"]
    W0 --> B["B · Mô hình mic và DSP A/B"]
    W0 --> A["A · Sourcing và datasheet"]
    W0 --> C["C · So topology và mô phỏng AFE/ADC"]
    W0 --> D["D · Giao diện firmware và hồi quy digital"]
    W0 --> E["E · Đế, cartridge và đồ gá"]
    A --> S["A/C · Chọn ADC và AFE có điều kiện"]
    C --> S
    B --> X
    S --> X["B · Tích hợp transfer/noise AFE"]
    S --> I["C/D/E · Review clock, ICD, rail và schematic"]
    D --> I
    E --> I
```

```mermaid
flowchart TD
    I["ICD analog có điều kiện"] --> TA["Owner · Bench analog và nguồn"]
    G0["Owner/E · G0 theo nhánh, mẫu thật và kích thước"]
    G0 --> TA
    G0 --> G1["G1 · Đồ gá âm học và kiểm lặp"]
    G0 --> TD["Owner · Bench digital và nguồn"]
    D["Firmware digital qua hồi quy"] --> TD
    TA --> AB["G2/G3 · Đo A/B và phantom"]
    G1 --> AB
    TD --> AB
    AB --> R["G4 · Owner chọn cấu hình từ kết quả đo"]
```

| Gói / đầu mối | Input và đầu ra cần bàn giao | Điều kiện chuyển bước |
|---|---|---|
| `w0-audit` · default | SHA và hồi quy V1, bảng reuse, kiến trúc, quyết định đề xuất, blocker. | Coordinator rà diff, manifest, pin map và phạm vi claim. |
| `w1-sourcing` · A | Datasheet hãng, EOL, CSV sourcing theo MPN/package; linh kiện và carrier đã xác minh khả năng đặt. | A/C review nguồn, topology và lựa chọn dự phòng ADC. Giữ analog bench pending nếu sourcing chưa đạt. |
| `w1-afe` · C | Model A1/A2/A3, raw/CSV/manifest; gain, swing, noise, rail, clock và power. | Wave 2 đưa exact ADC/AFE đã review vào ICD, schematic và power tree có điều kiện. |
| `w1-dsp` · B + default | Model V1, PhysioNet/KAUH/synthetic có provenance; scaffold `ANA_DSP`/`AB_DSP`. | Sau input C, đưa transfer/noise model vào `AB_DSP03`. Kết luận đo cần raw A/B hiệu chuẩn. |
| `w1-fw` · D | Build V1, hợp đồng native → mono, backend abstraction và host test. | Phần ADC-specific đợi exact ADC, clock, slot và rail từ C/D. Xác nhận packing/clock trên bench. |
| `w1-mech` · E | File CAD có nguồn/license, đế và cartridge tham chiếu, checklist đo G0 và protocol G1. | Chốt hình học sau đo ống/board/port và thử lắp/kín; rà giao diện điện với C/D. |
| Waves 2–5 · coordinator và owner | Review chéo và bench package; T01, D-B01–02, A-B01–03, P-B01–02, G1–G4; index gói bàn giao. | Owner chạy phép đo trên phantom. Engineer review schematic/BOM/ICD/DFM trước việc PCB ở phase sau. Báo gate thiếu dữ liệu trong handoff. |

## Blocker tại Wave 0

| Hạng mục | Trạng thái và tác động | Điều kiện gỡ / phụ trách |
|---|---|---|
| Nguồn ICS-40730 và carrier | `PENDING_PROCUREMENT / BLOCKING_ANALOG_BENCH`. Hãng đánh dấu EOL, chưa có xác nhận đặt được đúng MPN hoặc mẫu đã lắp. | A xác minh nguồn, package, MOQ, giao, truy xuất lô và cách hàn bottom-port; owner chấp thuận ngoại lệ nếu cần. Nghiên cứu C/B vẫn chạy bằng input có provenance. [TDK InvenSense](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730). |
| AFE/ADC và ICD | `CONDITIONAL`. Chưa chọn exact topology/ADC/carrier. Clock, MCLK, mức logic, giắc, rail và gain chưa chốt. | A/C so ba topology; C/D/E rà schematic/ICD với input exact và thử clock ở board trước khi phát hành pinout. |
| Rail analog 5 V | `CONDITIONAL`; nếu chọn ADC cần 5 V, chặn chốt power design đến khi có rail đủ dòng và noise. | C xác minh nguồn lab cho bench, budget, ripple, sequencing và ground return; owner duyệt power architecture cuối. |
| AP2112, EN và C07 | `CONDITIONAL`; SIM01/SIM05 có giới hạn nhiệt/dropout, SIM02 RC-only FAIL ramp 50 ms. ADC error bound là tính toán, STOP được đánh giá lại sau reset. | Owner/C đo VIN/3V3/EN, dòng và nhiệt, ADC quanh ngưỡng, reset/dip và thời gian dừng UART tại T01/T10 hoặc P-B01/P-B02. [Bàn giao V1](../../hardware/HANDOFF_V1.md). |
| Đồng bộ annotation V1 | `CONDITIONAL`. Trang 7 schematic tái sinh còn ghi chờ ≥20 ms và giả định manifest của verify còn nhắc reset rời. Source mạch và firmware thực tế theo D35–D36. | Coordinator giao cập nhật chú thích và manifest ở scope schematic. Dùng 30 ms cho mọi thiết kế/test mới. [Handoff Wave 0](../../reports/handoff/v2_w0-audit.md). |
| G0–G1 cơ khí và phần cứng | `PENDING_HARDWARE`. Thiếu kích thước đo FT-801, OD/ID ống, mẫu breakout HS1271V, mẫu carrier analog, độ kín và độ lặp đồ gá. | E/owner ghi ảnh, kích thước, cách lắp, kiểm coupon/độ kín và reference phát thấp; gỡ G0 riêng theo nhánh. |
| G2/G3 và lựa chọn G4 | `PENDING_HARDWARE`. Thiếu raw digital/analog và đo A/B trên cùng FT-801, source, lực, geometry, gain/calibration. | Owner đo bench và phantom sau G0/G1. Giữ A/B inconclusive nếu uncertainty bao phủ chênh lệch. Digital bench có thể đi sớm theo điều kiện riêng. |
| ICBHI | `BLOCKED` đối với dataset ICBHI, do chưa có bộ WAV và metadata trong kho nguồn. | B cần mẫu hợp lệ cùng license, Fs và SHA256. KAUH v3 và synthetic có provenance riêng để làm replay. [Baseline dữ liệu](00_baseline_and_scope.md). |
| Quy định học phần | `PENDING_INSTRUCTOR_CONFIRMATION` ở các mục DevKit dùng lab, module ADC/op-amp, carrier ICS-40730 và yêu cầu số cảm biến/thu đồng thời. | Owner xác nhận với giảng viên trước fixture/triển khai chịu ràng buộc. Dựng fixture WROOM nếu DevKit bị giới hạn. |

Bàn giao kỹ thuật nhận ICD đã review và transfer/noise model. Khi có phép đo, bổ sung kết quả G2–G4. Phần đầu ra đo của §11–12 tiếp tục chờ owner nếu thiếu mẫu. Coordinator có thể chuẩn bị bàn giao digital và analog có điều kiện theo §13, §16. Layout, Gerber, chế tạo PCB và tích hợp APP/BLE thuộc các phase sau. [Master §11–16](MASTER_PROMPT_V2.md).
