# Bàn giao cơ khí · adapter FT-801 (in 3D)

**Trạng thái:** CAD `CAD_PREVIEW_READY` (kiểm bằng phần mềm). Chưa có số đo mẫu thật (G0 `PENDING_HARDWARE`), chưa in coupon (`PENDING_COUPON`). **Chưa được in bộ hoàn chỉnh để dùng.** Làm theo thứ tự ở mục 4. Mọi kích thước là mm và `PROVISIONAL` cho đến khi G0 và coupon xác nhận.

Người nhận: người in 3D / gia công cơ khí. Không cần đọc phần điện, trừ khoảng hở dây ở mục 2.

## 1. Sản phẩm là gì

Adapter nối ống PVC của ống nghe **ALPK2 FT-801** (giữ nguyên đầu nghe) tới mic MEMS cổng đáy, để thu âm tim/phổi. Đúng **01 INMP441** (mạch Hshop HS1271V) và **01 ICS-40730** (carrier hàn riêng) dùng chung cho ba cấu hình lắp thay thế nhau:

| Cấu hình | Chi tiết in | Mic |
|---|---|---|
| A-D | `common_inlet` + `single_top` + `digital_mount` | INMP441 |
| A-A | `common_inlet` + `single_top` + `analog_mount` | ICS-40730 |
| B | `common_inlet` + `dual_manifold_B2` + `digital_mount` + `analog_mount` | cả hai |

![Ba cấu hình](adapter/drawings/slides/b2_assembly.png)

Hình: [A-D](adapter/drawings/slides/ad_assembly.png) · [A-A](adapter/drawings/slides/aa_assembly.png) · [B2 tách lớp](adapter/drawings/slides/b2_exploded.png) · [mặt cắt B2](adapter/drawings/slides/b2_section.png) · [kích thước B2](adapter/drawings/slides/b2_dimensions.png)

## 2. Yêu cầu

| ID | Yêu cầu | Giá trị / tiêu chí | Nguồn | Kiểm bằng |
|---|---|---|---|---|
| RM-01 | Barb cắm kín vào ống PVC FT-801, không nong, không tuột khi kéo nhẹ | Ống ID 4 mm danh nghĩa; barb tip/peak/root Ø3,85/5,0/4,0 | IFU FT-801 tr.1; `parameters.csv` | Coupon barb + đo ống (M0-02) |
| RM-02 | Đường âm thông, không sợi nhựa/support trong lỗ | Bore Ø2,05 (ứng viên), đối chứng Ø2,60 | D-V3M-11, [print spec](adapter/print_specification.md) | Soi, pin GO/NO-GO |
| RM-03 | Thành barb in được bằng nozzle 0,4 mm | Thành mỏng nhất 0,900 mm (Ø2,05) ≥ 2 line 0,42 mm | print spec | Preview slicer + cắt coupon |
| RM-04 | Kín khí từng cổng mic | Không rò thô; lỗ rò ~Ø0,2 mm đã làm mất ~10 dB ở 20 Hz (mô hình) | [Âm học](adapter/acoustic_model/README.md) | Thử rò từng cổng ([protocol](acoustic_test_protocol.md)) |
| RM-05 | Gioăng nén đúng | Nén 15–25% (thiết kế 16,3–23,6%); silicone tấm dày tự do 1,25 → ép 1,00 | `parameters.csv`, D-V3M-11 | Đo dày trước/sau ép, ≥3 lượt |
| RM-06 | Lỗ âm mic thẳng tâm cổng, gioăng không che lỗ | Biên căn tâm cổng analog còn +0,020 mm | [ICD cơ khí](adapter/interface_control.md) | Đo carrier thật (M0-03/05) |
| RM-07 | Kẹp giữ PCB, không ép lên mic/thiếc, không cong PCB | Vít M2.5 vào lỗ pilot in sẵn (ứng viên) | interface_control | Coupon seat/clamp, mô-men |
| RM-08 | B2 hai nhánh cân bằng, ít khí thừa | Rãnh 2,15 × 1,45; hai cổng cách tâm ±12,25 | D-V3M-11 | Đo coupon kênh B2 |
| RM-09 | Ống PVC tự do ngắn | ≤ 30 mm, mục tiêu ~15 mm (đề xuất) | Âm học | Đo khi lắp |
| RM-10 | Hai bó dây ra riêng, có chỗ giảm căng, rút giắc được | JST XHP-6 (INMP441) và XHP-8 (analog), không gộp một khe | [ICD điện](../docs/design/electrical/dual_icd.md) | Lắp thử M0-10 |
| RM-11 | Vật liệu | PETG cho chi tiết thật; PLA chỉ để xem dáng; gioăng silicone mua sẵn | print spec | — |
| RM-12 | Không đổi đầu nghe, không dán keo chắn lỗ âm | — | Spec §5 | Soi khi lắp |

## 2b. Môi trường chạy source

Chỉ cần khi muốn sửa kích thước và dựng lại STL. Người chỉ in thì dùng file có sẵn ở mục 3.

| Phần mềm | Phiên bản đã kiểm | Dùng cho | Cài |
|---|---|---|---|
| Windows 10/11 + PowerShell 5.1 | — | Chạy lệnh | Có sẵn |
| Git | bất kỳ | Lấy nhánh `mechanical` | https://git-scm.com |
| FreeCAD | **1.1.4** (Python kèm 3.11) | Dựng B-rep, xuất STEP/STL/FCStd, kiểm độc lập | https://www.freecad.org/downloads.php — cài mặc định vào `%LOCALAPPDATA%/Programs/FreeCAD 1.1/` |
| Python | **3.10** | Render hình, mô hình âm học | https://www.python.org (chọn "Add to PATH"; lệnh `py -3.10`) |
| Thư viện Python | numpy 2.0.2, scipy 1.15.3, matplotlib 3.10.8 | Render, âm học | `py -3.10 -m pip install -r mechanical/requirements.txt` |
| MATLAB R2025a | tùy chọn | Đối chiếu âm học (`xcheck_tl.m`) | Không bắt buộc |
| Slicer (PrusaSlicer/Cura/Bambu Studio) | bất kỳ | Xem đường đùn, xuất G-code | Theo máy in |

Kiểm môi trường và dựng lại (chạy từ gốc repo):

```powershell
git clone -b mechanical https://github.com/Thinhqn0905/Ong_nghe_dien_tu.git
cd Ong_nghe_dien_tu
py -3.10 -m pip install -r mechanical/requirements.txt
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
& $fc -c "import FreeCAD; print(FreeCAD.Version()[:3])"          # mong đợi ['1', '1', '4']
$env:PYTHONIOENCODING = 'utf-8'
$run = "runs/" + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + "_ADAPTER_CAD"
& $fc mechanical/adapter/adapter_build.py --run $run               # STEP/STL/FCStd + kiểm hình học
py -3.10 mechanical/adapter/adapter_build.py --render $run         # hình PNG
& $fc mechanical/adapter/tools/independent_check.py --run $run     # mong đợi PASS 512/512
```

Đổi kích thước: sửa cột `value` trong [`adapter/parameters.csv`](adapter/parameters.csv) (giữ trong `min`–`max`) hoặc thêm `--set TEN=GIA_TRI` vào lệnh dựng, rồi chạy lại ba lệnh. Builder từ chối giá trị ngoài dải. Thư mục `runs/` không đưa lên Git. Builder ghi hash datasheet tham chiếu vào manifest nếu có (đặt `$env:STETHO_DATASHEETS` tới thư mục PDF); thiếu thì manifest ghi `MISSING_REFERENCE`, dựng vẫn chạy.

## 3. File cần dùng

| Loại | Đường dẫn |
|---|---|
| Chi tiết in (STEP/STL, mm) | [`adapter/exports/preview/`](adapter/exports/preview/) — hậu tố `_PROVISIONAL_PREVIEW` |
| Coupon in trước | [`adapter/coupons/`](adapter/coupons/): `coupon_barb_v3` (Ø2,05), `coupon_barb_v2` (Ø2,60), `coupon_seat_clamp`, `coupon_B2_channel` |
| Mẫu cắt gioăng | `seal_template`, `face_seal_template`, `single_face_seal_template` |
| CAD nguồn | [`adapter/adapter.FCStd`](adapter/adapter.FCStd) (FreeCAD 1.1), [`parameters.csv`](adapter/parameters.csv), lệnh dựng ở [adapter/README](adapter/README.md) |
| Hướng in từng chi tiết, bù co | [print_specification.md](adapter/print_specification.md) |
| Hỏi giá xưởng (chỉ hỏi, không đặt) | [print_shop_rfq.md](adapter/print_shop_rfq.md) · [6 xưởng](adapter/local_services.md) |
| Lắp ráp | [assembly_guide.md](adapter/assembly_guide.md) |
| Đo mẫu G0 | [measurement_checklist.md](measurement_checklist.md) · [phiếu CSV](adapter/measurements_template.csv) · [hướng dẫn chụp/đo](adapter/measurement_guide.md) |
| Vật tư (gioăng, vít, nhựa) | [mechanical_bom.csv](adapter/mechanical_bom.csv) · [nguồn mua](adapter/sourcing_mech.md) |

## 4. Thứ tự việc và giao việc

Ghi người nhận, hạn, kết quả `OK` / `NG` / `N/A` và đường dẫn ảnh/số đo.

| # | Việc | Đầu vào | Trả lại | Đạt khi | Người nhận / hạn | KQ |
|---|---|---|---|---|---|---|
| 1 | Đo G0 ống PVC và mạch HS1271V (M0-01…03) bằng thước kẹp | FT-801, HS1271V | Phiếu CSV + ảnh có thước | Đủ 3 lần đọc mỗi số, không điền số danh nghĩa | | |
| 2 | Mua gioăng silicone, vít M2.5, PETG | `mechanical_bom.csv` | Lô, độ dày thật của tấm | Có trace lô | | |
| 3 | In 4 coupon bằng PETG, nozzle 0,4, layer 0,16 | `adapter/coupons/` | Ảnh, kích thước thật, preview slicer | Theo RM-01/02/03/05/07/08 | | |
| 4 | Thử coupon: cắm/rút ống, ép gioăng ≥3 lượt, vặn vít, pin GO/NO-GO bore | Coupon + ống thật | Bảng kết quả, ca lỗi kèm ảnh | Không nứt, không rò thô, nén 15–25% | | |
| 5 | Gửi số đo + kết quả coupon cho coordinator để sửa `parameters.csv`, dựng lại STL | Kết quả 1–4 | — | STL revision mới | Coordinator | |
| 6 | In bộ A-D (đế + top A + gá D), lắp INMP441, thử rò | STL revision mới | Ảnh lắp, kết quả rò | RM-04/06/10/12 | | |
| 7 | In B2 + gá A khi đã có mic ICS-40730 và carrier (M0-04/05) | STL mới, carrier thật | Như 6, rò từng cổng | RM-04/06/08 | | |
| 8 | Hỏi giá xưởng nếu không tự in | `print_shop_rfq.md` | Báo giá, nhận xét khả năng in | Chỉ hỏi giá; owner duyệt trước khi đặt | | |

Cổng chặn: không làm bước 6 khi bước 4 chưa đạt; không làm bước 7 khi chưa có carrier ICS-40730.

## 5. Không thuộc phạm vi

Vỏ máy hoàn chỉnh (chờ outline main PCB), thiết kế lại chestpiece, layout PCB, đặt in/mua khi owner chưa duyệt. Không ghi nhãn `PRINT_READY` khi chưa qua G0 và coupon.

[Tổng quan cơ khí](README.md) · [Checklist MG0–MG8](adapter/release_checklist.md) · [Điểm mở](adapter/OPEN_ISSUES.md) · [Quyết định](../decisions/DECISIONS.md)
