# Bàn giao đối chứng độc lập AFE/ADC V2

## Task ID / Branch / Commit

`w1-xcheck` / `ANA_XCHECK01` · `v2w/w1-xcheck` · commit mã nguồn `f7a49cbd714a5668d576b4a716ddb6bf592b320d`. Baseline V2 `cfc018d99a605e90c9d6d67449244b73b189be43`. Hai manifest trỏ đến commit mã nguồn. `git log -1 -- reports/handoff/v2_w1-xcheck.md` truy ra commit tài liệu.

## Goal · Mục tiêu

Tính độc lập các mốc §6.2–6.3 cho ICS-40730, MCP6022 và PCM1808. Chạy Python, tích phân kiểm bằng SciPy và đối chứng MATLAB bằng tổng trở phức. Đọc kết quả cuối của C nếu có lúc bàn giao.

## Inputs and source revisions · Đầu vào và phiên bản

- [Master prompt](../../docs/design/MASTER_PROMPT_V2.md) §1–3, §6.2–6.3, §14–16, [quyết định D15–D36 và D-V2-01…07](../../decisions/DECISIONS.md), [hợp đồng xuất kết quả](../../docs/02_output_contract.md), [handoff V1](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/hardware/HANDOFF_V1.md) và file meta tại repo chính.
- PDF ICS-40730 DS-000139 Rev 1.1 (tr. 3 Bảng 1, tr. 7 Hình 3, tr. 8–9), PCM1808 SLES177B (tr. 4–6, tr. 14–17, tr. 19 Hình 26), MCP6022 DS20001685F (tr. 3–4, tr. 8 Hình 2-8). [Nguồn, URL, ngày truy cập UTC và SHA256](../../simulation/python/xcheck_afe/sources.json).

## Commands executed / tool versions · Lệnh và phiên bản

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case baseline --matlab E:/Programer/bin/matlab.exe
py -3.10 simulation/python/xcheck_afe/run.py --project-root E:/PROJECTS/ong_nghe_dien_tu --case replay --matlab E:/Programer/bin/matlab.exe
```

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3, Matplotlib 3.10.8, MATLAB R2025a Update 1 (25.1.0.2973910), Poppler 24.04.0. Lệnh MATLAB `-batch` đầy đủ nằm trong mỗi manifest. Đã kiểm PDF nguồn bằng `pdftotext -layout`, chữ ký `%PDF` và SHA256. Đã render hình bằng `pdftoppm -png -r 105 -singlefile` và kiểm từng trang bằng ảnh raster, kiểm PNG gốc 300 dpi.

## Artifacts and evidence paths · Sản phẩm và bằng chứng

| Sản phẩm | Đường dẫn |
|---|---|
| Mã Python và MATLAB | [run.py](../../simulation/python/xcheck_afe/run.py), [model.py](../../simulation/python/xcheck_afe/model.py), [xcheck_afe_check.m](../../simulation/matlab/xcheck_afe/xcheck_afe_check.m) |
| Công thức, nguồn theo trang/bảng, điều kiện và kết quả | [Tính đối chứng AFE/ADC](../../docs/design/xcheck/tinh_doi_chung_afe.md) |
| Bảng so sánh C | [Đối chiếu với C](../../docs/design/xcheck/doi_chieu_C.md) |
| Run gốc tại repo chính | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173348Z_ANA_XCHECK01_baseline/manifest.json` |
| Run tái lập tại repo chính | `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173408Z_ANA_XCHECK01_replay/manifest.json` |

Mỗi manifest liệt kê SHA256 của 20 tệp đầu ra. Dữ liệu chính là `headroom.csv`, `clipping_thresholds.csv`, `coupling.csv`, `response.csv`, `thermal_noise.csv`, `opamp_noise.csv`, `clocks.csv`. `self_checks.csv`, `checkpoints.csv`, `metrics.csv` và log đối chứng lưu expected, actual, sai số hoặc kết quả theo từng ca. Ba đồ thị `headroom`, `frequency_response` và `opamp_noise` có cả PNG lẫn PDF vector.

## Results · Kết quả

- **PASS · Tính đối chứng.** Python đạt 22 mốc số và các assert bổ sung. MATLAB đạt 118/118 mốc trong cả hai run, sai lệch tối đa theo đơn vị lần lượt `5,68×10⁻¹⁴ Vrms`, `6,04×10⁻¹⁴ Pa`, `2,67×10⁻¹⁴ dB`, `1,78×10⁻¹⁵ Hz` và `1,11×10⁻¹⁶ µVrms`. Đã xác minh SHA256 đầu vào, nguồn và 20/20 tệp đầu ra trùng giữa hai run.
- **CONDITIONAL · Gain.** Tại 110 dB SPL giả định, SE 10× còn 2,49 dB danh định và 0,49 dB ở độ nhạy +2 dB. SE 20×, 40× và vi sai lý tưởng từ 10× trở lên vượt full scale. Ca thao tác tương đương 120 dB SPL đưa SE 10× tới 2,518 Vrms so với 1,061 Vrms của PCM1808 tại 5 V.
- **PASS / FAIL · Coupling theo từng ca.** Danh định 16 kHz suy hao 0,308 dB tại 20 Hz so với 100 Hz. Ca các tụ hiệu dụng ×0,5 suy hao 1,183 dB, **FAIL** mục tiêu ≤1 dB. RC Hình 26 riêng có tần số cắt 2,6526 Hz.
- **CONDITIONAL · Clock.** 16 kHz cho LRCK/BCLK/MCLK = 16 kHz/1,024 MHz/4,096 MHz. 48 kHz cho 48 kHz/3,072 MHz/12,288 MHz. Cả hai dùng slave 64 BCK/frame và SCKI 256 Fs theo datasheet.
- **PENDING · So sánh worker C.** Kiểm đường dẫn handoff cuối và lịch sử của file trên `v2w/w1-afe` sau khi các phép tính đã chốt. Chưa có báo cáo cuối tại thời điểm bàn giao. Bảng ghi rõ các mục chưa so được và tiêu chí 1%. Phần độc lập đã chạy đủ.

## Scope of evidence · Phạm vi bằng chứng

`MODEL_SIM` cho tính toán điện áp, headroom, RC/HPF, nhiễu thành phần và clock. `DESIGN_ASSUMPTION` cho SPL trong mô hình, ca thao tác, R/C nhiều cực, C ×0,5 và các góc 1/f giả định. Điểm làm việc mạch, clock thực, PSD thực và khoang FT-801 ở `PENDING_HARDWARE`.

## Limitations / assumptions · Giới hạn và giả định

Quy chiếu 1 Pa ≈ 94 dB SPL, tín hiệu sin tương đương 1 kHz và gain lý tưởng. Chuỗi nhiều cực giả định các tầng được đệm, HPF nội ADC xấp xỉ một cực. Giới hạn headroom xét ADC. Dung sai rail/bias, THD, settling, hồi phục và tải thật cần kiểm ở Gate C1. Nhiễu tính cho từng nguồn nhiệt hở mạch hoặc `e_n` đầu vào op-amp. Đóng ngân sách nhiễu và xác định gain cần PSD mic/ADC cùng băng, noise gain, nguồn bias và thông tin topology.

## Impact on V1 and shared interface · Ảnh hưởng đến V1 và giao diện dùng chung

Thay đổi trong gói gồm bộ tính và tài liệu V2. Nhánh INMP441 dùng hợp đồng mono 16 kHz của D-V2-03. Các phương án ADC slave giữ raw 24 bit trong slot 32 bit và quy về mono 16 kHz sau capture. PCM1808 có rail analog danh định 5 V riêng cần audit theo D-V2-06. V1 tiếp tục áp dụng D31/D32/D35/D36 với ngưỡng dừng <4,0 V, cầu chia 160 kΩ/51 kΩ, RC reset + brownout 2,98 V và chờ đo pin 30 ms.

## Open decisions / next step · Quyết định mở và bước tiếp theo

**Đề xuất D-V2-08 · `CONDITIONAL`, coordinator cấp ID khi ghi chính thức.** Bổ sung Gate C1 của D-V2-05 bằng phép đo headroom với gain A1 thấp (1× trên ca kích lớn, khảo sát 10× ở mức thấp hơn), kiểm chuỗi coupling/HPF với C hiệu dụng tối thiểu và mục tiêu ≤1 dB tại 20 Hz theo 100 Hz. Với PCM1808, kiểm 16 kHz/256 Fs trên module thật, lưu 48 kHz/256 Fs cùng lọc hạ mẫu 3:1 làm phương án dự phòng. Đối chiếu với C khi có giá trị cùng điều kiện. Chốt gain/filter dựa trên SPL, PSD và headroom đo được.

## Tự kiểm

| Yêu cầu | Đối chiếu và kết quả |
|---|---|
| §1–3, §14, quyết định V2 | Kiểm đúng nhánh analog ICS-40730 và vai trò đối chứng độc lập. Giao diện chuẩn 16 kHz và điều kiện một nhánh mỗi lần theo D-V2-02/03. |
| §6.2 áp suất, mic, gain, headroom | ICS tr. 3 Bảng 1 và tr. 8. PCM1808 tr. 4 §6.3. `headroom.csv` đủ 656 dòng với tám lưới 30–110 từng 1 dB và tám dòng thao tác 120 dB SPL. |
| §6.2 coupling, ripple, anti-alias | PCM1808 tr. 6 §6.5, tr. 19 Hình 26 và tr. 21 §10.2. ICS tr. 3 và 9. Kiểm năm mốc 100 Hz đều bằng 0 dB trong `response.csv`. Giữ ca FAIL và giới hạn ripple/alias mô hình. |
| §6.2 nhiễu | MCP6022 tr. 4 §1 và tr. 8 Hình 2-8. Kiểm đủ ba dải và bốn giá trị góc 1/f. Tích phân PSD dùng phép tính giải tích, SciPy và MATLAB. |
| §6.3 clock và mode | PCM1808 tr. 14–16 Bảng 1–3 và tr. 17 Hình 24. Assert clock BCLK/MCLK ở cả hai Fs và ghi MD0/MD1/FMT trong tài liệu. |
| §15–16 và output contract | Handoff đủ trường, ghi phiên bản, SHA256 và giới hạn. Render và xem đủ 3/3 trang PDF và 3/3 PNG, đã chỉnh chú thích đè đường đáp tuyến và xem lại. Chạy entry point từ commit trong hai run mới, đầu ra 20/20 trùng hash. |

Các cách kết quả có thể sai đã kiểm riêng.

| Cách sai | Kiểm tra và kết quả |
|---|---|
| Nhầm SPL, độ nhạy hoặc dùng sai chân OUT+ | Assert mốc 25,12 và 12,59 mV/Pa, kiểm +20 dB SPL cho áp suất ×10, kiểm `p(94) = 1,002374 Pa`. Tra OUT+ 180 Ω và OUT− 250 Ω trong Bảng 1. |
| Dùng Vpp như Vrms, hoặc đảo dấu headroom | Kiểm 3 Vpp thành 1,060660 Vrms. Thế ngược cả tám ngưỡng clip vào công thức điện áp, thu lại full scale. Ca SE 20×/110 dB SPL vượt 3 Vpp và mang headroom âm. |
| Bỏ qua cực hồi tiếp hoặc đánh giá tụ theo giá trị in trên linh kiện | MATLAB tính lại bằng tổng trở phức và xác nhận các Δ20/100. Ca ×0,5 đi qua ngưỡng −1 dB và được ghi FAIL. |
| Tích phân trực tiếp mật độ biên độ, bỏ qua góc 1/f | So RMS giải tích với căn tích phân PSD từ SciPy và MATLAB. Ví dụ 20–60 Hz tăng từ 0,05502 lên 0,29357 µVrms khi góc giả định đi từ 0 lên 1000 Hz. |
| Đếm 24 bit dữ liệu như độ rộng slot hoặc dùng BCLK làm MCLK | Kiểm tỷ số 64 BCK/frame và 256 SCKI/Fs với Bảng 1–3, assert riêng BCLK và MCLK tại cả hai Fs. |
