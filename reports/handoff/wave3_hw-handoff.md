# Bàn giao Wave 3 · Hardware Handoff Package

Ngày 2026-11-28, branch `wave3/hw-handoff`. Đã soạn bảy tệp cho kỹ sư phần cứng theo Wave 3 §5 (`flow/wave3/WAVE3_BRIEF.md#5-profile-default-thay-e--hardware-handoff-package`, local) và [D15–D20](../../decisions/DECISIONS.md). Gói cung cấp yêu cầu, pin map, kết nối tham khảo, BOM ứng viên, TP, T01–T03 và câu hỏi review. Phần schematic, layout và hồ sơ chế tạo thuộc kỹ sư phần cứng. [Mở gói bàn giao](../../hardware/handoff/README.md)

Đối chiếu TLV803EA30DBZR và AP2112K-3.3TRG1 từ datasheet, tổng hợp lại số liệu mô phỏng từ `metrics.csv` và kiểm Kconfig bên firmware. Gói chọn C_EN DNP, GPIO1/ADC1_CH0 với cầu chia 36 kΩ/10 kΩ lấy VIN sau selector và phương án AA–OFF–USB làm điểm xuất phát review. Các giá trị và linh kiện đề xuất có trạng thái `PROVISIONAL` tại chỗ.

## Kết quả đối chiếu

| ID | Giá trị / điều kiện | Đơn vị | Mức bằng chứng | Trạng thái / nguồn |
|---|---|---|---|---|
| SIM01 rail | 3,29670–3,29967, 25/25 case trong 3,135–3,465 | V | CIRCUIT_SIM | PASS trong mô hình, S1 `rail_min`, `rail_max`, `rail_5pct` |
| SIM01 nhiệt | P_loss max 0,851936 tại VIN=5 V, xung 500 mA dài 1 ms | W | CIRCUIT_SIM | BLOCKED nghiệm thu nhiệt, S1 `ploss_peak`, case025 |
| SIM02 RC-only | Ramp 50 ms: 18/18 vi phạm ở biên EN thấp, 15/18 ở biên cao; margin nhỏ nhất −40,025 | case; ms | CIRCUIT_SIM | FAIL, S2 `startup_low_margin`, `startup_high_margin` |
| SIM03 | Z max 62,8319 không tụ / 0,1363 có tụ tại 100 MHz | Ω | CIRCUIT_SIM | RECORDED, thiếu target Z và parasitic PCB, S3 `z_peak` |
| SIM04 | Dây dài, overshoot tại 0/22/33 Ω: 2,21997/0,66038/0,16984. Ở 0 Ω, Vrx min/max −2,19959/5,51997 | V | CIRCUIT_SIM | RECORDED, R cuối chờ scope, S4 case002/004/006 |
| SIM05 AA steady | 2,16347–3,29967; 9/27 ngoài 3,0–3,6 | V; case | CIRCUIT_SIM | FAIL, S5 `aa_rail_in_spec` |
| SIM05 đổi nguồn | Vout min 1,52227; 18/27 ngoài 3,0–3,6 | V; case | CIRCUIT_SIM | FAIL, S5 `switch_min_in_spec` |
| SIM02 Rev.B · nhả EN | 75/75 đạt stabilization ≥50 µs. Margin nhả nhỏ nhất 130,003 ms, case058 | case; ms | CIRCUIT_SIM | PASS tiêu chí nhả trong mô hình. Dùng run tạm thời, chờ chốt handoff Rev.B và T01 |
| SIM02 Rev.B · C_EN lớn | 3/3 case073–075 (tụ EN danh định 1 µF) vi phạm `settled_vil_margin`, vượt VIL tối đa 0,72624 | case; V | CIRCUIT_SIM | FAIL tiêu chí EN thấp trong khảo sát tụ lớn |
| RST-01 · TLV803EA30DBZR | Ngưỡng rơi 3,0184–3,1416; ngưỡng nhả ước tính 3,0456–3,1887; delay 130–270 | V; V; ms | SOURCE_REPORTED cho tham số, DERIVED cho khoảng ngưỡng | PROVISIONAL triển khai và margin boot |
| SIM05 Rev.B | VIN có tải ≥3,8; cảnh báo khoảng 3,9; dừng thu 3,8 | V | — (ngưỡng sơ bộ D17) | PROVISIONAL · chờ SIM05 Rev.B và T01 |
| FW-I2S/UART | GPIO4/5/6/17; WS 16; 2×32 bit, BCLK 1,024 | GPIO; kHz; bit/frame; MHz | TOOL_CHECK đối chiếu source + DERIVED cho BCLK | Khớp Kconfig và spec. Build/trace theo gói bench-fw |
| ADC-01 | GPIO1/ADC1_CH0. 3,8/3,9 V ở VIN → 0,8261/0,8478 V ở ADC | V | DERIVED | PROVISIONAL, xác nhận ADC/calibration và ngưỡng |
| T01–T03 | Cần board/fixture, firmware được duyệt và thiết bị đo | — | NOT_RUN | Chờ mẫu và bench |

### Đồng bộ với power-reset

Đọc hai bản trong `E:/PROJECTS/ong_nghe_wt/power-reset/hardware/schematic/reset_power_notes/`. SHA256 của `C02_reset_reference.md` là `6d3c40ed0c902d58efb73fa990a3eb694a6a32d37201980ead09bb2b37a53331` và của `C07_battery_reference.md` là `667dd35474ff11253b0750365fc9b730096eba9679f1d8e0184b5c2973e9c018`. Gói dùng cùng ứng viên TLV803EA30DBZR, pull-up 10 kΩ, bypass 100 nF và C_EN DNP ban đầu. C07 khảo sát cầu chia 120 kΩ/47 kΩ. Gói này đề xuất 36 kΩ/10 kΩ cho ADC nối liên tục để giữ điện áp ADC dưới 1,4 V ở thời điểm startup. Xem điều kiện và sai số trong [mạch tham khảo](../../hardware/handoff/reference_circuits.md#sense-vinvbat--adc-0102).

Đã đọc run SIM02 Rev.B `20261128T124825Z_SIM02_revb`, outcome `COMPLETED_WITH_FAILURES`, model behavioral, với SHA256 manifest `24715c4169e8812c5a62969ca08132dc3b14ad1bc27fb3770a0ff38e8d75d695` và metrics `6327ba42b6b9e6ad5759b8be0bfaf7a84aef57c729e281f6a1fcadc0a96b6efb`. Giá trị trong bảng dùng cho review trong lúc worker C tổng hợp. Chưa có handoff chính thức `reports/handoff/wave3_power-reset.md` khi đối chiếu. Coordinator xác nhận run SIM02/SIM05 Rev.B đã chọn, sau đó cập nhật các corner, ngưỡng và envelope. Giữ nguyên các case FAIL Wave 1.

## Run và tái lập

Gốc `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Wave 1 dùng LTspice 24.0.12, Python 3.10.11. Mỗi run bên dưới có lệnh, tham số, `.cir/.raw/.log`, CSV và SHA256 output trong manifest.

| Run | Thư mục | SHA256 `manifest.json` | SHA256 `metrics.csv` |
|---|---|---|---|
| S1 | `20261128T122559Z_SIM01_wave1` | `a8286f2a17a31a13f198888b082baf1681e385cd7c4465fc9744483ca4547ab6` | `96ca6bfafdc8ddb49c114e48c29bb627854ab08538e839a64629a89726c9902f` |
| S2 | `20261128T122117Z_SIM02_wave1` | `1af9d085a5ae1636d3827dded96467e08eb4bf2c92551f18f7163af6a0516efd` | `693b44c2ca932c8458578db4a46f89bd1c034e32a9ccdd8b4831851d9f11455c` |
| S3 | `20261128T122544Z_SIM03_wave1` | `a03b6715a23b561048ec8a5c6dc9ad8b2ee08597072a7c0a3081b584ce52a73f` | `7d8df89e5f7b743139cc21ee9b58251d8bc871fa0ab42b184c39af30bc4cb048` |
| S4 | `20261128T122333Z_SIM04_wave1` | `f8dbd1216fe213382c92eddecdd3db9ae121f79743a9dc7acfc2972006e6c6f1` | `ef16153253d9e2f4a587a3865c83dddff48479386807506e1f2fc18e22a0a67d` |
| S5 | `20261128T122627Z_SIM05_wave1` | `4adb7d954b7f53ce45edc29715fe4ac1c6c01cdf2b03694a22ac78299804423b` | `27d9ffa2849139c49a7137988212e1c33ffe64f43aa2ed6b16d3623f5fde40aa` |

Gói này đọc lại kết quả Wave 1. Khi cần chạy lại LTspice, dùng `python simulation/ltspice/tools/run.py SIM02` (hoặc ID SIM01–05), ghi vào run mới theo [handoff Wave 1](wave1_ltspice.md). Tự kiểm bàn giao đạt 56/56 mục ở mức `TOOL_CHECK`, gồm liên kết tương đối, cấu trúc BOM, pin Kconfig, SHA256 PDF và artifact mô phỏng đã dẫn. Xem `20261128T125545Z_TOOL_CHECK_hw_handoff/manifest.json`, `metrics.csv`, `audit.log` và script trong run.

```powershell
$audit = 'E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T125545Z_TOOL_CHECK_hw_handoff'
python -X utf8 "$audit/audit_hw_handoff.py" --worktree 'E:/PROJECTS/ong_nghe_wt/hw-handoff' --repo-root 'E:/PROJECTS/ong_nghe_dien_tu'
git diff --check
```

## Datasheet và firmware đầu vào

PDF tại `E:/PROJECTS/ong_nghe_dien_tu/references/datasheets/`. Đã đối chiếu chữ ký `%PDF-` và SHA256. URL dưới đây chỉ đến bản phát hành hãng hoặc nơi tải bản sao cụ thể.

| Tệp | SHA256 | Nguồn |
|---|---|---|
| `AP2112.pdf` | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` | [Diodes](https://www.diodes.com/datasheet/download/AP2112.pdf) |
| `ESP32-S3-WROOM-1.pdf` | `27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435` | [Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| `INMP441.pdf` | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` | [TDK](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) |
| `TLV803E.pdf` | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` | [TI](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) |
| `MCP120-MCP130.pdf` | `4a71b5087051894f5b8a696c039152071bf6f1419520dbb93e55caf7390fece8` | [Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf) |
| `MAX803-MAX810Z_Rev10.pdf` | `2da36fc7b96031eda7d09b329db44cce6ff3bbee05e5b2654d80512d62ce8829` | [Bản Maxim Rev.10 tải từ LCSC](https://datasheet.lcsc.com/datasheet/pdf/60b7733c351a43e5912539c7d21032f9.pdf?productCode=C114477) |
| `TPD2EUSB30.pdf` | `0598c5db22020f75981a25648f963d7065f76d9a3635c2bacb98cbfc49884d33` | [TI](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) |
| `GCT_USB4105.pdf` | `fb331fbabee8392ed2937ed757c1610cb0f174b84625147c0b580a18eea8c0e5` | [Bản vẽ GCT](https://gct.co/files/drawings/usb4105.pdf) |
| `E91NA0426.pdf` | `9168114bbb994df6e05f22ea4499dab7c78748199969ca002d53736616f1535c` | [Energizer](https://data.energizer.com/pdfs/E91NA0426.pdf) |

MAX803 Rev.11 đọc được qua web. Tải trực tiếp bị timeout, nên bản lưu cục bộ mới là Rev.10 và có tên riêng. MAX803 vẫn là ứng viên dự phòng. Các đường dẫn nhà bán trong CSV là listing đã tra ngày 2026-11-28, cần xác nhận tồn kho, MOQ và giao hàng. [ADI Rev.11](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX803-MAX810Z.pdf)

Nguồn firmware `E:/PROJECTS/ong_nghe_wt/bench-fw/firmware/capture_i2s/`, commit `ff15885089c8fbab9fc9188d0a1ec6aba2986625` của `wave1/bench-fw`. SHA256 của các tệp đọc tại worktree dưới đây. Kconfig đã đối chiếu thêm với blob Git được pin.

| Tệp | SHA256 |
|---|---|
| `main/Kconfig.projbuild` | `247a7922a8606c963c644f1d168716867b376970a67117c85606f582baa3f8f1` |
| `main/capture.c` | `b9a7e4e18fc8d2c34013418f2f84f7af418dfba04e028790467c4cfaa2fba0c3` |
| `sdkconfig.defaults` | `6fb266aa1e99892aea0eb2913c29d66147c3764cf18d10dc6eafa569ca66b1b7` |

## Điểm mở và đề xuất điều phối

- **STATUS và checklist phiên:** thêm đường dẫn gói bàn giao, ghi đã đối chiếu yêu cầu và nguồn ở mức tài liệu/mô phỏng, T01–T03 `NOT_RUN`. Sau khi gói C và D bàn giao, cập nhật run Rev.B và kết quả build/packing đã kiểm độc lập.
- **DECISIONS:** giữ D15–D20. Để coordinator chốt mã supervisor, guard band nhả reset, tồn kho, envelope nhiệt/tải, chính sách ngắt khi pin yếu và chế độ USB sau khi đủ bằng chứng. Mục Q01–Q09 mang tới schematic review. [Bảng điểm mở](../../hardware/handoff/open_questions.md)
- **Tiếp theo:** đối chiếu SIM02/SIM05 Rev.B, nhận mẫu chính xác, review nguồn/reset, chân và fixture với kỹ sư, rồi đo T01 → T02 → T03. Acoustic feasibility tiếp tục qua T04–T06/G2.
