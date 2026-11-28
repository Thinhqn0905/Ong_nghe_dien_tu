# Bàn giao Wave 3 · cad-reuse

Đã đối chiếu FT-801 và khảo sát hình học M01–M03 để Codex-A chọn cách ghép INMP441. Ưu tiên **MODIFY M01** cho prototype cục bộ. STEP Mic Insert có solid chỉnh được. STEP thân rỗng, lấy kích thước từ STL. Dựng mặt tựa PCB có gioăng và chỉnh đầu nối theo mẫu FT-801. M04 **BLOCKED** do HTTP 403. [Phân tích, ma trận quyết định và nguyên lý ghép](../../mechanical/cad_reuse_analysis.md), [nguồn, license, attribution và ảnh](../../mechanical/references/README.md), [thông số FT-801](../../mechanical/references/ft801_verified_specs.md)

## Kết quả

| ID | Giá trị | Đơn vị | Mức bằng chứng | Trạng thái |
|---|---|---|---|---|
| FT801-01/05 | No.801C, nhôm, hai mặt. Xoay shaft để chọn mặt. | — | SOURCE_REPORTED | VERIFIED · ALPK2 Description, PDF tr. 1 mục hình dạng và bước dùng số 3. |
| FT801-02/03/04 | Bell Ø30, mặt diaphragm Ø47, màng nhựa Ø44 | mm | SOURCE_REPORTED | VERIFIED · PDF tr. 1, mục cấu tạo và chú thích hình đầu nghe. |
| FT801-06 | PVC Y-tube No.Y-05, ID Ø4, dài 600 | mm | SOURCE_REPORTED | VERIFIED · ALPK2 Description, PDF tr. 1 cạnh hình bộ ống nghe. |
| FT801-07/08/09 | OD PVC và kích thước shaft chưa có số | mm | — | UNVERIFIED/PROVISIONAL · Cần mẫu thật. |
| CAD-M01-STEP | Thân rỗng. Insert 1 solid, lỗ Ø8,28 → Ø6,70, bậc sang Ø8,20 | solid, mm | TOOL_CHECK/DERIVED | BLOCKED cho STEP thân. STL thân dùng đo. Insert STEP hợp lệ. |
| CAD-M01-STL | Thân ống ID 5,50, OD 8,50, thành 1,50. Đường ống rỗng 591, hốc ren trống 2.280. Insert rỗng khoảng 1.812 | mm, mm³ | DERIVED | Đã đo trên CAD. MODIFY cho FT-801/HS1271V. |
| CAD-M01-F3D | 2 tệp qua CRC ZIP, có BREP và preview phù hợp mặt cắt | tệp | TOOL_CHECK | PROVISIONAL cho khả năng sửa nguyên gốc trong Fusion. |
| CAD-M02 | Thân ID 5,21–5,29, OD 8,43–8,49, thành 1,57–1,65 tại Z = 5. Vỏ rỗng 945, nắp rỗng 157 | mm, mm³ | DERIVED | Đã đo trên STL. MODIFY vỏ, REDESIGN nắp. |
| CAD-M03 | ID hai đầu 9,50/6,00, thành 1,50/1,80, rỗng 945 | mm, mm³ | DERIVED | Đã đo trên STL. MODIFY khi cần khớp TPU. |
| CAD-M04 | Thingiverse trang gốc, files, ZIP, API detail, API files đều 403 | HTTP | TOOL_CHECK | BLOCKED · Chưa có CAD hoặc giấy phép gốc. |
| MIC-HS1271V | PCB khoảng Ø14, tỷ lệ ảnh ước tính khoảng 13,5. Mặt lỗ đối diện mặt linh kiện. | mm | DERIVED · ảnh listing | PROVISIONAL · Đo mẫu trước khi sửa gá. |
| R02-COUPLING | M5Stack Core 2 + INMP441 I²S, adapter in 3D ghép bell Littmann Classic III, lấy mẫu 4.500 | Hz | SOURCE_REPORTED | VERIFIED · R02 §2.1, tr. 3–4, hình 2–3. |
| FT801-ASSEMBLY | — | mm³, dB | NOT_RUN | Thể tích thông âm khi lắp, độ kín và đáp tuyến T04–T07 cần mẫu thật và phantom. G2 còn mở. |

## Nguồn và chạy lại

Run nằm dưới `E:/PROJECTS/ong_nghe_dien_tu/runs/`. Hai lượt cuối là `20261128T161008Z_CAD_REUSE_final` và `20261128T161025Z_CAD_REUSE_final_clean`. Mỗi lượt có `manifest.json`, `results.json`, bản script, log FreeCAD và ảnh có SHA256. Lượt sạch có thêm `verify.py` và `verification.txt` để đối chiếu số đo, hash và hình. Hình học M01 giữ trong `mechanical/derived_local/<tên-run>/` của worktree. Run nguồn `20261128T160043Z_CAD_REUSE_sources` có `manifest.json`, PDF tải lại, PNG nguồn và `m04-http.txt`.

- `references/datasheets/FT-801_Matsuyoshi_att_00115788.pdf`, chữ ký `%PDF`, SHA256 `eda449ac27c9562fb37bcb915497241fe5795bc273d8201bfefc9d687dc3f194`. Tệp tải lại trùng nội dung đã lưu. [URL Matsuyoshi](https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf)
- `references/papers/R02.pdf`, chữ ký `%PDF`, SHA256 `6225cbacd5d6efe702db5dca4397f05a78221300800359dcbd1c2f9837559248`. [DOI R02](https://doi.org/10.1016/j.compeleceng.2025.110810)
- `references/datasheets/INMP441.pdf`, chữ ký `%PDF`, SHA256 `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150`. [URL TDK/InvenSense](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf)
- Ảnh Hshop 0200/0201 đối chiếu từ run review `20261128T143813Z_HW_SCH_review_D`. SHA256 tương ứng `2d98f5ef3851b22d22c4a04e62af633b84ff966b2dad1a3fd4f758ce4c7e1fd2` và `d0e59b534213df2580e0fc21b060131c8d2bc4d02b9fcd7c9a57fa315a8fe071`. Tọa độ điểm đọc có trong `hs1271v-pixels-reviewed.png`. [Hshop HS1271V](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone)

Chạy từ gốc worktree. FreeCAD 1.1.4 có `freecadcmd.exe`. Dùng Python 3.11.14 đi kèm cùng thư mục để gọi các mô-đun FreeCAD trực tiếp ở chế độ headless. Python hệ thống 3.10.11 chạy đo và vẽ với NumPy 1.26.4 và matplotlib 3.10.8.

```powershell
$root = 'E:/PROJECTS/ong_nghe_dien_tu'
$fc = Join-Path $env:LOCALAPPDATA 'Programs/FreeCAD 1.1/bin/python.exe'
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$run = Join-Path "$root/runs" "${stamp}_CAD_REUSE_replay"
python mechanical/tools/inspect_cad.py --freecad-python $fc --upstream "$root/references/upstream/mech" --run $run
curl.exe -fLsS 'https://www.matsuyoshi.co.jp/assets/pdf/att/att_00115788.pdf' -o "$run/ft801_download.pdf"
python -c "import pathlib,sys; assert pathlib.Path(sys.argv[1]).read_bytes().startswith(b'%PDF')" "$run/ft801_download.pdf"
Get-FileHash "$run/ft801_download.pdf", "$root/references/datasheets/FT-801_Matsuyoshi_att_00115788.pdf"
pdftoppm -png -r 180 "$root/references/datasheets/FT-801_Matsuyoshi_att_00115788.pdf" "$run/FT801"
pdftoppm -f 3 -l 4 -png -r 145 "$root/references/papers/R02.pdf" "$run/R02"
pdftoppm -f 17 -l 19 -png -r 120 "$root/references/datasheets/INMP441.pdf" "$run/INMP441"
```

## Tự kiểm

| Nội dung brief và đối chiếu | Bằng chứng | Kết quả |
|---|---|---|
| §0 và §6, giữ FT-801/INMP441, cổng âm đúng mặt, gioăng kín, thay mic, ≥3 chiều dài và điều kiện G2 | [Phân tích, mục bài học ghép](../../mechanical/cad_reuse_analysis.md#bài-học-ghép-âm-cho-mẫu-v1), INMP441 tr. 17–19, [handoff mech-phantom](wave3_mech-phantom.md) | Bàn giao cách ghép và kiểm. Kích thước mẫu và test phantom giữ PROVISIONAL/NOT_RUN. |
| Gói mục 1, từng thông số FT-801 và các kích thước phải đo | [FT801-01 đến FT801-09](../../mechanical/references/ft801_verified_specs.md), `FT801-1.png` và hash PDF trong run nguồn | Đã đối chiếu từng dòng. Ø5 mm trong hướng dẫn thuộc ống kim loại gọng tai. |
| Gói mục 2, mở STEP/STL, đo hộp bao, ID/OD, thành, thể tích, ảnh | [Script](../../mechanical/tools/inspect_cad.py), `results.json` ở run cuối và [ảnh](../../mechanical/references/README.md) | Sáu file có hình học. Một STEP thân trống xác nhận qua cấu trúc STEP. Hai F3D kiểm CRC và preview. |
| Gói mục 3, phân loại từng chi tiết, giấy phép, lắp FT-801/HS1271V và rủi ro | [Ma trận](../../mechanical/cad_reuse_analysis.md#kích-thước-và-lựa-chọn-tái-sử-dụng), [hash và license](../../mechanical/references/README.md), ảnh Hshop 0200/0201 | M01–M03 có quyết định theo từng chi tiết. M04 thiếu CAD/license. Tất cả kích thước breakout theo mẫu còn mở. |
| Gói mục 4 và R02, thiết bị, ghép mic, gioăng, thể tích | [Phân tích ghép âm và R02](../../mechanical/cad_reuse_analysis.md#bài-học-ghép-âm-cho-mẫu-v1), R02 tr. 3–4 hình 2–3 | Đã đối chiếu bản PDF. Công thức định hướng và phân tích hình học ở mức DERIVED. |
| §7–8 và output contract, truy xuất và mức bằng chứng | Cặp manifest/run cuối và run nguồn, danh sách đường dẫn trong handoff | Truy xuất đến input, version, tham số, hash, output và điều kiện thiếu. |

- **Đọc trực quan.** Mở PNG của toàn trang FT-801, tr. 3–4 R02, tr. 17–19 INMP441, hai ảnh Hshop và crop tọa độ. Mở đủ 6 PNG mặt cắt, 2 preview F3D và biểu đồ đường kính. Kiểm nhãn trục mm, chiều nhìn, dạng bậc/ren/lỗ thoát và con số ID/OD. PNG lượt sạch trùng SHA256 với lượt trước.
- **Chạy lại từ đầu.** Hai lượt cuối chạy cùng entry point trong hai thư mục mới. Bản JSON phần số đo, công cụ và đầu vào như nhau. Lệnh worker có đường dẫn bản script riêng theo run. Giữ `20261128T160212Z_CAD_REUSE_explore` với lỗi shape STEP rỗng và `20261128T160329Z_CAD_REUSE_profile` với lỗi cắt lưới tessellation STEP tại đường ghép mặt. Bản cuối xử lý STEP rỗng và dùng mép tròn STEP cho thể tích insert.
- **Phản biện 1 · Nhầm mặt, nhầm đường kính.** Đọc lại chữ Nhật và hình đầu nghe. Xác minh mặt diaphragm Ø47 và màng Ø44 là hai mốc. Đối chiếu ảnh cổng sau PCB với datasheet package tr. 17–19. Chờ mẫu để xác nhận tọa độ port và bề rộng mặt gioăng.
- **Phản biện 2 · Gán sai trục hoặc đơn vị STL.** So hai mặt cắt dọc và mặt cắt ngang, xác nhận M01 theo Y, M02/M03 theo Z. Đọc STL nhị phân bằng parser độc lập, 5/5 khớp số tam giác và hộp bao. Kích cỡ M02 gần khớp ống ID 8 mm trong README upstream, phù hợp giả định mm.
- **Phản biện 3 · Nhầm thể tích vật liệu với khoang âm.** So xấp xỉ trụ của thân M01 (591,27 mm³) với tích phân (590,60), STEP giải tích của insert và STL lệch 1,25 mm³, M03 côn/trụ lý tưởng và STL lệch 2,56 mm³. Lưới tích phân thay đổi tối đa 0,0392 mm³ mỗi đoạn. Kiểm cạnh STL cho 5/5 đều có hai mặt. Thể tích *vật liệu* insert STL từ tổng có dấu độc lập lệch FreeCAD 0,0944 mm³ (~0,0019%), vượt ngưỡng chẩn đoán 0,02 mm³ của verifier đầu. Giữ kết quả lệch trong `20261128T160936Z_CAD_REUSE_crosscheck/verification.txt`; số đo khoang dùng giao điểm tiết diện.
- **Phản biện 4 · Suy diễn quá phép đo.** Dùng ảnh listing chỉ để ước lượng PCB. Hốc ren chưa lắp chưa cho thể tích sau lắp. Kiểm giữ ống, lọt khí qua chân/ren/đường in, biến dạng khi nén, thể tích thực và đáp tuyến còn chờ mẫu FT-801, HS1271V và T04–T07.

## Điểm mở và đề xuất cho coordinator

- **STATUS/SESSION_STATE** ghi đã xác minh các kích thước FT-801 theo nguồn và đã đo M01–M03 ở mức DERIVED. Ghi riêng STEP thân M01 và M04 BLOCKED, kích thước ghép và G2 chưa chốt.
- **DECISIONS** đề xuất ghi nhận ưu tiên khảo sát M01 cục bộ, quyền dùng prototype và quy tắc lưu dưới `mechanical/derived_local/`. Dùng FT-801 ID 4 mm làm giá trị theo hãng, HS1271V và shaft theo số đo mẫu trước khi chốt CAD. Giữ tham chiếu D15/D27.
- **Việc tiếp theo** Codex-A đo ống, shaft và PCB theo checklist, thử đầu nối coupon và kiểm mặt kín quanh port. Sau đó đo hiệu ứng của ba chiều dài và ca kín/rò trên phantom. Nhờ người dùng tải thủ công CAD M04 và lưu bằng chứng license ở Thingiverse để có thể khảo sát bổ sung.
