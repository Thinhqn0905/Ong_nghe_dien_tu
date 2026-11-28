# Mô phỏng và tái lập

**Phiên bản** V2 draft 2 · **Owner** C / reviewer · **Đầu vào** SIM01–05, Rev.B/Rev.D, D35 · **Điểm mở** T01/T02, noise/PSRR/thực nghiệm analog · **Ngày** 2026-11-29

Kết quả kế thừa ở mức MODEL_SIM (CIRCUIT_SIM trong manifest gốc). ID thư mục thuộc `E:/PROJECTS/ong_nghe_dien_tu/runs/`; đọc `manifest.json`, `metrics.csv` và raw/log theo handoff nguồn. [Wave 1 và hash](../../reports/handoff/wave1_ltspice.md) · [Rev.B](../../reports/handoff/wave3_power-reset.md) · [Rev.D](../../reports/handoff/wave3_sup-discrete-sim.md)

| Ca | Thư mục run | Kết quả / giới hạn |
|---|---|---|
| SIM01 | `20261128T122559Z_SIM01_wave1` | Rail 3,29670–3,29967 V, 25/25 trong cửa sổ model. 0,852 W ở xung 500 mA/VIN 5 V; nghiệm thu nhiệt BLOCKED. |
| SIM02 RC-only | `20261128T122117Z_SIM02_wave1` | **FAIL** ramp 50 ms: 18/18 vi phạm tại biên EN thấp; margin nhỏ nhất −40,025 ms. Ramp 1 µs đạt 18/18 theo model. BOR D35 cần T01. |
| SIM03 | `20261128T122544Z_SIM03_wave1` | Đối chiếu Z phức 2/2. Kết quả phụ thuộc ký sinh giả định và thiếu target PDN. |
| SIM04 | `20261128T122333Z_SIM04_wave1` | Sáu case mô hình đường truyền. Damping và độ dài dây chờ scope/LA trên fixture thật. |
| SIM05 | `20261128T122627Z_SIM05_wave1` | **FAIL** AA steady 9/27, chuyển nguồn 18/27. USB steady 27/27 trong 3,0–3,6 V của model. |
| SIM05 Rev.B | `20261128T125736Z_SIM05_revb` | 117 PASS_IN_ENVELOPE, **7 FAIL_IN_ENVELOPE** do nhiệt, 168 OUT_OF_ENVELOPE. Behavioral dùng cho DC/dropout/ước lượng nhiệt. |
| SIM02 Rev.D | `20261128T144804Z_SIM02_revd_discrete` | HISTORY, **FAIL** nhả EN sớm ở ramp chậm, bỏ lỡ dip; xem D35 và báo cáo gốc về góc model, dữ liệu thiếu. Lượt 145653Z có raw/log một phần, thiếu manifest. |
| Analog AFE/ADC | CONDITIONAL · MODEL_SIM | ANA_SIM01–07 có run, nguồn và mô hình; chi tiết bên dưới. |

Từ gốc worktree, dùng LTspice 24.0.12 với `py -3.10 simulation/ltspice/tools/run.py self-check` rồi `py -3.10 simulation/ltspice/tools/run.py all`. Lệnh revision và tiêu chí đối chiếu ở [Rev.B](../../simulation/ltspice/REVB.md), [Rev.D](../../simulation/ltspice/REVD.md) và các handoff nguồn. Giữ từng run mới và các FAIL cũ. [Giới hạn model](../../simulation/ltspice/README.md)

## AFE, nguồn và DSP analog

Run nằm trong `E:/PROJECTS/ong_nghe_dien_tu/runs/`, mỗi run có manifest. Các lệnh chạy từ root worktree với `PYTHONIOENCODING=utf-8`.

| Hạng mục và mức bằng chứng | Run và kết quả | Lệnh và nguồn |
|---|---|---|
| Gate C1 · MODEL_SIM | `20261128T173812Z_ANA_SIM_release2`, đối chiếu `20261128T173642Z_ANA_SIM_release1`. 78 ca/lượt, sai số AC SPICE/Python tối đa 0,04872%, 13 kiểm AC/noise PASS, 2 ca G20/G40 handling 110 dB/+2 dB clip FAIL. Ca lịch sử Cout 1 µF/corner xấu −1,045 dB giữ FAIL. `20261128T173751Z_ANA_SIM_vendor_recheck` BLOCKED do model vendor không hội tụ. | `py -3.10 simulation/python/afe/run.py --label <nhãn_mới>`, thêm `--opamp vendor` để chạy ca vendor. Model hệ thống giới hạn ở gain/RC/white noise/clip, stability, THD, PSRR và slew/recovery thật còn mở. [Handoff C](../../reports/handoff/v2_w1-afe.md) · [Manifest đóng gói](../../simulation/ltspice/analog/evidence/manifest.json) |
| Đối chứng AFE · MODEL_SIM | `20261128T173408Z_ANA_XCHECK01_replay`, MATLAB 118/118 checkpoint. Mạng RC giả định của đối chứng tại C ×0,5 suy hao 1,183 dB, FAIL mục tiêu 1 dB tại 20/100 Hz. | Lệnh Python/MATLAB, mô hình và ngưỡng trong [báo cáo đối chứng](../../reports/handoff/v2_w1-xcheck.md). |
| Nguồn analog · MODEL_SIM | `20261128T175010Z_PWR_BUDGET01_replay`, `20261128T175010Z_PWR_SIM01_filter_replay`, `20261128T175016Z_PWR_SIM02_filter_replay`, `20261128T175018Z_PWR_SIM03_filter_replay`. Giữ FAIL ripple 2 kHz của bộ lọc MT3608. | `py -3.10 simulation/python/power_v2/run.py --case <nhãn_mới>`. Lọc tuyến tính, dạng kích ripple giả định. [Handoff nguồn](../../reports/handoff/v2_w2-power.md) · [Mục 09](09_power_budget.md) |
| S05 / AB_DSP01–04 · MODEL_SIM | `20261128T175416Z_AB_DSP01-04_replay`. S05 PASS với 3 Vpp = 1,060660 Vrms sine, SNR analog giảm 0,511525 dB ở 29/29 dòng với noise FS giữ nguyên. Baseline thang cũ nằm trong handoff S05. | `py -3.10 simulation/python/ab_dsp/run.py`. [Mô hình và replay ban đầu](../../reports/handoff/v2_w1-dsp.md) · [S05](../../reports/handoff/v2_w2-fix-s05.md) |
| ANA_DSP03 · MODEL_SIM | `20261128T175145Z_ANA_DSP03_afe`. PASS nạp transfer A1, ghép điện tử 20/100 Hz −0,021467 dB; HPF mic 20 Hz là DESIGN_ASSUMPTION, áp đúng một lần trong chuỗi. | `py -3.10 simulation/python/ana_dsp/integrate_afe.py`. [Handoff S05](../../reports/handoff/v2_w2-fix-s05.md) |
| Smoke DSP · SYNTHETIC_TEST | Lệnh mặc định ở baseline `2992aae` dùng profile Gate C1, thực thi ANA_DSP03_AFE. Run kiểm gói tại handoff. | `py -3.10 simulation/python/regress_all.py`. [Run kiểm gói](../../reports/handoff/v2_w5-handoff-fill.md) |

G2/G3 còn PENDING_HARDWARE. Đáp tuyến và PSD trong mô phỏng chưa định lượng được khoang âm FT-801 hay biến thiên theo lô.
