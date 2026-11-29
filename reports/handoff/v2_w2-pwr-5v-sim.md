# Bàn giao V2 · w2-pwr-5v-sim-cont

## Task ID / Branch / Commit

`w2-pwr-5v-sim-cont` · profile codex-C · branch `v2w/w2-pwr-5v-sim`.
Tiếp tục sáu file dở dang từ baseline `392632d`; đã `git merge v2/dual-path` fast-forward đến `467696a3eb59c21bfb4053209f0894ac0d3878cd` trước khi sửa. Commit bàn giao: `git log -1 --format=%H -- reports/handoff/v2_w2-pwr-5v-sim.md`.

## Goal

Mô phỏng J6 → F1 → Q2 AO3401A → TP9/J7.8 (Value J_CART) → J1.8 của cartridge A1. Giữ F1 cũ 100 mA/15 Ω như ca lịch sử **FAIL**; kiểm F1 **MF-NSMF020X-2** theo D-V2-16, DC/xung/inrush/đảo cực nguội và cắm ngược khi tụ còn điện. Đối chiếu Python độc lập, tái lập và bàn giao ở mức **MODEL_SIM / CONDITIONAL / PENDING_HARDWARE**.

## Inputs and source revisions

- [Master §§1–3, 10, 15–16](../../docs/design/MASTER_PROMPT_V2.md), [D15–D36, D-V2-10/12/15/16](../../decisions/DECISIONS.md), [output contract](../../docs/02_output_contract.md), [power tree](../../docs/design/power/power_tree.md), [hồ sơ F1](../../docs/design/power/f1_selection.md), [V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md). Brief gốc và meta đọc ở repo chính theo đường dẫn tuyệt đối; không sửa meta/quyết định.
- [Main netlist](../../hardware/schematic/main/main.net), [A1 netlist](../../hardware/schematic/cartridge_a1/cartridge_a1.net), [BOM MAIN_F1](../../hardware/handoff/07_bom.csv): F1.2 → Q2.3 drain, Q2.2 source → TP9/J7.8, Q2.1 gate qua R26 10 kΩ về GND. Diode thân từ drain sang source. J6.2 là GND. Runner kiểm topology và MPN thực tế, gồm ref KiCad J7 cho Value J_CART.
- Tụ trực tiếp: C4 100 nF + C5 1 µF + C9 100 nF + C10 10 µF = **11,2 µF**. R4/R5 10 kΩ/10 kΩ, C3 47 µF tại VMID giữ riêng; kiểm cả hai đầu tụ vào rail/GND. Không cộng tụ 3V3 hoặc VREF vào tụ nạp trực tiếp.
- Ngân sách tải: BLOAD 13,95 mA + divider thực khoảng 0,25 mA, xung thêm 5,8 mA. Dây vòng **1 Ω**, chia đều trước J6 và sau TP9; `vin` là cọc nguồn trước dây, `source` là TP9, `ana` là chân IC. Đo sụt RF1 và Q2 riêng, không cộng dây vào sụt F1.
- [Đối chứng độc lập](v2_w2-xcheck-5v.md), hàm `load_case` từ [xcheck_5v/run.py](../../simulation/python/xcheck_5v/run.py), giữ nguyên source. Entry point lịch sử đó khóa F1 cũ nên không chạy nguyên entry point với BOM mới; runner này chỉ tái sử dụng hàm tính độc lập với đầu vào khai báo, không lấy nghiệm LTspice làm đầu vào bảng DC/xung.

| PDF hãng ở `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/` | Trang / điều kiện dùng |
|---|---|
| [Bourns MF-NSMF Rev. AF 09/26](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf), `Bourns_MF-NSMF_v2-w2-f1-select.pdf` | Tr. 1: MF-NSMF020X Rmin 0,60 Ω, R1max 3,3 Ω ở 23 °C sau reflow 1 h; Ihold 0,20 A, Itrip 0,40 A, trip max 0,6 s tại 1 A. Tr. 3: Ihold 0,14 A ở 60 °C, 0,10 A ở 85 °C. Hai mốc 3,5 Ω/25 °C và 5 Ω/60 °C là tiêu chí D-V2-16, chờ đo. |
| [AOS AO3401A Rev. 3.1, 12/2023](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf), `AO3401A.pdf` | Tr. 1–2: VGS ±12 V; RDS(on) 47 mΩ typ / 60 mΩ max tại −4,5 V, ID −3,5 A, TJ 25 °C. Không có hàng guaranteed riêng tại −5 V. Ciss/Coss/Crss 645/80/55 pF typ tại VDS −15 V, 1 MHz. IDSS max 1/5 µA tại −30 V và 25/55 °C. |
| [TI PCM1808 SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf), `PCM1808_SLES177B.pdf` | Tr. 4 §§6.1/6.3: VCC hoạt động 4,50–5,50 V, absolute minimum −0,3 V. Tr. 6 §6.5: ICC 8,6 mA typ / 11 mA max, VCC 5 V/VDD 3,3 V/25 °C, master 48/96 kHz. Tr. 19 Hình 26: bypass 100 nF + 10 µF. |
| [Microchip DS20001685F](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf), `MCP6022_DS20001685F.pdf` | Tr. 3 §1: 2,50–5,50 V, IQ 1,0 mA typ / 1,35 mA max mỗi kênh, IO=0; dùng 2,7 mA cho hai kênh. |

Bốn PDF local đều kiểm `%PDF-` và SHA256 cố định trong runner. Mỗi manifest ghi đầy đủ hash/URL/revision/trang/ngày kiểm lại bản lưu. Không tải PDF mới hoặc thay tài liệu nguồn.

## Commands executed / tool versions

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
py -3.10 simulation/python/power_v2/j6_5v.py --case baseline
py -3.10 simulation/python/power_v2/j6_5v.py --case replay
py -3.10 E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222828Z_PWR_SIM05V_QA_review/audit.py
git diff --cached --check
```

Runner gọi `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe -b -ascii` riêng từng case. LTspice 24.0.12, Python 3.10.11; NumPy/Matplotlib và PyMuPDF ghi bản thực tế trong manifest. Engine 25 °C, Gear, `reltol=1e-5`, `abstol=1p`, không nén RAW, **threads=1**. Ca RON 120 mΩ là độ nhạy nóng, không phải giải nhiệt tại 60 °C. Probe RC trong run QA xác nhận bản LTspice này nhận một luồng; probe không phải bằng chứng đường J6.

## Artifacts and evidence paths

- [Entry point + tự kiểm](../../simulation/python/power_v2/j6_5v.py), [model chung](../../simulation/ltspice/power_v2/j6_5v_behavioral.inc).
- [PWR_SIM05V_01 DC/xung](../../simulation/ltspice/power_v2/PWR_SIM05V_01.cir), [02 inrush](../../simulation/ltspice/power_v2/PWR_SIM05V_02.cir), [03 ngược cực nguội](../../simulation/ltspice/power_v2/PWR_SIM05V_03.cir), [04 tụ còn điện](../../simulation/ltspice/power_v2/PWR_SIM05V_04.cir).
- [QA manifest](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222828Z_PWR_SIM05V_QA_review/manifest.json>) · [Cặp run, kiểm hash và tái lập](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222828Z_PWR_SIM05V_QA_review/checks.json>). Mỗi run có `runner_snapshot.py`, `metrics.csv`, `summary.csv`, `result.png` 300 dpi, `result.pdf` vector một trang; 01/04 có `xcheck.csv`. Mỗi case giữ `.cir/.inc/.raw/.log`, console, `waveform.csv`; manifest băm từng artifact.

| ID / số ca mỗi lượt | Baseline cuối | Replay cuối |
|---|---|---|
| PWR_SIM05V_01 / 32 | [20261128T225518Z_PWR_SIM05V_01_baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225518Z_PWR_SIM05V_01_baseline/manifest.json>) | [20261128T225548Z_PWR_SIM05V_01_replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225548Z_PWR_SIM05V_01_replay/manifest.json>) |
| PWR_SIM05V_02 / 21 | [20261128T225547Z_PWR_SIM05V_02_baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225547Z_PWR_SIM05V_02_baseline/manifest.json>) | [20261128T225619Z_PWR_SIM05V_02_replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225619Z_PWR_SIM05V_02_replay/manifest.json>) |
| PWR_SIM05V_03 / 8 | [20261128T225618Z_PWR_SIM05V_03_baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225618Z_PWR_SIM05V_03_baseline/manifest.json>) | [20261128T225644Z_PWR_SIM05V_03_replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225644Z_PWR_SIM05V_03_replay/manifest.json>) |
| PWR_SIM05V_04 / 14 | [20261128T225629Z_PWR_SIM05V_04_baseline](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225629Z_PWR_SIM05V_04_baseline/manifest.json>) | [20261128T225654Z_PWR_SIM05V_04_replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T225654Z_PWR_SIM05V_04_replay/manifest.json>) |

**QA cuối:** 1.067 file input/output khớp SHA256; mọi CSV/netlist/PNG và pixel của tám PDF render trùng theo từng cặp. Tám PDF đều một trang, toàn bộ bbox nhãn nằm trong trang; đã xem bốn PNG 300 dpi và bốn trang render độc nhất, các bản replay trùng pixel.

## Results

| Ca tại nguồn 4,75 V, dây vòng 1 Ω | DC tại IC (V) | Xung 1 ms (V) | Kết luận PCM1808 |
|---|---:|---:|---|
| Bourns 3,3 Ω / Q2 60 mΩ | 4.68816 | 4.66288 | PASS · MODEL_SIM |
| Tiêu chí 25 °C: 3,5 Ω / 60 mΩ | 4.68532 | 4.65888 | PASS · MODEL_SIM |
| Tiêu chí nóng: 5 Ω / 120 mΩ | 4.66320 | 4.62772 | PASS · MODEL_SIM |
| F1 cũ 15 Ω / 60 mΩ | 4.52233 | 4.42969 | FAIL xung |

32/21/8/14 ca tương ứng bốn ID: **75 ca mỗi lượt**, 150 ca ở cặp cuối. Giữ 21 metric FAIL mỗi lượt: 4 ở DC/xung F1 cũ/stress, 4 ở control lỗi cố ý, 13 ở thử chặn dòng khi tụ còn điện (gồm ca giảm bước).

- Xung 100 µs: F1 nóng **4.63583 V**, F1 cũ **4.48237 V (FAIL)**. F1 nóng/xung 1 ms sau trừ 25 mV dự trù còn **4.60272 V**; dự trù là giả định, không phải ripple đo.
- F1 nóng/DC: ΔVF1 **70.9157 mV**, ΔVQ2 **1.7023 mV**. Sai lệch KVL lớn nhất **4,735 µV**, nhỏ hơn 10 µV.
- Inrush nguồn 5,25 V, F1 0,6 Ω/ramp 1 µs: I(J6) peak **2.71635 A**, dòng tụ trực tiếp **2.71561 A**, |dI/dt| peak **3136071 A/s**. F1 3,5 Ω/ramp 1 µs: **0.994137 A**. Chưa mô hình CC nguồn.
- Cắm ngược nguội: rò DC lớn nhất **1,04993 µA** (4–5 ms), thấp hơn tiêu chí mô hình 2 µA; sáu ca đúng topology không vi phạm −0,3 V. Hai control lỗi đều FAIL. Không suy bảo đảm rò theo nhiệt từ kiểm này.
- Giảm maxstep 2→1 µs: chênh đỉnh inrush **0** ở độ chính xác `.meas`; dòng kênh Q2 khi tụ nạp đổi **5,086×10⁻¹¹ tương đối**, đều <1%.

**Cắm ngược khi còn điện: FAIL tiêu chí chặn dòng ngược của kênh Q2.** Deck 04 giải điểm làm việc với nguồn +5 V, ngắt J6 ở 90 µs, đổi nguồn thành âm khi đang hở, nối lại ở 110 µs qua tiếp điểm 1 mΩ giả định. Không dùng `.ic` áp đặt lên các nút ký sinh. Tại −5,25 V/F1 5 Ω/dây 1 Ω, rail còn khoảng 4,889 V; VGS ban đầu khoảng −4,9 V nên kênh vẫn mở. Dòng ngược kênh khoảng **1,673 A**, diode thân chỉ cỡ pA. Với F1 3,5 Ω, dòng kênh khoảng **2,228 A**. Thay F1 giảm R không giải quyết cơ chế này. Đây là kết quả mô hình, chưa phải dòng đo thật hoặc chứng nhận SOA.

Control tắt kênh sau khi ngắt J6 hạ dòng ngược BQ2 xuống khoảng 2 µA; J6 vẫn có xung dịch chuyển qua điện dung ký sinh khi đóng tiếp điểm. Vì vậy không dùng riêng đỉnh I(VJ6) để kết luận kênh Q2 dẫn. Ca nguội tách cửa sổ dòng DC 4–5 ms khỏi đỉnh quá độ.

### Bảng Python / LTspice / sai lệch / kết luận

| Đại lượng / ca | Python | LTspice | LT − Python | Kết luận |
|---|---:|---:|---:|---|
| DC F1 3,5 Ω | 4.685248 V | 4.685320 V | +0.0720 mV | Khớp ≤2 mV; rail PASS |
| DC F1 nóng 5 Ω | 4.663096 V | 4.663200 V | +0.1040 mV | Khớp ≤2 mV; rail PASS |
| Xung 100 µs, F1 nóng | 4.635974 V | 4.635830 V | -0.1437 mV | Khớp ≤2 mV; rail PASS |
| Xung 1 ms, F1 nóng | 4.627600 V | 4.627720 V | +0.1200 mV | Khớp ≤2 mV; rail PASS |
| Xung 100 µs, F1 cũ | 4.482150 V | 4.482370 V | +0.2196 mV | Khớp ≤2 mV; rail FAIL |
| Xung 1 ms, F1 cũ | 4.428664 V | 4.429690 V | +1.0256 mV | Khớp ≤2 mV; rail FAIL |
| Dòng kênh khi cắm −5,25 V, F1 5 Ω, tụ còn 4.888618 V | 1.672763 A (proxy thuần R) | 1.672801 A | +0.0378 mA | Khớp proxy ≤2%; chặn ngược FAIL |

Bảng DC/xung dùng `xcheck.load_case` với tải hằng 14,2→20 mA; LTspice giữ divider/VMID nên tổng tải thay đổi nhẹ theo rail. Python dùng đoạn phẳng `PWIDTH − 1 µs`; LTspice có cạnh lên/xuống 1 µs. Dung sai so sánh đặt trước **2 mV**, không coi sai lệch do khác mô hình tải là sai số số học. Giải KVL độc lập cho đúng tải divider của LTspice kiểm riêng **≤10 µV**. Ca F1 cũ 100 µs trong báo cáo Python lịch sử bắt đầu từ 14 mA (4,48370 V); ca ở đây bắt đầu gần 14,2 mA nên đáy thấp hơn, cả hai **FAIL**.

Các mốc inrush và CC của báo cáo đối chứng lịch sử dùng bước áp/kênh dẫn ngay hoặc diode cố định, tải IC ngắt, F1 5 Ω/dây 0,5 Ω và CC 100 mA. Ở đây dùng dây 1 Ω, tải IC/VMID và gate động, ramp 1/10/1000 µs, không CC. Không tính phần trăm sai lệch giữa hai kích khác nhau. CC thực 30 mA của FT-2R và I²t/độ bền PTC/Q2 vẫn **PENDING_HARDWARE**.

## Scope of evidence

**MODEL_SIM** cho toàn bộ số mạch; **DESIGN_ASSUMPTION** cho tải bước, R nóng, ramp, ký sinh và tiếp điểm. PASS chỉ cho ngưỡng điện và tự kiểm được ghi trong CSV. **CONDITIONAL** cho sử dụng 5 V đúng cực theo D-V2-16; **FAIL** cho F1 cũ ở góc thấp và chặn ngược khi tụ còn điện. F1 **PENDING_PROCUREMENT**, mọi gate thực nghiệm **PENDING_HARDWARE**.

## Limitations / assumptions

- Q2 behavioral, 60 mΩ dựa max tại −4,5 V/25 °C; 120 mΩ chỉ là độ nhạy. Ca cũ xuống dưới |VGS|=4,5 V không được coi là đặc tính RDS(on) bảo đảm. Conductance tăng từ VSG 0,5 tới 2,5 V là giả định chưa hiệu chuẩn. Diode `Is=1p/N=1/Rs=20m`; không có model hãng, SOA hoặc nhiệt.
- Rò tắt dùng 5 MΩ, khoảng 1 µA ở 5 V. Tiêu chí 2 µA là sàng lọc ở proxy 25 °C, không bảo đảm rò ở nhiệt độ khác. IDSS datasheet ở −30 V không phải số đo rò tại −5 V.
- Cgs/Cgd/Cds 590/55/25 pF suy từ số typ hãng; không có C(V), Miller/recovery đầy đủ. Tụ lý tưởng, quét C 50/120% là độ nhạy; không ESR/ESL, dây cảm ứng hoặc contact bounce. Đỉnh/dI/dt phụ thuộc kích và ký sinh giả định.
- F1 là điện trở cố định, không mô hình tự gia nhiệt/hold/trip; không suy khả năng chịu xung từ định mức hold/trip. D-V2-16 giữ nguồn lab 5,00 V/30 mA, bảo vệ chập dựa vào CC. Chưa mô phỏng vòng CC hoặc tụ đầu ra của nguồn thật.
- Tải không phải trace startup/clipping/16 kHz slave; chưa có nạp VREF nội ADC, clamp IC, backfeed qua 3V3/I²S/USB hoặc nguồn thứ hai. BLOAD giảm dưới 2,5 V và tắt ở rail âm để tránh nguồn dòng phi vật lý. Deck 04 giả định nguồn duy trì áp âm lý tưởng; cần fixture riêng để kiểm lỗi này.
- QA từng phát hiện nhãn trục PDF vượt mép 1,736 point ở bản khảo sát. Đã thêm lề xuất hình, giữ bản cũ và [log phát hiện](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222828Z_PWR_SIM05V_QA_review/layout_initial_failure.txt>); tám PDF cuối vượt kiểm bbox và đã xem lại.
- Lượt khởi tạo `.ic` đầu tiên sinh đỉnh pico giây không hội tụ khi giảm bước: [BLOCKED giữ nguyên](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222349Z_PWR_SIM05V_04_baseline/manifest.json>). Lượt solver ngắt giữa chừng giữ [raw/log và manifest phục hồi](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222723Z_PWR_SIM05V_02_baseline/manifest.json>). Những lượt nhiều luồng chậm/timeout và run khảo sát trước bản cuối không dùng để đóng kết luận; QA chọn cặp có đúng hash runner **và** model hiện hành.

## Impact on V1 and shared interface

Chỉ thêm source mô phỏng và handoff trong phạm vi được giao. Không sửa schematic/BOM/firmware, cấu hình V1, quyết định hay file meta. J_CART ↔ J1 vẫn 1:1, chỉ thay cartridge khi tắt nguồn. D31 dừng digital <4,0 V, D32 160k/51k, D35 RC + brownout 2,98 V và D36 chờ 30 ms giữ nguyên; supervisor rời là HISTORY. Không push, đổi branch, layout/Gerber, BLE/APP hoặc mua hàng.

## Open decisions / next step

**Đề xuất D-V2-xx, coordinator cấp số:** giữ D-V2-16 **CONDITIONAL** cho cấp đúng cực với F1 ≤3,5 Ω ở 25 °C/≤5 Ω ở 60 °C, dây vòng ≤1 Ω, nguồn thực ≥4,75 V dưới tải. Ghi rõ Q2 một P-MOS với gate về GND chỉ chặn ngược từ rail đã xả trong mô hình; không bảo đảm chặn khi tụ còn điện. Bổ sung quy trình xả/đo xác nhận rail đã hết điện trước khi sửa cực dây, chống cắm nhầm theo D-V2-18, và thử lỗi trên fixture tách cartridge. Nếu cần bảo vệ khi tụ/nguồn khác còn giữ rail, coordinator giao đánh giá cơ chế chặn ngược phù hợp; gói này không đổi kiến trúc/BOM.

Trước A-B01, owner/kỹ sư đo Kelvin F1 sau hàn và ổn nhiệt; đo CH2/J6/TP9/VCC, dòng J6 và VGS, tải DC/xung, inrush với CC thật, nhiệt và trình tự hai rail. Xác minh CC 30 mA bằng tải giả khi cartridge rời. Không thử đảo cực trực tiếp trên cartridge đang tích điện để xác nhận một con số mô phỏng.

## Tự kiểm

| Dòng yêu cầu / khả năng sai | Đã kiểm / giới hạn |
|---|---|
| Spec §§1–3, 10, 15–16; đúng phạm vi | Đọc brief/meta/decisions; merge branch được giao, kiểm diff; chỉ source mới và handoff, không ảnh hưởng đường digital. |
| F1 cũ + mới, nguồn 4,75–5,25 V | 32 ca DC/xung, gồm 15 Ω FAIL, 3,3 Ω R1max, hai mốc 3,5/5 Ω và 100 µs/1 ms. Bourns tr. 1/3; R nóng là tiêu chí đo. |
| Có thể nhầm D/S hoặc chiều diode | Netlist main xác nhận Q2.3 drain/Q2.2 source, AOS tr. 1–2; control đổi chiều diode và ép kênh ON đều bị ngưỡng rail/dòng phát hiện FAIL. |
| Có thể cộng nhầm tụ VMID/VREF, hụt dòng nạp | Kiểm cả chân GND của C4/C5/C9/C10; 11,2 µF; tích phân dòng tụ so C·ΔV ≤0,5%. VMID giữ riêng. TI tr. 19 Hình 26. |
| Có thể lấy TP9 thay chân IC, hoặc dùng tải hằng sai | Dây chia trước/sau Q2, đo `ana` tại IC; đối chứng hàm Python độc lập ≤2 mV, giải KVL đúng divider ≤10 µV. TI tr. 4/6, Microchip tr. 3. |
| Có thể bỏ sót dẫn ngược khi tụ còn điện | 14 ca deck 04, giải trạng thái nạp/ngắt/cắm ngược; đọc riêng I(BQ2), I(DBODY), VGS; control tắt kênh phân biệt xung điện dung. |
| Có thể nhầm đỉnh do khởi tạo/bước thời gian | Giữ `.ic` BLOCKED; chuyển sang trình tự đóng/ngắt có điểm làm việc; giảm maxstep 2→1 µs ở inrush và ca tụ nạp, ngưỡng chênh đỉnh <1%. |
| Có thể nhầm số mô phỏng với bảo vệ thực | Không gán PASS SOA/trip/CC; các giới hạn nguồn/ESR/ESL/nhiệt/clamp/backfeed ghi rõ, giữ PENDING_HARDWARE. |
| Chạy lại / artifact / hình | Cặp 75 ca baseline/replay được chọn theo hash; kiểm SHA256 input/output, so CSV/netlist/PNG và pixel PDF render; xem từng trang, không cắt đỉnh dòng ở hình cuối. Xem QA/checks.json. |
