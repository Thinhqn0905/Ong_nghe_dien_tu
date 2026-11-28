# Review độc lập V2-W4-FW-REVIEW

## Phạm vi và nguồn

Review trên branch `v2w/w4-fw-review`, baseline `467696a3eb59c21bfb4053209f0894ac0d3878cd`. Đối chiếu master §1–3, §8, §15–16; D26/D31/D32/D35/D36, D-V2-09/11/17/20; `hardware/handoff/08_pin_map_icd.md`; firmware, parser và run thực tế. Datasheet local: ESP32-S3-WROOM-1 v1.8 Bảng 3-1 (GPIO8/pad 12), PCM1808 SLES177B tr. 14, 16–17 (slave I²S/clock), INMP441 Rev. 1.1 tr. 11–12 (I²S). Đây là review mã và test, chưa có mẫu phần cứng.

PDF local đều có magic `%PDF`; SHA256 theo thứ tự WROOM/PCM1808/INMP441: `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435`, `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547`, `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`. Đã đọc lại text các trang nêu trên bằng PyMuPDF.

## Checklist theo yêu cầu

| Yêu cầu | Bằng chứng / kết luận |
|---|---|
| Bypass mặc định tắt | Kconfig `default n`, hai preset chuẩn ghi tắt rõ ràng; Kconfig chỉ cho chọn khi backend PCM1808. Build gate kiểm macro ở ba cấu hình sinh riêng. |
| UART0 cảnh báo | `capture.c` log `VBAT BYPASS` trước guard reset; compile-time yêu cầu console UART0 khi bypass. Kiểm chuỗi trong ảnh bench. |
| Vẫn đo VBAT và ghi metadata | `battery_adc_init` và `read_boot_min_mv` chạy trong cả hai nhánh; vòng lặp 100 ms vẫn gọi ADC. I2S4 ghi cờ tại 60, mV tại 64, CRC tại 68; PWR1 ghi số đo boot. ADC lỗi dùng `0xffffffff` và JSON `null`. |
| D26/D31 khi tắt bypass | `battery_state.c` giữ STOP dưới 4000 mV, WARN 4000–4100 mV, không tự thu lại sau STOP. Test state machine kiểm biên, debounce, hồi phục, lỗi ADC. Cầu chia 160/51 kΩ, chờ 30 ms, brownout 2,98 V được kiểm trong `sdkconfig.h`. |
| I2S1–I2S4 / layout | Header C có `_Static_assert` kích thước 60/64/72 và offset; parser dùng `struct.Struct` little-endian, so version, size, Fs, backend, ADC, flag, CRC. Fixture C và replay giữ đúng 256 từ DMA. I2S1 cũ tiếp tục được test. |
| Header cắt ngắn và version lạ | Đã bổ sung test cho header/payload cắt tại 1, 4, trước CRC, sau header và trước byte cuối; version/size lạ bị từ chối, magic lạ bị bỏ, frame kế tiếp vẫn đọc được. Parser giờ báo `stream_error` khi kết thúc với frame dở. |
| R27 MCLK | Netlist main V2: `U1:12 → R27:1`, `R27:2 → J7:7/TP8`. ICD J_CART.7 là MCLK GPIO8; `capture_profile.c` và preset PCM1808 giữ GPIO8. R27 0 Ω chỉ thêm phần tử thụ động, không đổi firmware. |

Header `little-endian` kiểm bằng `struct.Struct('<...')`: I2S1/PWR1 dài 20 byte; I2S2 dài 60 byte (version 2, CRC offset 56); I2S3 dài 64 byte (version 3, settling offset 56, CRC 60); I2S4 dài 72 byte (version 4, settling 56, `vbat_bypass` 60, `vbat_mv` 64, CRC 68). Payload mỗi frame audio là 256 từ 32 bit = 1024 byte. `capture_format.h` kiểm layout C bằng `_Static_assert`.

## Lỗi đã sửa

1. Parser trước đây im lặng khi EOF nằm giữa header hoặc payload; có thể chỉ hiện thiếu frame mà không chỉ rõ stream hỏng. `bench_wire.py` nay đánh dấu `stream_error` nếu cửa sổ chưa đủ và phần đệm bắt đầu bằng magic hợp lệ hoặc tiền tố của nó.
2. Kconfig trước đây cho bật bypass cùng INMP441; đã thêm dependency PCM1808 và dòng tắt explicit trong hai preset chuẩn. Preset bench vẫn opt-in.

## Kết quả chạy độc lập

- [Manifest Gate D](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221927Z_W4_FW_REVIEW_gate_d/manifest.json>): build ESP32-S3 đạt 3/3. Ảnh app INMP441 223.312 byte, PCM1808 chuẩn 223.344 byte, FT-2R 223.456 byte. Macro bypass chỉ hiện trong FT-2R; ảnh bench chứa chuỗi cảnh báo UART0.
- Host battery state: 54/54 dòng PASS ở mỗi preset chuẩn; FT-2R có 54 dòng chuẩn và 14 dòng bypass, tất cả PASS. Gate kiểm GPIO1, 160/51 kΩ, 30 ms, 4000/4100 mV và brownout trong từng `sdkconfig.h`.
- [Replay](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221927Z_W4_FW_REVIEW_gate_d/capture-v2-results.json>): 480.000 mẫu/preset, I2S2/3/4 đúng thứ tự, wire 67.750/68.000/68.500 byte/s danh định. Test mới kiểm EOF I2S1–I2S4 và PWR1, version/size/magic lạ; lệnh `check_capture_v2.py` exit 0. Đó là `SYNTHETIC_TEST`, không xác nhận thông lượng UART trên mẫu.
- [Replay lượt hai](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223716Z_W4_FW_REVIEW_replay_b/manifest.json>) chạy entry point trong run mới từ fixture cùng SHA256. [So sánh](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223716Z_W4_FW_REVIEW_replay_b/comparison.json>) đạt: metadata, mẫu, byte wire và số lỗi bằng nhau; loại trừ đường dẫn artifact và thời gian chạy host.
- [Host ADC/AFE FT-2R](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T223747Z_W3_SYNTH_ft2r/manifest.json>) `check_bench_v2.py --case ft2r --ft2r`: PASS, `SYNTHETIC_TEST`.
- [Hồi quy V2](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T222151Z_REGRESS_V2/manifest.json>) `scripts/regress_v2.ps1`: **PASS 11/11, exit 0**. Gồm DSP, bench V1/V2, toolchain, hai build firmware, hai test pin, schematic V1/A1 và CAD adapter. Gate CAD vẫn `CONDITIONAL` do G0 thiếu mẫu thật.
- Đầu ra trực quan đã render và xem: 8/8 trang PDF schematic V1 qua PNG, 4/4 trang PDF analog qua PNG, footprint PNG/SVG và 4/4 hình CAD. Số trang PDF xác nhận bằng PyMuPDF; không thấy lỗi cắt trang/chữ trong các artifact này. Việc xem hình chỉ kiểm trình bày, không xác nhận điện/cơ trên mẫu.

## Tự kiểm

| Cách kết quả có thể sai | Kiểm tra |
|---|---|
| Cấu hình cũ giữ bypass khi đổi preset | Gate dùng `SDKCONFIG`/build dir riêng cho từng preset, kiểm macro sinh; người chạy trực tiếp vẫn phải dùng build dir riêng như firmware README. |
| Đổi struct làm sai endian hoặc offset | So fixture C từng byte với `struct.pack('<...')`, CRC, DMA biên signed và WAV; `_Static_assert` offset và kích thước. |
| Parser bỏ sót EOF giữa frame hoặc báo nhầm byte dư sau đủ target | Test từng điểm cắt I2S1–I2S4 và test byte dư sau khi đã đủ target. |
| R27 bị đặt sai phía J7 hoặc pin firmware lệch ICD | Đối chiếu netlist main, bảng J_CART.7 và macro GPIO8 từ build. Chất lượng cạnh MCLK tại ADC còn `PENDING_HARDWARE`. |

## Giới hạn

`FIRMWARE_BUILD` và `SYNTHETIC_TEST` chứng minh cấu hình, byte layout và parser trên host. Cảnh báo UART0, ADC và thông lượng UART thực tế, rail TP2, cạnh MCLK qua R27, lockout khi chạy pin phải đo trên fixture: `PENDING_HARDWARE`. Không nâng thành phép đo bench.
