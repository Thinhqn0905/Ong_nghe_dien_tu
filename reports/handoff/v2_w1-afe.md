> **Đính chính coordinator (2026-11-29):** đề xuất MCLK GPIO7 trong báo cáo này đã được thay bằng **GPIO8** theo D-V2-09; số chân PCM186x là TSSOP-30.

# Bàn giao V2-W1C — AFE/ADC

## Task ID / Branch / Commit

- Task ID: **V2-W1C / w1-afe**, profile codex-C.
- Branch: `v2w/w1-afe`.
- Baseline: `4d4ab228670fd5f9d9f0939013f9f76e0811011b` từ `v2/dual-path`.
- Commit bàn giao: commit chứa tệp này; lấy SHA chính xác bằng `git log -1 --format=%H -- reports/handoff/v2_w1-afe.md`. Hash source đã chạy nằm trong manifest và source snapshot, không dựa riêng vào baseline Git khi file còn chưa commit.
- Ngày: 2026-11-29 theo Asia/Bangkok; tên run dùng UTC ngày2026-11-28.

## Goal

So sánh A1/A2/A3, chọn một primary có điều kiện, tính gain/headroom/coupling/noise, xác định PCM1808 clock/mode/pinout và cung cấp reference netlist cho Wave2. Chạy ANA_SIM01–07 với provenance và giữ FAIL. **Gate C1: CONDITIONAL**; chưa đủ bằng chứng noise/nguồn/sourcing để freeze phần cứng.

## Inputs and source revisions

Đã đọc master §1–3/6/15/16, D15–D36, output contract, HANDOFF_V1, báo cáo và meta ở repo chính. Chỉ thay file trong `simulation/ltspice/analog/`, `simulation/python/afe/`, `docs/design/afe/`, `reports/handoff/`; không sửa meta/decisions/V1/worktree khác.

PDF được tái dùng từ audit A `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T171532Z_V2-W1A_source_audit/manifest.json`, kiểm `%PDF` và SHA256 trước chạy. [sources.json](../../docs/design/afe/sources.json) ghi URL, path tuyệt đối, ngày truy cập và full hash:

| Nguồn | Revision / trang dùng |
|---|---|
| ICS-40730 DS-000139 | Rev1.1; tr.3 bảng1, tr.6 bảng4, tr.8/9 |
| AN-1165 | Rev1.0; tr.2–6, noise/GBW/noninverting/coupling |
| PCM1808 SLES177B | tr.3/4/6/7, tr.14 bảng1, tr.16 bảng2, tr.17 Fig24, tr.19 Fig26, tr.21 |
| MCP6022 DS20001685F | tr.3/4/5, tr.15 bảng3-1 |
| PCM186x SLAS831D | tr.1 cho so sánh A3, chưa thiết kế sâu |
| MCP6021_MM_B_Microchip.zip | RevB27-Aug-06 Level1.17; member MCP6021.txt, header bao gồmMCP6022; hash archive/member đã kiểm |

## Commands executed / tool versions

PowerShell, Python3.10.11, numpy2.0.2, scipy1.15.3, LTspice24.0.12. Không cần thêm dependency. Dùng `PYTHONIOENCODING=utf-8`; khi pipe script có chữ Việt, đặt thêm `$OutputEncoding=[System.Text.UTF8Encoding]::new()`.

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/afe/run.py --label release1
py -3.10 simulation/python/afe/run.py --label release2
py -3.10 simulation/python/afe/run.py --label vendor_recheck --opamp vendor
git diff --check
```

Hai lệnh release exit0, outcomeCONDITIONAL, mỗi run78case. Lệnh vendor exit1 vì không hội tụ; không diễn giải thành pass vendor. Exact LTspice commands trong manifest: `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe -b -ascii <case.cir>`. Script hỗ trợ `--budget-only`; label phải mới, không ghi đè run.

## Artifacts and evidence paths

- [Thiết kế và budget](../../docs/design/afe/design.md), [reference netlist](../../docs/design/afe/reference_netlist.md), [checklist từng dòng](../../docs/design/afe/checklist.md), [tự xem hình](../../docs/design/afe/visual_review.md).
- Entry point [run.py](../../simulation/python/afe/run.py); template [a1.cir](../../simulation/ltspice/analog/a1.cir); model giả định [opamp_assumed.lib](../../simulation/ltspice/analog/opamp_assumed.lib).
- [Evidence đóng gói](../../simulation/ltspice/analog/evidence/manifest.json): bảngCSV,11PNG, .cir/.log đại diện, history và package_manifest.json. Mọi hash của raw/output đầy đủ ở manifest run gốc; không chép raw lớn vào git.
- Run chính: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173812Z_ANA_SIM_release2/`.
- Run đối chiếu: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173642Z_ANA_SIM_release1/`.
- Vendor BLOCKED: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173751Z_ANA_SIM_vendor_recheck/`.
- [Reproduction](../../simulation/ltspice/analog/evidence/reproduction.json):106tệpCSV/PNG/JSON trùng byte,13cross-checkPASS,78case/run; đã kiểm toàn bộ outputhash của cả hai manifest.

## Results: PASS / FAIL / BLOCKED / CONDITIONAL / PENDING

| Hạng mục | Kết quả có thể kiểm | Trạng thái |
|---|---|---|
| Primary | A1: OUT+ SE, MCP6022 gain10, PCM1808; OUT−NC | CONDITIONAL |
| SPL/headroom | 1632 tổ hợpSPL30–110,3sensitivity,8tone,4gain;80row clip | MODEL_SIM; giữFAIL |
| Coupling | Cin=Cout2,2µF; điện tử20/100Hz−0,02147dB; cornerxấu−0,25695dB | PASS trong sweep giả định |
| AC SPICE/Python | Max relativeerror0,04872%, target≤0,1%;13check gồm4AC+9noise | PASS trongmodel |
| Passband | AFE100–2000Hz variation<0,0008dB trong model; ADC ripple hãng±0,05dB tách riêng | MODEL_SIM |
| Corners | CombinedAFE LF−3dB≈1,52Hz; HF−3dB>100kHz, ngoài sweep | MODEL_SIM, không ngoại suy actualHFcorner |
| Noise G10 | Electronics input0,09494/0,32855/0,66211µVrms cho3band ởwhite/ADC×1 | DESIGN_ASSUMPTION |
| Noise target | Electronics/mic≈0,67 trong white scenario; không đạt0,4×; scenario bất lợi có thể vượtmic | CONDITIONAL, chưa đủ PSD/calibration |
| ANA_SIM01/05 | Rails4,5/5/5,5V;±2,5mVoffset/C/nhiệt stress không vượtmargin0,3..VCC−0,3 trongmodel | MODEL_SIM |
| ANA_SIM04 | G20/G40 handling110dB,+2dBsensitivity clipADC; burst/charging riêng | 2caseFAIL, không xóa |
| Charging | Outputvề2,5V±10mV sau≈2,292s; burstvềADC0±10mV tại≈0,299s tuyệt đối | MODEL_SIM, không recoverytime hãng |
| ANA_SIM06 | Cload10/100/1000nF,100mVpp rail100kHz,1mVpkreference1kHz,step | MODEL_SIM; stability/PSRR thậtBLOCKED |
| ANA_SIM07 | 8tone qua micHPF20Hz/AFE/ADCload/clip, sample/quantize24bit vàtimingJSON | MODEL_SIM |
| Clock | 16kHz, MCLK4,096MHz256Fs;BCLK1,024MHz64Fs;FMT/MD0/MD1=0/0/0 | Đối chiếu datasheet; hardwarePENDING |
| Procurement/5V | Chưa xác nhậnmic/carrier/ADC/op-amp mua được; chưa có rail5V từpin | PENDING_PROCUREMENT / PENDING_HARDWARE |
| Vendor model | Bản gốc Microchip không hội tụ ởmạchgain/reference; lỗi được tái hiện | BLOCKED |

Các FAIL lịch sử giữ tại run gốc và `evidence/history/`: Cout1µF ởcornerC×0,5/RADC×0,5 cho−1,045dB; công thứcAC thiếuRout gâyerror10,4%; toleranceAC0,001% quá chặt so giả địnhidealVBIAS; thửvendor/translation không hội tụ. Run đầu bị dừng do nguồnSINE100kHz amplitude0 ép timestep gâyraw lớn cũng được giữ và có manifestFAIL. Không xóa dữ liệu chạy dở.

## Scope of evidence

**MODEL_SIM / DESIGN_ASSUMPTION** cùng đối chiếu datasheet có revision/hash. Không có BENCH_MEASURED/PHANTOM_MEASURED hay firmware build trong góiC. Matching giữa Python và SPICE kiểm hiện thực phương trình, không chứng minh MCP6022/PCM1808/mic thật đạt noise,THD,PSRR hay đáp tuyếnacoustic.

## Limitations / assumptions

Model Microchip không hội tụ ở mạch tham chiếu; thay bằng model hệ thống có nhãn rõ. Chưa kiểm được stability, slew/current limit, recovery hay THD của MCP6022 thật. Mic chỉ có SNR A-weighted; ADC99dB tại48kHz, A-weighted và bộ lọc đo400HzHPF khác điều kiện16kHz/20–60Hz. Budget noise dùng các kịch bản, không phải giới hạn trên của hãng. ANA_SIM07 không mô phỏng serial/decimator; HPF0,304Hz chỉ nhân trong budget Python. Chưa biết SPL trong cavity FT-801.

RADC60kΩ là typical; sweep×0,5–1,5 là giả định. Điện dung hiệu dụng, leakage và offset theo common-mode cần chọn part rồi đo. Unused VINR nối AC xuống GND qua C8 là DESIGN_ASSUMPTION vì datasheet không có hướng dẫn riêng cho kênh không dùng. Nguồn5V và connector analog8chân chưa freeze.

## Impact on V1 and shared interface

Không sửa firmware, nguồn/reset, schematic hay DSP V1. D31/D32/D35/D36 tiếp tục là nguồn sự thật: dừng thu<4,0V; chia160k/51k; resetRC+brownout2,98V; chờ VBAT30ms. Không có lý do chạy lại toàn bộ V1 khi chỉ thêm tài liệu/mô hình độc lập.

Nhánh analog cần thêm5V và MCLK, không vừa cách cắm header digital6chân cũ. Đề xuất MCLK GPIO7, chưa freeze; BCLK/WS/DIN giữGPIO4/5/6. Header tham chiếu8chân ở reference_netlist.md. Chỉ nối một DOUT vào GPIO6, thay cartridge khi tắt nguồn. Với B, `transfer.csv` tách AFE complex và ADC HPF; tránh tính mic HPF hoặc ADC HPF hai lần. Với D, raw24bit/slot32bit/stereo64BCLK/frame, canonical mono16kHz; discard≥3,5s là giả định bench, không nhầm với VBAT30ms.

## Open decisions / next step

Các ID sau là **đề xuất**, coordinator kiểm xung đột ID và ghi quyết định nếu chấp nhận; worker không sửa DECISIONS.md.

| ID đề xuất | Nội dung | Điều kiện còn thiếu |
|---|---|---|
| D-V2-C01 | A1 OUT+ → MCP6022 gain10 → PCM1808 là primary CONDITIONAL cho bring-up | Mua được linh kiện; đo noise/headroom; chưa freeze sản xuất |
| D-V2-C02 | Cin/Cout2,2µF hiệu dụng≥1,1µF; bias riêng, không tải VREF ADC | Chọn exact capacitor, kiểm leakage/bias/nhiệt |
| D-V2-C03 | PCM1808 slave16kHz,256Fs,64BCLK, FMT/MD0/MD1=0/0/0; GPIO7 MCLK đề xuất | D build, scope/LA, actual module schematic, review GPIO |
| D-V2-C04 | Nguồn lab5V+3V3 cho bench; rail5V từ pin là blocker Wave2 | Engineer/coordinator chọn nguồn và đo ripple/thermal |

A xác nhận mic EOL/stock, carrier, exact MPN/package và nguồn mua. Wave2 dựng KiCad, kiểm pin/footprint/ERC và power budget, không làm layout/Gerber. D kiểm clock/slot/alignment/startup; B dùng model với giới hạn đã nêu. Owner đo ADC riêng, AFE riêng rồi mic+AFE+ADC trước phantom. Không mua hàng, không đổi sensor hay triển khai APP/BLE trong gói này.

## Tự kiểm

1. **Render/xem:** đã mở đủ11PNG của bản bàn giao, kiểm trục/đơn vị/legend. Sửa lỗi gộp cycles/giây bằng hình riêng rồi chạy lại. Các bản lỗi trước đó cũng đã xem; raw và hình lỗi vẫn giữ. Có [biên bản](../../docs/design/afe/visual_review.md). Không tạo PDF/schematic/CAD mới.
2. **Spec/datasheet từng dòng:** [checklist](../../docs/design/afe/checklist.md) map6.1–6.4 tới trang/bảng và artifact; phần thiếu ghi BLOCKED/PENDING.
3. **Tái lập:** release1/release2 cùng source hash, mỗi78case/exit0;106tệpCSV/PNG/JSON trùng byte;13cross-checkPASS. Đã kiểm outputhash của cả hai manifest.
4. **Các cách kết quả có thể sai và kiểm tra tương ứng:**

| Rủi ro sai | Đã kiểm | Kết luận |
|---|---|---|
| Sai Pa, SE/diff6dB, nhầm Vpp/Vrms | Assert94dB≈1Pa; ratio6dB; VFS=3/(2√2); sensitivity±2dB | Công thức/đơn vị đã kiểm |
| Chỉ kiểm từng pole nên bỏ suy hao cascade | Nhân complexRC+ADC HPF;36 cornerC/R/ADC impedance | Bắt case1µF FAIL;2,2µF đạt trong sweep |
| Bỏ tải Rout/reference buffer | AC cross-check bắt error10,4%; thêm finiteAol/Rout, ghi rõ idealVBIAS | Error cuối≤0,04872%, target0,1%; FAIL cũ giữ |
| Suy LFnoise chính xác từ dBA | Chuẩn hóa shape1/f cùng74dBA; ADCnoise×1/3/10;9check tích phân | White check sai khác≤1,079%; noise thật vẫn CONDITIONAL |
| Gain cao che clipping/settling | 4gain×8tone, handling110dB/+2dB, burst/startup | 2caseclipFAIL, không loại bỏ |
| Nhầm SCKI/BCK hoặc strapfloating | Đối chiếu14pin và mode/timing; tính high/low/duty | Datasheet check đạt; LA/build chờD |
| Sai revision/file corrupt/tái chạy khác | %PDF, fullSHA256 archive/member/source/output,106file bytecompare | Kiểm tính toàn vẹn đạt, không nâng mức bằng chứng |

5. **Phạm vi/commit:** chỉ add file được giao, không meta/decisions/PDF nguồn/raw. Kiểm `git diff --check` và staged diff trước commit. Không push/đổi branch. Rủi ro còn mở: noise/PSRR/stability thực, nguồn5V và sourcing.
