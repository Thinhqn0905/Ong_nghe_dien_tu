# Bàn giao V2 · w2-power

## Task ID / Branch / Commit

**w2-power (Wave 2, profile default)** · `v2w/w2-power` · Baseline `36dda071f7bcea7c810196ba3da5e25ca89328a0`. Tra SHA commit bàn giao bằng `git log -1 --format=%H -- reports/handoff/v2_w2-power.md`. Manifest lưu SHA256 của các nguồn đã chạy trong worktree.

## Goal · Mục tiêu

Lập ngân sách và power tree cho từng cartridge. Rà AP2112, so nguồn 5 V cho PCM1808 + AFE, khảo sát độ nhạy ngưỡng pin analog và chuẩn bị cấu hình thử. [Master V2 §§1–3, 10, 15–16](../../docs/design/MASTER_PROMPT_V2.md)

## Inputs and source revisions · Đầu vào

- D15–D36, trọng tâm D25/D31/D32/D35/D36 và D-V2-06. Đối chiếu meta ở repo chính, HANDOFF_V1, output contract, C06/C07, báo cáo SIM01/02/05 và sơ đồ nguồn V1. [Quyết định](../../decisions/DECISIONS.md) · [Bàn giao V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) · [Output contract](../../docs/02_output_contract.md)
- AFE A1 `4913e8dd785e4ee7e91859708929162910fe8af7:docs/design/afe/reference_netlist.md` và ICD `dbb20f2169741b72cf1fdf65699bd0c54e022fbb:hardware/handoff/08_pin_map_icd.md` đọc từ Git. A1 và ICD cùng cấp 5V_ANA cho MCP6022 và PCM1808 VCC. Pin 8 J_CART là 5V_ANA, pin 1 là 3V3_CART, pin 2/5 là hồi. C/D cần đối chiếu khác biệt GPIO7/GPIO8, thứ tự header A1/J_CART và thời gian discard AFE trước C1.
- Chín tài liệu PDF kiểm chữ ký `%PDF-` và SHA256. MT3608 Rev. 1.0 và TPS7A20 SBVS338H mới lưu ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Danh mục ghi URL tải, thời điểm UTC, SHA256 và trang dùng. Listing Hshop, Linh Kiện Đây Rồi và Shopee VN mở ngày 29/11/2026 theo Asia/Bangkok. [Nguồn kỹ thuật](../../docs/design/power/sources.json) · [Listing và trạng thái](../../docs/design/power/power_tree.md#listing-đã-mở-ngày-29112026-giờ-địa-phương)

## Commands executed / tool versions · Lệnh và công cụ

~~~powershell
$env:PYTHONIOENCODING = 'utf-8'
py -3.10 simulation/python/power_v2/run.py --case baseline
py -3.10 simulation/python/power_v2/run.py --case replay
git diff --cached --check
~~~

Hai lượt bàn giao exit 0. Runner gọi `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe -b -ascii <PWR_SIM0x.cir>` trong thư mục từng run. Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8, LTspice 24.0.12. Dùng pdftotext/PyMuPDF để tra trang nguồn và render lại PDF đồ thị. Dùng Markdown và Edge qua Playwright để xem trước bản in của hai tài liệu. Các run dùng giờ UTC.

## Artifacts and evidence paths · Tệp bàn giao

- [Power tree, bảng và quy trình bench](../../docs/design/power/power_tree.md) · [Entry point](../../simulation/python/power_v2/run.py) · [Mạch lọc thử](../../simulation/ltspice/power_v2/filter_5v.inc).
- Thư mục gốc run `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Mỗi run có `manifest.json` với input/output SHA256. PWR_BUDGET01 có `thermal.csv`, `boost_current.csv`, `battery.csv`, `summary.json`. PWR_SIM01–03 có .cir/.inc/.raw/.log, `metrics.csv`, PNG 300 dpi và PDF vector.

| Test | Lượt bàn giao | Lượt tái lập |
|---|---|---|
| PWR_BUDGET01 | `20261128T174954Z_PWR_BUDGET01_baseline` | `20261128T175010Z_PWR_BUDGET01_replay` |
| PWR_SIM01 | `20261128T174954Z_PWR_SIM01_filter_baseline` | `20261128T175010Z_PWR_SIM01_filter_replay` |
| PWR_SIM02 | `20261128T175000Z_PWR_SIM02_filter_baseline` | `20261128T175016Z_PWR_SIM02_filter_replay` |
| PWR_SIM03 | `20261128T175003Z_PWR_SIM03_filter_baseline` | `20261128T175018Z_PWR_SIM03_filter_replay` |

Các lần debug và số của bản nháp trước khi ghép A1/ICD vẫn trong run riêng. PWR_SIM01 lúc 17:43:22 UTC **BLOCKED** do cửa sổ .meas lệch offset của .tran. PWR_SIM03 lúc 17:43:54 UTC **BLOCKED** khi đối chiếu pha/phức, sau đó quy định Rser của L trong netlist để tránh điện trở mặc định ngoài mô hình giải tích.

## Results · Kết quả

| Hạng mục | Kết quả | Trạng thái |
|---|---|---|
| AP2112 | 104,5 mA digital / 113,6 mA analog trên 3V3 ở ca DC stress, so với ≤191 mA liên tục ở 4,95 V/45 °C. Kịch bản BLE +20 dBm 348,5/357,6 mA cần trace Vin/I và duty riêng. | CONDITIONAL |
| Rail analog A1 | 10,85 mA ca typ, 14,2 mA DC stress, 20 mA bước thử trên 5V_ANA. Nguồn lab 3,30 V + 5,00 V làm baseline. MT3608 và LC có damping là ứng viên thử 3×AA. | CONDITIONAL, PENDING_HARDWARE |
| 1,2 MHz, 100 mVpp | Cấp thẳng 99,994 mVpp **FAIL**. Hai LC 0,0559/0,0537 mVpp. | Hai LC PASS trong mô hình so mốc 1 mVpp |
| 2 kHz, 20 mVpp | Cấp trực tiếp/LC/LC + RC cho 20,000/20,289/18,786 mVpp. | FAIL cả ba trong mô hình |
| Cộng hưởng AC | LC đơn +7,35 dB ở 15,14 kHz, LC + RC khoảng 0 dB ở đỉnh sweep. | LC đơn FAIL so +3 dB |
| Pin | Tái lập bound D36 117,07 mV tại 4,00 V. Đáy TP cho analog thử ở 3,85 V. Mốc D31 thiếu biên ở 22/24 ca analog, hai ca còn lại dư dưới 2 mV. | Các ca vượt biên giữ FAIL trong CSV. Ngưỡng analog PENDING_HARDWARE |

## Scope of evidence · Phạm vi bằng chứng

**MODEL_SIM** cho ngân sách và mạch RLC kích lý tưởng. Số typ/max hãng có phiên bản, trang và điều kiện. VIN min của module trong phép thử, mốc 1 mVpp/+3 dB và giả định tải/hiệu suất là **DESIGN_ASSUMPTION**. **PENDING_HARDWARE** cho rail, hiệu suất, ripple thực, PCM noise, ramp/EN, nhiệt, dropout và hiệu chuẩn VBAT. **PENDING_PROCUREMENT** cho mẫu module và ICS-40730. Gate C1 phụ thuộc review AFE/ICD, schematic và bộ linh kiện thực.

## Limitations / assumptions · Giới hạn

- WROOM modem-sleep typ và RF peak ở điều kiện hãng. 500 mA là khả năng nguồn yêu cầu tại WROOM. Dòng boot/PSRAM, tải carrier, tổng trung bình và peak khi thu chưa có trace. Dòng PCM1808 ở 48/96 kHz và bias A1 chỉ dùng để đặt tải khảo sát cho 16 kHz slave.
- MT3608 chưa có đặc tính ở 14,2 mA, fixture và pack thật. PWR_SIM01–03 bỏ qua converter loop, model PFM, ESL/dây, tải động và ghép EMI. SLES177B thiếu PSRR định lượng để suy từ ripple VCC ra PCM. Cần baseline nguồn lab và đo A/B đúng gain/clock.
- Sụt tải dùng Thévenin và 60% hiệu suất trong quét ngưỡng. C07 chưa bao phủ drift thật, trễ giữa mẫu và transient ngắn, tải khởi động, biến thiên holder và ngắt lặp khi pin hồi. SIM01/SIM02/SIM05 gốc dùng phần cứng V1. Khối boost và inrush còn giả định, nên dùng PWR_BUDGET01 để rà điểm DC và cập nhật T01 để kiểm tải/ramp/EN, không áp kết quả V1 cho topology mới.

## Impact on V1 and shared interface · Ảnh hưởng

Giữ AP2112 **CONDITIONAL** và D31/D32/D35/D36 cho digital. Dòng mic và pin J2 kế thừa. Hồ sơ SIM02 RC-only FAIL ramp 50 ms và 7 FAIL nhiệt SIM05 Rev.B được giữ. Supervisor rời thuộc HISTORY. Gói nguồn khớp mapping rail của A1/ICD đã commit. Nguồn lab nối qua fixture cô lập VBUS, pin, LDO và rail module theo cấu hình đang đo, giữ chung GND.

## Open decisions / next step · Đề xuất

**D-V2-06 đề xuất bổ sung.** Dùng lab 3,30 V cho WROOM/ICS-40730/PCM1808 VDD và 5,00 V cho MCP6022/PCM1808 VCC để lấy baseline. Với 3×AA, thử MT3608 + LC có nhánh RC và giữ **CONDITIONAL**, có thể thử post-LDO khi đủ headroom. T01 xác minh tương quan dòng, hiệu suất, nhiệt, ripple/PCM, sequencing và VIN dưới tải. Đề xuất 4,05 V và 4,25 V là các mốc chạy stress analog theo kịch bản đã nêu. Firmware chỉ đổi ngưỡng analog sau khi owner duyệt theo trace. Ghi bổ sung vào D-V2-06 do coordinator phụ trách.

**Đề xuất cho Codex-E, mục `hardware/handoff/09_power_budget.md`.** Dẫn về power tree, cập nhật J_CART 5V_ANA cấp cả MCP6022 và PCM1808 VCC, 113,6 mA trên 3V3 và 14,2 mA trên 5V_ANA ở ca DC stress, cấu hình lab ưu tiên và điều kiện dùng boost. Giữ gate 5 V ở **PENDING_HARDWARE** tới khi có bằng chứng riêng. Gói w2-power bàn giao đề xuất qua tệp này.

## Tự kiểm

| Dòng yêu cầu | Đối chiếu |
|---|---|
| §§1–3, 10.1 · Hai nhánh, rail, đỉnh/trung bình | WROOM v1.8 tr. 27–29 Bảng 6-2/5/6. INMP441 tr. 4 Bảng 1. ICS-40730 tr. 3 Bảng 1. MCP6022 tr. 3 §1. PCM1808 tr. 3–4, 6 §6.5. So A1/ICD ở hai commit ghi trên, chỉ 5V_ANA AFE/ADC và pin 8 NC ở digital. |
| §10.1 · Lab/USB/boost, lọc, nhiễu | PCM1808 tr. 8 Hình 2, tr. 16 §7.3.4, tr. 19 Hình 26, tr. 21 §§9–10.1. MT3608 tr. 1, 3, 5–6 và TPS7A20 tr. 5–7. Đối chiếu 3 listing và tách số người bán khỏi mô hình. |
| §10.2 · Nhiệt, dropout, pin/reset | AP2112 tr. 3, 8, 12. E91 tr. 1. WROOM §4.5 tr. 16 Bảng 4-6. Đối chiếu TP sau SW1, D31–D36, C06/C07; xác nhận chạy lại bound 117,07 mV và 191,42 mA chưa làm tròn. |
| §10.3 · Tích hợp | Đọc manifest SIM01, SIM02, SIM05 Rev.B, so sự khác nhau của tải V2. Netlist/hàm truyền cho rail 5 V, điều kiện đo T01 và chú thích GPIO8/5V_ANA khớp ICD đề xuất. |
| §§15–16 · Bằng chứng và tái lập | Kiểm SHA256 input/output của tám manifest và so byte CSV/summary/PNG/vùng dữ liệu RAW giữa hai lượt. Xem từng trang PDF đồ thị, kiểm trục, legend, đơn vị, căn lề và dấu FAIL trong CSV. Xem bản in 5 trang power tree và 3 trang handoff. |

- **Sai rail của MCP6022 hoặc cộng trùng dòng.** So pin 8 của U2 trong A1 và 5V_ANA tại J_CART. Tính lại 3V3 = 113,6 mA, 5V_ANA = 14,2 mA với đúng rail. Hạn chế dùng số 48 kHz làm phân bổ khảo sát.
- **Sai biên VIN vì nhầm OCV hoặc chiều sai số ADC.** Giải nghiệm điện áp cao và thế ngược kiểm KVL ở thời điểm đọc và đỉnh. Tái lập D36 tại 4,0 V, dùng bound cho overread. So kịch bản Rcommon và bước tải khác nhau, giữ hai ca sát biên trong CSV.
- **Sai ripple do cửa sổ hoặc dùng sai thang đo.** Đối chiếu p-p .meas với p-p từ RAW và biên độ hàm truyền, sai lệch ≤2% theo tiêu chí runner. So phức AC mỗi điểm với RLC giải tích, dung sai tương đối 0,1%. Giữ ca 2 kHz FAIL dù ra dưới mốc ở 1,2 MHz.
- **Overclaim vì thiếu PSRR/nguồn bán.** Đối chiếu TI §6.5/§9 và trang spec nhà bán. Bộ lọc chỉ cho nhiễu dẫn trong mô hình và cần đo PCM cùng fixture kiểm soát. Việc giao hàng, chip thật và khả năng boost ở tải nhẹ còn phải xác minh.
