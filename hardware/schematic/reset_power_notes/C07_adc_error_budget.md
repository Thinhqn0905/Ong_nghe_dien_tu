# C07 — ngân sách sai số VBAT

> **Cập nhật D32/D31/D36 (2026-11-28, hiện hành):** cầu chia **160 kΩ / 51 kΩ** (k = 0,241706), ngưỡng dừng 4,0 V / cảnh báo 4,1 V, chờ **30 ms** trước lần đọc đầu. Tính lại bằng `c07_budget_d32.py` (cùng phương pháp và nguồn như phần D23 bên dưới; script tự kiểm tái tạo đúng 129,53 mV của bản D23).
>
> | Thành phần (quy về VIN) | 4,0 V | 4,1 V |
> |---|---:|---:|
> | R ratio worst overread (±1 %) | +60,98 mV | +62,50 mV |
> | ADC calibrated ±10 mV / k | ±41,37 mV | ±41,37 mV |
> | Rò pad 50 nA × Rtop,max | ±8,08 mV | ±8,08 mV |
> | Startup, τmax 4,69 ms, chờ 30 ms (underread) | −6,6 mV | −6,8 mV |
> | **Overread tĩnh đã định lượng** | **110,4 mV** | 112,0 mV |
> | Bound tuyệt đối bảo thủ (chờ 30 ms) | 117,1 mV | 119,4 mV |
>
> Biên D31 = 4,0 − 3,8 = **200 mV** → còn ~83 mV cho nhiệt, TCR, sag tải và chênh sense–VIN (chưa định lượng, đo T01). Với chờ 20 ms bound là 166,5 mV (startup −56,1 mV) nên D36 tăng lên 30 ms. Mức bằng chứng: DERIVED; chưa phải phép đo ADC.
>
> Phần dưới là bản **D23 (120 k/47 k, ngưỡng 3,9/4,0 V) — HISTORY**, giữ để truy vết.


**Kết luận: chưa chứng minh được tổng sai số ≤0.1 V.** Bound bảo thủ của các phần đã định lượng tại 20 ms là 127.33/129.53 mV ở 3.9/4.0 V, chưa gồm nhiệt độ, SAR acquisition và động học tải thật. Riêng overread tĩnh ở 25 °C đã chiếm 97.89/99.33 mV. D24 vẫn PROVISIONAL; C07 = PENDING_HARDWARE. Các con số là DERIVED hoặc CIRCUIT_SIM, không phải phép đo ADC.

## Mạch và nguồn

D23/D28: VIN tại chân AP2112, sau selector/công tắc → 120 kΩ ±1% → GPIO1/ADC1_CH0; 47 kΩ ±1% và 100 nF xuống GND; ADC_ATTEN_DB_6 (ATTEN2), curve-fitting; chờ ít nhất 20 ms. Bình thường >4.0 V, cảnh báo 3.9–4.0 V, dừng <3.9 V; không tự thu lại theo D26. Chưa triển khai hay kiểm firmware trong gói này. Không dùng contract STOP 3.8 V của snapshot Rev.B làm yêu cầu mới.

Nguồn chính hãng (PDF lưu tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`; SHA256 trong manifest và handoff):

| Nguồn | Vị trí / điều kiện dùng |
|---|---|
| [ESP32-S3 Series Datasheet v2.2](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf) | tr.65 bảng 5-4: CIN pad 2 pF **typ**, rò digital input ≤50 nA tại 3.3 V/25 °C; tr.66 bảng 5-5/5-6: ±10 mV ATTEN2, dải hữu hiệu 0–1600 mV, DC + tụ ngoài 100 nF, 25 °C, Wi-Fi tắt |
| [ESP32-S3 TRM v1.8](https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf) | §39.3, tr.1465–1473; hình 39.3-2 tr.1467: architecture; bảng chân tr.1468: GPIO1/ADC1_CH0; tr.1469: atten 6 dB; tr.1470–1471: clock DIG ADC, 25 chu kỳ/sample, độ chính xác giảm trên 5 MHz |
| [Espressif ADC Calibration Driver](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/adc/adc_calibration.html) | mục Curve Fitting và Result Conversion; cấu hình unit/atten/bitwidth phù hợp dữ liệu raw, kiểm lỗi tạo calibration và chuyển mV. Bản online là hướng dẫn API, không cung cấp thêm bound nhiệt độ |
| [Espressif Hardware Design Guidelines — ADC](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc) | ADC1 + 100 nF; điều kiện điện áp ADC GPIO lúc khởi động, cần kiểm trên PCB |

Không tìm thấy giá trị Csample, điện trở switch/attenuator và thời gian acquisition có bảo đảm trong datasheet và phần ADC của TRM đã đọc. **2 pF là điện dung pad, không phải tụ SAR**; không lấy 25 chu kỳ chuyển đổi làm thời gian acquisition. Do đó phần SAR vẫn BLOCKED. Input impedance động và dòng rò analog toàn nhiệt độ chưa được nguồn trên định lượng cho mạch này.

## Settling sau cấp nguồn

`k=47/167=0.281437126`, `Rth=120k || 47k=33.772455 kΩ`, `τ=Rth·C=3.377246 ms`. Với nguồn bước từ 0 lên V và C ban đầu 0: `VADC(t)=kV(1−exp(−t/τ))`; sai số quy về VIN là **underread** `Estart=V·exp(−t/τ)`.

Giả định C ±20% kế thừa Rev.B, chưa có MPN/DC-bias thật. Khi hai R cùng +1%, C +20%: τmax=4.093222 ms. Đây là corner của settling, khác corner R sai số ratio; cộng hai cực trị riêng cho bound bảo thủ, không nói mọi cực trị cùng xảy ra trên một board.

| VIN (V) | VADC nominal (V) | E20ms nominal (mV) | E20ms corner (mV) |
|---:|---:|---:|---:|
| 3.9 | 1.097605 | 10.45 | 29.45 |
| 4.0 | 1.125749 | 10.72 | 30.20 |

Để riêng Estart <10 mV tại VIN=4.0 V cần `t≥τmax·ln(4/0.01)=24.52 ms`; <5 mV cần 27.36 ms; ở 30 ms còn khoảng 2.62 mV. Đây là đề xuất chờ lâu hơn nếu cần, không tự đổi D23. Thời gian phải tính sau khi VIN ổn định; nguồn ramp chậm không được coi như bước ngay khi bật công tắc. 20 ms không bảo đảm settling SAR, và sau bước tải vẫn có độ trễ RC.

## Charge sharing: mô hình có tham số chưa biết

Đặt Cs là **điện dung lấy mẫu hiệu dụng quy về pad**, Cf=100 nF; tụ lấy mẫu trước đó ở 0 V; bỏ qua thời gian và điện trở switch. Khi nối lý tưởng: `ΔVADC=VADC·Cs/(Cf+Cs)`, nên `Eshare,VIN=VIN·Cs/(Cf+Cs)`. Đây là mô hình nhạy cảm với Cs, không phải model silicon Espressif. Điện tích do attenuator, charge injection và settling nội bộ chưa có bound.

Với lấy mẫu lặp Fs, tụ SAR reset về 0 sau mỗi lần, `q=Cf/(Cf+Cs)`, `a=exp(−1/(Fs·Rth·Cf))`; sai lệch ngay sau sampling ở trạng thái xác lập `E=VIN·(1−q)/(1−aq)`. Đã đối chứng công thức với truy hồi nạp/xả. Chưa cộng giá trị sweep này vào tổng như một thông số hãng; charge sharing DC có thể đã nằm trong ±10 mV ở điều kiện characterization, tránh đếm hai lần.

| Cs giả định (pF) | Một lần tại 4.0 V (mV) | 100 sample/s nominal (mV) | 1000 sample/s nominal (mV) |
|---:|---:|---:|---:|
| 1 | 0.040 | 0.042 | 0.156 |
| 5 | 0.200 | 0.211 | 0.780 |
| 10 | 0.400 | 0.422 | 1.560 |
| 20 | 0.800 | 0.843 | 3.119 |
| 100 | 3.996 | 4.214 | 15.547 |

Cf=80 nF, Cs=20 pF, Fs=100/1000 Hz cho 1.025/3.230 mV; toàn sweep nằm trong `charge_sharing_sensitivity.csv`. Nhiều phép đọc dồn để averaging có Fs tức thời cao dù task chạy 100 Hz; không suy averaging tự sửa được droop có hệ thống. Cần bench sweep tốc độ/burst và so nguồn trở kháng thấp trước khi chốt discard/average hay acquisition.

## Ngân sách tại 3.9 V và 4.0 V

Quy ước `E=Vđo−VIN chân LDO`, mọi giá trị dưới đây quy về VIN. Nếu chỉ dùng calibration eFuse/curve-fitting thì ratio R của board vẫn chưa hiệu chuẩn.

`Eratio=VIN·(kactual/knom−1)`. Duyệt bốn corner R±1% cho overread khi Rtop thấp/Rbottom cao. RSS tuyến tính của **hai tolerance**: `ER,RSS=VIN·(1−k)·sqrt(0.01²+0.01²)`; đây không phải bảo đảm worst-case hay khoảng tin cậy. Nếu dung sai độc lập phân bố đều, độ lệch chuẩn của riêng R bằng RSS/√3; chưa có phân bố linh kiện thật.

| Thành phần | 3.9 V (mV) | 4.0 V (mV) | Điều kiện / trạng thái |
|---|---:|---:|---|
| R ratio worst overread | +56.29 | +57.74 | DERIVED, đúng bốn corner |
| R ratio worst underread | −55.80 | −57.23 | DERIVED |
| R RSS tolerance | 39.63 | 40.65 | DERIVED, hai R độc lập giả định; không cộng vào worst-case lần nữa |
| ADC calibrated | ±35.53 | ±35.53 | ±10 mV/k, chỉ điều kiện tr.66; không cộng thêm INL/DNL/Vref như sai số độc lập |
| Rò pad sensitivity | ±6.06 | ±6.06 | 50 nA·Rtop,max; digital pad tr.65/25 °C, **chưa là analog leakage bound** |
| Startup 20 ms corner | −29.45 | −30.20 | Giả định C ±20%, nguồn bước, C ban đầu 0 |
| Tổng overread tĩnh đã định lượng | 97.89 | 99.33 | Chưa gồm nhiệt/PCB/dynamic acquisition; không chứng minh đạt 100 mV |
| Bound tuyệt đối bảo thủ tại 20 ms | 127.33 | 129.53 | Cộng max(abs(Rratio))+ADC+rò+abs(startup); vượt budget 100 mV |
| ADC drift nhiệt độ / analog leakage | chưa biết | chưa biết | BLOCKED, datasheet không cho bound toàn nhiệt độ cho mạch này |
| R TCR / tracking | chưa biết | chưa biết | Chưa có MPN; sensitivity riêng bên dưới |
| Chênh sense–VIN + ground offset | chưa biết | chưa biết | Đo/layout tại pad VIN và GND LDO; không mặc định bằng 0 |
| Sag + độ trễ RC + pha đọc/latency | theo tải | theo tải | Xem bảng xung; không có worst-case tải thật |

Temperature của R: `Etemp≈VIN·(1−k)·|αbottom−αtop|·|ΔT|`. Ví dụ **giả định** mỗi R ±100 ppm/°C, drift ngược chiều, từ 25→45 °C: 11.21/11.50 mV tại 3.9/4.0 V. Cùng nhiệt và cùng TCR thì tỷ số gần triệt tiêu; chưa có bảo đảm tracking. Không mượn ±100 ppm/°C của AP2112 để gán cho ADC/R. Nhiệt ADC vẫn unknown, không ghi số 0; `resistor_temperature_sensitivity.csv` giữ các giả định 25/50/100 ppm và ΔT20/40 °C.

Điện trở đường **sau điểm sense** Rpost gây overread `Epath≈Iin·Rpost`, cộng cả ground offset ΔVGND/k nếu ADC ground khác ground cầu chia. Ví dụ giả định Rpost=0.1 Ω, I=0.5 A → 50 mV. REXT 0.1 Ω trong Rev.B nằm **trước node VIN/sense**, đã thuộc sag nguồn, không cộng lần nữa làm Rpost. Sense phải nối Kelvin tại VIN/GND LDO; holder/switch/battery IR vẫn tạo sag dù Kelvin tốt.

## Sag tải xung và ý nghĩa D24

Mô hình bước sụt tại VIN: Δ=Rnguồn·ΔI. Trong xung, overread RC `E(t)=Δ·exp(−t/τ)` nếu tụ trước đó đã ổn định. Với xung lặp high H=2 ms, low L=8 ms: `Eđầu=Δ·(1−exp(−L/τ))/(1−exp(−(H+L)/τ))`, `Ecuối=Eđầu·exp(−H/τ)`. Sag là điện áp thật mất đi, RC lag là sai số quan sát cùng hiện tượng; **không cộng toàn bộ sag và RC lag hai lần**. Nếu đọc ở tải thấp rồi dùng để cho phép tải cao, phải dự phòng toàn bộ Δ còn sắp xảy ra.

| Rnguồn giả định (Ω) | ΔI (mA) | Sag VIN (mV) | Overread đầu/cuối xung lặp (mV) |
|---:|---:|---:|---:|
| 0.55 | 150 | 82.5 | 78.86 / 43.62 |
| 0.55 | 450 | 247.5 | 236.58 / 130.86 |
| 1.00 | 450 | 450.0 | 430.15 / 237.92 |
| 3.10 | 450 | 1395.0 | 1333.47 / 737.55 |

Đọc lại netlist/raw Rev.B **case180** (OCV4.5 V, Rnguồn0.55 Ω, tải50→500 mA, 2/10 ms): VINmin4.224942 V, overread analog max234.660 mV trong 20–40 ms. Kết quả CIRCUIT_SIM, chưa có SAR; gần nghiệm RC lý tưởng236.583 mV, chênh do cạnh/CIN và mô hình nguồn. Không dùng nó làm worst-case board; case thuộc envelope điện áp vẫn có sai số quan sát >0.1 V. Tại vùng pin yếu, profile0.45 A/Rnguồn3.1 Ω có thể ra ngoài envelope trước khi firmware nhận biết.

**Không thể ký đạt D24 với biên 3.9−3.8=0.1 V hiện tại.** Bound tuyệt đối phần biết tại 20 ms >0.1 V; overread tĩnh đã sát 0.1 V, còn sag có thể lớn hơn. Startup rising tạo underread (dừng sớm), không phải nguyên nhân tự làm bỏ sót pin yếu; falling VIN/RC lag tạo overread mới là hướng nguy hiểm. Không lấy RSS để chứng minh bảo vệ.

Đề xuất để coordinator chốt, không tự sửa threshold/firmware:

1. Hiệu chuẩn **từng board cả divider+ADC** bằng DMM truy xuất được, ít nhất hai điểm bao vùng3.8–4.1 V ở tải ổn định, rồi kiểm độc lập điểm giữa, nhiệt độ và sampling/burst thật. eFuse curve-fitting vẫn dùng; calibration hệ số divider không thay kiểm drift/dynamic. Chưa có residual đạt được, không tự tuyên bố còn 10/20 mV.
2. Đặt `VSTOP_measured ≥3.8 V + Eover_validated + ΔVIN_during_decision/stop + margin`. Nếu cần tạm chọn **biên tĩnh** trước bench, đề xuất stop4.0 V và dịch mức cảnh báo/bình thường lên4.1 V, dành0.2 V thay0.1 V; đây chỉ là đề xuất PROVISIONAL cho tải ổn định, **không bảo vệ mọi xung**. Giữ D24 hiện hành tới khi quyết định được cập nhật.
3. Ví dụ envelope giả định Rnguồn≤0.55 Ω, ΔI≤0.45 A, đọc ở tải thấp: riêng phần đã biết cần `Vread≥3.8+0.09933+0.2475≈4.147 V`, chưa nhiệt/đường/latency. Lấy trên4.15 V vẫn chưa đủ ký nếu các phần unknown chưa có bound. Hoặc kiểm preflight dưới tải đại diện và chứng minh VINmin≥3.8 V trong mọi xung; ADC RC không thay được thiết kế giữ rail.

Kiểm nguồn ADC lúc boot: hướng dẫn Espressif yêu cầu ADC GPIO ≤1.4 V hoặc ≥2.0 V trong 5 ms đầu sau CHIP_PU lên0.75VDD. Với pack giả định4.95 V, corner R cho VADCmax1.41323 V (nominal1.39311 V), có thể không đạt điều kiện này; **PENDING_HARDWARE**, cần trace VIN/ADC/EN tại startup và power-cycle. Không đổi supervisor hay thêm IC trong gói này. 4.95 V vẫn là bound khảo sát, chưa được hãng pin bảo đảm. Kiểm thêm clamp/backfeed khi MCU mất3V3 nhưng tụ ADC còn điện; tắt pull-up/down GPIO đo.

## Artifact và bench bàn giao

Entry: `python simulation/ltspice/tools/power_budget.py`; run cuối và tái lập ghi trong [handoff](../../../reports/handoff/wave3_power-budget.md). Các CSV `adc_budget`, `settling`, `charge_sharing_sensitivity`, `resistor_temperature_sensitivity`, `pulse_sag`, `metrics` có đơn vị trong header; PNG/PDF `adc_settling_sag` thể hiện nguồn bước và xung Rev.B.

Kỹ sư đo đồng thời VIN pad LDO, node ADC, 3V3, EN và marker UART lúc đọc/dừng; DMM làm chuẩn DC; ghi raw ADC trước/sau calibration, cấu hình kênh/atten/bitwidth, delay, Fs/burst/average và nhiệt độ. Thử3.8/3.9/4.0/4.1 V, nguồn mới và pin yếu, tải thu I²S+UART, boot, BLE riêng phase sau; quét nhiệt độ dùng thật và R nguồn thực; kiểm hồi áp không tự thu lại, thời gian finalize file và tính toàn vẹn raw/WAV. T01/phantom, nhiệt độ và dữ liệu bench đều NOT_RUN trong gói này.
