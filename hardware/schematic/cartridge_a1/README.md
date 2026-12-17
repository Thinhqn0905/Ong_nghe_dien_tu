# Cartridge analog A1 — schematic tham chiếu

> **Đã thay thế (2026-12-17):** board hiện hành là [PCB v1 Cartridge_board](../../pcb_v1/review/SUMMARY.md) (R1 = 10k). Schematic A1 này chỉ giữ làm lịch sử; không dùng để đặt mạch.

**CONDITIONAL / DESIGN_ASSUMPTION**, footprint **PROVISIONAL**. Mở [project KiCad 10](cartridge_a1.kicad_pro), [PDF 4 trang A3](cartridge_a1.pdf) hoặc [netlist XML KiCad](cartridge_a1.net). Generator dùng chung hàm vẽ với project main.

| Trang | Nội dung |
|---|---|
| 1 | J1 JST XH 8 chân theo ICD 08, phân cấp và TP1–14 |
| 2 | ICS-40730 bottom-port, OUT− NC, Cin 2,2 µF / 25 V, bias input |
| 3 | MCP6022-I/SN 5 V, buffer VBIAS, gain 10×, RC và Cout 2,2 µF / 25 V |
| 4 | PCM1808PWR VCC 5 V/VDD 3,3 V, strap 000 qua R7/R8/R9 10 kΩ xuống DGND, VREF và decoupling |

Linh kiện trong từng cụm nối bằng dây: C1 sát U1, C2/R1 trên đường tín hiệu; R2/R3 hồi tiếp quanh U2, R4/R5/C3 chung nút VMID; các tụ nguồn/VREF và C8 cạnh chân U3 tương ứng. Nhãn chỉ dành cho net đi xa/điểm đo/liên trang. Sheet con dùng `port` phân cấp tới trang 1; GND chỉ có một net, hai dây hồi J1.2/J1.5. PWR_FLAG khai báo nguồn ngoài ở đầu nối cho ERC, không phải linh kiện tạo rail.

J1.3 là BCLK logic 3,3 V, **5 V chỉ ở J1.8**. J1 nối 1:1 với J7/J_ANA. J1.6 đưa DOUT qua MAIN.R28 tới GPIO21/pad 23 và MAIN.TP10. Kiểm continuity và điện áp từng hốc theo [ICD hiện hành](../../handoff/08_pin_map_icd.md#j_ana--mainj7-nối-11-với-a1j1) trước khi cấp nguồn.

Chú thích GPIO6 trong PDF A1 tr. 4 áp dụng khi thu trên fixture một nhánh. Đấu A1 với main theo J7/J_ANA trong ICD. [Wiring fixture](../../breadboard/wiring.md)

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/cartridge_a1/generate.py
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/<run-truoc>
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net
```

`generate.py` dùng lại `Sheet`, `label`, `port`, kiểm dây và symbol chuẩn từ `../main/generate.py`; generator dùng chung được hash và lưu snapshot trong run. Nguồn code nội bộ cùng repo; baseline `40abf84`. Symbol/footprint chuẩn KiCad 10.0.8 dùng theo [giấy phép KiCad libraries](https://www.kicad.org/libraries/license/); không sao chép mã vendor ngoài repo. Symbol custom và footprint mic là bản vẽ mới từ datasheet có provenance trong [sources.json](../../../docs/design/afe/sources.json), không nhập CAD không rõ giấy phép.

`verify.py` tạo run mới ở repo chính, snapshot bộ sinh và đầu vào, kiểm `%PDF`/hash datasheet IC, ERC 0/0, 21 net và 1 NC, 42 giá trị/BOM/footprint, 34 chân custom và chín lỗi cố ý, gồm đảo cực C10, sai MPN C2 và sai footprint C14. Bảng header đối chiếu đủ 8 chân giữa reference netlist, ICD và netlist KiCad. PDF render từng trang 150 dpi. Lần chạy lặp so source, netlist, PNG và footprint. Manifest giữ lệnh, phiên bản, hash và mọi lỗi. [Handoff D-V2-21](../../../reports/handoff/v2_w4-cap-apply.md)

D-V2-20 đặt R28 0 Ω giữa `ADC_DOUT_SRC` tại U3.9 và `ADC_DOUT` tại TP7/J1.6. R7/R8/R9 lần lượt kéo U3.10/11/12 xuống GND chung DGND U3.5 qua 10 kΩ theo SLES177B tr. 20 §8.2.2.1.

Footprint mic: `AnalogV2.pretty/ICS-40730_DS000139.kicad_mod`, DS-000139 Rev1.1 tr.6/11/13. Nhìn từ trên PCB: ba pad bên trái 1/2/3 từ trên xuống, vòng GND bên phải; đây là hình tr.6 xoay 90°. Pad Ø0,9/pitch 1,2; tâm hàng pad tới ring 2,34; ring đồng Ø2,9/2,3; lỗ NPTH Ø2. Paste pad nhỏ Ø0,65, ring Ø2,75/2,45 chia bốn cung với khe khoảng 0,15 theo Fig9. Kỹ sư phải review chiều đặt, mask/paste/NPTH, DFM và mẫu thật. Không coi footprint này là đã duyệt sản xuất.

J1 là đầu fixture có header trên cartridge và dây nối circuit 1:1 tới main. ICD còn cho phép dây hàn trực tiếp ở cartridge. Envelope J1 cần kỹ sư review. BOM 42 vị trí bao gồm linh kiện điện và điểm đo. Cáp/housing/terminal tra theo ICD 08/11. Giữ header ngoài gá, đối chiếu số circuit khi nhìn hai mặt phích và đo khoảng thao tác với hai bó dây trong B.

Theo D-V2-21, C2/C7 dùng TDK C2012X7R1E225K125AB 2,2 µF / 25 V X7R 0805, Ceff ≥1,1 µF và pad/stencil chờ kỹ sư duyệt. C10/C12/C14 dùng Nichicon UWT1C100MCL1GB 10 µF / 16 V Ø4 × 5,4 mm, pad 1 (+) lần lượt về 5V_ANA/3V3_CART/ADC_VREF và pad 2 (−) về GND theo SLES177B tr. 19/21. Cả năm vị trí giữ `PENDING_PROCUREMENT`, LCSC là ngoại lệ chờ duyệt. [BOM KiCad](bom_analog.csv) · [BOM lắp máy](../../handoff/07_bom.csv) · [Chọn tụ A1](../../../docs/design/afe/cap_selection.md)

Nguồn 5 V/sequence, tín hiệu cáp, noise, VINR AC-ground và fit vẫn **PENDING_HARDWARE**. Chỉ thay cartridge khi tắt nguồn, giữ DOUT analog và SD digital trên hai DIN độc lập.

[Tự kiểm từng dòng](../../../docs/design/afe/schematic_review.md) · [Handoff sửa trình bày/header](../../../reports/handoff/v2_w2-sch-analog-fix.md) · [Handoff ban đầu](../../../reports/handoff/v2_w2-sch-analog.md)
