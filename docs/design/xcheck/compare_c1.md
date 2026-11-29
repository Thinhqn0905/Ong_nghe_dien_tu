# Đối chiếu độc lập A1 với Gate C1

**PASS · MODEL_SIM.** Hai lượt đối chiếu khớp 8.492/8.492 dòng mỗi lượt. Sai lệch lớn nhất giữa các đại lượng so được là 0,227% ở thành phần nhiễu của điện trở cách ly 100 Ω. Gate C1 giữ **CONDITIONAL** theo D-V2-08/09/10. [Run A](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180136Z_V2_W2_C1_a/manifest.json>) · [Run B](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180253Z_V2_W2_C1_b/manifest.json>) · [Quyết định](../../../decisions/DECISIONS.md)

## Điều kiện và cách so

- Cấu hình đang chọn dùng ICS-40730 OUT+ ở chế độ SE, OUT− để hở, MCP6022 gain 10× và PCM1808 slave ở 16 kHz. Dùng Cin/Cout 2,2 µF, trở ra mic 180 Ω, Rbias 100 kΩ, Rf/Rg 9 kΩ/1 kΩ, chia VBIAS 10 kΩ/10 kΩ và 47 µF, Rout mô hình 50 Ω, Riso/Caa 100 Ω/10 nF và tải ADC điển hình 60 kΩ. Ở gain 1× dùng follower. Khảo sát 20×/40× lần lượt dùng Rf 19/39 kΩ với Rg 1 kΩ. [Netlist C1](../afe/reference_netlist.md) · [Model op-amp C1](../../../simulation/ltspice/analog/opamp_assumed.lib)
- Default dùng lại công thức áp suất, độ nhạy, full scale và clock của Wave 1. Chuỗi A1 được giải bằng ma trận nút phức, tích phân PSD một phía bằng Simpson và quy noise về đầu vào bằng gain danh định. C dùng hàm truyền rút gọn và quy tắc hình thang. Đối chiếu lấy CSV/JSON đã kiểm SHA256 và bảng timing trong run C. [Mã giải nút](../../../simulation/python/xcheck_afe/c1_model.py) · [Entry point](../../../simulation/python/xcheck_afe/compare_c1.py) · [Manifest C1](../../../simulation/ltspice/analog/evidence/manifest.json)
- Tiêu chí 1% dùng sai lệch tuyệt đối tương đối theo cột C cho đơn vị tuyến tính. Với dB, báo chênh lệch dB và quy sai lệch về tỷ số biên độ `100 × |10^(ΔdB/20) − 1|`. Clip so trực tiếp trạng thái. Bảng hiển thị số đã làm tròn, còn CSV lưu từng giá trị đầy đủ. [CSV đối chiếu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T180136Z_V2_W2_C1_a/comparison.csv>)

## Độ nhạy và điện áp mic

Độ nhạy từ C được suy ngược từ `Vmic / (p × |Hmic|)` ở 1 kHz. Điện áp trong bảng dùng HPF mic bậc một 20 Hz của C và SPL giả định. Datasheet ghi −38 dBV/Pa danh định cho SE, −32 dBV/Pa cho vi sai, dung sai ±2 dB và LFRO điển hình 20 Hz. Độ nhạy vi sai quy đổi là 25,11886 mV/Pa, phù hợp khoảng chênh 6 dB của C. Dãy headroom bên dưới áp dụng cho A1 SE. [ICS-40730 DS-000139 Rev. 1.1 tr. 3 Bảng 1, tr. 7–9 và hash](../afe/sources.json) · [Headroom C1](../../../simulation/ltspice/analog/evidence/headroom.csv)

| Đại lượng | Default | Gate C1 | Sai lệch | Kết luận |
|---|---:|---:|---:|---|
| SE −40 / −38 / −36 dBV/Pa, mV/Pa | 10 / 12,589254 / 15,848932 | 10 / 12,589254 / 15,848932 | <0,000001% | Khớp ba mức |
| Vmic tại 30 dB SPL, mVrms | 0,007961 | 0,007961 | <0,000001% | Khớp |
| Vmic tại 60 dB SPL, mVrms | 0,251735 | 0,251735 | <0,000001% | Khớp |
| Vmic tại 95 dB SPL, mVrms | 14,156085 | 14,156085 | <0,000001% | Khớp |
| Vmic tại 110 dB SPL, mVrms | 79,605515 | 79,605515 | <0,000001% | Khớp |
| Full scale ADC, Vrms sin @ 5 V | 1,060660 | 1,060660 | 0% | Khớp 3 Vpp |

## Headroom và clipping

Điều kiện bảng là sin 1 kHz tại 110 dB SPL. Trong mỗi ô có cặp số, giá trị trước dùng SE −38 dBV/Pa danh định và giá trị sau dùng độ nhạy +2 dB. Điện áp ADC là mức yêu cầu của mô hình tuyến tính trước clipping. Ngưỡng clip của C được suy từ `110 dB SPL + headroom C` với cùng linear transfer. [PCM1808 SLES177B tr. 4 §6.3 và hash](../afe/sources.json) · [Headroom C1](../../../simulation/ltspice/analog/evidence/headroom.csv)

| Gain | Đại lượng | Default | Gate C1 | Sai lệch | Kết luận |
|---:|---|---:|---:|---:|---|
| 1× | ADC, Vrms | 0,079328 / 0,099868 | 0,079328 / 0,099868 | <0,000001% | Khớp |
| 1× | Headroom, dB | +22,523 / +20,523 | +22,523 / +20,523 | <0,000001 dB | Dư biên |
| 1× | Ngưỡng, dB SPL | 132,523 / 130,523 | 132,523 / 130,523 | <0,000001 dB | Khớp, ngoại suy |
| **10×** | ADC, Vrms | 0,793209 / 0,998590 | 0,793209 / 0,998590 | <0,000001% | Khớp |
| **10×** | Headroom, dB | +2,524 / +0,524 | +2,524 / +0,524 | <0,000001 dB | Dư biên nhỏ ở +2 dB |
| **10×** | Ngưỡng, dB SPL | 112,524 / 110,524 | 112,524 / 110,524 | <0,000001 dB | Khớp, ngoại suy |
| 20× | ADC, Vrms | 1,586261 / 1,996984 | 1,586261 / 1,996984 | <0,000001% | Khớp |
| 20× | Headroom, dB | −3,496 / −5,496 | −3,496 / −5,496 | <0,000001 dB | **FAIL** do clip |
| 20× | Ngưỡng, dB SPL | 106,504 / 104,504 | 106,504 / 104,504 | <0,000001 dB | Khớp |
| 40× | ADC, Vrms | 3,171888 / 3,993170 | 3,171888 / 3,993170 | <0,000001% | Khớp |
| 40× | Headroom, dB | −9,515 / −11,515 | −9,515 / −11,515 | <0,000001 dB | **FAIL** do clip |
| 40× | Ngưỡng, dB SPL | 100,485 / 98,485 | 100,485 / 98,485 | <0,000001 dB | Khớp |

Cả hai mô hình tìm đúng 80 điểm vượt full scale trong 1.632 tổ hợp 30–110 dB SPL × tám tần số × ba mức độ nhạy × bốn gain. Bốn ca LTspice kích điện tương đương 110 dB SPL/+2 dB xác nhận cùng trạng thái clip: 1×/10× PASS, 20×/40× FAIL. Ở 20×/40×, đỉnh tuyến tính mặc định khoảng 2,82/5,65 Vpk, cao hơn đỉnh mô phỏng C khoảng 18%/135%. Đây là khác biệt mô hình do LTspice giới hạn swing rail. Vì vậy đối chiếu hai ca này dùng trạng thái clip. Với 120 dB SPL ở 10×, Default tính khoảng 2,51 Vrms trước clip. Gate C1 có ca burst riêng nhưng thiếu điểm 120 dB SPL cùng điều kiện để so số. [Ca C1 và phép đo mô phỏng](../../../simulation/ltspice/analog/evidence/metrics.csv)

## Cascade 20 Hz theo 100 Hz

| Trường hợp | Default | Gate C1 | Sai lệch | Kết luận |
|---|---:|---:|---:|---|
| C danh định 2,2 µF, 16 kHz | −0,021467 dB | −0,021467 dB | <0,000001 dB | PASS so mốc ≥−1 dB |
| Xấu nhất trong 36 corner của C | −0,256950 dB | −0,256950 dB | <0,000001 dB | PASS so mốc ≥−1 dB |
| HPF nội ADC trong mô hình ở 16 kHz | 0,304 Hz | 0,304 Hz | 0% | Khớp |

Chuỗi trên gồm RC vào, tải/RC cách ly, RC ra và HPF ADC. Loại HPF mic khỏi phép đo điện tử. Corner xấu nhất dùng C hiệu dụng ×0,5, Rbias ×0,99, RADC ×0,5 và Caa ×0,8. Wave 1 dùng tụ 1 µF, Rbias 47 kΩ và thêm HPF hồi tiếp, nên cho −0,308 dB danh định và −1,183 dB ở C ×0,5. Đổi topology và thông số giải thích chênh lệch với Wave 1. Ca FAIL lịch sử vẫn giữ ở run cũ. [Budget C1](../../../simulation/ltspice/analog/evidence/budget_summary.json) · [Sweep C1](../../../simulation/ltspice/analog/evidence/coupling_corners.csv) · [PCM1808 tr. 6, 19, 21](../afe/sources.json) · [Giả định Wave 1](tinh_doi_chung_afe.md)

## Nhiễu tích phân

Chỉ tiêu trong bảng là µVrms quy về đầu vào ở G10. Ca white dùng `f_k=0 Hz, ADC×1`. Ca bất lợi dùng `f_k=1000 Hz, ADC×10`. C chỉ có PSD proxy của ADC và các giả định cho LF/flicker. Cột tổng AFE được tính RSS từ các nguồn điện tử trừ ADC trong CSV C. [Noise budget C1](../../../simulation/ltspice/analog/evidence/noise_budget.csv) · [MCP6022 DS20001685F tr. 4 §1, tr. 8 Fig. 2-8 và PCM1808 tr. 6](../afe/sources.json)

| Dải | Đại lượng | Default | Gate C1 | Sai lệch | Kết luận |
|---|---|---:|---:|---:|---|
| 20–60 Hz | Riêng MCP6022, white | 0,05489133 | 0,05489133 | <0,000001% | Khớp |
| 20–60 Hz | AFE, white | 0,07861684 | 0,07861686 | 0,00002635% | Khớp |
| 20–60 Hz | AFE + ADC, white | 0,09493782 | 0,09493784 | 0,00001807% | Khớp |
| 20–60 Hz | AFE + ADC, ca bất lợi | 0,66248133 | 0,66248135 | 0,00000208% | Khớp |
| 20–500 Hz | Riêng MCP6022, white | 0,19025623 | 0,19025623 | <0,000001% | Khớp |
| 20–500 Hz | AFE, white | 0,27193925 | 0,27193931 | 0,00002080% | Khớp |
| 20–500 Hz | AFE + ADC, white | 0,32854519 | 0,32854524 | 0,00001425% | Khớp |
| 20–500 Hz | AFE + ADC, ca bất lợi | 1,97772386 | 1,97772392 | 0,00000309% | Khớp |
| 50–2000 Hz | Riêng MCP6022, white | 0,38349189 | 0,38349189 | <0,000001% | Khớp |
| 50–2000 Hz | AFE, white | 0,54800074 | 0,54800085 | 0,00002032% | Khớp |
| 50–2000 Hz | AFE + ADC, white | 0,66211268 | 0,66211277 | 0,00001392% | Khớp |
| 50–2000 Hz | AFE + ADC, ca bất lợi | 3,82253544 | 3,82253549 | 0,00000148% | Khớp |

Sai lệch 0,227% ở `aa_r` đến từ tải R/C được đưa vào bài toán nút. C dùng xấp xỉ nguồn nhiễu Riso chỉ qua HPF nội. Các sai lệch giữa noise riêng MCP6022 ở Wave 1 và tổng AFE + ADC vượt 1% vì tổng có thêm nguồn R, VBIAS và ADC. Tỷ số electronics/mic khoảng 0,67 ở kịch bản white của C vẫn vượt mục tiêu 0,4. Chờ A-B01/A-B02 và PSD của chuỗi ở 16 kHz. [Thiết kế C1](../afe/design.md)

## Clock và mode

| Clock | Default | Gate C1 | Sai lệch | Kết luận |
|---|---:|---:|---:|---|
| LRCK/WS | 16.000 Hz | 16.000 Hz | 0% | Khớp GPIO5 |
| BCLK/BCK | 1.024.000 Hz | 1.024.000 Hz | 0% | Khớp 64 Fs, GPIO4 |
| MCLK/SCKI | 4.096.000 Hz | 4.096.000 Hz | 0% | Khớp 256 Fs, GPIO8 |

PCM1808 slave, FMT/MD0/MD1 = 0/0/0, Philips I²S 24 bit trong hai slot 32 bit, DOUT vào GPIO6. 48 kHz là phương án Wave 1, ngoài cấu hình C1 đã chọn. Tần số và mode chờ scope/LA tại ADC theo D-V2-09. [PCM1808 tr. 14–17 Bảng 1–3 và Hình 24](../afe/sources.json) · [Timing C1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T173812Z_ANA_SIM_release2/ANA_SIM07_071_timing.json>) · [Handoff regression](../../../reports/handoff/v2_w2-xcheck-compare.md)
