# Review độc lập V2 trước release

**Kết luận đề xuất · HANDOFF_DRAFT.** Codex-D đã review main V2, A1 và giao diện firmware tại `467696a3eb59c21bfb4053209f0894ac0d3878cd`, ngày 29/11/2026 (ICT). CAD và mapping điện đạt tiêu chí bàn giao đã kiểm. Trước khi chuyển sang `HANDOFF_READY`, cần đồng bộ hai trang hướng dẫn lắp/thu FT-2R với preset đã merge, rồi ghi phạm vi tiếp nhận của kỹ sư trên SHA tích hợp cuối. Hồ sơ có thể bàn giao digital và analog `CONDITIONAL` sau khi đóng các việc đó theo §16. [Master §16](../../docs/design/MASTER_PROMPT_V2.md#16-definition-of-done) · [Checklist 15](../../hardware/handoff/15_release_checklist.md)

**Cập nhật sau review.** Gói `w5-pr-fix` đã xử lý tài liệu/BOM theo trạng thái từng PR bên dưới. Hướng dẫn FT-2R đã đồng bộ theo D-V2-17 và biến thể MAIN.R4. Hồ sơ giữ `HANDOFF_DRAFT` cho đến khi kỹ sư xác nhận tiếp nhận trên SHA tích hợp cuối. Bảng truy vết và nhận xét bên dưới ghi theo snapshot review ban đầu. [Handoff sửa PR](../handoff/v2_w5-pr-fix.md)

## Schematic, rail và firmware

Hai lần xuất mới KiCad 10.0.8 cho cùng kết quả. Main gồm 31 net, 138 đầu chân nối, 28 NC và 50 footprint. A1 gồm 21 net, 95 đầu chân nối, 1 NC và 42 footprint. ERC của mỗi board là 0 lỗi, 0 cảnh báo. Trình kiểm fixture đọc netlist xuất từ source và đối chiếu cùng ICD, wiring và reference netlist. Hai lượt cho 8/8 circuit, kết quả JSON cùng SHA256. [Mạch tham chiếu](../../hardware/handoff/reference_circuits.md) · [Run main](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_HW_SCH_v2_main/manifest.json>) · [Run A1](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_V2-W2C_schematic/manifest.json>) · [Run FT-2R](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220247Z_V2_W5_FIXTURE_netlist/manifest.json>)

| Circuit J7 ↔ A1.J1 | Main | A1 | ICD / firmware / fixture |
|---:|---|---|---|
| 1 | TP2/3V3_SYS → R5 → 3V3_MIC | 3V3_CART → U1.1, U3.4 | CH1 3,30 V → TP2 sau khi cách ly VOUT U2; AP2112 cấp rail khi dùng nguồn vận hành chuẩn. |
| 2 và 5 | Hai dây hồi cùng GND main | Chung GND cục bộ, gồm U3.2/.5 | Nối hai dây hồi. Giữ đường hồi AGND/DGND gần ADC và kiểm bó rời theo từng hốc. |
| 3 | WROOM pad 4/GPIO4 → R2 → I2S_SCK | BCLK → U3.8 | ESP phát 1,024 MHz, 64 BCLK/frame. |
| 4 | WROOM pad 5/GPIO5 → R3 → I2S_WS | WS → U3.7 | ESP phát LRCK 16 kHz. |
| 6 | I2S_SD → WROOM pad 6/GPIO6 | U3.9 → R28 → ADC_DOUT, TP7 phía dây | Dữ liệu vào ESP, Philips I²S, 24 bit trong slot 32 bit, VINL/slot 0. |
| 7 | WROOM pad 12/GPIO8 → R27 → MCLK, TP8 phía dây | MCLK → U3.6 | ESP phát 4,096 MHz, 256 Fs ở analog. Digital tắt MCLK và bỏ cos 7/8. |
| 8 | CH2 → J6.1 → F1 1206 → Q2.3/.2 → TP9/J7.8 | 5V_ANA → U3.3/U2.8 | 5,00 V, 30 mA, chỉ hốc 8; kiểm 4,5–5,5 V tại VCC PCM1808. |
| Sense riêng | TP1/VBAT → R11 160 kΩ → WROOM pad 39/GPIO1; R12 51 kΩ và C10 100 nF xuống GND | — | ADC1_CH0, chờ 30 ms, dừng dưới 4.000 mV ở preset chuẩn. D-V2-17 chỉ bypass lockout ở FT-2R, vẫn đo GPIO1. |
| Reset riêng | R14 10 kΩ/C6 1 µF ở EN, nút RESET | — | Brownout ESP32-S3 cấu hình mức 3, danh định 2,98 V. D35, supervisor rời HISTORY. Giữ FAIL ramp 50 ms. |

PCM1808 MD0/MD1/FMT chân 10/11/12 có ba đường riêng qua R7/R8/R9 10 kΩ xuống GND, mode 000. D-V2-11 bỏ 219 block × 256 = 56.064 mẫu (3,504 s danh định) từ RX; settling sau khi rail/clock ổn định chờ đo. J2 dùng fixture digital V1, cùng bus và DIN nên để rời khi dùng J7. Các ánh xạ dựa trên WROOM v1.8 tr. 11–12 Bảng 3-1, tr. 16 Bảng 4-6, PCM1808 SLES177B tr. 3–4, 7, 16–17 Bảng 2–3, INMP441 Rev. 1.1 tr. 8, 10–12, JST eXH tr. 3–5, AP2112 DS39724 tr. 2 và AO3401A tr. 1. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Power tree](../../docs/design/power/power_tree.md) · [Firmware](../../hardware/handoff/12_firmware_handoff.md) · [FT-2R](../../hardware/breadboard/fixture_two_rail.md)

## BOM và các lệch

Script bung ref gộp theo board. Đối chiếu **64 vị trí** trong BOM 07 gồm 50 main và 14 vị trí A1 có dòng đặt mua ngoài nhóm tụ. Tất cả 64 khớp footprint hoặc package tương ứng và số lượng theo đơn vị của BOM. A1 có thêm 14 pad đã đủ trong BOM KiCad, sơ đồ và ICD. Kiểm BOM KiCad A1 đạt 28/28 ref ngoài tụ. Tụ A1 bỏ qua theo phạm vi D-V2-21. Header thanh J2/J4/J5 tính theo 6/3/2 chân. Main TP1–7 là 0 linh kiện mua, TP8/9 đếm 2 pad. Bó dây digital dùng 1 header/1 housing/6 terminal, analog hàn trực tiếp 1/1/8, analog tháo hai đầu 2/2/16. Các MPN có trường CAD cho J1/J6/J7, F1, R27, A1.J1, A1.U1–U3 và A1.R28 khớp. [BOM tổng](../../hardware/handoff/07_bom.csv) · [BOM KiCad A1](../../hardware/schematic/cartridge_a1/bom_analog.csv) · [CSV đối chiếu từng ref](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220923Z_V2_W5_PRERELEASE_a/bom.csv>)

| ID | Lệch hoặc điểm cần phân biệt | Xử lý | Trạng thái sau xử lý |
|---|---|---|---|
| PR01 · chặn mục 10 | FT-2R r2 mục **Bật, thu và tắt** và Breadboard README mục **Thu analog** còn ghi cấp thẳng TP2 bị `BLOCKED`. Cùng FT-2R đã hướng dẫn build `bench_ft2r` với I2S4. README vẫn hướng sang quy trình I2S3 có sense VBAT. Capture contract cũng mô tả wire đến I2S3. | Đã đồng bộ mục bàn giao 12/13 và dẫn thẳng tới hướng dẫn preset từ trang vào. Các file trong `hardware/breadboard/` và `docs/design/fw/` cần owner đồng bộ D-V2-17. Giữ preset chuẩn cho nguồn có sense, FT-2R chỉ cho TP2 đã cách ly với nguồn lab giới hạn dòng. [Fixture](../../hardware/breadboard/fixture_two_rail.md) · [Breadboard README](../../hardware/breadboard/README.md#thu-analog) · [Capture contract](../../docs/design/fw/capture_contract.md) | Đã sửa · preset, I2S4 và kiểm JSON |
| PR02 · fixture | FT-2R dự báo DIN circuit 6 có kéo xuống khi chưa gắn cartridge. ICD và BOM lắp riêng analog để MAIN.R4 trống; netlist có footprint R4 cho main lắp digital/dùng chung. | Owner fixture ghi kỳ vọng theo lắp thực tế. Khi R4 bỏ trống và EN thấp, dùng high-Z/không có nguồn phát làm tiêu chí và kiểm scope như quy trình với các chân tín hiệu khác. [ICD](../../hardware/handoff/08_pin_map_icd.md#lắp-main-theo-nhánh) · [Fixture](../../hardware/breadboard/fixture_two_rail.md#kiểm-trước-khi-gắn-cartridge) | Đã sửa · hai cấu hình MAIN.R4 |
| PR03 · BOM | MAIN.SW1 CAD `MTS-103 (ON-OFF-ON)` và BOM `MTS-103` cùng mã, hậu tố trong CAD diễn giải chức năng. SW2/SW3 ghi `TS-6x6` trong CAD, BOM chưa chốt MPN. R2/R3/R5/R6/R7/R8/R9/R12 có exact MPN trong BOM và trường MPN CAD trống. | Mua/lắp theo BOM và xác nhận mẫu/dung sai. Kỹ sư chuẩn hóa trường MPN nếu cần xuất BOM sản xuất từ CAD. Các dòng `PENDING_PROCUREMENT` giữ theo hồ sơ. [CSV đối chiếu](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220923Z_V2_W5_PRERELEASE_a/bom.csv>) | Đã sửa · hậu tố SW1 khớp CAD |
| PR04 · BOM | A1.TP1–14 có đúng 14 pad trong BOM KiCad/ICD, thiếu tham chiếu trong BOM 07 mua hàng. Main TP8/9 đếm pad còn TP1–7 đếm linh kiện mua. MAIN.J2 và MAIN.R4 thuộc digital; main ghép chung có thể đã lắp. | Dùng BOM KiCad/ICD để kiểm pad và bảng biến thể ICD để xác nhận R4. Ghi mặt probe và đường hồi theo CR12 khi kỹ sư review bố trí. [Điểm mở](../../hardware/handoff/14_OPEN_ISSUES.md) | Đã sửa · 16 pad, số lượng mua 0 |
| PR05 · tài liệu | Kiến trúc handoff ghi FT-2R r1; mục 14 ghi chờ đồng bộ MPN J1/J6; mạch tham chiếu bỏ R27/R28; changelog còn mốc trước F1 sweep/bypass. | Đã cập nhật theo nguồn tại `467696a`. Chống cắm chéo J1/J6 còn việc của kỹ sư. [Changelog](../../CHANGELOG.md) · [Mạch tham chiếu](../../hardware/handoff/reference_circuits.md) | Đã sửa · FT-2R r2, D-V2-18/20/22 và changelog |
| PR06 · tiếp nhận | Checklist 15 và trang vào giữ `HANDOFF_DRAFT`; review D cũ chỉ bao phủ revision trước. | Checklist đã ghi review bổ sung trên `467696a`. Coordinator vẫn cần ghi SHA tích hợp, người duyệt, ngày và phạm vi tiếp nhận của kỹ sư sau khi xử lý PR01/02. [Checklist](../../hardware/handoff/15_release_checklist.md) | Tài liệu đã cập nhật · chờ kỹ sư xác nhận SHA cuối |
| PR07 · tên nguồn | Power tree dùng tên `TP_VBAT` là Value của MAIN.TP1, rail analog dùng tên giao diện 3V3_CART tại J7.1 còn net trên main là 3V3_MIC. Trang nguồn nói cần profile bench chính thức nhưng thiếu tên/link cụ thể D-V2-17. | Đọc theo bảng ICD. Khi đồng bộ PR01, thêm link preset ở power tree và ghi rõ alias trên main. [Power tree](../../docs/design/power/power_tree.md) · [ICD](../../hardware/handoff/08_pin_map_icd.md) | Đã sửa · VBAT, alias J7.1 và D-V2-17 |

F1 là MF-NSMF020X-2, hold 200 mA ở 23 °C theo Bourns tr. 1–3, footprint 1206 tr. 7. CH2 đảm nhiệm giới hạn dòng 30 mA. 4,636 V ở D-V2-16 là xung 100 µs mô hình tại R F1 = 5 Ω, C 11,2 µF, cọc 4,75 V. Ở bước 20 mA xác lập còn 4,62760 V, trừ 25 mV dự trù còn 4,60260 V. Giữ `MODEL_SIM`, ca F1 15 Ω FAIL và số đo R nóng, inrush, overshoot và VCC dưới tải `PENDING_HARDWARE`. [F1](../../docs/design/power/f1_selection.md#kết-quả-chạy-lại-5v_ana)

## Truy vết D-V2-01 đến D-V2-21

18 dòng có trong sổ chính. Ba ID không có dòng chính thức. Các tệp và 11 manifest được dẫn trong bảng kiểm đều tồn tại. Sổ đóng vai trò nguồn quyết định, handoff đề xuất chỉ dùng để truy vết. [Sổ quyết định](../../decisions/DECISIONS.md) · [Kết quả kiểm đường dẫn](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220923Z_V2_W5_PRERELEASE_a/results.json>)

| ID | Bằng chứng và quan hệ với quyết định khác |
|---|---|
| 01 | Hai mic INMP441/ICS-40730, WROOM-1-N8R8 và FT-801. Quy định học phần còn chờ xác nhận. [Kiến trúc](../../hardware/handoff/02_architecture.md) |
| 02 | ICD quy định một cartridge, lắp nguội, tắt nguồn và rút nhánh kia. Cùng chính sách với 12/15. [ICD](../../hardware/handoff/08_pin_map_icd.md) |
| 03 | Hợp đồng raw → mono 16 kHz → DSP → PCM16. 11/17 bổ sung metadata header, dùng cùng dạng payload. [Firmware](../../hardware/handoff/12_firmware_handoff.md) |
| 04 | Nguồn ưu tiên theo sổ. Listing ngoài luồng và EOL giữ chờ ngoại lệ. PCN-000772 tr. 1 liệt kê mic và flex. [Tờ trình mua](../../docs/design/sourcing/procurement_decision.md) |
| 05 | Lịch sử khảo sát A1/A2/A3, GPIO8/GPIO18. Sổ vẫn ghi chờ C1/chưa freeze. Hiện áp 08 cho A1 và 09 cho GPIO8. Nên ghi rõ superseded trong sổ. [Thiết kế AFE](../../docs/design/afe/design.md) |
| 06 | AP2112, D31/D32/D35/D36; run V1 RC `20261128T181439Z_HW_SCH_rc_reset`. 10 áp rail riêng analog, 17 chỉ đổi lockout ở FT-2R. [Ngân sách nguồn](../../hardware/handoff/09_power_budget.md) |
| 07 | FreeCAD concept và checklist G0, run `20261128T171550Z_W1E-CAD_release`. Barb Ø5 mm là giả định. [Checklist G0](../../mechanical/measurement_checklist.md) |
| 08 | ICS-40730 OUT+ → MCP6022 10× → PCM1808, run `20261128T173812Z_ANA_SIM_release2`. Gain 20×/40× FAIL ở ca 110 dB SPL có giả định +2 dB. 21 là đề xuất MPN cho topology hiện hành. [Mô phỏng](../../hardware/handoff/06_simulation_summary.md) |
| 09 | GPIO8, 256 Fs, PCM1808 slave 000; 20 thêm R27/R28 mà giữ mapping ở dây. [ICD](../../hardware/handoff/08_pin_map_icd.md) · [Preset PCM1808](../../firmware/capture_i2s/sdkconfig.defaults.pcm1808) |
| 10 | Hai rail lab; 14,2 mA tải DC stress 5 V. Boost 18,786 mVpp ở ca 2 kHz và ngưỡng analog chưa nghiệm thu, digital D31 giữ. [Power tree](../../docs/design/power/power_tree.md) |
| 11 | PCM1808 chuẩn I2S3, 64 byte, 56.064 mẫu, 20.000 milli-dB, VINL/slot 0. 17 áp I2S4 riêng cho FT-2R. [Build/host](../handoff/v2_w2-fw-adc.md) |
| 12 | Main sheet 08, A1 strap 3 × 10 kΩ. `J_CART` là Value của J7, F1 100 mA lịch sử đã thay theo 16. [Tích hợp main/A1](../handoff/v2_w2-main-v2.md) |
| 13 | Thiếu dòng trong sổ. ID tạm review harness; nội dung 1:1 và kiểm hốc áp dụng theo 15, phần strap theo 09/12. [Đề xuất review](../handoff/v2_w4-review-sch.md) |
| 14 | Thiếu dòng trong sổ. Hai đề xuất dùng cùng ID tạm; main/strap đã có 12, quy trình harness có 15. [Đề xuất main](../handoff/v2_w2-main-v2.md) · [Đề xuất tài liệu](../handoff/v2_w5-doc-fixes.md) |
| 15 | Hai run fixture xác nhận J7 ↔ J1 1:1. Kiểm nguội và từng hốc khi rời cartridge áp dụng trước A-B01. [Fixture](../handoff/v2_w5-fixture.md) |
| 16 | Mô hình F1 200 mA, tiêu chí điện trở 25/60 °C và giới hạn dòng CH2 như trên. CAD, BOM và PDF hiện hành cùng MPN. [Lựa chọn F1](../handoff/v2_w2-f1-select.md) |
| 17 | Build và replay 3 preset, 54/54 bước VBAT mỗi preset chuẩn, thêm 14/14 test bypass. I2S4 riêng FT-2R. PR01 là mâu thuẫn hướng dẫn, firmware theo quyết định. [Handoff bypass](../handoff/v2_w4-fw-bench-bypass.md) |
| 18 | J1/J6 cùng B2B-XH-A(LF)(SN) trong netlist và BOM. Cần kiểm nhãn/màu và duyệt chặn cơ khí. [CR15](../../hardware/handoff/14_OPEN_ISSUES.md#phát-hiện-đọc-nguội-cần-kỹ-sư-xử-lý) |
| 19 | Thiếu dòng trong sổ. ID tạm dành cho năm README đã merge ở `9ea169b`. Coordinator ghi nếu muốn gắn ID chính thức. [Đề xuất README](../handoff/v2_w5-readmes.md) |
| 20 | R27/R28 0 Ω 0603, DNP mở mạch, 22–33 Ω để thử sau trace. Khớp ref, MPN và vị trí TP sau R. [Run và diff](../handoff/v2_w4-series-r.md) |
| 21 | File chọn MPN và manifest `20261128T200020Z_V2-W2-CAP-MPN_selection` tồn tại, sổ ghi đề xuất chờ áp. Phần triển khai tụ thuộc gói đang làm song song. [Tài liệu chọn tụ](../../docs/design/afe/cap_selection.md) |

Các nhãn gói tổng trong HANDOFF_V2, chỉ mục hardware và checklist 15 đều là `HANDOFF_DRAFT`. Các chỗ `HANDOFF_READY` đã có thuộc gói con có phạm vi nêu riêng hoặc điều kiện trong §16. Quét ba nhãn bị cấm chỉ gặp câu quy định trong master prompt, không có trạng thái dự án dùng ba nhãn đó. `DONE` trong cột checklist là đánh dấu công việc hồ sơ, bằng chứng vẫn nằm ở cột cuối.

## Đối chiếu từng tiêu chí §16

| Mục | Kết quả và căn cứ |
|---|---|
| 01 · Hai cảm biến | PASS phạm vi kiến trúc/BOM. ICS-40730 Rev. 1.1 tr. 6/8 và INMP441 Rev. 1.1 tr. 8, 10–12 khớp loại giao diện. |
| 02 · V1 và hồi quy | V1 ghim `42378ba`. Main V2 giữ 25 net V1, thêm nhánh J7/nguồn lab và R27; 28 NC thay 29 do GPIO8 đã dùng. Regression mới PASS 11/11, exit 0. Giữ lịch sử SIM02/SIM05 FAIL. [Regression trên 467696a](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220304Z_REGRESS_V2/manifest.json>) |
| 03 · Sourcing/EOL | `CONDITIONAL`. PCN-000772 tr. 1–2, AN-000012 Rev. 1.4 tr. 1–2; cần owner duyệt ngoại lệ và xác nhận lô/carrier. |
| 04 · A1 và mô hình | `CONDITIONAL`. Có schematic, ERC, tính toán, run AFE và đối chứng; ICS-40730 tr. 3/8, MCP6022 DS20001685F tr. 5/15, PCM1808 tr. 3–4/7/16–21. PSRR, stability và biên 5 V chờ mẫu. [Tính toán](../../hardware/handoff/05_calculations.md) |
| 05 · Capture | PASS phạm vi build/host-test trên source firmware đã merge. Hai bản build chuẩn mới mỗi bản 54/54 bước VBAT. FT-2R dùng build Gate D đã merge và replay mới PASS. D28/D31/D32/D35/D36 và D-V2-09/11/17 khớp cấu hình sinh. Trace clock, packing và thu thật còn `PENDING_HARDWARE`. [Replay FT-2R](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T220845Z_W3_SYNTH_ft2r/manifest.json>) · [Ba header cấu hình](<E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T221244Z_V2_W5_PRERELEASE_controls/manifest.json>) |
| 06 · DSP A/B | Có profile AFE và DSP regression. Đồ thị mô hình, fixture tổng hợp và raw cần có metadata đúng nguồn. [Hợp đồng DSP](../../docs/design/dsp/regression_contract.md) |
| 07 · CAD và G0 | Có hồ sơ reuse/license, FreeCAD concept và bốn hình V2. DS-000139 tr. 11 Hình 8–9 và tr. 13 Hình 11 cho footprint/lỗ; FT-801 tr. 1 cho thông số ống, cần mẫu xác nhận barb, carrier và độ kín. [Handoff CAD](../handoff/v2_w1-mech.md) |
| 08 · Quy trình bench | `CONDITIONAL`. Đủ circuit, checklist cách ly và hai rail. PR01/02 cần đồng bộ hướng dẫn để người lắp theo đúng cấu hình ngay từ trang vào. |
| 09 · Kết quả vật lý | `PENDING_HARDWARE` cho G0–G4 và T01–T07; A-B03 bị chặn bởi procurement mic/carrier. |
| 10 · Tiếp nhận handoff | `BLOCKED`. Review D đã có trên snapshot nêu trên. Chờ đóng PR01/02 và xác nhận SHA cuối sau các gói song song. |
| 11 · Phạm vi | PASS diff của gói. Bàn giao tài liệu và kiểm tra tham chiếu. |

Nguồn 5 V standalone, chặn cắm chéo J1/J6, R nóng F1, G0, ramp EN/AP2112 và capture/phantom vẫn là việc mở theo bằng chứng. Chốt BOM sản xuất, fit và nghiệm thu điện thuộc các gate tương ứng. [Điểm mở và chủ sở hữu](../../hardware/handoff/14_OPEN_ISSUES.md)
