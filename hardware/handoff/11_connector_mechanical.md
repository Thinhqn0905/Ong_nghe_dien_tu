# 11 · Đầu nối và khe dây cartridge

## Hai bó dây riêng

**CONDITIONAL_ELECTRICAL · PROVISIONAL**, hai đầu nối trên một main theo D-V3M-06. J2 là **B6B-XH-A(LF)(SN)** + XHP-6; J7 giữ **B8B-XH-A(LF)(SN)** + XHP-8. Cùng terminal SXH-001T-P0.6/AWG26; XH pitch **2,50 mm**. J2 digital sáu đường theo [ICD08 V3](08_pin_map_icd.md); J7 analog tám đường **1:1** với A1.J1. Hai vỏ khác số hốc, nhãn `V3 J_DIG 6P / 3V3` và `V3 J_ANA 8P / 5V PIN8`, đánh dấu pin1 theo No.1 circuit, kiểm continuity vì mặt ghép nhìn đối diện phản chiếu. Cấm ép phích 6P vào 8P/gọt vỏ.

| Bao hãng (DATASHEET) | XH6P digital | XH8P analog |
|---|---:|---:|
| Rộng thân header | 17,4 mm | 22,4 mm |
| Rộng housing | 17,3 mm | 22,3 mm |
| Sâu header / housing | 5,75 / 5,7 mm | 5,75 / 5,7 mm |
| Cao ghép danh định trên PCB | 9,8 mm | 9,8 mm |

[JST eXH tr.1,3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf). Đây là bao connector; phần dây uốn/giãn rút và dung sai mẫu chưa đo. Bố trí **hai lối dây, hai strain relief** riêng ngoài buồng âm, kiểm riêng bao dây của cả 14 đường khi lắp B2. Hai phích nằm ngoài gá âm, thao tác rút độc lập, không kéo mối hàn/mic, không đè mặt gioăng hoặc cản xoay FT-801. Bao dây và khoảng rút phích ở B2 còn PENDING_HARDWARE. [Giao diện adapter](../../mechanical/adapter/interface_control.md)

G0 phải đo mặt cắt từng bó/cos/bọc, bán kính uốn, khoảng thao tác cắm/rút, lực giữ/cắm nhầm, hướng pin1 và khoảng anten/vít với cả hai dây lắp đồng thời. Các số clearance chưa có → **PENDING_HARDWARE**, không điền nominal thành measured. Giữ hai mic dùng chung bộ A/B, không nhân đôi A1. Lắp nguội, cấm harness Y và nối SD/DOUT. MPN/nguồn mua exact còn PENDING_PROCUREMENT; listing generic “XH2.54” không chứng minh JST. Main outline và bao A1 chờ kỹ sư; đo và kiểm fit ở G0. [Phiếu G0](../../mechanical/adapter/measurement_guide.md)

## Phân biệt đầu nguồn main

| Đầu nối | Circuit 1 | Circuit 2 | Nhãn đề xuất trên PCB và hai đầu dây |
|---|---|---|---|
| MAIN.J1 | BAT_RAW (+ pack 3×AA) | GND | AA |
| MAIN.J6 | +5,00 V từ CH2 giới hạn 30 mA theo FT-2R | GND | 5 V LAB |

Hai vị trí hiện dùng cùng header JST `B2B-XH-A(LF)(SN)`. Hướng cắm của XH cố định cực tính cho từng cổng, hai đầu dây 2P vẫn có thể cắm chéo. Đề xuất màu dây phân biệt và nhãn như bảng. Kỹ sư đánh giá giắc khác họ hoặc khác số chân nếu cần chống cắm chéo bằng cơ khí, rồi duyệt với bao lắp và lộ trình fixture. [JST XH tr. 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [CR15](14_OPEN_ISSUES.md)
