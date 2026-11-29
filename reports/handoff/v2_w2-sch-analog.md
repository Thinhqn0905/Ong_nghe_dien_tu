# Bàn giao V2-W2C — reference schematic cartridge analog A1

## Task ID / Branch / Commit

- Task ID: **V2-W2C / w2-sch-analog**, profile codex-C.
- Branch: `v2w/w2-sch-analog`; baseline `40abf84dbc81988767852420abc354d03040977b`.
- Commit bàn giao: commit chứa tệp này; lấy SHA bằng `git log -1 --format=%H -- reports/handoff/v2_w2-sch-analog.md`. Manifest ghi hash source thực đã chạy và baseline, không lấy baseline thay cho revision mới.
- Ngày: 2026-11-29 Asia/Bangkok; tên run dùng UTC ngày 2026-11-28.

## Goal

Dựng schematic tham chiếu KiCad 10 cho A1 đã qua C1: ICS-40730 OUT+ → MCP6022 gain10 → PCM1808, hai rail5V/3V3, Cin/Cout2,2µF; MCLK GPIO8 theo D-V2-09; connector theo ICD08. Bàn giao source, PDF, netlist/checker, symbol/footprint PROVISIONAL, BOM và review. **CONDITIONAL** cho phần cứng, có thể tiếp tục review schematic. Không làm layout/Gerber.

## Inputs and source revisions

Đã đọc master §1–3/6.3/15/16, quyết định D15–36/D-V2-08/09, output contract, HANDOFF_V1, handoff C1, ICD08 và connector11. Meta/evidence/checklist chỉ đọc ở repo chính theo đường dẫn tuyệt đối; không sửa/commit meta, quyết định, V1 hoặc hardware/handoff.

| Đầu vào | Revision/trang và đối chiếu |
|---|---|
| Mic | DS-000139 Rev1.1: tr.6 bảng4 từng chân, tr.8 OUT−NC, tr.9 Fig7 coupling/100nF, tr.11 Fig8/9 land/hole/paste, tr.13 Fig10 package |
| Op-amp | DS20001685F: tr.1 package MCP6022 SOIC, tr.15 bảng3-1 đủ8chân; nguồn5V, bufferB |
| ADC | SLES177B: tr.3 đủ14chân; tr.14/16/17 clock/slave/format; tr.19 Fig26 và tr.21 §10.1 nguồn/ground/VREF/RC |
| JST XH | eXH local9trang; tr.4 XHP-8, tr.5 B8B-XH-A, pin1/circuit và pitch2,50mm; ICD08/11 quy định pinout và dây |
| Sourcing | `docs/design/sourcing/sourcing_v2.csv` baseline40abf84; chỉ3IC có lead đúng MPN; không xác nhận đặt hàng |
| Hàm vẽ tái dùng | `hardware/schematic/main/generate.py` tại baseline40abf84; import Sheet/label/port/kiểm dây/symbol chuẩn, giữ snapshot/hash trong run |

PDF tái dùng tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`, kiểm `%PDF` và SHA256 so [sources.json](../../docs/design/afe/sources.json). Manifest ghi full hash/URL/ngày truy cập của nguồn; JST ghi hash/URL/ngày đọc local. Không tải PDF mới hay sao chép CAD vendor. Thư viện chuẩn KiCad theo giấy phép thư viện, link trong README.

## Commands executed / tool versions

Python3.10.11, KiCad10.0.8, PyMuPDF1.28.2; PowerShell. Không thêm dependency.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 hardware/schematic/cartridge_a1/generate.py
py -3.10 hardware/schematic/cartridge_a1/verify.py
py -3.10 hardware/schematic/cartridge_a1/verify.py --repeat-of E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180648Z_V2-W2C_schematic
py -3.10 hardware/schematic/cartridge_a1/check_netlist.py hardware/schematic/cartridge_a1/cartridge_a1.net
```

Mỗi `verify.py` chạy snapshot bộ sinh trong run mới, ERC với `--exit-code-violations`, xuất `--format kicadxml`, checker độc lập, ba case phá lỗi, PDF và từng PNG150dpi, SVG/PNG footprint. Exact argv/log/version nằm trong manifest. Khi sửa schematic chạy lại hai lệnh verify; không tái dùng log cũ.

## Artifacts and evidence paths

- [Project/source](../../hardware/schematic/cartridge_a1/cartridge_a1.kicad_pro), [PDF4trangA3](../../hardware/schematic/cartridge_a1/cartridge_a1.pdf), [netlistXML](../../hardware/schematic/cartridge_a1/cartridge_a1.net), [ERC](../../hardware/schematic/cartridge_a1/erc.rpt).
- [Bộ sinh](../../hardware/schematic/cartridge_a1/generate.py), [check_netlist](../../hardware/schematic/cartridge_a1/check_netlist.py), [entry point](../../hardware/schematic/cartridge_a1/verify.py), [bảng34châncustom](../../hardware/schematic/cartridge_a1/pin_audit.json), [hướng dẫn](../../hardware/schematic/cartridge_a1/README.md).
- [Thư viện symbol](../../hardware/schematic/cartridge_a1/lib/AnalogV2.kicad_sym), [footprintmic](../../hardware/schematic/cartridge_a1/AnalogV2.pretty/ICS-40730_DS000139.kicad_mod), [ảnhmic](../../hardware/schematic/cartridge_a1/mic-footprint.png).
- [Reference netlist](../../docs/design/afe/reference_netlist.md), [BOM38vịtrí](../../docs/design/afe/bom_analog.csv), [checklist từng dòng](../../docs/design/afe/schematic_review.md).
- Run cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180648Z_V2-W2C_schematic/`.
- Run lặp: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180757Z_V2-W2C_schematic/`, exit code 0, manifest PASS; source/net/4PNG/footprint khớp run trước.
- Mỗi run có `manifest.json`, `metrics.csv`, `inputs/`, `source/`, `erc.rpt`, `check.log`, PDF, `page-1..4.png`, `mic-footprint.png`, ba netlist lỗi cố ý và log lỗi được kỳ vọng.
- Bản trước còn giữ: `175334Z` FAIL xuất SVG vì chưa tạo thư mục, đồng thời ảnh có chữ xoay chồng; `175454Z` sửa hướng chữ; `175712Z/175859Z` kiểm lặp trước đổi tụ10µF điện phân; `180024Z/180053Z` trước sửa khe paste có tính đầu cung tròn. Run cuối180648Z/180757Z đã kiểm cả khe paste khoảng0,15mm. Tất cả cùng ngày20261128 và suffix `_V2-W2C_schematic`; không xóa/sửa raw/log cũ.

## Results

| Kiểm tra | Actual / tiêu chí | Trạng thái |
|---|---|---|
| ERC | 0 lỗi/0 cảnh báo, không thêm suppress/exclusion | PASS kiểm CAD |
| Netlist | 17net,87đầu chân nối,1NC U1.3; so chính xác từng tập chân | PASS |
| BOM/value/footprint | 38/38; 6R+14C+3IC+J1+14TP, footprint có thật và hash | PASS kiểm source; sourcing PENDING |
| Custom symbol | 4mic+8opamp+14ADC+8JST =34 chân đối chiếu độc lập | PASS tài liệu/CAD |
| Lỗi cố ý | Đảo J1.1/.8, R2→19k, OUT−→GND đều bị từ chối | PASS 3/3 |
| Nguồn/clock/gain | 5V_ANA/3V3_CART, MCLK GPIO8, gain10, strap000cứng | PASS nối dây; PENDING_HARDWARE |
| PDF/footprint | 4 trang A3 render 150 dpi, footprint có lỗ âm 2 mm, đã xem từng ảnh | PASS kiểm hình |
| Tái lập | Run180648Z →180757Z: source/net/bốn PNG/ảnh footprint khớp; exit code 0 | PASS |

ERC giữ nguyên các check mặc định KiCad bỏ qua: global label chỉ xuất hiện một lần, bốn điểm nối nhau, SPICE model và footprint filters. Không sửa thiết lập để giấu lỗi. Checker net độc lập vẫn kiểm hết87đầu chân và NC.

## Scope of evidence

**DESIGN_ASSUMPTION** với kiểm CAD tự động và đối chiếu datasheet. Không tạo kết quả MODEL_SIM/FIRMWARE_BUILD/đo mới trong gói này; mô hình C1 chỉ được dẫn tham khảo. Không có BENCH_MEASURED/PHANTOM_MEASURED. ERC0, pin table và render không chứng minh noise, tín hiệu điện, clock thực, hiệu dụng tụ hay fit cơ khí. **CONDITIONAL**, các gate thực nghiệm **PENDING_HARDWARE**, mua hàng **PENDING_PROCUREMENT**.

## Limitations / assumptions

- Nguồn5V chưa được duyệt/đo dưới tải; schematic chỉ nhận rail ở J1.8, không tự nối rawUSB/AA. Sequence, cấp ngược, ripple và nhiệt cần gói nguồn/bench.
- Toàn bộ footprint PROVISIONAL; exact MPN của 20 R/C và 14 TP chưa có trong sourcing. Ba IC có lead, đều chưa xác nhận mua. J1 có MPN theo ICD nhưng chưa có dòng sourcing. Coordinator/A cần bổ sung trước BOM mua hàng.
- J1 header trên cartridge là phương án fixture tháo được, cáp XHP-8/SXH nối1:1 tới main. ICD còn cho phép hàn trực tiếp đầu cartridge; header rộng22,4mm không đưa qua khe7mm, cần E/engineer review vị trí/fit. Phụ kiện bó dây theoICD, không gộp vào38vịtrí điện.
- Cin/Cout2,2µF dùng tụ không phân cực; hiệu dụng≥1,1µF và leakage cần exactpart/test. C10/C12/C14 điện phân10µF theoTI, cực+ VCC/VDD/VREF. Footprint mic theoDS, stencil/mask/NPTH/định hướng cần kỹ sưreview mẫu thật.
- VINR AC-ground quaC8 là giả định C1 cầnA-B01; không shortDC. Discard≥3,5s là đề xuất cầntrace; noise/stability/PSRR/alias chưa đo. Cáp50/100mm chưa kiểm timing/setup/hold/overshoot.

## Impact on V1 and shared interface

Không sửa V1, firmware, hardware/handoff, power/reset/VBAT hoặc quyết định. Không chạy lại test firmware/DSP vì không thay đường số hoặc code đó. D28/D31–36 vẫn nguyên. Tên net nguồn theoICD `3V3_CART/5V_ANA`; pinoutJ1 đã thay header A1 cũ. MCLK GPIO8, BCLK/WS/DIN GPIO4/5/6 đúngD-V2-09. Thay ba pull-down10k trong C1 bằng dây GND cứng theo brief hiện hành; logic000 không đổi. Coordinator/E cần đồng bộ câu “qua10k” và đoạn “GPIO7” còn cũ trongICD, worker không sửa file ngoài phạm vi.

## Tự kiểm

1. Checklist từng dòng: [schematic_review.md](../../docs/design/afe/schematic_review.md), đủ 34 chân custom và số trang datasheet. Bảng EXPECTED viết trước generator; checker đọc XML xuất bởi KiCad, không đọc dict nối dây từ generator.
2. Đã mở và tự xem **cả bốn ảnh trang của run180757Z ở 150 dpi**, cùng `mic-footprint.png`: trang 1 phân cấp/JST/14TP rõ; trang 2 OUT− có NC và Cin không chồng chữ; trang 3 follower B có dot nối, gain/RC/Cout tách rõ; trang 4 ba tụ điện phân có dấu (+) đúng rail/VREF, strap và label không đè chân. Không thấy chữ chồng, chân hở hoặc linh kiện thiếu dây/nhãn. Footprint: pad 1/2/3 bên trái từ trên xuống, ring GND bên phải, lỗ âm mở. Bản đầu có chữ xoay chồng đã được giữ và sửa.
3. Chạy lại entry point vào run180757Z, so với180648Z: **PASS**, source/net/bốn PNG/footprint khớp. Hash ảnh đã xem và manifest gốc được ghi trong [verification.json](../../hardware/schematic/cartridge_a1/verification.json); trường visual_review tự động trong manifest run vẫn PENDING vì script không thể thay người xem, handoff này ghi kết quả xem thực tế.
4. Ba cách có thể sai đã kiểm: **header cũ cấp nhầm rail** → từng chân ICD và cố ý đảo 1/8; **symbol/footprint sai số chân hoặc phản chiếu** → pin_audit 34 chân, DS top view tr.6 xoay 90° và tr.11/13, assert pad/hole và xem ảnh; **ERC0 vẫn sai gain/unused/VREF** → EXPECTED toàn bộ net, 38 giá trị, thử R2=19k/OUT−GND, xác nhận VREF không tải VBIAS. Fit và điện thực vẫn pending.
5. Chỉ stage phạm vi giao, xem diff và git status trước commit. Không push, đổi branch, chạm meta/decision/V1/handoff ICD hoặc xóa run FAIL.

## Open decisions / next step

**Đề xuất D-V2-xx (coordinator cấp số, chưa ghi vào DECISIONS):** nhận bộ schematic A1 này làm reference có điều kiện; FMT/MD0/MD1 nối cứng GND, 6R thay 9R của bảng C1; dùng đúng pinout ICD08/GPIO8. J1 cartridge là fixture PROVISIONAL, E/engineer quyết định giữ header hay hàn bó dây sau kiểm fit. Không chốt manufacturing hoặc nâng gate đo.

Coordinator/E đồng bộ hai câu ICD cũ (pull-down 10k/GPIO7); A bổ sung sourcing thụ động/JST/TP; gói nguồn cấp rail 5 V đã kiểm. Sau review điện/footprint mới giao engineer layout; đo A-B01/02, clock, settling, noise và G0 fit khi có mẫu. Giữ C1 noise/stability/procurement CONDITIONAL; không mở sensor khác.
