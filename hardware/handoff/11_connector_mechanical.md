# 11 · Đầu nối và khe dây cartridge

## V3 dual — hai bó dây riêng

**CONDITIONAL_ELECTRICAL · PROVISIONAL**, main source hiện hành sửa cùng project theo D-V3M-06. J2 là **B6B-XH-A(LF)(SN)** + XHP-6; J7 giữ **B8B-XH-A(LF)(SN)** + XHP-8. Cùng terminal SXH-001T-P0.6/AWG26; XH pitch **2,50 mm**, không phải header trần2,54 mm cũ. J2 digital sáu đường theo [ICD08 V3](08_pin_map_icd.md); J7 analog tám đường **1:1** với A1.J1. Hai vỏ khác số hốc, nhãn `V3 J_DIG 6P / 3V3` và `V3 J_ANA 8P / 5V PIN8`, đánh dấu pin1 theo No.1 circuit, kiểm continuity vì mặt ghép nhìn đối diện phản chiếu. Cấm ép phích6P vào8P/gọt vỏ.

| Bao hãng (DATASHEET) | XH6P digital | XH8P analog |
|---|---:|---:|
| Rộng thân header | 17,4 mm | 22,4 mm |
| Rộng housing | 17,3 mm | 22,3 mm |
| Sâu header / housing | 5,75 / 5,7 mm | 5,75 / 5,7 mm |
| Cao ghép danh định trên PCB | 9,8 mm | 9,8 mm |

[JST eXH tr.1,3–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf). Đây là bao connector; phần dây uốn/giãn rút và dung sai mẫu chưa đo. Bố trí **hai lối dây, hai strain relief** riêng ngoài buồng âm, không dồn14 dây vào khe7 mm V2. Hai phích nằm ngoài gá âm, thao tác rút độc lập, không kéo mối hàn/mic, không đè mặt gioăng hoặc cản xoay FT-801. Khe7 mm bên dưới chỉ là legacy một bó; không chứng minh đủ cho B.

G0 phải đo mặt cắt từng bó/cos/bọc, bán kính uốn, khoảng thao tác cắm/rút, lực giữ/cắm nhầm, hướng pin1 và khoảng anten/vít với cả hai dây lắp đồng thời. Các số clearance chưa có → **PENDING_HARDWARE**, không điền nominal thành measured. Giữ hai mic dùng chung bộ A/B, không nhân đôi A1. Lắp nguội, cấm harness Y và nối SD/DOUT; main V2 vẫn cấm J2+J7 đồng thời. MPN/nguồn mua exact còn PENDING_PROCUREMENT; listing generic “XH2.54” không chứng minh JST. Chưa chốt full enclosure/main outline hoặc đặt hàng/in.

## V2 legacy — một bó dây

**Phiên bản** V2 draft 2 · **Owner** w2-icd / Codex-E · **Đầu vào** ICD 08, w1-mech, JST XH · **Điểm mở** G0, routing dây, lực giữ và mẫu đầu nối · **Ngày** 2026-11-29

**PROVISIONAL · DESIGN_ASSUMPTION.** Header JST B8B-XH-A top entry rộng 22,4 mm theo trục hàng chân, housing XHP-8 rộng 22,3 mm, chiều cao lắp danh nghĩa XH 9,8 mm trên PCB main (chưa tính đoạn dây uốn). Khe `ConnectorW` trong CAD w1-mech là 7 mm. Bố trí J_CART trên main ngoài vùng gá âm, đưa **bó dây** cartridge qua khe theo hướng nhấc kẹp, bấm cos/lắp housing sau khi luồn nếu cần. Đầu cắm phải thao tác được từ phía main và nằm ngoài khe. [JST XH, tr. 1, 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [Tham số CAD](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/adapter_v2_build.py) · [ICD 08](08_pin_map_icd.md)

Khi lắp mẫu G0, đo mặt cắt bó dây có cos/bọc và bán kính uốn thực, clearance theo hướng cắm/rút, khoảng giữ tới vít, mức ép mép khe và độ lặp sau thay cartridge. Cố định bó tại tai giữ dây để lực kéo tránh mối hàn hoặc thân mic. Giữ bó dây ngoài đường âm và mặt ép gioăng. Ghi ảnh hướng pin 1, chiều dài dây điện và khoảng hở riêng cho từng cartridge. Nếu vỏ kín buộc phích đi xuyên khe, đo envelope và cập nhật gá/khe sau G0. [Checklist G0](../../mechanical/measurement_checklist.md) · [Lắp gá](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/assembly_guide.md) · [Handoff CAD V2](../../reports/handoff/v2_w1-mech.md)

## Phân biệt đầu nguồn main

| Đầu nối | Circuit 1 | Circuit 2 | Nhãn đề xuất trên PCB và hai đầu dây |
|---|---|---|---|
| MAIN.J1 | BAT_RAW (+ pack 3×AA) | GND | AA |
| MAIN.J6 | +5,00 V từ CH2 giới hạn 30 mA theo FT-2R | GND | 5 V LAB |

Hai vị trí hiện dùng cùng header JST `B2B-XH-A(LF)(SN)`. Hướng cắm của XH cố định cực tính cho từng cổng, hai đầu dây 2P vẫn có thể cắm chéo. Đề xuất màu dây phân biệt và nhãn như bảng. Kỹ sư đánh giá giắc khác họ hoặc khác số chân nếu cần chống cắm chéo bằng cơ khí, rồi duyệt với bao lắp và lộ trình fixture. [JST XH tr. 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [CR15](14_OPEN_ISSUES.md)
