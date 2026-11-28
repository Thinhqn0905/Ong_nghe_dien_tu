# V2 DSP: mô hình hai nhánh

[Hợp đồng DSP và regression một lệnh](regression_contract.md) bổ sung kiểm tra nhanh bằng tín hiệu tổng hợp, độc lập với replay đầy đủ bên dưới.

**Trạng thái:** `MODEL_SIM`; `PENDING_HARDWARE` cho so sánh âm học thực. Chỉ có `INMP441` và `ICS-40730`.

## Nguồn và cách đọc

- [ICS-40730 DS-000139 Rev 1.1](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-40730-datasheet.pdf), bản local `references/datasheets/ICS-40730_DS-000139_Rev1.1.pdf`, SHA256 `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901`. Trang 7 Figure 3 là đường **typical** chuẩn hóa 1 kHz; [CSV](ics40730_fig3.csv), [metadata](ics40730_fig3.json), [đồ thị](ics40730_fig3.pdf) trích nét vector và thêm cột quy chiếu 100 Hz. Ước lượng sai số **đọc hình** ±0,35 dB và ±2% tần số, không phải dung sai linh kiện. Trang 3 Table 1: −32 dBV vi sai/−38 dBV single-ended tại 94 dB SPL, 1 kHz; LF −3 dB 20 Hz typical. Trang 8: chân còn lại để hở khi dùng single-ended. Trang 9 Figure 7: tụ coupling tạo HPF phụ thuộc trở vào codec. Trang sản phẩm TDK công bố trạng thái EOL.
- Mô hình ANA_DSP02: `|H(f)| = f/sqrt(f²+fc²)`, nominal `fc=20 Hz`; sweep `fc=40/60 Hz` chỉ là **DESIGN_ASSUMPTION** để khảo sát độ nhạy, không phải tolerance hãng. Checkpoint không quy chiếu 100 Hz: `fc20@20 = −3,0103 dB`, `fc60@20 = −10,0000 dB`; MATLAB và Python đối chiếu trong run. Figure 3 và HPF không được cascade trên cùng mic. Trong 20–2000 Hz, chênh lệch lớn nhất giữa dữ liệu số hóa và HPF quy chiếu 100 Hz là `0,591 dB` tại 20 Hz; ở 20 kHz đường hãng cao khoảng +10,8 dB so 100 Hz, HPF không đại diện miền cao này.
- ANA_DSP03: hàm truyền phức tham số trong `simulation/python/ana_dsp/model.py`, gồm HPF mic, các cực coupling, ADC HPF tùy chọn và gain. Config mẫu trong `simulation/python/ab_dsp/config.json` dùng AFE gain 10, coupling 2 Hz, ADC HPF tắt, full scale ADC 1 Vrms, noise PSD trắng giả định; chờ gói C chốt transfer/noise và bench. Không coi 74 dBA SNR là phổ nhiễu 20–60 Hz.

## Replay và metric

`py -3.10 simulation/python/ab_dsp/run.py` đọc **cùng** tone, a0001 native 2 kHz và tám WAV KAUH Diaphragm native 4 kHz; nội suy sang 16 kHz mono. a0001 chỉ có nội dung nguồn tới Nyquist 1 kHz; KAUH tới 2 kHz với miền chuyển tiếp FIR sát biên. Nguồn WAV chưa hiệu chuẩn áp suất; `1 FS nguồn = 1 Pa tức thời` chỉ là surrogate chung để minh họa scale, không phải phép đo độ nhạy. KAUH đã qua hệ thu Littmann; filter mô hình là lớp tác động thêm.

- Metric năng lượng: bình phương rFFT Parseval một phía, cửa sổ chữ nhật toàn bản ghi, `[lo, hi)`, gồm quá độ đầu. Chia cho gain biên độ tại 100 Hz của **từng nhánh** trước khi tính phần còn/mất; đây là so sánh hình dạng đáp tuyến, không phải absolute sensitivity. Dải: 20–60, 20–500, 50–2000 Hz; bỏ dải vượt Nyquist nguồn.
- Noise: ba mật độ one-sided FS/√Hz trong config, tạo mẫu trắng `sigma=density*sqrt(Fs/2)`, seed cố định; sweep mật độ ×0,5/1/2. SNR tính trên thành phần clean và noise ở float64 trước lượng tử. Số này phụ thuộc hoàn toàn giả định PSD/gain và scale surrogate.
- Raw xuất IEEE float32 WAV riêng, sau lọc xuất PCM16; `listening_pcm16` cân đỉnh riêng chỉ để nghe. Metadata JSON từng output ghi Fs, số mẫu, thang gain và seed. Không dùng WAV cân mức để kết luận độ nhạy tuyệt đối. CSV `pipeline.csv` ghi clip, overshoot, lỗi lượng tử; WAV header/sample count được đọc lại; xử lý block 257 mẫu đối chiếu toàn chuỗi. PSD, STFT và waveform của a0001/KAUH DP102 được lưu trong run.

## Tái lập

```powershell
$env:PYTHONIOENCODING='utf-8'
py -3.10 simulation/python/ana_dsp/digitize.py
py -3.10 simulation/python/ana_dsp/check_matlab.py
py -3.10 simulation/python/ab_dsp/run.py
py -3.10 simulation/python/dsp_verify/audit.py
```

Mỗi lệnh tạo run UTC mới tại `E:/PROJECTS/ong_nghe_dien_tu/runs/`; xem `manifest.json` của run. Dữ liệu và quyết định V1 DSP01–07 được giữ nguyên. Chưa thể so sánh thực nghiệm SNR/độ nhạy của hai cartridge khi thiếu AFE/ADC và phantom đã hiệu chuẩn.
