# M-W4 · Hồ sơ phần cứng V3

**Task ID** M-W4 / m4-hw-docs · **Branch** `m3w/m4-hw-docs` · **Commit nguồn kiểm lặp** `d84e91cab36e8ad58161faad5ebdbd4811e4c6d2` · **Baseline** `eccbdf5d43f0f9465b65b260845409a80717ed27`. Commit bàn giao chứa báo cáo này và hai ghi chú đối chiếu chữ trên PDF KiCad.

## Mục tiêu và đầu vào

Hồ sơ phần cứng hiện hành mô tả một main dùng chung cho A-D, A-A và B2, đúng 01 INMP441 + 01 ICS-40730. Đọc spec §0–3, §13, audit M-W0, bảng công việc và D-V3M-01…12. Spec ban đầu còn mục lắp một nhánh của V2 và đường dẫn từ trước khi đổi tên. D-V3M-10, D-V3M-11 và D-V3M-12 quyết định pin analog, manifold B2 và tên thư mục hiện hành. Brief giao phần hồ sơ M-W4; task graph giao tích hợp tổng thể cho coordinator. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Audit](../../mechanical/adapter/audit_baseline.md) · [Task graph](../../mechanical/adapter/task_graph.md) · [Quyết định](../../decisions/DECISIONS.md)

Đầu vào kiểm là source/netlist main và A1, firmware preset `dual`, hợp đồng USB I2S5, dữ kiện datasheet ghim trong repo chính và bảng BOM hiện hành. Datasheet đã lưu có URL, SHA-256 và ngày truy cập trong manifest kiểm fixture. [Điện dual](../../docs/design/electrical/dual_icd.md) · [Firmware USB](../../docs/design/fw/dual_usb_capture.md) · [BOM](../../hardware/handoff/07_bom.csv)

## Lệnh

Chạy từ gốc worktree bằng PowerShell, Python 3.10.11 và KiCad 10.0.8.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
py -3.10 hardware/schematic/main/verify.py --case v3_dual
py -3.10 hardware/schematic/main/verify.py --case v3_dual --repeat-of "$runs/20261129T032353Z_HW_SCH_v3_dual"
py -3.10 docs/design/electrical/check_dual.py
py -3.10 docs/design/electrical/check_dual.py --case repeat
py -3.10 hardware/breadboard/check_fixture_netlist.py
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of "$runs/20261129T032355Z_V2-W2C_schematic"
$files = @(git diff --name-only eccbdf5 -- '*.md')
py -3.10 hardware/handoff/check_relative_links.py @files
```

## Sản phẩm và kết quả

- Hồ sơ hiện hành gồm kiến trúc A-D/A-A/B, ICD đúng J2/J_DIG và J7/J_ANA, PCB/đầu nối/nguồn, firmware, quy trình fixture, điểm mở, MG0–MG8 và phiếu kỹ sư. Phiếu 16 giữ bảng giao việc và thêm kiểm GPIO21, fan-out BCLK/WS, hai bó dây và USB raw. [Bàn giao](../../hardware/HANDOFF.md) · [Phiếu 16](../../hardware/handoff/16_engineer_acceptance.md)
- **Main PASS** trên cả `20261129T032353Z_HW_SCH_v3_dual` và `20261129T032809Z_HW_SCH_v3_dual`. ERC 0 lỗi/0 cảnh báo, 33 net, 27 NC, 52 linh kiện có footprint và sáu đối chứng lỗi của verifier. Source, netlist và 9 PNG khớp khi chạy lại.
- **Điện dual PASS 55/55**, giữ 5 đối chứng FAIL theo kỳ vọng. `20261129T032353Z_M1_DUAL_ICD_baseline` và `20261129T032809Z_M1_DUAL_ICD_repeat` cho cùng kết quả. **Fixture PASS 8/8**, bảng circuit khớp giữa `20261129T032353Z_M4_FIXTURE_netlist` và `20261129T032809Z_M4_FIXTURE_netlist`.
- **A1 PASS** ở `20261129T032355Z_V2-W2C_schematic` và `20261129T032810Z_V2-W2C_schematic`, ERC 0/0, 21 net, 42 BOM/footprint và 9 ca lỗi cố ý. Bốn PNG trang và PNG footprint khớp khi chạy lại.
- Script kiểm toàn bộ link tương đối trong tệp Markdown sửa và cả báo cáo này. Log, đối chứng link thiếu, net lỗi độc lập và manifest lưu ở `20261129T033134Z_M4_HW_DOCS_review`. Các run nằm tại `E:/PROJECTS/ong_nghe_dien_tu/runs/`. [Script kiểm link](../../hardware/handoff/check_relative_links.py)

## Phạm vi bằng chứng và giới hạn

TOOL_CHECK bao gồm netlist, ERC, fixture, link và tái lập hình. Dữ liệu USB hiện có thuộc FIRMWARE_BUILD/SYNTHETIC_TEST, âm học B2 thuộc MODEL_SIM và CAD thuộc CAD_PREVIEW_READY. G0, timing, USB/alignment, kiểm nguồn, phantom và fit thực tế PENDING_HARDWARE. Coupon PENDING_COUPON; MG6 BLOCKED; MG8 HANDOFF_DRAFT chờ kỹ sư ký phiếu 16.

PDF main tr. 9 vẫn hiển thị Value `J_CART` cho J7. PDF A1 tr. 4 ghi GPIO6 như fixture. Hai README giải thích cách tra đúng refdes và DIN của main V3. Schematic, firmware, bằng chứng cũ và dữ liệu đo nằm ngoài phạm vi thay đổi. [Main](../../hardware/schematic/main/README.md) · [A1](../../hardware/schematic/cartridge_a1/README.md)

## Ảnh hưởng V2

Snapshot bàn giao còn ở [tag v2-handoff](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V2.md). Giữ UART cho fixture một nhánh và các case hồi quy generator. Bằng chứng cũ tiếp tục dùng trong phạm vi revision ghi trong từng run, gồm kiểm `20261128T175702Z_V2_W2_XCHECK_regression`, `20261128T180253Z_V2_W2_C1_b`, `20261128T171550Z_W1E-CAD_release` và `20261128T174618Z_W2-CAD_repeat`. [Regression](v2_w2-xcheck-compare.md) · [Mô hình A1 và nguồn](../../hardware/handoff/06_simulation_summary.md) · [Run CAD](v2_w2-cad-connector.md) · [Kiểm bàn giao](v2_w5-release.md)

Giữ các ca FAIL ramp RC 50 ms, nhiệt AP2112, clipping gain 20×/40×, ripple boost, F1 cũ 4,430 V và cắm ngược J6 khi tụ còn điện. Giữ raw/manifest của các đối chứng lỗi trong run tương ứng. [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) · [Run LTspice](v2_w2-pwr-5v-sim.md)

## Câu hỏi cho owner và đề xuất quyết định

Chưa phát sinh quyết định về chi phí, linh kiện chính hay phạm vi. Các duyệt đang mở về nguồn mic/carrier và ngoại lệ mua tiếp tục ở HW-01/CR12. D-V3M-01…12 đủ để chốt nội dung hồ sơ. Kỹ sư ghi phạm vi tiếp nhận trên SHA tích hợp cuối qua MG8. [Điểm mở và phụ trách](../../hardware/handoff/14_OPEN_ISSUES.md)

## Tự kiểm

| Hạng mục | Đối chiếu | Kết quả |
|---|---|---|
| A-D/A-A/B, một main, đúng hai mic, B2 | Spec §1, D-V3M-02/05/06/11, BOM và ICD cơ khí | Hai dòng mic đều có lượng 1. B2 có hai port/gioăng, G0 và coupon còn chờ. |
| J2/J7 và hai dây hồi GND trên J7 | JST eXH tr. 1, 3–5; netlist main/A1; D-V3M-10 | XH6P/8P bước 2,50 mm, J7/A1.J1 1:1, 5 V chỉ circuit 8. Hai harness độc lập và thử fit đồng thời. |
| DIN và clock | WROOM v1.8 tr. 11–12 Bảng 3-1; INMP441 Rev. 1.1 tr. 5/10–12; PCM1808 SLES177B tr. 7, 16–18 Bảng 2–3 | GPIO6/pad 6 digital, GPIO21/pad 23 qua R28/TP10 analog; BCLK/WS GPIO4/5 chung, MCLK GPIO8. Timing thật PENDING_HARDWARE. |
| Nguồn, AFE và port âm | SLES177B tr. 3–4, 21–22; DS-000139 Rev. 1.1 tr. 6, 8, 11; D-V2-16/24/25 | Giữ A1 gain 10×, OUT− NC, strap 000, rail 3,3 V/5 V và CC 30 mA. Tải, nhiệt, backfeed và mẫu thật còn chờ. |
| Capture và gate | D-V3M-08/09/12, spec §13, preset và hợp đồng I2S5 | Main dùng USB I2S5; fixture UART dùng GPIO6. Kiểm riêng nguồn/VBAT và độ trễ vật lý. Phiếu 16 có đủ bốn điểm review dual. |
| Hiển thị | PNG 150 dpi của main tr. 1–9, A1 tr. 1–4, PNG footprint A1 và bản vẽ JST tr. 3–5 | Đã xem từng trang. Rà nhãn/dây, vị trí TP10/R28, khung trang, cực tụ và footprint. Kiểm số cột bảng Markdown và đích neo nội bộ. |

Các cách hồ sơ có thể sai đã kiểm trực tiếp:

1. **DIN nối chung hoặc dùng nhầm pad.** Verifier giữ ca nối chung DIN và mất TP10. Ca có tên `wrong_din_pad` trong verifier hiện có bắt thay đổi danh sách NC; thêm đối chứng độc lập đổi chính pad U1.23 của DIN_ANA_MCU sang pad 17 trong bản net thử. Checker trả FAIL đúng net analog.
2. **Nối lệch hốc hoặc đưa 5 V vào clock.** Checker fixture so đủ 8 circuit và net nguồn; verifier main/A1 bắt ca tráo nguồn và chân clock. Diễn giải tr. 3–5 JST dùng No. 1 circuit, hướng mặt ghép đối diện phản chiếu.
3. **Dùng preset UART GPIO6 trên analog main.** So wiring/FT-2R với source preset và ICD. Main dùng `dual`; fixture một nhánh dùng `pcm1808` hoặc `bench_ft2r`. FT-2R cấp thẳng TP2 và thiếu VBAT hợp lệ chỉ dùng cho kiểm điện trên main.
4. **Link gãy sau đổi tên hoặc trỏ nhầm mục.** Chạy kiểm đích cho toàn bộ Markdown sửa, rà anchor/link nguồn và giữ ca đích thiếu trả FAIL.
