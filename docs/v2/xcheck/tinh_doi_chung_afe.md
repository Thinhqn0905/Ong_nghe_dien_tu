# Đối chứng AFE/ADC V2

`ANA_XCHECK01` · `MODEL_SIM` · Ví dụ A1 với ICS-40730 OUT+, MCP6022 và PCM1808. Mô hình vi sai sang đơn cực lý tưởng dùng để đối chiếu biên độ A2. Giá trị tính sau dùng cho review Gate C1.

## Nguồn và điều kiện tra cứu

| Linh kiện | Trang, mục | Dữ liệu dùng trong phép tính |
|---|---|---|
| ICS-40730 DS-000139 Rev 1.1 | Tr. 3 Bảng 1, tr. 7 Hình 3 | −32 dBV vi sai, −38 dBV đơn cực tại 1 kHz/94 dB SPL, ±2 dB. Trở kháng OUT+ 180 Ω, OUT− 250 Ω, vi sai 430 Ω. Tần số −3 dB thấp điển hình 20 Hz. AOP 123 dB SPL ở 10% THD. |
| ICS-40730 DS-000139 Rev 1.1 | Tr. 6 Bảng 4, tr. 8–9, Hình 7 | OUT+ cùng cực tính, OUT− để hở khi lấy OUT+. Ghép AC trước đầu vào của tầng tiếp theo. |
| PCM1808 SLES177B | Tr. 4 §6.3, tr. 5–6 §6.5 | 3 Vpp tại VCC = 5 V, VIN đơn cực với điện áp tâm 0,5 VCC, trở kháng vào 60 kΩ điển hình. HPF nội −3 dB ở `0,019 Fs / 1000`. 24 bit danh định, SNR 99 dB điển hình tại 48 kHz có trọng số A. |
| PCM1808 SLES177B | Tr. 14–16 Bảng 1–3, Hình 24 tr. 17 | 8–96 kHz, SCKI = 256/384/512 Fs ở slave, chọn 64 BCK/frame ở 256 Fs, I²S 24 bit. |
| PCM1808 SLES177B | Tr. 19 Hình 26, tr. 21 §10.2 | Tụ đầu vào 1 µF, ví dụ RC 1 µF × 60 kΩ. VINL/VINR có lọc chống alias tích hợp. |
| MCP6022 DS20001685F | Tr. 3–4 §1, tr. 8 Hình 2-8 | Nguồn 2,5–5,5 V. `e_n` 8,7 nV/√Hz ở 10 kHz và `i_n` 3 fA/√Hz ở 1 kHz, đều điển hình. Hình 2-8 cho thấy nhiễu điện áp tăng ở tần số thấp. |

Ba PDF dùng để tính đã kiểm chữ ký `%PDF` và SHA256. URL, thời điểm truy cập UTC, phiên bản và SHA256 có trong [sources.json](../../../simulation/python/xcheck_afe/sources.json). Bản ICS-40730 lưu cục bộ trùng byte với bản sao datasheet TDK trên Sourcengine. URL PDF TDK trả HTTP 403 khi tải bằng `curl`, nội dung Bảng 1, Hình 3 và mục single-ended được đối chiếu qua bản PDF hãng trên web. [TDK InvenSense](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf), [Texas Instruments](https://www.ti.com/lit/ds/symlink/pcm1808.pdf), [Microchip](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf).

## Áp suất, điện áp và headroom

`p_rms = 20 µPa × 10^(L_SPL/20)`. Quy ước 1 Pa ≈ 94 dB SPL của §6.2 cho `S = 10^(S_dBV/20)` V/Pa. Giá trị `S_diff = 25,1189 mV/Pa` và `S_SE = 12,5893 mV/Pa` dùng với `H_mic(1 kHz) = 1`. Nếu quy chiếu chặt dBV datasheet tại 94,000 dB SPL, chia thêm cho `p(94) = 1,002374 Pa`, gây sai khác khoảng 0,237%. Sweep áp suất 30–110 dB theo bước 1 dB, tại cổng mic. Mức SPL trong khoang FT-801 là `PENDING_HARDWARE`.

`V_mic = p_rms S`, `V_ADC,yêu cầu = V_mic G`, `V_FS = 3 / (2√2) = 1,060660 Vrms` cho sóng sin. Headroom `20 log10(V_FS / V_ADC,yêu cầu)`. Dấu âm chỉ biên độ yêu cầu vượt full scale. Với độ nhạy +2 dB, mọi headroom giảm 2 dB. Ca thao tác 120 dB SPL dùng biên độ sin tương đương để thử độ nhạy của kết luận với mức lớn hơn, chưa biết crest factor và thời gian hồi phục thực tế.

| SPL (dB) | Áp suất (Pa RMS) | Vmic diff (mVrms) | Vmic SE (mVrms) |
|---:|---:|---:|---:|
| 30 | 0,000632456 | 0,015887 | 0,007962 |
| 94 | 1,002374 | 25,1785 | 12,6191 |
| 110 | 6,324555 | 158,866 | 79,6214 |
| 120 · thao tác giả định | 20,0000 | 502,377 | 251,785 |

Tại 110 dB SPL, số trong ngoặc là headroom danh định, đơn vị dB.

| Gain | ADC SE (Vrms) | ADC vi sai sang SE lý tưởng (Vrms) | Ngưỡng ADC SE danh định / +2 dB (dB SPL) | Ngưỡng ADC vi sai danh định / +2 dB (dB SPL) |
|---:|---:|---:|---:|---:|
| 1× | 0,07962 (+22,49) | 0,15887 (+16,49) | 132,49 / 130,49 | 126,49 / 124,49 |
| 10× | 0,79621 (+2,49) | 1,58866 (−3,51) | 112,49 / 110,49 | 106,49 / 104,49 |
| 20× | 1,59243 (−3,53) | 3,17731 (−9,53) | 106,47 / 104,47 | 100,47 / 98,47 |
| 40× | 3,18486 (−9,55) | 6,35463 (−15,55) | 100,45 / 98,45 | 94,45 / 92,45 |

Các ngưỡng lớn hơn AOP 123 dB SPL là ngoại suy để so với giới hạn ADC. SE 10× tại 110 dB SPL chỉ còn 0,49 dB khi mic ở +2 dB. Tại 120 dB SPL, SE 10× yêu cầu 2,518 Vrms và vượt full scale danh định 7,51 dB. Ưu tiên 1× cho ca kích lớn lúc bring-up, dùng 10× ở ca mức thấp hơn và đo headroom trước khi chọn gain cố định. Ngưỡng trên là giới hạn ADC lý tưởng. AFE có thể clip trước do rail, bias hoặc tải. MCP6022 chạy 3,3 V quanh 1,65 V với biên ±1,50 V chỉ còn khoảng 0,15 V mỗi rail trước xét tải và sai số bias. Giới hạn swing ở tr. 3 có điều kiện cung cấp và tải riêng. DC operating point, dung sai bias, THD, settling và hồi phục overload cần mô phỏng mạch hoặc đo.

## Coupling và HPF nội

Với tầng RC độc lập, `f_c = 1/(2πRC)`, `H_HP(s) = s/(s+2πf_c)`. Các tầng được đệm lý tưởng. Hình 26 ghi ~2,7 Hz cho 1 µF và 60 kΩ, công thức cho 2,652582 Hz. Ví dụ nhiều cực dùng C vào 1 µF với `Rb = 47 kΩ` tới bias AC lý tưởng và `Rs = 180 Ω` của OUT+. Dùng hồi tiếp không đảo `Rf = 19 kΩ`, `Rg = 1 kΩ`, `Cg = 47 µF` nối tiếp Rg, và C ra 1 µF với 60 kΩ. Phần hồi tiếp là shelf từ 1× đến 20×, với zero 0,1693 Hz và pole 3,3863 Hz. Hàm chuẩn hóa về gain 20× là `(s+2πf_zero)/(s+2πf_pole)`. Ghép AC vào/ra và HPF nội là các phần tử high-pass. Chuỗi nhân các hàm truyền, sau đó lấy `20 log10(|H(20)/H(100)|)`. HPF nội ADC được xấp xỉ một cực theo tần số −3 dB của hãng.

| Ca | Cực vào / hồi tiếp / ra / HPF nội (Hz) | 20 Hz theo 100 Hz (dB) | Độ biến thiên 100–2000 Hz do HPF (dB) | Mục tiêu LF ≥ −1 dB |
|---|---|---:|---:|---|
| RC Hình 26 | — / — / 2,6526 / — | −0,07268 | 0,00305 | PASS |
| RC + HPF nội 16 kHz | — / — / 2,6526 / 0,304 | −0,07364 | 0,00309 | PASS |
| Nhiều cực 16 kHz | 3,3734 / 3,3863 / 2,6526 / 0,304 | −0,30800 | 0,01297 | PASS |
| Nhiều cực 16 kHz, các C hiệu dụng ×0,5 | 6,7467 / 6,7726 / 5,3052 / 0,304 | **−1,18278** | 0,05166 | **FAIL** |
| Nhiều cực 48 kHz | 3,3734 / 3,3863 / 2,6526 / 0,912 | −0,31570 | 0,01329 | PASS |

Hệ số 0,5 là ca stress giả định cho C vào, C ra và C hồi tiếp. C hiệu dụng, dòng rò, trở kháng ADC thực tế và trở kháng nguồn AFE cần xác minh. `response.csv` chuẩn hóa theo midband, rồi theo 100 Hz. Hệ số chia áp ngõ vào ở midband là `47 kΩ / 47,18 kΩ` (−0,0332 dB) và triệt tiêu khi lấy tỉ số 20/100. Bảng xét phần điện và loại đáp tuyến mic/adapter khỏi mục tiêu −1 dB. Datasheet mô tả LPF analog 1,3 MHz tại −3 dB và lọc decimation kỹ thuật số ±0,05 dB đến `0,454 Fs`, stopband từ `0,583 Fs` với suy hao tối thiểu 65 dB. Dải 2 kHz nằm trong passband ở cả hai Fs. Phân tích alias toàn chuỗi, nguồn trở kháng, GBW/stability và ripple HF cần topology và dữ liệu bổ sung.

## Nhiễu thành phần

Ở `T = 298,15 K`, mật độ nhiễu nhiệt hai đầu điện trở hở mạch là `√(4kTR)`, tích phân nhiễu trắng cho RMS bằng mật độ nhân `√(f_H−f_L)`. Các giá trị 180 Ω / 1 kΩ / 10 kΩ / 19 kΩ / 47 kΩ / 60 kΩ cho 1,722 / 4,058 / 12,832 / 17,687 / 27,819 / 31,431 nV/√Hz. 180 Ω và 60 kΩ là ví dụ với trở kháng tương đương. Nhiễu nội của mic và ADC cần PSD hoặc mô hình riêng để tránh tính trùng.

Với MCP6022, đặt nền trắng `e_w = 8,7 nV/√Hz` theo điểm 10 kHz. Dùng `e_n(f)² = e_w² (1 + f_k/f)` và tích phân `e_rms = e_w √[(f_H−f_L) + f_k ln(f_H/f_L)]`. Góc 1/f là giả định để quét độ nhạy, không fit Hình 2-8. RMS dưới đây quy về đầu vào op-amp trước khi áp noise gain và các hàm truyền của mạch.

| Dải (Hz) | `f_k = 0 Hz` (µVrms) | `10 Hz` | `100 Hz` | `1.000 Hz` |
|---|---:|---:|---:|---:|
| 20–60 | 0,05502 | 0,06212 | 0,10650 | 0,29357 |
| 20–500 | 0,19061 | 0,19689 | 0,24636 | 0,52912 |
| 50–2000 | 0,38418 | 0,38780 | 0,41895 | 0,65330 |

Noise gain theo tần số, `i_n(f) × Z_source(f)`, nhiễu bias/nguồn, PSD ADC và PSD mic cùng băng là đầu vào còn thiếu để đóng ngân sách hệ thống. SNR có trọng số A của hãng giữ nguyên điều kiện test. Equivalent acoustic SPL, tỉ lệ noise AFE/mic, CMRR, mismatch A2 và noise penalty ở các dải mục tiêu cần thêm dữ liệu.

## Clock PCM1808

| LRCK | BCLK = 2 × 32 × Fs | MCLK/SCKI = 256 × Fs | HPF nội −3 dB | Mép passband / đầu stopband decimation |
|---:|---:|---:|---:|---:|
| 16 kHz | 1,024 MHz | 4,096 MHz | 0,304 Hz | 7,264 / 9,328 kHz |
| 48 kHz | 3,072 MHz | 12,288 MHz | 0,912 Hz | 21,792 / 27,984 kHz |

Theo Bảng 2–3, `MD1 = 0` (chân 11), `MD0 = 0` (chân 10) và `FMT = 0` (chân 12) chọn slave I²S 24 bit. ADC nhận SCKI riêng ở chân 6, LRCK/BCK ở chân 7/8 với 64 BCK/frame và truyền DOUT ở chân 9. Dùng VCC analog danh định 5 V và VDD digital 3,3 V. Timing, độ lệch pha, oscillator/module và đóng gói mẫu thực cần đo. Phương án 48 kHz cần lọc chống alias trước decimation 3:1 về 16 kHz mono nếu được chọn.

## Chạy lại

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case baseline --matlab E:/Programer/bin/matlab.exe
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case replay --matlab E:/Programer/bin/matlab.exe
```

Các script xuất CSV, PNG 300 dpi, PDF vector và manifest JSON vào thư mục run riêng. `headroom.csv` chứa toàn bộ sweep và ca thao tác, `clipping_thresholds.csv` ghi ngưỡng theo độ nhạy, `coupling.csv` và `response.csv` ghi từng ca, `thermal_noise.csv` và `opamp_noise.csv` ghi từng băng, `clocks.csv` ghi cả hai cấu hình. `self_checks.csv` có mốc assert và tích phân SciPy. `checkpoints.csv` ghi kiểm tra Python–MATLAB theo dung sai `max(10⁻¹⁰, |Python| × 10⁻¹²)` trên từng đơn vị.
