# Source schematic KiCad V1

Mở `stethoscope_v1.kicad_pro` bằng KiCad 10. Project gồm sheet gốc và 7 sheet con: nguồn, reset, ESP32-S3, mic, USB/nạp, đo pin, test point. Các global label cùng tên tạo kết nối xuyên sheet; netlist và ERC là đầu ra kiểm tra kết nối. Bản vẽ dừng trước PCB.

## Tái tạo và kiểm tra

```powershell
python hardware/schematic/stethoscope_v1/generate.py
kicad-cli sch erc hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o erc.rpt
kicad-cli sch export pdf hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o stethoscope_v1.pdf
kicad-cli sch export netlist hardware/schematic/stethoscope_v1/stethoscope_v1.kicad_sch -o stethoscope_v1.net
python hardware/schematic/stethoscope_v1/check_netlist.py stethoscope_v1.net
```

Đặt output vào run mới theo `docs/02_output_contract.md`; ví dụ trên chỉ biểu diễn cú pháp. `generate.py` lấy `Device:R/C`, `Switch:SW_Push`, `Connector:TestPoint` và `RF_Module:ESP32-S3-WROOM-1` từ bộ thư viện cài cùng KiCad 10, rồi nhúng bản sao vào `.kicad_sch`. Ký hiệu IC thiếu hoặc cần pinout cố định nằm trong `lib/Stetho.kicad_sym`. Đường dẫn thư viện chuẩn được khai báo ở `sym-lib-table`.

## Điểm cần review trước khi vẽ PCB

- U4 INMP441 IC trần là DNP; J2 breakout được dùng cho baseline. Thứ tự chân J2 chỉ là đề xuất, phải đối chiếu module mua được. C6 tụ EN là DNP mặc định.
- SW1 phải là loại AA–OFF–USB, break-before-make. MPN, bảo vệ đầu pin/USB, chống backfeed, USB ESD, connector và shield chưa chốt. Giá trị linh kiện ghi PROVISIONAL trong field `Note`/`MPN` nếu chưa xác minh.
- Mốc VIN ≥ 3,8 V, cảnh báo 3,9 V, dừng thu 3,8 V và nhiệt AP2112 vẫn cần SIM05 Rev.B và T01. ERC chỉ là TOOL_CHECK; không xác nhận phần cứng.
- Pad 4/5/6 của WROOM là GPIO4/5/6 theo firmware; pad 13/14 là USB D−/D+; pad 39 là ADC1_CH0. IO0/3/45/46 là strap; IO35–37 của N8R8 dùng cho PSRAM.
- Footprint trong field chỉ là đề xuất. Kỹ sư phần cứng cần xác minh package và vị trí anten, decoupling, trở kháng USB, tải nguồn, cơ khí và đo trên mẫu trước release.

Nguồn pinout: ESP32-S3-WROOM-1 datasheet v1.8 tr.11–13; INMP441 DS-INMP441-00 Rev1.1 tr.8; AP2112 datasheet tr.2; TLV803E SLVSES2J tr.4/26. KiCad standard symbols từ bản cài 10.0.8, [giấy phép thư viện CC-BY-SA 4.0 kèm ngoại lệ](https://www.kicad.org/libraries/license/); xem hash, đường dẫn và run trong `reports/handoff/wave3_schematic-src.md`.
