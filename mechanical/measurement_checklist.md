# Đo đầu ống Y‑05 và breakout trước khi chỉnh adapter V1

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
