# 11 · Đầu nối và khe dây cartridge

**Phiên bản** V2 draft 2 · **Owner** w2-icd / Codex-E · **Đầu vào** ICD 08, w1-mech, JST XH · **Điểm mở** G0, routing dây, lực giữ và mẫu đầu nối · **Ngày** 2026-11-29

**PROVISIONAL · DESIGN_ASSUMPTION.** Header JST B8B-XH-A top entry rộng 22,4 mm theo trục hàng chân, housing XHP-8 rộng 22,3 mm, chiều cao lắp danh nghĩa XH 9,8 mm trên PCB main (chưa tính đoạn dây uốn). Khe `ConnectorW` trong CAD w1-mech là 7 mm. Bố trí J_CART trên main ngoài vùng gá âm, đưa **bó dây** cartridge qua khe theo hướng nhấc kẹp, bấm cos/lắp housing sau khi luồn nếu cần. Đầu cắm phải thao tác được từ phía main và nằm ngoài khe. [JST XH, tr. 1, 4–5](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) · [Tham số CAD](../../mechanical/adapter_v2_build.py) · [ICD 08](08_pin_map_icd.md)

Khi lắp mẫu G0, đo mặt cắt bó dây có cos/bọc và bán kính uốn thực, clearance theo hướng cắm/rút, khoảng giữ tới vít, mức ép mép khe và độ lặp sau thay cartridge. Cố định bó tại tai giữ dây để lực kéo tránh mối hàn hoặc thân mic. Giữ bó dây ngoài đường âm và mặt ép gioăng. Ghi ảnh hướng pin 1, chiều dài dây điện và khoảng hở riêng cho từng cartridge. Nếu vỏ kín buộc phích đi xuyên khe, đo envelope và cập nhật gá/khe sau G0. [Checklist G0](../../mechanical/measurement_checklist.md) · [Lắp gá](../../mechanical/assembly_guide.md) · [Handoff CAD V2](../../reports/handoff/v2_w1-mech.md)
