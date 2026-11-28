# Nguồn CAD cho FT-801 và INMP441

Các đường dẫn CAD trong bảng tính từ `E:/PROJECTS/ong_nghe_dien_tu/references/upstream/mech/`. Đọc các tệp dưới dạng dữ liệu tại commit đã khóa. SHA256 nhận diện nội dung tệp đã đọc.

| ID | Nguồn và attribution | Commit | Giấy phép và phạm vi dùng |
|---|---|---|---|
| M01 | ccteng · Stethogram, README ghi thiết kế attachment dựa trên GliaX Stethoscope | [a13cefb8d09e1cca9bb6cc5093f7140df04ecf08](https://github.com/ccteng/Stethogram/tree/a13cefb8d09e1cca9bb6cc5093f7140df04ecf08) | Repo tại commit này thiếu LICENSE. Theo chỉ định của người dùng, dùng và chỉnh hình học cho prototype nội bộ, ghi attribution. Hình học phát sinh lưu cục bộ dưới `mechanical/derived_local/`, đã có quy tắc trong `.gitignore`. |
| M02 | Fioscopeco · Fioscope 3D Print v1, dùng mic mini và ống silicone/vinyl ID 8 mm theo README | [6ac14b0f8c82d904bbc8e4d8c52574d4be721dfe](https://github.com/Fioscopeco/Fioscope_3d_print_v1/tree/6ac14b0f8c82d904bbc8e4d8c52574d4be721dfe) | [Apache-2.0](https://github.com/Fioscopeco/Fioscope_3d_print_v1/blob/6ac14b0f8c82d904bbc8e4d8c52574d4be721dfe/LICENSE). Khi phân phối bản CAD sửa, giữ thông báo áp dụng, kèm giấy phép và đánh dấu thay đổi. |
| M03 | Hxpnot1c · Digital-Stethoscope, © 2024 Abel Kulangara, Darragh Evanson, Nithin Ravi | [87e166cad1448f33b31070ce16ef5e1ef4e85d4f](https://github.com/Hxpnot1c/Digital-Stethoscope/tree/87e166cad1448f33b31070ce16ef5e1ef4e85d4f) | [MIT](https://github.com/Hxpnot1c/Digital-Stethoscope/blob/87e166cad1448f33b31070ce16ef5e1ef4e85d4f/LICENSE). Giữ thông báo bản quyền và giấy phép khi phân phối bản tái sử dụng. |
| M04 | INVESTEGATE · INMP441 Holder Mount Bracket Cap | [Thingiverse 6069614](https://www.thingiverse.com/thing:6069614), [trang của tác giả trên Thangs](https://thangs.com/designer/INVESTEGATE/3d-model/INMP441%20Digital%20Microphone%20Mic%20I2S%20MEMS%20Holder%20Mount%20Bracket%20Cap-988165) | BLOCKED. Trang gốc, trang files, ZIP và các API công khai được thử đều trả HTTP 403. Thangs hiện thông báo model có điều khoản hạn chế. Giấy phép cụ thể ở Thingiverse và nội dung CAD chưa xác minh. Nhờ người dùng tải thủ công và lưu kèm ảnh hoặc nội dung mục license từ trang gốc. |

| ID | Tệp nguồn | SHA256 |
|---|---|---|
| M01 | `Stethogram/Inline Mic Capped v4.step` | `fb3508d1c1f928bd3a166798744cd44ced5c40a6222a0902915ade07c7b7670c` |
| M01 | `Stethogram/Inline Mic Capped v4.stl` | `0814029c086ff508d421eac1e98a0db76597f882cf8042ba64d0ca3f535b456e` |
| M01 | `Stethogram/Inline Mic Capped v4.f3d` | `613d6740dd0fa487e680441ab33593d1fd43da3f02ef06fc38e711c282d4bf29` |
| M01 | `Stethogram/Mic Insert v3.step` | `4b2027fd87b2e1be624cf9ef24936e066bdff7eebb2b5e11423460d2208ef19a` |
| M01 | `Stethogram/Mic Insert v3.stl` | `e0b364dac5c62e7fdb854e23fc27846c5fa9ddcc09b7c619eebc243bff5d7a6b` |
| M01 | `Stethogram/Mic Insert v3.f3d` | `2991b6997c7a7affc8b165f10f98a83d55d7c423c8600f2ec6f10778c0239aa7` |
| M02 | `Fioscope_3d_print_v1/Microphone_case.stl` | `2bd92bb0171ebca368042139f62df74ad036184deaa26402408088467540a8bc` |
| M02 | `Fioscope_3d_print_v1/Microphone_lid.stl` | `3ba2daf89ef5121f83bdbe9a6092e13a03aa0a5b843da3f0cf73427966135b40` |
| M03 | `Digital-Stethoscope/3d_models/TPU_Stethoscope_Connection.stl` | `84da5360d55f44ca238339bc8e34407838181fb7e46972ce8825eb83af8dc370` |

F3D của M01 qua kiểm tra CRC ZIP và chứa BREP, dữ liệu thiết kế cùng preview. Preview thân cho thấy ổ ren cái và đầu ống, preview insert cho thấy ren đực và lỗ xuyên. Lịch sử chỉnh sửa Fusion chưa được mở, trạng thái PROVISIONAL. STEP thân chỉ có khai báo hình dạng gắn với placement, FreeCAD đọc ra shape rỗng. STEP insert mở được.

Ảnh trong `img/` gồm [biểu đồ số đo M01](img/M01-diameters.png), [mặt cắt vỏ M02](img/M02-case.png), [mặt cắt nắp M02](img/M02-lid.png) và [mặt cắt M03](img/M03-tpu.png). Mặt cắt và preview chính xác của M01 do [script](../tools/inspect_cad.py) ghi cục bộ vào `mechanical/derived_local/<tên-run>/`. [Phân tích lựa chọn và cách đo](../cad_reuse_analysis.md)

## M04 — Thingiverse thing:6069614 (người dùng tải tay, 2026-11-28)

INMP441 Digital Microphone Mic I2S MEMS Holder Mount Bracket Cap — tác giả Thingiverse **INVESTEGATE**, https://www.thingiverse.com/thing:6069614. Giấy phép **CC BY-NC-SA** (ghi nguồn, phi thương mại, chia sẻ tương tự). File local: `references/upstream/mech/thingiverse_6069614/files/mic-holder-inmp441.stl` (không commit). Đo bằng FreeCAD 1.1.4: hộp bao 17,4 × 17,4 × 5,4 mm, mesh kín, thể tích 592 mm³ — vòng ôm breakout INMP441 tròn, có khe dây; tác giả gợi ý cố định bằng keo nóng. Dùng làm tham chiếu kích thước breakout (PROVISIONAL, chưa đo mẫu thật); bản chỉnh sửa phải giữ CC BY-NC-SA.
