# Trạng thái dự án

Cập nhật 2026-11-28 sau tích hợp wave 1–2 (Codex default/A/B/C/D). Run nằm ở `runs/` (local, gitignore); handoff ở `reports/handoff/`, review ở `reports/review/`.

| Hạng mục | Trạng thái |
|---|---|
| Baseline | [ong_nghe_dien_tu.md](ong_nghe_dien_tu.md), [cập nhật quyết định](decisions/DECISIONS.md) và [truy vết](requirements/TRACEABILITY.md) |
| Toolchain | Python 3.10.11, MATLAB R2025a, LTspice 24.x tại `D:/Subject_ProjectClass/AnalogDesign/LTspice.exe` (registry trỏ sai đường cũ). ESP-IDF v6.1.1 đang cài tại `E:/Espressif` |
| Nguồn | R01 OMES + R04 Gaudio có PDF; R02, R03 BLOCKED PDF, có ghi chú bản online ở `references/notes/`. Fig.5 INMP441 số hóa ở `references/digitized/` |
| Gate | G0–G4 mở. G2 cần T04–T06 trên phantom; SIM06 phụ thuộc G2 |

## Kết quả Phase 1

| ID | Kết quả | Mức | Run / nguồn |
|---|---|---|---|
| DSP01 | PASS. −10.000/−5.119/−3.010/−1.335 dB tại 20/40/60/100 Hz (fc 60 Hz); Python–MATLAB lệch tối đa 3.55e−15 dB | MODEL_SIM | `20261128T122023Z_DSP01_default` |
| DSP01 vs Fig.5 | 206 điểm 20.08–5000 Hz, quy chiếu 100 Hz: lệch max 1.261 dB, RMSE 0.265 dB (mô tả, không phải PASS) | DERIVED | `20261128T121952Z_DSP01_fig5_overlay`, `20261128T121758Z_DSP01_fig5digitize` |
| DSP02/03 | PASS. a0001 mất 60.99/76.96/85.23 % năng lượng 20–60 Hz ở fc 40/60/80 Hz. Phổi thật BLOCKED (thiếu WAV), có bản SYNTHETIC | MODEL_SIM | `20261128T122857Z_DSP02_default`, `20261128T122911Z_DSP03_default` |
| DSP04/05 | PASS cutoff hai mode, block-wise = one-shot, đỉnh tone trong 1 bin | MODEL_SIM | `20261128T121840Z_DSP04_butterworth`, `20261128T121853Z_DSP05_tone_pcg_native` |
| DSP06/07 | Chạy đủ; SNR/độ trễ/PCM16 ghi nhận, chưa có limit thiết kế | MODEL_SIM | `20261128T122709Z_DSP06_noise_snr`, `20261128T122722Z_DSP07_ab_pcm16` |
| SIM01 | PASS 25/25 rail 3.2967–3.2997 V (behavioral LDO); P_loss max 0.852 W, nhiệt BLOCKED | CIRCUIT_SIM | `20261128T122559Z_SIM01_wave1` |
| SIM02 | **FAIL** ramp 50 ms tại biên EN (18/18 và 15/18 case) | CIRCUIT_SIM | `20261128T122117Z_SIM02_wave1` |
| SIM03/04 | Chạy đủ; nghiệm thu PDN/clock thiếu target và PCB thật | CIRCUIT_SIM | `20261128T122544Z_SIM03_wave1`, `20261128T122333Z_SIM04_wave1` |
| SIM05 | **FAIL** 3×AA: rail 2.163–3.300 V, 9/27 case ngoài 3.0–3.6 V; đổi nguồn min 1.522 V | CIRCUIT_SIM | `20261128T122627Z_SIM05_wave1` |
| Bench tools | TOOL_CHECK PASS trên dữ liệu tổng hợp. Firmware build BLOCKED; review B1 (proof packing) chưa sửa; branch `wave1/bench-fw` chưa merge | TOOL_CHECK | `20261128T122915Z_TOOL_CHECK_bench_fw` |
| T01–T10 | NOT_RUN, cần phần cứng/phantom | — | `mechanical/phantom_adapter_plan.md` |

Task kế tiếp: build firmware sau khi ESP-IDF cài xong + sửa B1; quyết định thiết kế cho SIM02/SIM05 (xem SESSION_STATE).
