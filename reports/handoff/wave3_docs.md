# Bàn giao Wave 3 · docs

Hoàn thành README gốc và 17 README thư mục, gồm Getting Started trên Windows, sơ đồ hệ thống Mermaid, quy trình worktree và điểm vào theo nhóm test. Thêm trình kiểm liên kết trong gói bàn giao. Cơ sở kiểm là `wave3/docs` tại `0139470ea1ecba5754da94bc4a6098d42464c663` trước thay đổi. [README gốc](../../README.md) · Brief gói (`flow/wave3/docs.md`, local) · [Trình kiểm link](check_wave3_docs_links.py)

## Tự kiểm

| Yêu cầu | Đối chiếu và bằng chứng | Kết quả |
|---|---|---|
| Brief docs §Phạm vi | 18 README, gồm 4 tệp cập nhật và 14 tệp mới. `runs/` được giải thích tại `README.md:58–69`. Kiểm danh sách tệp stage, phạm vi bổ sung gồm handoff và script kiểm link. | Đạt |
| Brief docs §Nội dung mỗi README | Đọc lần lượt bảng file, đầu vào/ra, mức bằng chứng, điểm mở và lối vào của 17 thư mục. Thư mục có source dẫn đến runner/handoff. `app/README.md:3` ghi Phase 6, chưa có code. | Đạt |
| Kiến trúc, Wave 3 §0 và D15/D25/D28/D30 | `README.md:5–26` có FT-801, adapter, INMP441, I²S, MCU, UART1 qua USB–UART và USB native nạp/debug. Sơ đồ có nguồn 3×AA/USB qua bộ chọn và AP2112, rail 3V3, supervisor tới EN, BLE/app phase cuối. I²S 24 bit có nghĩa, 64 SCK/frame theo DS-INMP441-00 Rev. 1.1 tr. 10–11. AP2112 DS39724 Rev. 2-2 tr. 8 giới hạn số liệu theo VIN/tải. [Pin map](../../hardware/handoff/pinmap.md) · [Quyết định](../../decisions/DECISIONS.md) | Đạt ở mức kiến trúc mục tiêu |
| Phase 1 và Wave 3 §7–8 | `README.md:28–32` dẫn STATUS, ca FAIL Wave 1 và Rev.B, bằng chứng build, replay KAUH và G2. `README.md:77–81` dẫn quy cách manifest và định nghĩa mức bằng chứng. STATUS (`STATUS.md`, local) · [Contract](../../docs/02_output_contract.md) | Đạt, T01–T10 vẫn cần bằng chứng vật lý/tích hợp |
| Getting Started, worker và bàn giao phần cứng | `README.md:34–75` có Python/pip, kiểm workspace, công cụ và branch phần cứng. Đã đọc trực tiếp `git show hardware/v1-handoff:hardware/handoff/README.md`. `flow/README.md:3–18` đối chiếu tham số và đích log từ launcher. | Đạt, installer/launcher chỉ kiểm tĩnh |
| Lệnh và link | Chạy parser Markdown trên đủ 18 README. Đọc mọi block PowerShell bằng PowerShell parser. Chạy các lệnh nhẹ và các mode tái lập bên dưới trong thư mục run mới. | Đạt, ngoại lệ phụ thuộc được ghi theo lệnh |

Đã mở hai bản render PDF DSP01 và bốn trang PDF DSP04 do lần chạy thử sinh ra. Kiểm legend, dải, đơn vị Hz/dB, mốc quy chiếu 100 Hz, độ và ms cho pha/group delay của DSP04. Đồ thị quá độ DSP04 có trục thời gian giây. Source hiện hữu thiếu nhãn trục dọc trên bốn panel, nên [README DSP](../../dsp/README.md) ghi rõ đại lượng là biên độ tuyến tính không thứ nguyên. Đã mở hai bộ ảnh CAD gồm chín lưới OFF và cụm CSG cho mỗi lần chạy. Mermaid được kiểm bằng mắt theo brief, gồm node, hướng cạnh, nhãn và các nhánh; không yêu cầu render. Schematic và PDF tham chiếu KiCad được dẫn theo handoff của gói phần cứng.

### Phản biện

1. **Nhầm cổng hoặc đơn vị I²S.** Đối chiếu D28, Kconfig và DS-INMP441-00 tr. 10–11. `16.000 × 2 × 32 = 1.024.000` Hz. UART1 GPIO17 truyền raw qua adapter USB–UART. Native USB GPIO19/20 là đường nạp/debug tham chiếu. Kiểm bằng LA vẫn thuộc T02/T03.
2. **Ghi sơ đồ mục tiêu thành revision đã nghiệm thu.** Đối chiếu D30 với [handoff sch-redraw](wave3_sch-redraw.md) và D31 với [handoff fw-power](wave3_fw-power.md). Mốc sch-redraw còn supervisor TBD/DNP và fw-power dùng ngưỡng D24. README ghi riêng yêu cầu hiện hành và revision của bằng chứng.
3. **Nâng mô phỏng hoặc dữ liệu tổng hợp thành đo thật.** Đọc [SIM02/SIM05](wave3_power-reset.md), [KAUH](wave3_lung-replay.md) và [bench-fw](wave3_bench-fw.md), đối chiếu outcome. Replay WAV nguồn là `MODEL_SIM`, host là `TOOL_CHECK`, build trước đó là `BUILD_PASS`, các gate bench/G2 còn mở.
4. **Lệnh chạy sai bối cảnh hoặc link chỉ hợp lệ trên máy bàn giao.** Chạy kiểm workspace ở repo chính và worktree, phân biệt nguồn local với tệp Git. Kiểm đích link tương đối trong phạm vi checkout. Chạy Python host và ESP-IDF ở shell riêng như README hướng dẫn.

## Lệnh và run

Từ gốc worktree trong PowerShell. Riêng `python scripts/check_workspace.py` cần checkout chính có cấu trúc local đã chuẩn bị.

```powershell
python reports/handoff/check_wave3_docs_links.py
git diff --check
python simulation/python/dsp01/dsp01.py
python simulation/python/dsp04_05/run_dsp04.py
python experiments/tools/check_bench.py
python simulation/ltspice/tools/run.py self-check
```

Các lệnh MATLAB độc lập, OpenSCAD, ESP-IDF và bench có tham số trong README tương ứng. Script `verify_readme_commands.ps1` và log trong hai run kiểm docs dưới đây. Chạy mỗi lượt audit từ một PowerShell mới, truyền `-Run` với đường dẫn thư mục run mới. Tất cả ID dưới đây nằm dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`.

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái / run |
|---|---|---|---|---|
| DOC-LINK | 18 README, 174 liên kết tương đối, 0 đích lỗi. Đối chứng phát hiện link đến tệp thiếu. | tệp, link | TOOL_CHECK | PASS |
| DOC-ENV | Python 3.10.11, các phiên bản trong `requirements.txt`, pySerial 3.5, KiCad CLI 10.0.8, ESP-IDF v6.1.1, LTspice 24.0.12.0 | phiên bản | TOOL_CHECK | PASS, `20261128T142851Z_TOOL_CHECK_wave3_docs` và `20261128T143135Z_TOOL_CHECK_wave3_docs`. Lệnh pip xác nhận gói đã có. Vị trí MATLAB và LTspice tồn tại. |
| DOC-WS | 16.000 / 1.024.000, hash nguồn đã khai báo tải và commit OMES khớp | Hz | TOOL_CHECK | PASS ở repo chính hai lượt. Worktree trả exit 1 vì thiếu `hardware/pcb_v1/`. Các mục `OPEN` vẫn xuất theo catalog. |
| DOC-CLI | 13 block PowerShell đúng cú pháp, 4 lệnh bench chấp nhận argv, ESP-IDF nhận các tác vụ và tùy chọn nêu trong tài liệu, LTspice parser/RC self-check đạt | block, lệnh | TOOL_CHECK | PASS. Board thật và flash `NOT_RUN`. Cài mới ESP-IDF, chạy launcher, build, KiCad suite và LTspice suite được kiểm cú pháp hoặc đường dẫn. |
| DSP01 | 6 tệp trùng byte giữa hai lượt, gồm 5 CSV và PNG. Sai lệch Python–MATLAB tại fc 60 Hz là 3,55 × 10⁻¹⁵ dB. | tệp, dB | MODEL_SIM | PASS ở `20261128T142154Z_DSP01_default`, `20261128T142513Z_DSP01_default`. PDF render trùng hash ảnh. MATLAB độc lập `20261128T142543Z_DSP01_matlab_only` xuất CSV trùng byte với run Python. |
| DSP04 | 5 tệp CSV/PNG trùng byte | tệp | MODEL_SIM | PASS ở `20261128T142955Z_DSP04_butterworth` và `20261128T143005Z_DSP04_butterworth`. Xem ảnh render trong `20261128T142940Z_TOOL_CHECK_wave3_docs`. |
| HOST | 25 metric cùng giá trị, đơn vị, limit và trạng thái qua hai lượt | metric | TOOL_CHECK | PASS ở `20261128T142153Z_TOOL_CHECK_bench_fw` và `20261128T142412Z_TOOL_CHECK_bench_fw`. Bỏ cột đường dẫn run khi so. |
| CAD | 11/11 mỗi lượt, 9 OFF trùng tọa độ/mặt có hướng sau chuẩn hóa thứ tự, 1 CSG trùng byte | case / tệp | TOOL_CHECK | PASS ở `20261128T142137Z_TOOL_CHECK_ft801_cad` và `20261128T142410Z_TOOL_CHECK_ft801_cad`. Tám tệp OFF đổi thứ tự khi xuất nên hash byte khác. [Handoff gốc](wave3_mech-phantom.md) |

Run `20261128T143135Z_TOOL_CHECK_wave3_docs` có `manifest.json` và `metrics.csv` của kiểm docs. Log và ảnh kiểm bổ sung ở `20261128T142325Z_TOOL_CHECK_wave3_docs` và `20261128T142509Z_TOOL_CHECK_wave3_docs`. Hai audit đầu giữ exit 2 của phép thử `set-target esp32s3 --help`, vì CLI chạy cấu hình CMake rồi hiểu `--help` là tác vụ khác. Kiểm lại bằng help đúng của từng subcommand và global options. Audit `20261128T142940Z_TOOL_CHECK_wave3_docs` giữ log pip khi vô tình chạy trong shell đã kích hoạt ESP-IDF và gặp DNS của NVIDIA extra-index. Dừng phép thử đó và chạy lại từ PowerShell mới. Các ca FAIL của test gốc vẫn truy được qua manifest/handoff.

## Điểm mở và đề xuất điều phối

- Có thể ghi vào STATUS/SESSION_STATE rằng README gốc và 17 README thư mục đã sẵn sàng để tích hợp. Đồng bộ trạng thái firmware, KAUH, ngưỡng D31 và schematic bằng handoff của gói tương ứng. D15/D25/D28/D30/D31 đủ làm nguồn cho tài liệu hiện tại.
- Xác nhận revision của `hardware/v1-handoff` khi bàn giao. Cập nhật catalog nguồn theo các PDF được cung cấp và D20. Giao nhãn trục dọc của hình quá độ DSP04 cho chủ gói DSP khi chỉnh runner.
- Bước kỹ thuật tiếp theo thuộc các gói phần cứng và bench. Chốt fixture G0, T01–T03, T04–T06 rồi đánh giá G2. Giá trị PASS trong bàn giao docs chỉ áp dụng cho các phép kiểm đã ghi.
