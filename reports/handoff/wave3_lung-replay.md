# Handoff Wave 3 — Replay âm phổi KAUH

## Phạm vi và nguồn

DSP02/03 đã chạy tám WAV âm phổi KAUH v3 qua mô hình HPF bậc một với fc 40/60/80 Hz ở Fs 16 kHz. Tập con gồm bốn mẫu Normal và bốn mẫu có chẩn đoán được gán nhãn, với bốn cặp cùng vị trí thu (`P L L`, `P L M`, `P R M`, `P R U`). Mỗi mẫu thuộc một mã đối tượng riêng, kéo dài 19,056–30 s và có nhãn khớp duy nhất với bảng chú giải. Chọn cùng chế độ Diaphragm của 3M Littmann 3200 để giữ nhất quán chế độ xuất và dùng bản có dải công bố tới 2 kHz. Tập con được chọn có chủ đích để khảo sát độ nhạy của mô hình. [Attribution, giấy phép CC BY 4.0 và hash bộ dữ liệu](../../references/notes/kauh_lung_v3.md).

| Nhóm | Tên WAV gốc | Hàng Sheet1 | Thời lượng (s) | SHA256 |
|---|---|---:|---:|---|
| Normal | `DP102_N,N,P L L,41,M.wav` | 103 | 19,056 | `ad319ead7b78384745dfa604d202ce601cce6fddf318b9a9941887828d2a7296` |
| Bệnh lý | `DP1_Asthma,I E W,P L L,70,M.wav` | 2 | 30,000 | `4a1d265458c705575b8b7b331c3ddfa4e7e4dcc9c0bec8c0502c8c402fdb0934` |
| Normal | `DP89_N,N,P L M,70,M.wav` | 90 | 22,064 | `4d622392af3e8549e0202cb6372bed354afc7d05cf9de5b30ef5c52317ee7999` |
| Bệnh lý | `DP62_COPD,E W,P L M,53,M.wav` | 63 | 30,000 | `32755549b610c8371ee65594d50f1e779821fd914c63064db1de1de6dbae55ca` |
| Normal | `DP99_N,N,P R M,50,M.wav` | 100 | 27,888 | `9b68da69437fa25e94f3e6fa93dcdc0c1368e0b5f93a65fa2a92872dc0ca9f5b` |
| Bệnh lý | `DP36_pneumonia,Crep,P R M,36,F.wav` | 37 | 30,000 | `c242bb6817273b66b8a7a1a7669d49acc9ac378af51898e061822fa75c0d9e02` |
| Normal | `DP72_N,N,P R U,24,F.wav` | 73 | 24,240 | `64260cd8c7833059954c8fcb7c0039ec8e6feba0d5be86c6e1c56556677a90fd` |
| Bệnh lý | `DP19_heart failure,C,P R U,70,F.wav` | 20 | 23,856 | `3fdeb0b7d1415c2a8b2f7d5f6770a5e527be6e428ae3496679aa435ce610fd6c` |

Mã dự án tái sử dụng tại `simulation/python/dsp02_03/dsp02_03.py` (commit `bb42222777efc62f9cdf9a6af7361b8b7e3777c3`), `simulation/python/dsp01/dsp01.py` (`427243ff701138f10a58162e9e0e7e22fdf992fd`) và `dsp/stetho_dsp/spectra.py` (`dc7242bf81864382b42a72a903d17f80d4144208`). Phần bổ sung chỉ dùng mã nội bộ và API thư viện, không sao chép mã upstream. [Handoff DSP02/03 Wave 2](wave2_dsp02-03.md).

## Tái lập và bằng chứng

Chạy từ worktree `E:/PROJECTS/ong_nghe_wt/lung-replay` với Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3 và Matplotlib 3.10.8.

```powershell
py -3.10 simulation/python/dsp02_03/dsp02_03.py --kauh
py -3.10 -m compileall -q simulation/python/dsp02_03
git diff --check
```

- **DSP02** lưu WAV gốc, XLSX, WAV float32 trước/sau, metadata, đồ thị waveform/Welch/STFT, hệ số và đáp tuyến FIR. WAV gốc và bảng chú giải khớp byte với dữ liệu đóng gói. Mã đọc trực tiếp OOXML của `Data annotation.xlsx` bằng thư viện chuẩn Python. [Manifest DSP02](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130238Z_DSP02_kauh_v3/manifest.json)
- **DSP03** lưu 108 hàng năng lượng và RMS, gồm cả dải đối chứng [50, 1800) Hz. Bốn WAV SYNTHETIC lấy từ `20261128T122857Z_DSP02_default` và đối chiếu hash trong manifest Wave 2 `20261128T122911Z_DSP03_default`. [Manifest DSP03](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130321Z_DSP03_kauh_v3/manifest.json), [CSV theo từng mẫu](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130321Z_DSP03_kauh_v3/lung_band_energy.csv)
- Các run KAUH trước đó `20261128T125827Z_DSP02_kauh_v3`, `20261128T125910Z_DSP03_kauh_v3`, `20261128T125940Z_DSP02_kauh_v3` và `20261128T130012Z_DSP03_kauh_v3` được giữ trong cùng thư mục `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

WAV nguồn mono PCM16 ở 4 kHz có Nyquist 2 kHz. Tăng mẫu 4→16 kHz với `resample_poly(4, 1)` dùng FIR thông thấp 1.601 tap, Kaiser β = 8,6, cutoff 1.900 Hz và padding 0. FIR chống alias và loại ảnh phổ khi nội suy, giữ dải tới 1.800 Hz trong ngưỡng kiểm. Gain FIR ở 1.900 Hz là −6,02 dB và ở 2.000 Hz là −107,49 dB. Vì vậy dải yêu cầu [50, 2000) Hz vẫn chịu giới hạn Nyquist và chuyển tiếp FIR. Dải [50, 1800) Hz cho độ nhạy của kết quả với việc loại vùng biên. [Đáp tuyến FIR](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130238Z_DSP02_kauh_v3/kauh_resample_response.csv)

Mỗi WAV gốc có một mẫu chạm một trong hai mã biên PCM16. Các WAV KAUH xuất dùng cùng gain cố định 0,5 để chừa headroom sau nội suy và lọc; đỉnh lớn nhất là 0,52814 FS trong WAV xuất. CSV quy RMS về thang FS của WAV nguồn, không chuẩn hóa riêng từng file. FS của các nguồn chưa hiệu chuẩn về cùng áp suất âm. Năng lượng là tổng các bin rFFT một phía chuẩn Parseval trên toàn WAV, cửa sổ chữ nhật, `[lo, hi)`, gồm quá độ zero-state. Phần trăm mất = `100 × (P_trước − P_sau) / P_trước` trong cùng dải, với tín hiệu đã nội suy làm tham chiếu.

## Kết quả

Các bộ ba theo thứ tự fc **40 / 60 / 80 Hz**. Cột RMS theo thứ tự **trước → 40 / 60 / 80 Hz**. Với KAUH, bảng dùng trung vị bốn mẫu trong mỗi nhóm. Với SYNTHETIC, bảng dùng một WAV lưu từ Wave 2.

| ID / nhóm / dải | Mất năng lượng (%) | RMS trước → sau (FS nguồn) | Mức bằng chứng | Trạng thái |
|---|---|---|---|---|
| DSP03 KAUH Normal · 20–60 Hz | 64,82 / 79,73 / 87,17 | 0,05059 → 0,03004 / 0,02281 / 0,01815 | MODEL_SIM | REPORTED |
| DSP03 KAUH bệnh lý · 20–60 Hz | 66,13 / 80,77 / 87,93 | 0,03556 → 0,02082 / 0,01569 / 0,01243 | MODEL_SIM | REPORTED |
| DSP03 SYNTHETIC · 20–60 Hz | 34,70 / 54,40 / 67,92 | 0,01812 → 0,01464 / 0,01224 / 0,01026 | MODEL_SIM | REPORTED |
| DSP03 KAUH Normal · 50–2.000 Hz | 23,98 / 39,29 / 51,02 | 0,01901 → 0,01640 / 0,01450 / 0,01285 | MODEL_SIM | REPORTED |
| DSP03 KAUH bệnh lý · 50–2.000 Hz | 16,72 / 28,19 / 37,72 | 0,02114 → 0,01941 / 0,01810 / 0,01690 | MODEL_SIM | REPORTED |
| DSP03 SYNTHETIC · 50–2.000 Hz | 6,92 / 12,42 / 17,60 | 0,07715 → 0,07443 / 0,07220 / 0,07003 | MODEL_SIM | REPORTED |
| DSP02 FIR · sai số biên độ tối đa 0–1.800 Hz (giới hạn ≤ 0,05 dB) | 0,00011580 dB | — | MODEL_SIM | PASS |
| DSP02 FIR · gain ảnh phổ tối đa 2.000–8.000 Hz (giới hạn ≤ −70 dB) | −97,83 dB | — | MODEL_SIM | PASS |

Ở fc 60 Hz, cả tám WAV KAUH mất 78,76–81,95% trong [20, 60) Hz, cao hơn mức 54,40% của SYNTHETIC vốn giới hạn băng từ 50 Hz. Dải [50, 2000) Hz trải rộng hơn giữa các WAV KAUH, với mức mất 8,53–43,45% so với 12,42% của đối chứng. Với các WAV KAUH đã chọn, giảm biên trên từ 2.000 xuống 1.800 Hz làm đổi tỷ lệ mất dưới 0,001 điểm phần trăm trong cả ba kịch bản.

Tự kiểm 128 hash đầu ra và 72 mục hash đầu vào từ hai manifest, tất cả khớp. Tính lại 108 hàng bằng `scipy.signal.periodogram` với boxcar, `detrend=False` và `scaling="spectrum"`. Sai lệch tối đa là 6,94×10⁻¹⁸ FS cho RMS và 2,84×10⁻¹⁴ điểm phần trăm cho tỷ lệ mất. Bốn RMS SYNTHETIC 20–60 Hz khớp chính xác với CSV Wave 2. [Metrics DSP02](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130238Z_DSP02_kauh_v3/metrics.csv), [Metrics DSP03](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T130321Z_DSP03_kauh_v3/metrics.csv)

Chạy thử CLI không kèm `--kauh` cũng cho PASS ở `20261128T130238Z_DSP02_default` và `20261128T130255Z_DSP03_default`. WAV và giá trị số trong CSV khớp Wave 2, với đường dẫn nguồn trong CSV DSP03 trỏ đến run mới.

## Điểm mở và bước tiếp theo

- Đề xuất coordinator cập nhật STATUS, SESSION_STATE và checklist từ “âm phổi thật BLOCKED” thành “KAUH v3 · DSP02/03 MODEL_SIM · REPORTED”, ghi hai manifest và phạm vi tám mẫu. T04–T06 vẫn NOT_RUN, G2 vẫn mở.
- Dữ liệu đã mang đáp tuyến của hệ thu và chế độ xuất Diaphragm. Kết quả mô tả tác động của HPF áp thêm lên tám bản ghi đã chọn. Chưa có bằng chứng bench cho INMP441, độ kín adapter hay hiệu năng trên phantom.
- Đề xuất giữ D18 và ghi liên kết kết quả vào hồ sơ quyết định. Bước kế tiếp là T04–T06 trên phantom với nguồn tham chiếu và raw ON/OFF để đánh giá G2.
