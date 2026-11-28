# Review chéo clock/data PCM1808

**W2-FW-ADC · §10.3 · CONDITIONAL.** Schematic analog của Codex-C khớp firmware và ICD 08 ở các đường clock/data. Tại bàn thử, dùng số circuit của ICD 08 và kiểm continuity trước khi cấp hai rail.

## Đối chiếu kết nối

| Tín hiệu | Main và chiều | J_CART / J1 | Trên schematic Codex-C | Đối chiếu |
|---|---|---:|---|---|
| SCKI | GPIO8 / pad 12 → ADC, 4,096 MHz | 7 | U3.6, TP4 | 256 × 16 kHz, D-V2-09 |
| BCK | GPIO4 / pad 4 → ADC, 1,024 MHz | 3 | U3.8, TP5 | 64 × 16 kHz, hai slot 32 bit |
| LRCK | GPIO5 / pad 5 → ADC, 16 kHz | 4 | U3.7, TP6 | Trái khi thấp, phải khi cao |
| DOUT | ADC → GPIO6 / pad 6 | 6 | U3.9, TP7 | DOUT nối DIN main, ESP32 chỉ nhận |
| VDD / VCC | Main → cartridge | 1 / 8 | U3.4 3,3 V / U3.3 5 V | VDD 2,7–3,6 V, VCC 4,5–5,5 V |
| Hồi nguồn, tín hiệu | GND chung | 2 / 5 | AGND U3.2, DGND U3.5 cùng net GND | Kiểm đường hồi tại IC khi triển khai PCB |
| MD0/MD1/FMT | Mức thấp ngay từ lúc cấp nguồn | — | U3.10/11/12 nối GND | Slave tự nhận 256 Fs, định dạng Philips |
| Tín hiệu analog | ICS-40730 OUT+ → C2 → MCP6022 10× → C7 → VINL | — | U3.13 nhận ADC_L, U3.14 ghép AC xuống GND | D-V2-08 dùng slot trái |

Đối chiếu schematic bốn trang và netlist XML xuất bằng KiCad 10.0.8 với ICD 08, D28/D-V2-08/09, PCM1808 SLES177B tr. 3–5, 7, 14, 16–19 và WROOM v1.8 Bảng 3-1. GPIO4/5/6/8 nằm ngoài nhóm boot strap, flash/PSRAM, USB và UART0 của D28. GPIO8 được nối ra qua GPIO matrix của I²S master và tách khỏi VBAT GPIO1, UART1 GPIO17. [ICD 08](../../../hardware/handoff/08_pin_map_icd.md) · [Quyết định](../../../decisions/DECISIONS.md) · [PCM1808 SLES177B](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

Ở 3,3 V danh định, ngưỡng PCM1808 ở đường clock là VIH ≥ 2,0 V và VIL ≤ 0,8 V. ESP32-S3 có VOH ≥ 2,64 V và VOL ≤ 0,33 V theo đặc tả DC với tải trở kháng cao. Chiều DOUT có VOH ≥ 2,8 V và VOL ≤ 0,5 V tại điều kiện dòng thử TI ±4 mA, so với ngưỡng ESP32-S3 là 2,475 V và 0,825 V. Biên DC danh định nhỏ nhất theo hai chiều lần lượt là 0,47 V và 0,325 V. Đo mức và overshoot tại đầu nhận trên cáp thực. [PCM1808 tr. 4–5, §6.3–6.5](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [ESP32-S3 §5.4, Bảng 5-4](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf)

Trong firmware, cấu hình Philips là stereo 32 bit, WS thấp ở slot trái, `bit_shift=true`. Trên dây, MSB của 24 bit đến sau biên LRCK một BCK. Sau khi RX bù trễ Philips, mã 24 bit dự kiến nằm ở [31:8] của từ DMA little-endian. Hình 24 phân biệt FMT thấp Philips và FMT cao left-justified trên dây. Host test kiểm mẫu trái/phải có dấu khác nhau, thứ tự MSB/byte và CRC, còn packing DMA thật cần trace kèm raw cùng frame. [SLES177B tr. 9 Hình 4, tr. 16 Bảng 3, tr. 17 Hình 24](https://www.ti.com/lit/ds/symlink/pcm1808.pdf)

## Điểm cần xử lý tại bench

- **Sai pinout trong bản Gate C1 cũ.** [Reference netlist hiện trong worktree firmware](../afe/reference_netlist.md) đặt 5VA ở chân 3 và WS ở chân 5. Schematic Codex-C và ICD 08 đặt 5V_ANA ở chân 8, BCLK chân 3, WS chân 4 và GND ở chân 5. Codex-C đã cập nhật reference netlist trong worktree schematic. Dùng ICD 08 cho schematic này. Nếu có fixture A1 cũ, nối chuyển theo tên net và kiểm continuity từng circuit, rồi mới cấp nguồn. [ICD 08](../../../hardware/handoff/08_pin_map_icd.md)
- **Một nguồn phát DIN.** Dây INMP441 dùng circuit 6 cho SD, bỏ circuit 7 và 8. Dây analog dùng circuit 6 cho PCM1808 DOUT. Thay cartridge khi các nguồn đã ngắt, dùng đúng preset và một cartridge mỗi lần. Schematic analog chỉ có một nguồn DOUT. Tính cách ly trên main và cáp lắp thật còn `PENDING_HARDWARE`. [ICD 08](../../../hardware/handoff/08_pin_map_icd.md)
- **Biên timing.** Với xung 50% lý tưởng, SCKI high/low 122,07 ns so với yêu cầu ≥8 ns, duty yêu cầu 40–60%. BCK high/low 488,28 ns so với ≥366,21 ns (1,5 × chu kỳ SCKI). Đo đủ 64 cạnh lên BCK trong mỗi chu kỳ LRCK, LRCK setup ≥50 ns/hold ≥10 ns, DOUT valid ≤40 ns sau cạnh xuống BCK và rise/fall ≤20 ns. Điều kiện tải DOUT của TI là 20 pF. Đo tại chân ADC và DIN ESP32 khi dùng dây mẫu 50 mm và giới hạn thử 100 mm. [SLES177B tr. 7, 9, 14, 16](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [ICD 08](../../../hardware/handoff/08_pin_map_icd.md)
- **Khởi động.** Đo VDD, VCC, SCKI, BCK/LRCK và DOUT cùng lúc. Xác minh hai rail ổn định, MCLK đi trước, BCK/LRCK đồng bộ trong 280 ms sau SCKI, mẫu đầu ra sau cửa sổ discard 56.064 mẫu mặc định đạt yêu cầu bias/transient. Kiểm trace power-on lẫn trường hợp SCKI dừng/rồi chạy lại. Khoảng dừng SCKI ≥4 µs có thể reset ADC. Firmware chưa có đường báo mất đồng bộ ADC. [SLES177B tr. 8–9, 15–18](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) · [Trình tự firmware](capture_contract.md)

Review đã mở từng trang PDF 1–4 và đối chiếu J1, đường mic/AFE, U3 và các TP với XML. Kiểm netlist của C báo 17 net, 87 chân nối, strap 000 và 38/38 mục BOM/footprint. Bằng chứng và revision của snapshot nằm trong handoff. Rail 5 V, timing vật lý, pinout module ADC mua về, contention trên main lắp thật và ADC settling còn `PENDING_HARDWARE`.
