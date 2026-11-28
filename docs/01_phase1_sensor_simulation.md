# Phase 1 · Kiểm tra cảm biến và chuẩn bị mô phỏng

## 1. Câu hỏi và thứ tự

INMP441 sẽ suy hao bao nhiêu trong vùng 20–60 Hz theo mô hình? Vùng đó còn đủ tín hiệu để nhận S1/S2 với đầu FT-801, adapter và phantom của nhóm hay không? Câu thứ nhất dùng DSP01; câu thứ hai cần T04–T06. Dải âm tim 20–500 Hz, âm phổi 50–2000 Hz. Giữ baseline một INMP441, Fs 16 kHz và hai slot 32 bit. Dùng MATLAB/Python cho phân tích, LTspice cho phần điện.

1. Chốt nguồn Fig. 5 và thông số digital filter trong DS-INMP441-00 Rev.1.1. Đọc điều kiện đo của đồ thị nguồn và ghi rõ vùng có dữ liệu. Kiểm tra 2–3 breakout theo nhãn, ảnh, lỗ âm, kích thước, pin và tình trạng hàn khi có mẫu.
2. Chạy DSP01 độc lập bằng Python và MATLAB theo đặc tả bên dưới; review đầu ra trước khi replay WAV.
3. Chạy DSP02–07 trên mẫu PCG và âm phổi, ưu tiên input ngắn và tone đối chứng. Sau đó chuẩn bị SIM01–05 và kích thước adapter/phantom. Giữ SIM06 theo điều kiện G2.
4. Nếu G0 cho phép fixture, thu raw và đo T02–T07 ngay. Nếu chỉ được dùng PCB tự làm, mang cùng protocol sang P3/P4.

## 2. Task đầu tiên — SIM_INMP441_Frequency_Response (DSP01)

- Input cố định từ `configs/phase1.json`. Python và MATLAB cùng lưới 10–5000 Hz, với các điểm tường minh 20, 30, 40, 60, 100, 200, 500, 1000, 1600 và 2000 Hz. Lưới figure dùng trục log; vùng 20–60 Hz có phần phóng to.
- Tính mô hình bậc một \(H(s)=s/(s+2\pi f_c)\), \(f_c=60\) Hz, bằng biểu thức đáp tuyến và hàm truyền phức độc lập. Mốc so ô run là khoảng −10.000 dB tại 20 Hz, −5.119 dB tại 40 Hz, −3.010 dB tại 60 Hz và −1.335 dB tại 100 Hz (tham chiếu gain tiệm cận). Từ 100 Hz, báo thêm giá trị tương đối riêng cho gate T04. Kiểm tra chênh Python–MATLAB ≤ 0.01 dB trên toàn lưới và monotonic theo tần số.
- Nếu số hóa Fig.5, lưu bảng riêng với trang/hình, cách lấy mẫu, trục, sai số đọc và dải bao phủ. So sánh sau khi thống nhất điểm chuẩn. Tại vùng thiếu dữ liệu hãng, ghi model extrapolation. Lập sweep độ nhạy cho cutoff 40/60/80 Hz, đây là giá trị khảo sát, không phải tolerance hãng. Digital filter nội bộ được ghi chú riêng theo Fs và điều kiện datasheet. Chỉ gộp vào model khi có dữ liệu phù hợp và tránh tính hai lần roll-off đã có trong đường tham chiếu.
- DSP01 xuất CSV, PNG/PDF và manifest theo [quy cách đầu ra](02_output_contract.md). Ghi hai kết quả riêng: đối chiếu hiện thực công thức và đối chiếu với dữ liệu hãng ở dải được số hóa. Cả hai thuộc mô hình, G2 dùng phantom.

## 3. DSP sau DSP01

| ID | Việc làm | Điều kiện và đầu ra |
|---|---|---|
| DSP02 | Replay qua model INMP441 ở 16 kHz | Ghi native Fs, hardware thu gốc, thời lượng, channel, hash và phép resample có chống alias. Ghi băng gốc; PCG 2 kHz phù hợp khảo sát vùng tim. |
| DSP03 | Khảo sát 20–60 Hz | Bảng gain so 100 Hz, RMS theo dải và các kịch bản cutoff. Tách tín hiệu tone chuẩn, âm tim và âm phổi. |
| DSP04 | Butterworth hai mode | Bắt đầu butter order 2 theo mẫu §7.3, BPF có tổng 4 cực. Dùng SOS causal với state qua block, export gain/phase/group delay và đáp ứng start/stop. |
| DSP05 | FFT và spectrogram | Báo window, FFT length, overlap, scaling, Fs và trục Hz. Dùng FFT dài cho 20–60 Hz và STFT ngắn hơn để thấy diễn tiến. |
| DSP06 | Noise và SNR | Seed xác định, SNR in-band, separable signal/noise để so before/after. Thử white noise, rò và tiếng cọ như kịch bản, clipping và độ nhạy. |
| DSP07 | A/B DSP | Dùng cùng raw và cùng thư viện. So DC-only với BPF, align và giữ một scale chung. Kiểm tra waveform, lỗi hình dạng, clipping, độ trễ và PCM16. Kiểm tra anti-alias nếu export 8 kHz. |

## 4. LTspice theo bảng ID mới

| ID | Stimulus và corner | Đầu ra |
|---|---|---|
| SIM01 | AP2112K-3.3, VIN 3.8–5.0 V, 50→400 mA, 500 mA có điều kiện; sweep C hiệu dụng và dropout | Rail min/max, ripple, settling, headroom, I/P; với model xấp xỉ ghi giả định từng tham số. Nhiệt và tải BLE cần T01. |
| SIM02 | EN 10 kΩ/1 µF, R ±1%, C ±20% và DC bias, nguồn ramp và reset pulse | V(EN), mốc threshold theo Espressif, thời gian trì hoãn. Đối chiếu RC lý tưởng và kiểm thử nút reset. |
| SIM03 | AC inject 1 A, C 100 nF/4.7 µF/10 µF/22 µF theo vị trí, ESR/ESL/đường nguồn có giả định | Z(f), peak do cộng hưởng, trace với và thiếu tụ. Model ideal cần ghi phạm vi. |
| SIM04 | Clock 1.024 MHz, cạnh hữu hạn, damping 0/22/33 Ω, dây ngắn/dài và tải C | Overshoot/undershoot, ringing/settling. Scope tại chân nhận kiểm chứng. |
| SIM05 | 3×AA alkaline hoặc USB bench, nguồn độc lập; sweep Ri pin, VIN và tải | Headroom dropout, dòng, tổn hao, chuyển nguồn và brownout dự kiến. |
| SIM06 | Nếu G2 cần nhánh electret: bias capsule, MCP6002 hoặc module MAX4466 đã xác minh, ADC load | Điểm làm việc, gain 20–2000 Hz, noise, headroom, clipping và anti-alias. |

Đối chiếu §7.2 bản gốc: SIM01→SIM01, SIM02→SIM02, SIM03→SIM04, SIM04→DSP01–03, SIM05→DSP04–07, SIM06→SIM06. Nội dung acoustic của SIM07 cũ chuyển thành chuẩn bị adapter và test T04/T07. SIM03 mới là decoupling, SIM05 mới là nguồn pin/USB theo §6.4.

## 5. Quy trình bench

| Bước | Thao tác | Bằng chứng và quyết định |
|---|---|---|
| Nhận mẫu | Đặt ID từng breakout, chụp 2 mặt; đo port, PCB, ống theo mốc lắp; xác minh VDD/GND/LR và tụ/pull-down hiện diện | Ảnh pin map thật, kích thước mm, mã lô nếu có, adapter revision |
| T01–T03 | Kiểm rail/EN rồi đo BCLK 1.024 MHz, WS 16 kHz và SD L/R=0, 64 clock/frame, Philips delay 1 bit. Thu tone 1 kHz 30 s bằng đường đủ băng thông | Trace LA/scope cùng raw; kiểm số mẫu dự kiến 480000 cho đúng cửa sổ 30 s, overflow/gaps, signed 24-bit packing và clipping; sai tần số đối chiếu resolution FFT |
| T04 | Sweep 20/30/40/60/100/200/500/1000/1600/2000 Hz, ghi mic+reference ở cùng điều kiện; kiểm dải đo và noise của nguồn/fixture ở 20–60 Hz | Relative amplitude sau chuẩn hóa mức kích, quy chiếu 100 Hz, tối thiểu 3 lần gắn; ghi nguồn yếu/clipping thay vì nội suy |
| T05–T06 | Phantom tim có S1/S2 và phantom phổi có chu kỳ; thu source ON/OFF cùng gain, dải, thời lượng và môi trường. Ghi lực/điểm đặt và khoảng cách | Mục tiêu nội bộ SNR ≥10 dB và lặp lại đặc trưng. SNR dùng 10 log10((P_on−P_noise)/P_noise) khi P_on>P_noise>0; nếu không, ghi trạng thái không ước lượng được |
| T07/G2 | So adapter kín/rò hoặc 0/30/60 mm khi vừa; thay một biến, giữ fixture và nguồn ổn định | T04 suy hao >12 dB so 100 Hz là cảnh báo đề xuất. Xác minh source, adapter và I²S, rồi đo lại trước khi đổi electret. Chọn mic theo T04–T06 và lưu lý do |

Quy trình bench dùng phantom. Việc đo người theo điều kiện an toàn và chấp thuận ở §1.2 của đề bài.
