# Bàn giao M-W1 · Khả thi firmware DUAL_CAPTURE

| Mục | Giá trị |
|---|---|
| Task ID | M-W1 / `m1-dual-fw` / codex-D |
| Branch | `m3w/m1-dual-fw` |
| Commit mã nguồn và báo cáo kỹ thuật | `458ce3ceeba949461bcef49ca85ed258ebf3d577` |
| Baseline | M-W0 `0e0b388`, base hardware `263ed2e` |
| Review | Tự kiểm codex-D. Review chéo C/D và kỹ sư tại M-W3 còn mở. |

## Mục tiêu

Đánh giá thu INMP441 và ICS-40730/A1 đồng thời trên một main V3, với chung BCLK/WS và hai DIN. Bổ sung preset build-only và kiểm hồi quy ba preset V2.

## Đầu vào

- Spec §0–3, §6.3–4, §6.8–9, §13, audit M-W0, task graph, D-V2-02/09/11/14/17, D-V3M-01…03, ICD 08 và hai hợp đồng capture/đầu ra. [Spec](../../docs/design/MASTER_PROMPT_MECH_V3.md) · [Audit](../../mechanical/adapter/audit_baseline.md) · [Task graph](../../mechanical/adapter/task_graph.md) · [Quyết định V3](../../mechanical/adapter/design_decisions.md)
- ESP-IDF v6.1.1 ở `E:/Espressif/esp-idf-v6.1.1`, commit `051e4c4eb20346e043cdd47bc388fde75ff8af63`. Datasheet PCM1808 SLES177B, INMP441 DS-INMP441-00 Rev. 1.1, ICS-40730 DS-000139 Rev. 1.1, WROOM v1.8 và TRM ESP32-S3 v1.8 từ `references/datasheets/` của repo chính. Tệp và SHA256 trong manifest.
- Codex-C đề xuất GPIO9 (pad module 17) tại `docs/design/electrical/pin_resource.md` trên worktree `m1-dual-icd`. Main V3 và pin chưa freeze. Phụ thuộc review M-W3.

## Lệnh và bằng chứng

```powershell
$runs = 'E:/PROJECTS/ong_nghe_dien_tu/runs'
$first = "$runs/20261129T013508Z_M-W1_dual-fw"
$repeat = "$runs/20261129T013813Z_M-W1_dual-fw-repeat"
& firmware/capture_i2s/tests/build_gate_d.ps1 -Run $first -Dual
& firmware/capture_i2s/tests/build_gate_d.ps1 -Run $repeat -Dual
```

Các thư mục run được tạo trước mỗi lệnh và lưu `commands.txt`, `manifest.json`, log toolchain, `sdkconfig`, binary, host fixtures và pin checker. Đối chứng V2 là run `20261128T192848Z_V2_W4_FW_BYPASS_gate_d_a`. Run `20261129T014445Z_M-W1_din2-guard` giữ lệnh Xtensa, SHA256 đầu vào và cả ba log ca bị chặn. Run `20261129T015017Z_M-W1_dual-host` lưu harness GCC với mock I²S. Run `20261129T015255Z_M-W1_dual-host-repeat` lặp các ca với `sdkconfig.h` của preset dual. Ca thu log `20261129T015222Z_M-W1_dual-host-repeat` giữ FAIL do trình đối chiếu đọc UTF-16 LE dưới dạng UTF-8. ESP-IDF v6.1.1, Xtensa GCC 15.2.0 và Python 3.10.11.

## Hiện vật bàn giao

| Tệp | Nội dung |
|---|---|
| [dual_capture_feasibility.md](../../docs/design/fw/dual_capture_feasibility.md) | Topology, dẫn dòng SDK, startup/dừng, metadata, transport, marker/độ trễ/drift, rủi ro |
| [capture_dual.c](../../firmware/capture_i2s/main/capture_dual.c) · [capture_dual.h](../../firmware/capture_i2s/main/capture_dual.h) | API ba chế độ, hai RX, raw từng nguồn, snapshot counters, startup và epoch |
| [Preset dual](../../firmware/capture_i2s/sdkconfig.defaults.dual) · [Kconfig](../../firmware/capture_i2s/main/Kconfig.projbuild) · [Gate D](../../firmware/capture_i2s/tests/build_gate_d.ps1) | Cấu hình DIN2 PROVISIONAL và build thêm khi truyền `-Dual` |

## Kết quả

| Preset | Build lần đầu / lần lặp | App binary | Host |
|---|---|---:|---|
| `inmp441` | PASS / PASS | 223.312 B | VBAT 54/54, fixture I2S2 khớp V2 |
| `pcm1808` | PASS / PASS | 223.344 B | VBAT 54/54, fixture I2S3 khớp V2, pin checker PASS |
| `bench_ft2r` | PASS / PASS | 223.456 B | VBAT 54/54 và bypass 14/14, fixture I2S4 khớp V2 |
| `dual` | PASS / PASS | 150.032 B | API dual hiện diện trong archive. Host mock 4/4 nhóm trong cả hai lượt. |

`sdkconfig` và `sdkconfig.h` khớp byte giữa hai run cho cả bốn preset. Header config, fixture và CSV VBAT của ba preset cũ khớp byte với run đối chứng V2. App image của mỗi preset giữ nguyên kích thước giữa hai run. Các byte đổi nằm trong trường ngày/giờ build, SHA256 của ELF và checksum/hash footer. Esptool xác nhận checksum/hash hợp lệ ở cả hai run. Manifest giữ SHA256 của từng image gốc. Hai run giữ log lỗi đóng gói `inputs-precheck-fail.log` cùng danh sách hash đã kiểm lại. Firmware được build trên HEAD M-W0 với thay đổi có SHA256 trong manifest, sau đó commit thành mã nguồn ở đầu báo cáo.

Clock chung khả thi qua GPIO matrix theo mã nguồn ESP-IDF. I²S0 RX master cấp BCLK/WS và MCLK. I²S1 RX slave nhận BCLK/WS từ cùng GPIO4/5 và lấy DOUT riêng trên GPIO9 PROVISIONAL. UART 921600 8N1 thiếu ít nhất 35.840 B/s để tải dual raw. USB CDC-ACM là ứng viên thử bench.

## Phạm vi bằng chứng và giới hạn

**TOOL_CHECK** cho đường matrix in/out cùng pad, chọn driver clock, vòng đời I²S và guard GPIO. **FIRMWARE_BUILD** cho preset dual và hồi quy preset V2. **SYNTHETIC_TEST** cho máy trạng thái VBAT, wire fixture V2 và API dual với driver mock. **DERIVED** cho tốc độ byte, tần số và độ trễ danh định từ công thức. Clock và rail chưa có mẫu đo để điền số MEASURED.

**CONDITIONAL_ELECTRICAL** tại MG1. **PENDING_HARDWARE** tại MG7. Build-only có API raw và metadata RAM. `app_main` chỉ log, chưa nối sink USB/storage, VBAT cho vận hành dual hay start các RX trên board. Hai hàng đợi dùng chung WS. Offset sample-index và trễ cả nhánh cần đo vì timestamp phần mềm chứa trễ lập lịch. Thu 30 s và kiểm packing/marker/drift là các ca bench đang chờ main V3, wiring, nguồn và A1.

## Ảnh hưởng V2

D-V3M-01 supersede một phần D-V2-02/14 chỉ cho main revision V3. J2/J7 hiện cùng DIN GPIO6 trên V2, áp dụng quy trình dùng một cartridge theo ICD 08. Ba preset V2 giữ tệp defaults, mã thu đơn và framing I2S2–I2S4. FT-2R chỉ phục vụ fixture theo D-V2-17. Rủi ro nguồn analog và các ca FAIL trong V2 giữ theo [Điểm mở phần cứng](../../hardware/handoff/14_OPEN_ISSUES.md).

## Câu hỏi cho owner

| Cần quyết | Lựa chọn và đánh đổi | Khuyến nghị |
|---|---|---|
| Cho phép review clock/pin trước freeze | Clock chung GPIO4/5, GPIO8 và DIN2 GPIO9 tiết kiệm chân và có chung nhịp frame nhưng cần xác minh pha và setup/hold qua matrix. Hai master clock tách bus về điện, cần chân thêm và xử lý drift. | Tiếp tục clock chung ở mức PROVISIONAL. Codex-C/D + kỹ sư xác nhận netlist/trace trước khi chốt. Chỉ xét hai master khi có bằng chứng common clock thất bại. |
| Chọn sink cho bench dual raw | USB Serial/JTAG CDC-ACM qua cổng native thuận tiện cho host, phụ thuộc backpressure. Lưu local hỗ trợ offline, cần budget dung lượng và stall ghi. | Ưu tiên USB CDC trên đúng host/cáp và giữ UART0 cho log. Chỉ chốt sau thử 30 s và kiểm tình huống host nghẽn. |

## Đề xuất quyết định D-V3M-xx

Coordinator cấp số sau review. Chấp nhận hướng thử I²S0 RX master làm chủ GPIO4/5/8, I²S1 RX slave đọc lại BCLK/WS qua matrix, hai DIN cách ly và GPIO9 PROVISIONAL. Ghép metadata theo epoch và giữ raw tách nguồn. Việc sử dụng cho bench phụ thuộc review M-W3, sink và phép đo clock/marker. Giữ D-V3M-01 và ICD V2 về phạm vi áp dụng.

## Tự kiểm

| Dòng spec / rủi ro | Kiểm đã thực hiện | Kết quả và giới hạn |
|---|---|---|
| §6.3–4 · cấu hình input ghi đè clock output hoặc hai driver xung đột | Truy vai trò RX, signal index, selector in/out và IE/OE theo ESP-IDF tại `i2s_std.c:234–257`, `i2s_common.c:1088–1155`, TRM §6.3–6.5 tr. 474–477. Đối chiếu PCM1808 tr. 16 Bảng 2–3 và thứ tự enable/disable trong host mock. | TOOL_CHECK thấy một đường output mỗi pad và input I²S1 độc lập. Scope tại module và ADC PENDING_HARDWARE. |
| §6.3 · nhầm frame/slot hoặc thiếu cửa sổ SCKI | Đối chiếu 64 BCLK/WS, 256 MCLK/WS, nhánh VINL và thời gian startup với PCM1808 tr. 5–7, 14–18 và INMP441 tr. 5, 10–12. | Danh định khớp. Đo cạnh, rail, phase, shift và drift PENDING_HARDWARE. |
| §6.8 · ngầm dùng DIN cũ hoặc đụng USB/PSRAM | Đối chiếu GPIO theo ICD 08, WROOM v1.8 Bảng 3-1 và Kconfig đã sinh. Guard biên dịch chấp nhận 9, chặn 6 (DIN1), 19 (USB), 35 (PSRAM). | 4/4 đúng kỳ vọng trong kiểm cú pháp Xtensa. GPIO9 PROVISIONAL. |
| §6.8 · đổi mặc định V2, nhầm frame hoặc bypass | Chạy Gate D trong hai run mới, kiểm config và so byte fixture/VBAT với run V2. Xem header, calibration riêng và entry point build-only. | Build 4/4 ở cả hai lượt. Cả ba preset V2 khớp header, fixture và CSV VBAT đối chứng. |
| §6.8 · lẫn luồng raw hoặc lọt lỗi DMA vào epoch | Mock dùng payload khác nhau ở hai DIN và hai slot. Kích overflow, timeout, short-read và lỗi cấp phát I²S0 sau khi I²S1 đã cấp phát. | SYNTHETIC_TEST 4/4 nhóm, gồm cả cleanup và khởi động phiên lại. |
| §6.9 · nhầm baud thành B/s hoặc dùng delay ADC làm offset mic | Tính chéo 64.000/128.000/92.160 B/s và 17,4/Fs tại 16 kHz, đối chiếu PCM1808 tr. 6 §6.5 và INMP441 tr. 4 Bảng 1. | DERIVED, transport và offset thực PENDING_HARDWARE. |
| §13 · lẫn build với đo | Kiểm kết quả theo từng mức bằng chứng, links và phạm vi git diff. Deliverable gồm Markdown/mã nguồn/binary/log. Gói này không sinh hình, đồ thị hay PDF cần render. | FIRMWARE_BUILD, SYNTHETIC_TEST và TOOL_CHECK. |
