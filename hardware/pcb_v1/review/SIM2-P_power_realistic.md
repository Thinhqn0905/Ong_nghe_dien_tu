# SIM2-P — Mô phỏng khối nguồn Main_board v1 sát thực tế (thay macro-model HV-A)

Snapshot: `hardware/pcb_v1/Main_board/` (`Main_board.net` sha256 và `Main_board.kicad_pcb` có trong manifest). Chỉ đọc, không sửa KiCad, không commit.
Run: `E:/PROJECTS/ongnghe/temp/runs/20261216T122812Z_HWV1_SIM2-P/` (`manifest.json`, `lt/*.cir|log`, `ng/*.cir`, `hotplug|load|en|rev|mc_*.json`, `thermal.csv`, `analysis_summary.txt`, `reltol_check/`).
Deck/script: `hardware/pcb_v1/review/sim2/SIM2-P/` (`netlist.py` sinh deck, `sim2p.py` nominal, `mc.py` Monte Carlo, `pcb_paths.py`/`pcb_copper.py` trích PCB, `thermal.py`, `analyze.py`, `validate_models.py`, `make_manifest.py`).
Công cụ: LTspice 24.0.12 (`D:/Subject_ProjectClass/AnalogDesign/LTspice.exe`, `-b`), ngspice-46 (ngspice.dll của KiCad 10, cùng deck). Mức bằng chứng: CIRCUIT_SIM / DERIVED, không phải bench.

## 0. Giới hạn quan trọng (đọc trước)

1. **Không tải được model SPICE của hãng cho cả ba linh kiện (BLOCKED).** AP2112: diodes.com chặn bằng Cloudflare (HTTP 403 với curl và WebFetch; URL đoán `Spice-Models/AP2112K-3.3.spice.txt` trả 404). AO3401A: aosmd.com không công bố model (URL 404, trang sản phẩm không có liên kết SPICE, WebSearch không thấy). USBLC6-2SC6: st.com timeout, không thấy model công khai. Danh sách URL/kết quả nằm trong `manifest.json` (`models.attempts`). Chỉ tải được datasheet ST (sha256 `bc30154f…9068`, trùng bản trong repo).
   Vì vậy ba linh kiện được dựng **behavioral hiệu chỉnh theo đường cong datasheet trong repo** (bảng §1). Đây tốt hơn macro-model cũ (có foldback, PSRR, dropout theo đường cong, DC-bias tụ, ký sinh PCB thật) nhưng **không phải model hãng**; mọi kết luận chỉ ở mức CIRCUIT_SIM.
2. Giá trị không có trong datasheet được gắn **GIẢ ĐỊNH** (liệt kê trong từng mục). Quan trọng nhất: đường cong DC-bias MLCC (Murata GRM X5R điển hình, không có part number trong BOM), VBR tối đa của USBLC6 (ST chỉ cho min 6 V), điện trở tiếp điểm khi nảy (5 Ω), profile dòng ESP32 (thời gian burst), Ri pin.
3. Quy tắc chống kẹt đã áp dụng: LTspice timeout 120 s/ca, không retry, ca hết giờ ghi FAIL; MC 200 mẫu, tối đa 4 tiến trình. Ghi nhận: reltol mặc định 0,002 (xem §8).

## 1. Model đã dùng và kiểm chứng

| Khối | Model | Hiệu chỉnh theo (nguồn) | Kết quả kiểm (ngspice, `validate_models.py`; LTspice AC) |
|---|---|---|---|
| AP2112K-3.3 | `netlist.py:ldo()`: PMOS pass (triode/saturation) + khuếch đại lỗi 2 nhánh + foldback + EN + xả 60 Ω + diode thân | Dropout 255 mV @600 mA 25 °C, +0,29 %/°C (DS39724 tr.10 Hình Dropout vs Iout); foldback 0,80 A knee, 0,19 A khi ngắn mạch (tr.10, tr.11 Application Note); EN VIL 0,4/VIH 1,5 V, RDCHG 60 Ω, IQ 55 µA (tr.8); PSRR 65 dB 100 Hz–1 kHz (tr.11 Hình PSRR, bản VOUT 1,2 V) | PSRR 65,2/64,7 dB @100 Hz/1 kHz, 38,9 dB @100 kHz (datasheet 65/65/~38). Dropout 0,6 A: 283 mV tại Vin 3,55 V (datasheet 255 typ, 400 max). Điều tiết tải −16 mV/A (0,5 %/A; datasheet 0,2 typ, 1 max). Bước tải 20→420 mA/1 µs: lõm −72 mV với C2+C5, không dao động kéo dài (±16 mV, bảo thủ so với tr.11). Tham số `eta`, `Kp`, `fp` là núm hiệu chỉnh, **không có xuất xứ hãng** |
| AO3401A (Q1) | MOSFET PMOS level-1 + RS/RD, Cgs 590 pF, Cgd 55 pF | Rds(on) 41/47/60 mΩ @ Vgs −10/−4,5/−2,5 V, Vth −0,9 V (−0,5…−1,3), Ciss 645 pF, Vsd 0,7 V @1 A (AOS datasheet `references/datasheets/AO3401A.pdf`) | 41,2/47,3/60,6 mΩ; 66,7 mΩ @125 °C (datasheet 62 typ/75 max); Vsd 0,69 V |
| USBLC6-2SC6 (D1) | Zener behavioral: knee 1 mA tại VBR, Rd tuyến tính trên đó | VBR ≥ 6 V @1 mA (ST DS tr.2 Bảng 2), VCL 12 V @1 A, 17 V @5 A (max), Rd 0,5 Ω, VBR 6,1 V (văn bản ST tr.5) | MC quét VBR 6,0–7,0 V và Rd 0,4–0,8 Ω. **7,0 V là giả định** (datasheet không có max) |
| MLCC | ESL 0,7 nH + ESR + C(V)=C0/(1+(V/V0)²) (điện tích Q=C0·V0·atan(V/V0), bảo toàn điện tích) | **GIẢ ĐỊNH** (Murata GRM X5R điển hình): suy giảm tại Vr/2 là 0,65 (1 µF/10 V), 0,50 (4,7 µF), 0,45 (22 µF/6,3 V), 0,40 (10 µF/10 V); ESR 25/12/6/8 mΩ; dung sai ±10 % (C1,C2,C3), ±20 % (C5,C6); dC/dT −3 % @0 °C | C1 1 µF: 0,81 µF @3,3 V, **0,65 µF @5 V, 0,63 µF @5,25 V**, 0,52 µF @6,5 V. C5 22 µF: **9,4 µF @3,3 V**. C6 10 µF: **6,0 µF @3,3 V**. C2/C3 1 µF: 0,88/0,81 µF @2,5/3,3 V |
| Pin 3×AA alkaline | Thevenin: Rs (55 %) + Rp‖Cp (45 %, Cp 0,5 F, Rp phụ thuộc dòng không dùng) + dây 0,05 Ω | Ri gói 0,45–0,9 Ω (Energizer E91, trích trong `docs/design/power/power_tree.md`); hệ số nhiệt Ri ×1,8 @0 °C, ×0,85 @45 °C (**giả định**) | — |
| Pin Li-ion 1S | Thevenin Ri 0,15 Ω (×1,6 @0 °C), Cp 2 F | giả định | chỉ để so sánh |

## 2. Ký sinh PCB (trích từ `.kicad_pcb`, hai lớp 1,6 mm, đồng 35 µm)

Công thức (có trong `pcb_paths.py`): R = ρ·L/(w·t), ρ=1,72e-8 Ω·m, t=35 µm. Điện cảm riêng thanh dẹt (Grover/Ruehli) L[nH]=0,2·l·(ln(2l/(w+t))+0,5+0,2235(w+t)/l) (l,w,t mm). Điện cảm vòng với hồi tiếp song song cách d=3 mm: L_loop = 2(L − M), M = 0,2·l·(ln(2l/d) − 1 + d/l). Mặt phẳng GND chỉ là đổ đồng F.Cu không liền khối (không có lớp GND đặc), nên không dùng công thức microstrip. Đường đi tìm bằng Dijkstra trên track/via; đoạn nối qua vùng đồng (không có track) dùng khoảng cách đường thẳng, w=0,4 mm (cận trên).

| Net | Từ → đến | Dài (mm) | w tb (min) mm | R (mΩ) | L riêng (nH) | L vòng (nH) | Ghi chú |
|---|---|---|---|---|---|---|---|
| /VBUS | USB1.A4 → D1.5 | 7,0 | 0,26 (0,25) | 13,3 | 6,1 | 9,5 | track |
| /VBUS | D1.5 → J1.3 | 12,4 | 0,32 (0,25) | 19,2 | 11,8 | 16,9 | track |
| /VBAT | J1.2 → C1.1 | 17,9 | 0,55 (0,40) | 15,9 | 16,6 | 21,3 | track |
| /VBAT | C1.1 → U1.1 | 2,5 | 0,40 | 3,1 | 1,5 | 2,3 | vùng đồng |
| /3V3_SYS | U1.5 → C2.1 | 1,7 | 0,40 | 2,0 | 0,9 | 1,1 | track |
| /3V3_SYS | U1.5 → **C5.1** | **33,8** | 0,40 | **41,5** | 37,5 | 45,2 | track |
| /3V3_SYS | U1.5 → U2.2 (VDD ESP32) | 30,0 | 0,40 | 36,9 | 32,6 | 40,0 | track |
| /01_Power_input/VBAT+ | Q1.2 → J1.1 | 3,3 | 0,40 | 4,1 | 2,2 | 3,4 | track |
| /01_Power_input/BAT_RAW | CN1.1 → Q1.3 | 12,9 | 0,40 | 15,9 | 11,9 | 16,6 | track |
| /EN | R2.2 → U2.3 | 5,4 | 0,20 | 13,3 | 4,7 | 7,6 | track |

Tổng track: VBUS 28,7 mm (w 0,2–0,4), VBAT 59,2 mm, 3V3_SYS 84,6 mm, GND 92,7 mm track + đổ đồng F.Cu. Phát hiện: **tụ 22 µF C5 nằm cách U1 33,8 mm** (41 mΩ, ~45 nH), nên tụ cục bộ tại chân LDO chỉ là C2 1 µF. Jumper J1 (đầu cắm 2,54 mm + shunt) được thêm 15 mΩ + 10 nH (giả định). Đồng quanh U1 (`pcb_copper.py`): trong bán kính 10 mm, F.Cu phủ 49 % (GND 47 %), B.Cu 58 %. MC thay đổi L ×0,8–1,3 và R ×0,9–1,2.

## 3. Hot-plug USB (jumper 2-3) — A2

Cấu hình: nguồn 5,0/5,25 V, Rsrc 0,05 Ω, cáp L 0,5/1/2 µH, R 0,1/0,2/0,3 Ω (vòng), có/không tụ phía host 100 µF (ESR 20 mΩ), khóa đóng lý tưởng (10 ns), đo đỉnh tại chân VIN của U1 (`vpk`, LTspice/ngspice). Lưới 36 ca mỗi phương án (LT và ng đều chạy 398/398 ca, 0 lỗi; lệch LT–ng tối đa 97 mV, trung vị 18 mV).

| Phương án | Đỉnh VIN LT (V) | Đỉnh VIN ng (V) | Số ca >6,5 V |
|---|---|---|---|
| Hiện tại: C1 1 µF + D1 USBLC6 | 6,92–7,66 | 6,94–7,71 | 36/36 |
| Không D1 (kiểu macro-model cũ, có DC-bias) | 7,71–11,79 | 7,75–11,85 | 36/36 |
| C1 4,7 µF | 6,08–7,46 | 6,12–7,50 | 33/36 |
| C1 10 µF | 5,40–7,29 | 5,44–7,35 | 28/36 |
| + TVS 5 V (kiểu SMF5.0A, VBR 6,7 V, Rd 0,12 Ω) đặt tại USB | 6,92–7,66 | 6,94–7,71 | 36/36 (không tác dụng) |
| + TVS đặt tại VIN | 6,91–7,11 | 6,92–7,13 | 36/36 |
| TVS tại VIN + C1 4,7 µF | 6,08–7,12 | 6,12–7,14 | 33/36 |
| C1 1 µF + tụ điện phân/polymer 47 µF (ESR 0,5 Ω) | 4,87–5,28 | 4,87–5,28 | 0/36 |
| Rnt 0,5 Ω sau D1 + C1 4,7 µF | 4,86–6,28 | 4,86–6,29 | 0/36 |
| Rnt 1 Ω sau D1 + C1 4,7 µF | 4,68–5,26 | 4,68–5,27 | 0/36 |
| Rnt 1 Ω sau D1 + C1 10 µF | 4,65–5,00 | 4,65–5,00 | 0/36 |

- Nút kẹp D1 (VBUS cạnh USB) giữ khoảng 6,5–6,6 V (VBR 6,1 V + Rd·I), nhưng **VIN lên 6,9–7,7 V**: năng lượng cuộn cảm trong đoạn D1 → jumper → C1 (≈ 48 nH) đẩy C1 vượt nút kẹp 0,4–1,1 V. TVS "SMF5.0A" (VBR min 6,4 V) không dẫn trước USBLC6 (VBR 6,1 V), nên thêm nó tại cổng USB không đổi gì như báo cáo cũ đề xuất; đặt sát VIN chỉ hạ trần xuống ~7,1 V vì VBR ≥ 6,4 V đã vượt 6,5 V. Thông số SMF5.0A là giả định (datasheet không có trong repo).
- Host USB-C kiểu soft-start 1 ms (nguồn Type-C bật VBUS sau khi nhận CC): đỉnh 5,25 V, không vượt. Chỉ cáp Type-A→C (VBUS sống khi cắm) bị.
- Mitigation hiệu quả: điện trở nối tiếp 0,5–1 Ω **sau D1** cộng C1 ≥ 4,7 µF, hoặc tụ 47 µF ESR ~0,5 Ω. Điện trở 1 Ω với tải 0,1–0,4 A tốn 0,1–0,4 V (VIN còn >4,5 V, dư dropout).
- Nảy tiếp điểm: khóa lý tưởng nảy hoàn toàn gây xung cảm kháng vô hạn (artefact: vpk 18–150 V, ca đầu MC bị loại); mô hình dùng đường song song 5 Ω khi nảy (**giả định**), bản MC đầu (đường hở hoàn toàn) lưu ở `old_mc_bounce_open/`.
- **Monte Carlo (200 mẫu, LT hợp lệ 188/200, ng 200/200)**: dung sai C ±10 %, đường cong DC-bias ±0,1, VBUS 5,0–5,25 V, L 0,5–2 µH, R 0,1–0,3 Ω, Chost {0, 10, 100 µF}, nhiệt độ {0,25,45} °C, VBR 6,0–7,0 V, Rd 0,4–0,8 Ω, 0–3 lần nảy, L,R PCB ±. Đỉnh VIN: LT trung vị 7,51 V, p5 7,02, p95 7,99, max 8,25 V, **P(>6,5 V) = 98,4 %**; ng trung vị 7,55, max 8,32, P = 98,5 % (lệch LT–ng tối đa 64 mV). Phương án "TVS + C1 4,7 µF" (TVS tại USB): trung vị 7,20 V, max 8,23 V, P(>6,5 V) = 88,5 % (LT) / 90 % (ng). 12 + 8 ca LT bị timeout 120 s (FAIL, nằm ở đầu run do tranh chấp file khóa; ng không lỗi).

**Kết luận: có vượt 6,5 V (abs max VIN của AP2112) trong gần như mọi ca cắm Type-A→C, kể cả khi đã tính USBLC6.** Lưu ý: 6,5 V là mức tuyệt đối DC; xung 1–2 µs không được hãng định mức nên không suy ra hỏng chắc chắn, nhưng không có biên.

## 4. Tải ESP32-S3 thực và 3V3 tối thiểu — A6

Profile (`profiles.py`): nền 75 mA (CPU 160 MHz hai lõi 49,6–66,7 mA typ, WROOM-1 v1.8 Bảng 6-6, + PSRAM/mic/cartridge giả định); BLE connection 1,5 ms/15 ms tại 202 mA (9 dBm, Bảng 6-5) hoặc 344 mA (20 dBm); advertising 3×0,4 ms/100 ms; Wi-Fi TX stress 355 mA (Bảng 6-4) 3 ms/10 ms. Trung bình: adv 76,5, conn 88,3, 20 dBm 103, Wi-Fi 159 mA. Thời gian burst là giả định. Đo `V(3V3)` tại chân VDD của ESP32 (kể cả đường 30 mm).

Nominal (LT ≈ ng trong 3 mV), V tại VDD ESP32:

| Pin (OCV, Ri 25 °C) | BLE conn 9 dBm | BLE adv | BLE 20 dBm | Wi-Fi TX 355 mA |
|---|---|---|---|---|
| AA 4,5 V, 0,9 Ω | 3,271 | 3,263 | 3,238 | 3,236 |
| AA 3,9 V, 0,9 Ω | 3,268 | 3,261 | 3,222 | 3,218 |
| AA 3,6 V, 0,9 Ω, 25 °C | 3,250 | 3,244 | 3,161 | 3,150 |
| AA 3,6 V, 0,9 Ω, **0 °C** | 3,220 | 3,216 | **3,009** | **2,986** |
| AA 3,6 V, 0,9 Ω, 45 °C | 3,251 | 3,245 | 3,169 | 3,160 |
| Li-ion 3,3 V, 0,15 Ω (0/25 °C) | 3,136/3,141 | — | — | 3,010/3,017 |

Boot (RF cal 355 mA): 3,240 V (AA 4,5 V), 3,153 V (AA 3,6 V, 0,9 Ω). Mốc: brownout 2,98 V (D35), VDD min WROOM 3,0 V.
- Chỉ ca **pin gần cạn (OCV 3,6 V, Ri 0,9 Ω) + 0 °C + Wi-Fi TX hoặc BLE 20 dBm** chạm 2,99–3,01 V, tức dưới 3,0 V của module và cách brownout 6–30 mV. Firmware hiện tại (BLE, Wi-Fi tắt) không rơi dưới 3,15 V ở 25–45 °C và dưới 3,22 V ở 0 °C với 9 dBm.
- **Monte Carlo** (OCV 3,6–4,5 V, Ri 0,45–0,9 Ω × hệ số nhiệt, 4 profile, T∈{0,25,45}, dung sai C/R, Vth/Rds Q1, Vref ±1,5 %, dropout ×1–1,6, giới hạn dòng, ESR, PCB): ng n=200: min 3,031 V, p5 3,158, trung vị 3,227, **P(<3,0 V) = 0 %, P(<2,98 V) = 0 %**, P(<3,135 V) = 1 %. LT hợp lệ 132/200 (68 timeout 120 s = FAIL; 107 ca LT báo "Gmin stepping failed" ở OP rồi hội tụ qua fallback, kết quả vẫn khớp), lệch LT–ng trung vị 0,2 mV, max 1,6 mV. Theo profile (LT): BLE conn min 3,218; adv 3,207; 20 dBm 3,154; Wi-Fi 3,046 V.
- MC ít chạm góc xấu nhất do OCV/Ri/nhiệt lấy ngẫu nhiên độc lập; ca xấu nhất tất định ở bảng trên mới là cận.

## 5. EN delay — A9

R2 45 kΩ ±1 %, C3 1 µF ±10 % với DC-bias (0,88 µF @2,5 V), nhiệt độ, ramp pin 0,1–20 ms. Đo t(EN=0,75·VDD=2,475 V) − t(3V3=2,8 V):
- Nominal: R2 45k: 58,8 ms (LT)/57,9 ms (ng, ramp 0,1 ms), 58,9 ms (ramp 2 ms), 56,6 ms (ramp 20 ms); USB soft-start 58,7 ms. R2 10k: 12,9 ms (đề xuất hãng 14 ms ideal).
- **MC 200 mẫu**: 47,0–67,9 ms, trung vị 56,4 ms, p5 50,0, p95 62,7 (LT n=197, 3 timeout; ng n=200; lệch ≤1,2 ms, trung vị 7 µs). Luôn ≫ tSTBL 50 µs (WROOM v1.8 Bảng 4-6). Hệ quả (EN không rơi dưới VIL khi mất nguồn < ~60 ms) giữ như HV-A.

## 6. Dòng ngược khi cắm cả hai jumper (A1)

Cả J1 1-2 và 2-3 + USB: VBAT+ lên 5 V qua jumper, Q1 (Vsg ≈ 5 V) dẫn ngược nạp pin. Nạp ổn định (A, dương = vào pin; khởi động có ramp 50 µs; **không mô hình giới hạn dòng host**, host USB 0,5–3 A sẽ tự giới hạn/ngắt):

| Pin | VBUS 5,0 V | VBUS 5,25 V |
|---|---|---|
| AA 4,8 V, Ri 0,45 Ω | 0,30 | 0,67 |
| AA 4,8 V, Ri 0,9 Ω | 0,22 | 0,49 |
| AA 3,6 V, Ri 0,9 Ω | 1,53 | 1,80 |
| Li-ion 4,2 V, 0,15 Ω | 1,60 | 2,10 |
| Li-ion 3,7 V | 2,59 | 3,09 |
| Li-ion 3,0 V | 3,98 | 4,48 |
| Pin ngược cực 4,8 V / 4,2 V (VBUS 5,1 V) | 10,0 (ngắn mạch qua Q1) | 10,0 |

LT và ng lệch ≤1 %. **MC (ng, 200 mẫu: 60 % AA OCV 3,3–4,8 V/Ri 0,45–0,9, 40 % Li 3,0–4,2 V, Q1 Vth/Rds, VBUS, T, cáp, dây)**: AA trung vị 1,2 A (0,32–2,86 A), P(>1 A) = 64 %; Li trung vị 2,9 A (1,6–5,2 A). LT hợp lệ 179/200 (21 timeout) lệch trung vị 15 mA.

## 7. Nhiệt AP2112 SOT-23-5 — A5

P = (Vin−3,3)·Iavg + Vin·Ig (Ig = 57 µA + 0,26 mA/A, DS39724 tr.10); Tj = Ta + P·θJA. θJA = 184 °C/W (DS39724 tr.3, "No heatsink") làm cận xấu; do đồng quanh U1 phủ ~50 % (§2), thêm hai mức PCB **ước lượng** (không đo) 140 và 110 °C/W. Bảng đầy đủ `thermal.csv`. Ta = 45 °C, Vin = 5,25 V (USB):

| Profile (Iavg) | Tj, θ=184 | Tj, θ=140 |
|---|---|---|
| BLE adv (76,5 mA) | 72,5 °C | 65,9 °C |
| BLE conn 9 dBm (88,3 mA) | 76,8 °C | 69,2 °C |
| BLE 20 dBm (103 mA) | 82,1 °C | 73,2 °C |
| Wi-Fi stress 30 % duty (159 mA) | 102,1 °C | 88,5 °C |
| Wi-Fi TX liên tục 355 mA | **172,5 °C** | **142,0 °C** |
| 355 mA + nền (430 mA) | 199 °C | 162 °C |

Trên pin 3×AA (Vin 4,7 V): BLE conn 67,8/62,4 °C; 355 mA liên tục 136,6/114,7 °C. Giới hạn: abs max Tj 150 °C, thermal shutdown 160 °C typ (DS39724 tr.3, tr.8).

## 8. Độ chính xác số

reltol 0,002 (mặc định), đã chạy lại 5 ca tới hạn với reltol 1e-4 (`reltol_check/reltol_check.json`): 3V3 min lệch ≤0,2 mV (LT 2,9858→2,9858; 3,1498; ng 3,2704→3,2705), EN không đổi (60,2 ms), đỉnh hot-plug LT 7,218→7,235 V (+17 mV); ca hot-plug ng ở 1e-4 không hội tụ (ghi FAIL, không retry). Chênh LT–ng hot-plug 38 mV ở reltol 0,002 nên sai số số nhỏ so với kết luận 6,5 V.

## 9. Bảng so sánh với báo cáo cũ

| Chỉ tiêu | Model cũ (HV-A, ngspice, macro) | Model LTspice (SIM2-P) | ngspice (SIM2-P) | Kết luận |
|---|---|---|---|---|
| A1: dòng ngược J1/Q1 (cả hai jumper) | AA 4,8 V 0,098 A; Li 4,2 V 1,15 A; pin ngược 6,7 A | AA 4,8 V: 0,22–0,67 A (VBUS 5,0–5,25 V); Li 4,2 V: 1,6–2,1 A; ngược 10 A; MC AA 0,3–2,9 A, Li 1,6–5,2 A | cùng (≤1 %) | **Xác nhận RISK**, độ lớn tăng 2–7× (Ri thực < giả định cũ; host chưa giới hạn dòng) |
| A2: đỉnh hot-plug tại VIN | 6,7–9,7 V (không tính D1) | có D1: 6,92–7,66 V; không D1: 7,7–11,8 V; MC trung vị 7,5 V, P(>6,5)=98 % | 6,94–7,71 V; MC 7,55 V, 98,5 % | **Nâng mức** (vẫn RISK, chắc hơn): USBLC6 không đủ; TVS SMF5.0A đề xuất cũ không giúp; dùng R nối tiếp 0,5–1 Ω + C ≥4,7 µF hoặc tụ 47 µF |
| A3: Q2/F1 quá áp lab | 12 V→11,9 V, 16 V→15,9 V | **không chạy lại** (không phụ thuộc model; Q2 chỉ chống ngược, không kẹp) | — | **Giữ nguyên RISK** (kết luận cấu trúc, NOT_RUN trong SIM2-P) |
| A5: nhiệt AP2112 | 150 mA: ΔTj 47 °C; 355 mA: Tj 136–151 °C | BLE: Tj ≤ 82 °C (USB 5,25 V, 45 °C, θ184); Wi-Fi liên tục 142–172 °C | — (DERIVED) | **Hạ mức với firmware BLE-only** (NOTE); giữ RISK nếu bật Wi-Fi TX liên tục |
| A6: 3V3 tối thiểu | OCV 3,4 V, Ri 0,2 Ω, 355 mA → 3,05 V | Wi-Fi/20 dBm @OCV 3,6 V, 0,9 Ω, 0 °C: 2,99–3,01 V; BLE 9 dBm ≥ 3,22 V; MC min 3,03 V | khớp ≤3 mV; MC min 3,03 V, P(<3,0)=0 | **Hạ mức** (NOTE): BLE-only có biên ≥0,2 V; chỉ ca pin cạn+lạnh+TX mạnh sát 3,0 V |
| A7: Cin/Cout | C1 1 µF; 3V3 min 3,26–3,28 V | C1 hiệu dụng 0,63 µF @5,25 V; C5 hiệu dụng 9,4 µF, C6 6,0 µF; C5 cách U1 34 mm; lõm −72 mV/bước 0,4 A | — | **Xác nhận NOTE**, thêm phát hiện bố trí tụ C5 |
| A9: EN RC | 62 ms | nominal 58,8 ms; MC 47–68 ms (trung vị 56) | 57,9–58,9 ms; MC cùng | **Xác nhận NOTE** (DC-bias giảm ~5–10 %) |
| Lệch LT–ng | — | — | hot-plug ≤0,097 V; 3V3 ≤1,6 mV; EN ≤1,2 ms | hai trình mô phỏng nhất quán; sai chung do giả định model |

Mức tin cậy: A1 trung bình (Ri pin/host limit giả định); A2 trung bình–cao về định tính (vượt 6,5 V ở mọi giả định L,R,C; phụ thuộc VBR/Rd USBLC6 và đường cong DC-bias, bench scope cần xác nhận); A5 trung bình (θJA PCB ước lượng); A6/A9 trung bình–cao (EN dựa RC đơn giản; 3V3 phụ thuộc profile giả định).

## 10. Chưa làm / hạn chế

- Model hãng AP2112/AO3401A/USBLC6: BLOCKED; cần thử lại từ mạng khác hoặc xin trực tiếp Diodes/AOS/ST rồi chạy lại cùng deck.
- A3 (Q2/F1) không mô phỏng lại. F1 0ZCJ0020FF2E vẫn không có datasheet.
- Bench: scope cắm cáp thật, đo Tj, đo ESP32 dòng thực, ESR/DC-bias của C1/C5/C6 theo part number thật.
- MC lấy phân phối đều độc lập; thời gian burst và nền dòng ESP32 là giả định; tụ phía host 100 µF và cáp L/R là đầu vào, không phải đo.
- 68+12+8+3+21 ca LT MC bị timeout 120 s (ghi trong `manifest.json`, mục `timing_and_failures`); thống kê lấy từ số ca hợp lệ, ngspice đủ 200/200.
