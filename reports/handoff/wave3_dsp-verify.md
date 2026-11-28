# Handoff Wave 3 — dsp-verify

## Đã làm

- Review độc lập DSP03/06/07 và ghi [báo cáo chi tiết](../review/wave3_dsp_verify.md). Không sửa thuật toán gốc; không dùng code `references/upstream/`.
- Thêm `simulation/python/dsp_verify/fetch_physionet.py` để tải và kiểm SHA256 năm WAV `a0001`–`a0005` từ PhysioNet; bốn WAV mới lưu ở `E:/PROJECTS/ong_nghe_dien_tu/references/samples/physionet_2016/`. Dataset [PhysioNet Challenge 2016 v1.0.0](https://physionet.org/content/challenge-2016/1.0.0/) có license ODC-By 1.0, [danh mục SHA256](https://physionet.org/content/challenge-2016/1.0.0/training-a/SHA256SUMS) hash `a6aa9aa0785f72984fb50969da2634db3edab18347cf8b1f1a0379d537620a08`.
- Thêm `simulation/python/dsp_verify/audit.py` để đối chiếu 3 manifest cũ, tính lại SNR, PCM16, group delay, và tỷ lệ năng lượng trên năm PCG. Tái dùng thiết kế lọc nội bộ tại commit `dc7242bf81864382b42a72a903d17f80d4144208`; phương pháp replay đối chiếu commit `bb42222777efc62f9cdf9a6af7361b8b7e3777c3`, DSP06/07 commit `5bda53c76dc36dde0efc3f4d28056863ea422512`. Không sao chép mã bên ngoài.

## Tái lập

Tại `E:/PROJECTS/ong_nghe_wt/dsp-verify`:

```powershell
python simulation/python/dsp_verify/fetch_physionet.py
python simulation/python/dsp_verify/audit.py
python -m compileall -q simulation/python/dsp_verify
git diff --check
```

Python 3.10.11, NumPy 2.0.2, SciPy 1.15.3. Run cuối: `E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T124510Z_DSP_VERIFY_wave3/` (`manifest.json`, `metrics.csv`, `heart_samples.csv`, `run.log`). Run trước `20261128T124429Z_DSP_VERIFY_wave3/` được giữ. Đầu vào cũ: `20261128T122911Z_DSP03_default`, `20261128T122709Z_DSP06_noise_snr`, `20261128T122722Z_DSP07_ab_pcm16`; nguồn và hash nằm trong manifest từng run.

## Bảng kết quả

| ID | Giá trị actual | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---:|---|---|---|
| V-INPUT PhysioNet a0001–a0005 | 5/5 hash khớp SHA256SUMS | WAV | TOOL_CHECK | PASS |
| V-ARTIFACT DSP03/06/07 | 47/47 hash đầu ra khớp | file | TOOL_CHECK | PASS |
| V-SNR DSP06 | Sai lệch tối đa 3,55e-15 / 48 chỉ số | dB | MODEL_SIM | PASS công thức |
| V-PCM DSP07 | Sai lệch tối đa 0 / 12 WAV 16/8 kHz | LSB | TOOL_CHECK | PASS |
| V-DELAY DSP07 | Sai lệch group delay tối đa 2,29e-9 | ms | MODEL_SIM | PASS công thức |
| V-ENERGY a0001 fc60 | Mất 76,9625% dải 20–60; mất 54,6157% tổng 0–1000; RMS dải còn 0,480 lần | % / lần | MODEL_SIM | REPORTED |
| V-ENERGY năm PCG fc60 | 72,9569–81,7224 | % năng lượng riêng dải 20–60 | MODEL_SIM | REPORTED |
| V-LUNG nguồn phổi thật | Chưa có WAV/hàm băm | — | BLOCKED | BLOCKED: API nguồn CC BY 4.0 trả HTTP 403 |
| T04–T06/G2 | Chưa đo phantom | — | NOT_RUN | NOT_RUN |

SHA256 từng WAV: `a0001` `54af4b3bf9646860bf1c6fd6fd2ccc4241012bce730b116fd732375e6d7e8aa0`; `a0002` `b669be688b1eccffcfb7358ed2c55d47feb59f7b2c8cd3135d545e05ecbb16ab`; `a0003` `b10bca567fe8d0c637c1b593011cca6183c5eb5d064440cd3f8d477f5b6542bd`; `a0004` `76119b7a07eb78746d2dbb300a16280b40b3a046b6d96c67afedfc45fd937320`; `a0005` `23541d5b1997c159c9bbb742f5e368df598959dfdb220fc9f4cd74bb56f89449`. URL tải: `https://physionet.org/files/challenge-2016/1.0.0/training-a/<tên>.wav`.

## Điểm mở và bước tiếp

- [KAUH/Mendeley Data v3](https://data.mendeley.com/datasets/jwyy9np4gv/3) có giấy phép CC BY 4.0 và mô tả âm phổi thu ở thành ngực, nhưng API `https://api.data.mendeley.com/datasets/jwyy9np4gv/files?version=3` trả 403. Cần file từ nguồn chính thức kèm license/hash trước khi phân tích; nhánh này không chặn PCB.
- DSP06 dùng reference sạch mô phỏng, không phải phép đo ON/OFF của T05/T06. DSP07 cross-correlation không phải latency hệ thống; chỉ số hiệu năng chưa có limit. Năm PCG cùng `training-a` và đã qua hệ thu khác; không suy ra đáp tuyến INMP441. Không kích hoạt electret hay inverse filter từ kết quả này.
- Đề xuất coordinator cập nhật `STATUS.md`/`SESSION_STATE.md`: thêm run kiểm chứng và năm PCG ở mức MODEL_SIM; phổi thật BLOCKED; T04–T06/G2 NOT_RUN. `DECISIONS.md` D18 giữ nguyên, chưa có quyết định mới; checklist ghi đã kiểm hash và lệnh tái lập. Worker không sửa các file cấm.
- Bước kế: khi có phantom và raw source ON/OFF, chạy T04–T06 với metadata fixture, gain cố định, hash; rồi đánh giá G2 theo điều kiện đã chốt.
