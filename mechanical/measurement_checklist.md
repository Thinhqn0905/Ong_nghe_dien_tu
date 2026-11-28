# Checklist G0 adapter V2 · PENDING_HARDWARE

Mỗi dòng ghi ID mẫu/lô, nguồn hoặc người đo, dụng cụ và độ phân giải, ảnh có thước, min/max qua ít nhất ba lần đo hoặc ba mẫu nếu có, số thực tế và trạng thái. Đánh dấu +Y về phía tai giữ dây, X qua hai gối, Z dọc đường âm. Lấy tâm lỗ âm tại mặt dưới PCB làm gốc X/Y. Chụp hai mặt PCB có nhãn, ảnh cạnh có chiều dày và ảnh đối diện thẳng trục lỗ. Giữ phiếu nguồn mẫu/MPN và bản vẽ có revision.

| ID | Kiểm trên mẫu | Giá trị/tham chiếu | Điều kiện qua G0 |
|---|---|---|---|
| M0-01 | Mã FT-801/No.801C, hai mặt và hướng shaft khi diaphragm mở. OD đỉnh/chân gờ, ID, vai và độ ngập | FT-801 tr. 1: Bell Ø30, mặt diaphragm Ø47, màng Ø44 mm. OD shaft chờ đo | Ảnh hướng trục/điểm đánh dấu, ID/OD/độ ngập theo hai phương |
| M0-02 | Ống Y-05 đoạn thẳng: ID bằng chốt trơn, OD hai phương, thành, ôvan. Shore A trên mẫu phẳng hợp lệ hoặc ghi tải/độ bóp thực. Đánh dấu độ ngập hai đầu | ID Ø4 mm và 600 mm cho cả ống hãng. Barb V1 Ø5 mm ở đỉnh là PROVISIONAL | Mẫu ống cùng lô, giữ được trên barb, không gập/rạn/trượt, chiều dài tự do 15/30/60 mm ghi riêng chiều dài cắt |
| M0-03 | HS1271V: biên PCB, khuyết/biên chống xoay, dày, lỗ âm Ø và tâm so với mốc cạnh. Chân hàn nhô dưới PCB, linh kiện hai mặt, hướng và bao đầu cắm của cả hai hàng chân | Bao Ø14 × 1,6 mm và lỗ Ø0,8 mm là PROVISIONAL. DS-INMP441-00 tr. 17 Hình 14, 15: port Ø0,25 mm, PCB khuyến nghị Ø0,5–1 mm | Đo pin map/continuity, xác minh C 100 nF, R SD 100 kΩ và nhận dạng L/R. Chụp góc lắp phích/dây |
| M0-04 | ICS-40730: MPN, lô/dấu pin 1, hướng package và lỗ PCB theo mặt lắp, ảnh trước/sau reflow | DS-000139 Rev 1.1 tr. 6 Hình 2/Bảng 4. Tr. 11 Hình 8, 9. Tr. 12 hướng dẫn. Tr. 13 Hình 10, 11. Body danh nghĩa 4,72 × 3,76 × 3,50 mm, port Ø1,5 mm | Carrier đã lắp với lỗ âm thông, không bẩn/solder paste chắn, có ảnh và xác nhận continuity VDD/GND/OUTPUT± |
| M0-05 | Carrier analog: dài/rộng/dày, Ø lỗ xuyên và tọa độ hai mặt, đồng tâm lỗ với package, độ phẳng vùng ép. Linh kiện, phích cắm, pad hàn nhô và dây | Bao 14 × 16 × 1,6 mm là PROVISIONAL. Lỗ Ø2 mm là khuyến nghị hãng, kích thước thật chờ đo | Kỹ sư xác nhận vùng đặt gối/kẹp, vị trí lỗ, hướng dây và lớp phủ. Ghi mép trống hai mặt, mặt kín không vướng via, pad hoặc gờ |
| M0-06 | Gioăng: vật liệu, ID/OD tự do và sau nén, dày tại ≥3 điểm, đo hình chiếu vòng tiếp xúc 360°, nén và hồi phục qua ≥3 lượt | CAD ID/OD Ø2,8/5,4 mm, dày 1,25 → 1,00 mm (20%) là PROVISIONAL | Sau ép vẫn thông lỗ. Kiểm độ kín, độ phẳng mặt, biến dạng PCB và lệch tâm đo ở hai giao diện. Ngân sách danh nghĩa 0,20 mm mỗi giao diện |
| M0-07 | Thân/gá: lỗ âm, hốc và trục, cao độ gối cứng, lỗ vít/vòng đệm, chênh cao giữa kẹp và PCB. Đo khe nhỏ nhất tại đầu +Y và cao độ bậc đáy khe, bề rộng tai, tâm và Ø lỗ dây rút | PROVISIONAL: vít X ±14 mm, vít +X lệch Y +2 mm. `ConnectorW` 7 mm, `ConnectorSill` 1,2 mm, `TabW` 15 mm, `TieX` ±5 mm, `TieY` +16 mm, `TieHole` Ø3 mm | Vít xuyên tự do, PCB không lắc/cong. Đánh dấu HS1271V chống xoay. Ghi khoảng hở nhỏ nhất giữa bó dây, mép khe và phần cứng M3 sau lắp |
| M0-08 | Lắp khô ≥3 lần với mỗi cartridge và 3 chiều dài: thông lỗ, rò thô có đối chứng, giữ ống, độ ngập, tháo dây và hướng mode | Xem [lắp V2](assembly_guide.md) và [protocol A/B](acoustic_test_protocol.md) | Ghi sự cố/lần lặp, giữ raw/ảnh và chuyển kết quả cho coordinator trước khi sửa CAD |
| M0-09 | J_CART trên main: xác nhận mã XHP-8/B8B-XH-A(LF)(SN), pin 1, bước và độ phủ 8 chân. Đo bao housing gồm gờ, bao header, chiều cao đã ghép, hành trình cắm/rút và vùng ngón tay hoặc dụng cụ. Ghi hình nhìn từ hai mặt ghép và ảnh cạnh | JST XH tr. 1–2, 4–5: bước 2,50 mm, span 17,5 mm, bao 22,3 × 5,7 × (7,5 + 0,25) mm và 22,4 × 5,75 × 7 mm, cao lắp 9,8 mm. `MainY` 41 mm, `UnplugTravel` 8 mm là giả định khảo sát | Hướng gờ/pin 1 khớp, cắm tới vị trí giữ, rút hết hành trình ngoài gá khi đã tắt nguồn. Đo chỗ hở nhỏ nhất tới tai, kẹp, vít, vỏ và linh kiện main. [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) |
| M0-10 | Bó dây từng cartridge: đo OD cách điện, bao lớn nhất theo X/Z tại khe, bao khi có bọc/co nhiệt, bán kính uốn tại khe và sau housing, chiều dài điện, độ chùng và bao khi thao tác. Đánh dấu bó hai phía tai rồi thử kéo theo tải đã thống nhất, ghi lực và độ trượt | JST XH tr. 3: SXH-001T-P0.6 nhận OD cách điện 0,9–1,9 mm. Giả định CAD OD 1,5 mm, digital 6 sợi 4,5 × 3 mm, analog 8 sợi 6 × 3 mm. ICD đề xuất mẫu 50 mm và giới hạn khảo sát ban đầu 100 mm | Bó đi qua khe +Y, không ép cổng âm/gioăng, không cấn kẹp/vít, giữ lực tại tai qua ít nhất 3 lượt lắp. Kiểm continuity và hốc bỏ trống 7–8 của digital trước cấp điện. [ICD](../hardware/handoff/08_pin_map_icd.md) |

**Phiếu mỗi dòng** · ID hạng mục ___ · ID mẫu/lô ___ · Dụng cụ/độ phân giải ___ · Giá trị và đơn vị ___ · Ảnh/trace + SHA256 ___ · Điều kiện ___ · Trạng thái ___.

---

﻿# Đo đầu ống Y‑05 và breakout trước khi chỉnh adapter V1

Ghi ngày, người đo, mã FT‑801, lô ống, serial/ảnh hai mặt PCB HS1271V, dụng cụ, độ phân giải, ảnh mốc và nhiệt độ. Với mỗi kích thước, lưu từng số đọc, min–max và độ bất định. Các kích thước dựng thử trong [Spreadsheet FreeCAD](adapter_v1.FCStd) ở trạng thái **PROVISIONAL**. Ô thiếu số đo ghi **BLOCKED**.

## PVC nguyên bản và đầu nghe

| Mục | Cách đo, dụng cụ và số lần | Cập nhật |
|---|---|---|
| ☐ Phiên bản, đoạn cắt | Xác nhận FT‑801/Y‑05. Giữ ống gốc trên shaft, lấy đoạn thử từ phần thẳng trước nhánh Y của ống/phụ tùng Y‑05. Nếu chỉ có một bộ, dùng đoạn Y‑05 dự phòng cho khảo sát nhiều chiều dài hoặc chốt kế hoạch cắt trước khi cắt. Cắt vuông, xem mặt cắt bằng kính lúp. | Ảnh, lô, mốc đầu cắm và nhánh Y. |
| ☐ ID | Dùng chốt trơn GO/NO-GO theo bước khoảng 0,05 mm, đưa vào nhẹ, không nong PVC. Ở ít nhất 3 đầu cắt cùng lô, chụp mặt cắt có thước chuẩn, đo hai trục vuông góc để phát hiện oval; ghi riêng ID mỗi đầu lắp. | `TubeFitId`; giá trị 4 mm trong tài liệu là danh nghĩa. |
| ☐ OD và thành | Thước cặp lực nhẹ, 2 trục tại đầu cắt và ở khoảng ngập barb, lặp 3 lần mỗi vị trí trên mỗi mẫu. Đối chiếu ảnh, ước lượng bề dày từ (OD−ID)/2 cùng phương. | `TubeOd`, cỡ kẹp, kiểm thành và gập. |
| ☐ Độ cứng và lực lắp | Shore A nếu có mẫu phẳng cùng vật liệu đạt yêu cầu của dụng cụ, đo ≥5 điểm. Nếu chỉ có ống cong, dùng lực kế và hai bản ép phẳng: ghi lực tại mức bóp đường kính ngoài đã định trước, khoảng hồi phục sau nhả và nhiệt độ, ≥3 mẫu cùng lô. Ghi số đọc theo N và mm, giữ mã phép đo để so giữa lô. Đo lực cắm/rút và trạng thái sau 3 chu kỳ thử trên coupon. | Chọn `TipRelief`, `BarbInterference` và lực kẹp theo ma trận coupon; ô độ cứng của Spreadsheet để chờ đo. |
| ☐ Độ ngập, uốn và chế độ mặt nghe | Đánh dấu độ ngập ống trên các đầu cắm bằng thước mm, 3 lần lắp; đo đoạn tự do giữa hai miệng cắm hiệu dụng và bán kính uốn. Kiểm mặt diaphragm đang thông khi khóa xoay; chụp vị trí shaft, mặt nghe và tuyến ống. | `BarbLength`, chiều dài cắt thực = chiều dài tự do + độ ngập hai đầu. |

## Breakout INMP441

Đặt mặt có lỗ PCB hướng xuống về thân, mặt linh kiện hướng +Z. Chọn +Y về phía tai giảm căng dây, hai khuyết đối diện theo X. Dùng ảnh có thước chuẩn để khớp đường tròn theo vành lành. Từ tiếp tuyến −X và −Y của đường tròn đó, đo `PortX` và `PortY` tới tâm lỗ, theo hình chiếu nhìn từ +Z. Ảnh chụp phía lỗ từ −Z phải quy đổi chiều trước khi nhập. CAD đặt tâm lỗ tại X=Y=0.

| Mục | Cách đo, dụng cụ và số lần | Cập nhật |
|---|---|---|
| ☐ Biên dạng PCB | Thước cặp và ảnh có thước chuẩn, 3 lần mỗi trục trên mỗi board. Đo đường kính ở vành nguyên, bề dày, độ phẳng, hai khuyết gồm bán kính, tọa độ tâm và độ lệch trục. Nếu có 2–3 mẫu, ghi từng mẫu. | `PCBWidth` (đường kính), `PCBT`, `NotchR/Out/Y`, `SideClear`; đánh dấu vùng gối/kẹp trống. Sửa hình gá nếu hai khuyết thật bất đối xứng. |
| ☐ Lỗ âm PCB và mặt kín | Ảnh phóng đại có chuẩn mm, 3 ảnh lấy nét độc lập; đo X/Y và đường kính theo 2 phương. Soi từ hai hướng để xác nhận lỗ mic và lỗ PCB thông, phân biệt lỗ chân header. Ghi vùng phẳng 360° quanh cổng, thiếc/sơn/gờ trong vùng gioăng và lệch tâm. | `PortX`, `PortY`, `PCBPort`, `AlignMargin`, `GasketId/Od`; chụp ảnh vết ép vòng. DS‑INMP441‑00 Rev. 1.1 tr. 17 ghi Ø0,25 mm cho lỗ package và khuyến nghị Ø0,5–1 mm cho lỗ PCB (Fig. 14 và đoạn PCB DESIGN). |
| ☐ Linh kiện và thiếc hai mặt | Thước đo cao hoặc ảnh cạnh có chuẩn, 3 lần tại vị trí cao nhất từng mặt. Lập bản đồ X/Y mặt dưới và hai mép. Đặt PCB trên hai cữ và soi kẽ hở ở thiếc, linh kiện và phần dây qua cạnh. | `UnderBoardH`, `BoardGap`, `ChipW/L/H/Dx`, `EdgeContact`, `SideRailLength`. Nếu bao nhô nằm ngay trên gối/cữ hoặc gioăng, sửa hình gá theo bản đồ trước khi lắp. |
| ☐ Chân, connector và dây | Ảnh 2 mặt có thước chuẩn và thước cặp. Đo 3 lần bước chân liền kề, khoảng hai tâm chân ngoài cùng từng hàng, độ cao chân bao gồm thiếc, tọa độ hai hàng từ tâm đường tròn, vùng cắm/rút và bán kính uốn dây. Ghi tối đa khi lắp và khi thao tác. | `PinPitch`, `PinSpan`, `HeaderOffset/Depth`, `WireX/W/H/Reach`, `CableTabW/L`, `TiePitch/Hole`. Mô hình giả định hai hàng đối xứng theo Y. |
| ☐ Gioăng, vít và các kích thước in | Đo 3 lần độ dày tự do, độ dày ép tới cữ, ID/OD khi nén và vết vòng. Đo OD vòng đệm/ê-cu, thử vít qua lỗ và quan sát mỏ kẹp tỳ mép trước khi cấp nguồn. Đo lòng barb và độ phẳng mặt kín trên 3 coupon. | `GasketFreeT`, `GasketId/Od`, `GasketPocketDepth/Clear`, `ScrewClear`, `WasherOd`; lưu ảnh đối sáng sau lắp. |

Đưa min/max và sai số vào chọn mẫu `--set`; chạy lại kiểm CAD khi có số đo. Nếu biên port chạm gioăng, PCB cong hoặc ống gập, sửa tham số/hình học và đo lại trước khi lên phantom.
