# Soát trực quan V2 · Codex-E

**Kết quả trình bày tại baseline — FAIL.** Đã xem 26 tệp track tại `9438fde96f33156032adc417fcee69e1b5193b46` của `v2/dual-path`, gồm 23 PNG và 3 PDF. Hai schematic có 13 trang A3. PDF đồ thị có 1 trang. Cả 14 trang có nội dung. Đối chiếu tới commit 3448329 của v2/dual-path khi chốt, bộ hình giữ cùng byte. Hai lỗi mức cao đang do Codex-D xử lý ở `w4-kicad-polish`.

Render PDF ở 180 dpi, xem toàn trang/ảnh và soi crop ở pixel gốc. Đánh giá A3/A4 theo bố cục khi thu vừa trang trên màn hình. Khi thu schematic A3 vừa A4, chiều dài còn khoảng 71%; cụm chân ESP32 và ghi chú nhỏ cần kiểm riêng nếu phát hành A4. Kích thước in của PNG theo tỉ lệ gốc. Chưa in giấy.

Run chính `runs/20261128T190959Z_V2_VISUAL_QA_review/` tại repo chính. `render/` chứa ảnh nguyên, `preview/` chứa ảnh xem toàn trang, `crop/` chứa bằng chứng bên dưới. Hai lượt đầy đủ khớp SHA256 của 124/124 tệp kê trong manifest. [Manifest soát](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/manifest.json) · [Manifest lặp](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T191039Z_V2_VISUAL_QA_repeat/manifest.json)

## Phát hiện

QA06–QA14 đã xử lý trong gói `w5-fig-fix`. QA06 dùng preview tài liệu có chú thích, sinh từ footprint KiCad hiện có. Cột trạng thái ghi kết quả của gói này. Các phát hiện QA01–QA05 theo dõi ở gói schematic của Codex-D. [Handoff và crop trước/sau](../handoff/v2_w5-fig-fix.md)

**Cao** — cần xử lý trước khi phát hành bản vẽ tham chiếu. **Vừa** — có thể đọc sai kết nối, điều kiện hoặc trạng thái. **Thấp** — đọc được khi xem kỹ, khó đọc khi thu nhỏ hoặc in đơn sắc.

| ID | Tệp | Trang/vùng | Vấn đề | Mức | Crop | Đề xuất | Owner tệp | Trạng thái | Commit |
|---|---|---|---|---|---|---|---|---|---|
| QA01 | `analog_v2.pdf` | 3, sau C7 | Cổng sát khung trong. Cả hai nét khung phải chạy xuyên nhãn `ADC_L`, phần cuối tên nằm ngoài khung bản vẽ. **D đang sửa.** | Cao | [QA01_adc_l.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA01_adc_l.png) | Dời cổng/nhãn vào trong khung, kiểm khoảng đệm và đối chiếu tên với VINL trang 4. | C · analog KiCad, D sửa | **PASS** tại 1621954, kiểm lại analog trang 3. | `1621954` |
| QA02 | `stethoscope_v1.pdf` | 9, đầu cartridge | `J_CART` là reference thực thể ngay trên giá trị B8B-XH-A, nên khó đối chiếu với reference KiCad/BOM chuẩn. W4 đã ghi cảnh báo annotation khi xuất netlist. **D đang sửa.** | Cao | [QA02_j_cart.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA02_j_cart.png) | Dùng reference số đã đối chiếu BOM (ứng viên J7 theo W4), giữ `J_CART` ở chú thích giao diện, đồng bộ PDF/ICD/netlist/BOM. | C · main KiCad, D sửa | **PASS** tại 1621954, kiểm lại main trang 9. | `1621954` |
| QA03 | `stethoscope_v1.pdf` | 6, U5 cạnh J3 | U5 đứng riêng, phải dò ba nhãn từ J3. U5 chân 2 có ký hiệu/chữ GND gần dây USB_DM chân 3. Chân 1/6 và 3/4 lặp tên ở hai phía làm đường tín hiệu khó lần trên giấy. | Thấp | [QA03_usb_esd.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA03_usb_esd.png) | Gom J3/U5 thành cụm trực quan. Thể hiện rõ hai cặp xuyên kênh theo DS4260, dời GND ra khỏi tuyến D−. Đối chiếu netlist khi vẽ lại. | C · main KiCad | **PASS**, dây J3–U5–cổng sheet và GND tách riêng. | `2ef8155` |
| QA04 | `analog_v2.pdf` | 1, TP2/TP3 | Dây đứng cắt đầu chữ `AMP_OUT` và `ADC_VREF` trên nhánh ngang ngắn. | Vừa | [QA04_analog_tp.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA04_analog_tp.png) | Kéo dài nhánh ngang hoặc đổi vị trí neo nhãn. Rà cùng cách đặt trên cả lưới TP1–TP14. | C · analog KiCad | **PASS**, nhãn TP1–TP14 cách dây đứng. | `2ef8155` |
| QA05 | `stethoscope_v1.pdf` | 4, U1 | Số chân và dấu NC sát nhau. Có thể đọc từng chân ở crop A3, nhưng dễ lẫn GPIO với số pad khi thu vừa A4. | Thấp | [QA05_esp_pins.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA05_esp_pins.png) | Tăng khoảng cách/pitch hoặc cung cấp chi tiết U1 riêng khi xuất A4. | C · main KiCad | **PASS**, cụm chân NC đọc được khi thu vừa A4. | `2ef8155` |
| QA06 | `mic-footprint.png` | Toàn ảnh | Preview 315×333 px có `REF**` màu nhạt, dấu pin 1 màu nhạt, thiếu chữ PROVISIONAL, hướng nhìn và số pad. README có các chú giải này nhưng ảnh tách riêng dễ được hiểu như hình footprint đã chốt. | Vừa | [QA06_footprint.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA06_footprint.png) | Thêm PROVISIONAL, top view, mũi tên pin 1 và legend lớp hoặc caption gắn cùng ảnh khi bàn giao. | C · analog KiCad | FIXED · [preview tài liệu](../../docs/design/afe/mic-footprint.png) | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA07 | `adapter_v2_ics40730_section.png`, `adapter_v2_inmp441_section.png` | Ô trên phải | Chữ “Lỗ PCB” cắt qua ranh giới PCB xanh/gioăng cam. Chú thích “Gioăng nén” nằm trên vùng thân xanh đậm. Ở bản ICS-40730, mũi tên cổng đi qua hai nền đậm trước khi tới lỗ. | Thấp | [QA07_ics_section.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA07_ics_section.png), [QA07_inmp_section.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA07_inmp_section.png) | Đặt chữ trên nền sáng hoặc dùng hộp nền trắng, giữ đầu mũi tên ở đúng chi tiết. Khi dùng riêng từng panel, đưa PROVISIONAL vào caption chung hoặc nhắc trên panel. | E · cơ khí V2 | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA08 | `cross_section.png` | Panô trái, chân ống | Mũi tên “PVC từ đầu nghe” chĩa vào đường tâm nét đứt; vật liệu PVC trong legend là hai thành xám. | Vừa | [QA08_v1_arrows.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA08_v1_arrows.png) | Chĩa mũi tên vào thành xám, ghi riêng đường tâm nếu cần. | E · cơ khí V1 | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA09 | `ics40730_fig3.pdf`, `ics40730_fig3.png` | 1 / bên trái | Vùng tô 20–60 Hz hiện rõ trên màn hình nhưng thiếu tên và vạch số 20/60 trên trục log. Legend phân biệt đủ đường số hóa và HPF. | Thấp | [QA09_fig3_pdf.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA09_fig3_pdf.png), [QA09_fig3_png.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA09_fig3_png.png) | Gắn “20–60 Hz” trực tiếp lên vùng hoặc thêm vạch/tên ở hai biên, giữ chuẩn hóa 100 Hz. | B · DSP | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA10 | `ANA_SIM01.png`, `ANA_SIM05.png` | Hai panel | Chỉ số ca thiếu bảng ánh xạ ngay trong ảnh. SIM01 hiện tick lẻ giữa ba ca rail; SIM05 dựa vào index và chu kỳ màu, khó biết tổ hợp offset/nhiệt/C khi in riêng. | Vừa | [QA10_sim01.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA10_sim01.png), [QA10_sim05.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA10_sim05.png) | SIM01 dùng rail VCC (V) trên trục. SIM05 dùng tick nguyên và caption giải mã hoặc bảng case đi kèm. | C · mô phỏng AFE | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA11 | `ANA_SIM04.png` | Hai panel | Nhiều gain/biên độ/tần số chồng nhau, thiếu legend truy vết ca. Nhãn “ADC AC” và đỉnh khoảng 2,4 V có thể bị đọc như ADC còn tuyến tính tới đó vì hình thiếu mốc full-scale. | Vừa | [QA11_sim04.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA11_sim04.png) | Đặt tên “điện áp vào mô hình ADC”, đánh dấu giới hạn danh định ±1,5 V ở ca 5 V theo SLES177B Hình 26 và ghi rõ gain/SPL/f cho ca vượt ngưỡng. Giữ các ca FAIL. | C · mô phỏng AFE | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA12 | `ANA_SIM04_047.png`, `ANA_SIM04_048.png` | Vùng đường đỏ | Hai nét đứt tạo dải settling ±10 mV gần như nhập thành một ở thang toàn hình, thiếu nhãn ngưỡng hoặc mốc đọc thời gian. | Vừa | [QA12_burst.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA12_burst.png), [QA12_charge.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA12_charge.png) | Gắn giá trị và mục đích của dải, thêm panel phóng gần điểm ổn định; giữ hình toàn biên độ. | C · mô phỏng AFE | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA13 | `ANA_SIM06.png`, `ANA_SIM07.png` | Panel trên, góc phải | Legend bán trong suốt đè lên waveform. SIM06 còn thiếu đơn vị điện dung ở legend của ảnh này; ảnh load step ghi F. | Thấp | [QA13_sim06.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA13_sim06.png), [QA13_sim07.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA13_sim07.png) | Đặt legend ngoài vùng dữ liệu và dùng nF/µF cho C. | C · mô phỏng AFE | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |
| QA14 | `budget.png` | Panel điện tử chuẩn hóa 100 Hz | Nét đứt −1 dB và trace xanh thiếu chú giải bổ sung ở panel dưới. Legend bốn gain ở panel trên khiến trace xanh dưới dễ bị hiểu là G=1. | Thấp | [QA14_budget.png](E:/PROJECTS/ong_nghe_dien_tu/runs/20261128T190959Z_V2_VISUAL_QA_review/crop/QA14_budget.png) | Gắn nhãn G=10 ở panel dưới theo source, chú thích tiêu chí tại 20 Hz và đánh dấu 20 Hz. | C · mô phỏng AFE | FIXED | `9a2d61a1e34437f10d8f28b86140f6240e584cb8` |

Owner lấy theo gói quản lý artifact. Hai điểm D sửa được ghi theo bản đã merge. [Handoff review D](../handoff/v2_w4-review-fix-d.md)

## Sổ kiểm đủ 26 tệp

Ký hiệu thư mục dùng trong bảng. **MAIN** = `hardware/schematic/main/`. **A1** = `hardware/schematic/cartridge_a1/`. **DSP** = `docs/design/dsp/`. **CAD** = `mechanical/`. **REF** = `mechanical/references/img/`. **SIM** = `simulation/ltspice/analog/evidence/`.

| Tệp | Trang/hình đã xem | Kết quả quan sát |
|---|---|---|
| MAIN/stethoscope_v1.pdf | 1 · Hệ thống | Dò dây giữa khối bằng chấm junction. Phân biệt J2/J_CART và nguồn lab. |
| MAIN/stethoscope_v1.pdf | 2 · Nguồn | J1/Q1/SW1/U2 theo cùng tuyến, ghi chú nguồn và PROVISIONAL nằm trong khung. |
| MAIN/stethoscope_v1.pdf | 3 · EN | RC và nút reset rõ; ghi chú D35 và FAIL ramp còn thấy đầy đủ. |
| MAIN/stethoscope_v1.pdf | 4 · ESP32-S3 | Dò cụm chân, MCLK và J4/J5. QA05. |
| MAIN/stethoscope_v1.pdf | 5 · INMP441 | J2 có dây L/R xuống GND, ghi chú breakout PROVISIONAL. |
| MAIN/stethoscope_v1.pdf | 6 · USB | Đọc được cặp D+/D−, CC, shield. Cụm ESD nối bằng nhãn, QA03. |
| MAIN/stethoscope_v1.pdf | 7 · VBAT | Cầu chia, tụ và ghi chú ngưỡng/settling nằm trong khung. |
| MAIN/stethoscope_v1.pdf | 8 · Điểm đo | Bảy TP tách riêng theo chức năng, mỗi TP có cổng phân cấp dễ dò. |
| MAIN/stethoscope_v1.pdf | 9 · Cartridge V2 | Tám chân, lab 5 V, TP8/TP9 và note một cartridge rõ. QA02. |
| A1/analog_v2.pdf | 1 · Giao diện và TP | J1, sheet con và TP hiện đủ. QA04. |
| A1/analog_v2.pdf | 2 · Mic/coupling | Nhìn rõ dấu NC OUT− và đường OUT+ qua C2, ghi chú footprint trong khung. |
| A1/analog_v2.pdf | 3 · Bias/gain | Dò được hồi tiếp, VMID/VBIAS và coupling, trừ vùng giáp lề phải QA01. |
| A1/analog_v2.pdf | 4 · PCM1808 | VINL/VINR, VREF, rail/clock và ba strap đọc được. Khoảng cách từ R9 đến khung nhỏ nhưng chữ nằm trong khung. |
| A1/mic-footprint.png | Ảnh 1 | Có vòng, ba pad và dấu pin 1. QA06. |
| DSP/ics40730_fig3.pdf | 1 | Trục Hz/dB và legend đầy đủ; vùng tần số thấp QA09. |
| DSP/ics40730_fig3.png | Ảnh 1 | Cùng nội dung PDF, QA09. |
| CAD/adapter_v2_ics40730_exploded.png | Ảnh 1 | Trình tự tách lớp, legend màu, hướng ra dây và PROVISIONAL đọc được. |
| CAD/adapter_v2_ics40730_section.png | Ảnh 1 | Trục mm, PROVISIONAL, hướng lỗ, dây và legend rõ; QA07. |
| CAD/adapter_v2_inmp441_exploded.png | Ảnh 1 | Legend phân biệt kẹp, gioăng, PCB, mic và XHP-8; PROVISIONAL hiện rõ. |
| CAD/adapter_v2_inmp441_section.png | Ảnh 1 | Trục mm, tên cảm biến, cổng âm và điểm lắp main rõ; QA07. |
| CAD/cross_section.png | Ảnh 1 | Trục mm/legend/PROVISIONAL đủ, QA08. |
| CAD/exploded_view.png | Ảnh 1 | Có tiêu đề, PROVISIONAL và legend. Vùng chừa dây dùng nét đứt dễ phân biệt. |
| REF/M01-diameters.png | Ảnh 1 | Tiêu đề “tham chiếu”, trục đường kính mm và nhãn từng thanh đủ. |
| REF/M02-case.png | Ảnh 1 | Ba mặt cắt có tọa độ và đơn vị mm. |
| REF/M02-lid.png | Ảnh 1 | Hai panel thấp theo hình học nắp; mỗi panel có trục mm và đường bao rõ. |
| REF/M03-tpu.png | Ảnh 1 | Ba mặt cắt có trục mm, đường bao đọc được. |
| SIM/ANA_SIM01.png | Ảnh 1 | Hai panel đủ trục và đơn vị V, QA10. |
| SIM/ANA_SIM02.png | Ảnh 1 | Gain/phase, trục Hz, dB/độ, legend bốn gain ở panel trên. |
| SIM/ANA_SIM03.png | Ảnh 1 | Output/input noise nV/√Hz, trục log và legend ba gain. |
| SIM/ANA_SIM04.png | Ảnh 1 | Panel cycles và peak theo Hz, QA11. |
| SIM/ANA_SIM04_047.png | Ảnh 1 | Trục s/V, burst thấy rõ; QA12. |
| SIM/ANA_SIM04_048.png | Ảnh 1 | Trục s/V và startup mô hình thấy rõ; QA12. |
| SIM/ANA_SIM05.png | Ảnh 1 | Hai panel đủ trục và đơn vị V, QA10. |
| SIM/ANA_SIM06.png | Ảnh 1 | Hai panel đủ trục ms/V, QA13. |
| SIM/ANA_SIM06_step.png | Ảnh 1 | Hai panel đủ trục µs/V, legend có đơn vị F, không đè lên đoạn đáp ứng chính. |
| SIM/ANA_SIM07.png | Ảnh 1 | Hai panel đủ trục cycles/Hz và V, QA13. |
| SIM/budget.png | Ảnh 1 | Có nhãn MODEL_SIM, gain điện tử và chuẩn hóa 100 Hz, QA14. |
