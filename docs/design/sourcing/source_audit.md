# Kiểm kê nguồn Wave 1A

Ngày kiểm tra 29/11/2026 (UTC+7). Các đường dẫn trong cột tệp tương đối với `E:/PROJECTS/ong_nghe_dien_tu/references/`. Tệp PDF mới qua kiểm tra chữ ký `%PDF`, mở được bằng PyMuPDF và có mã tài liệu/revision trong nội dung. Giữ nguyên byte của tệp đã có.

| Tệp local | Mã tài liệu / revision | SHA‑256 | Nguồn |
|---|---|---|---|
| `datasheets/ICS-40730_DS-000139_Rev1.1.pdf` | DS-000139 Rev. 1.1, 19/05/2020 | `184cb0761955eb8d676e963d21ebd7a20c1078461f04607d67f4c6924145b901` | [Trang InvenSense](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730) · [PDF từ trang hãng](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/DS-000139-ICS-40730-v1.1.pdf?VersionId=IVQKr8vz7woyQPI5EBsWrZWWRALQNIAC) |
| `datasheets/AN-1165_Rev1.0.pdf` | AN-1165-00 Rev. 1.0, 31/12/2013 | `2d7734b495b4d37144cb34940d9a89225e42ab263356fa676662ca748b80f672` | [PDF từ trang InvenSense](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1165%20%E2%80%93%20Op%20Amps%20for%20MEMS%20Microphone%20Preamp%20Circuits.pdf?VersionId=kIrX2XKkBnGl5CFvqF5u5npSKUgx.U_x) |
| `datasheets/ICS-40730_PCN-000772.pdf` | PCN‑000772, mẫu QAF‑009‑00 v6.6 | `2fe286cb87cd9e7e23de1c661cc1f885ca5c091f4a3a7c02aff8701e793a9338` | [Thông báo InvenSense do Mouser lưu](https://www.mouser.com/PCN/TDK_PCN_000772.pdf) |
| `datasheets/INMP441.pdf` | DS-INMP441-00 Rev. 1.1, 21/05/2014 | `ddcc8ac55f9ff15e93760b5d01814bccbef0cebbb3857e0fb3954b2b4973d150` | Tệp sẵn có, hash trùng `references/downloads.json`. [Bản đã lưu từ LCSC](https://atta.szlcsc.com/upload/public/pdf/source/20260302/0362EE0C534AF925A98E012804182F4D.pdf) · [Link hãng](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) |
| `datasheets/PCM1808_SLES177B.pdf` | SLES177B, sửa 08/2015 | `4ac1a7ec0c05ee972ba52ad8ebbd7cc661ce1c4dff59cf33429b684ca0595547` | Bản tải trực tiếp trùng hash tệp local. [TI PCM1808](https://www.ti.com/lit/ds/symlink/pcm1808.pdf) |
| `datasheets/MCP6022_DS20001685F.pdf` | DS20001685F, © 2023 | `628caaef3fbc5d8a00edb0cccbd612ca2a24b15a27b2446b78fc7906cd061738` | [PDF Microchip](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf) |
| `datasheets/MCP6002.pdf` | DS20001733L, © 2020 | `4f879ab31115ecfa149dfea62073c9efdbc4beccbdfc3a8d7e10281f3877f8fb` | Bản local trùng hash `references/downloads.json`. Trang hãng hiện liên kết revision L. [Nguồn đã lưu](https://ww1.microchip.com/downloads/en/devicedoc/mcp6001-1r-1u-2-4-1-mhz-low-power-op-amp-ds20001733l.pdf) · [PDF hãng hiện hành](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf) |
| `datasheets/PCM186x_SLAS831D.pdf` | SLAS831D, sửa 03/2018 | `c42b9dfac5d8a4f684edc45edc8a3b2b82d3e26ea352f1e019044ed8aad4ab50` | Hai URL TI trả cùng SHA‑256. [PCM1860](https://www.ti.com/lit/ds/symlink/pcm1860.pdf) · [PCM1861](https://www.ti.com/lit/ds/symlink/pcm1861.pdf) |
| `vendor_models/MCP6021_MM_B_Microchip.zip` | Rev. B, 27/08/2006, Level 1.17 | `3b4ea5202ef12a5d546f99b8d79d05d32e9faac10bda24225b104f1b72928e44` | [ZIP Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/MCP6021_MM_B.zip) |

ZIP có `MCP6021.txt`, SHA‑256 `363ec7efc5a3e6c640b2f9dfedc2de4c810b250a403fa3a4f3c0e7c872e4439e`. Header ghi phạm vi gồm MCP6022. Dùng một instance mỗi kênh theo `.SUBCKT MCP6021 1 2 3 4 5`, thứ tự IN+, IN−, V+, V−, OUT. Model hãng nhắm PSpice, có DC/AC/transient/noise typical. Header giới hạn biến thiên nguồn/quy trình, méo chi tiết và vận hành ngoài vùng danh định. Khả năng chạy LTspice và khớp noise LF/CMRR còn `PENDING_HARDWARE` đối với bench. Kết quả mô phỏng sẽ thuộc gói W1C. Giữ license trong ZIP và ngoài Git. [File model trực tiếp](https://ww1.microchip.com/downloads/en/DeviceDoc/MCP6021_MM_B.txt) · [DS20001685F, tr. 23 §5.1](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6021-Data-Sheet-DS20001685.pdf)

## Sai khác giữa các nguồn ICS-40730

| Vấn đề | Quan sát | Giá trị dùng ở V2 |
|---|---|---|
| AOP và dải tần | Brief DS-000139 Rev. 0.1 (30/05/2016, preproduction, tr. 1) và mục Features của trang InvenSense ghi 124 dB SPL, dải 25 Hz–20 kHz. Bảng key details ngay trên trang ghi 123 dB SPL và LF cutoff 20 Hz. TDK Product Center ghi 124 dB SPL ở 10% THD và mục lower cutoff 35 Hz. | Rev. 1.1 tr. 3 B. 1: 123 dB SPL typ ở 10% THD, LFRO 20 Hz typ tại −3 dB, điểm trên >20 kHz typ. Dùng H. 3 tr. 7 nếu cần đường LF. |
| Trở kháng từng ngõ | TDK Product Center ghi OUTP 250 Ω, OUTN 180 Ω. Tổng vi sai 430 Ω giống bảng Rev. 1.1. | Rev. 1.1 tr. 3 B. 1: OUT+ 180 Ω, OUT− 250 Ω. Lịch sử tr. 14 ghi cập nhật cực tính ở H. 2/B. 4. |
| PSR và PSRR | Brief/trang marketing nêu −77 dBV. TDK Product Center nêu −45 dB. Hai phép đo theo điều kiện và đại lượng khác nhau. | Rev. 1.1 tr. 3 B. 1 ghi PSR với sóng vuông 217 Hz A-weighted, PSRR với sóng sin 1 kHz. |
| Lifecycle | TDK Product Center ghi Production (NRND). InvenSense ghi EOL. PCN‑000772 ngày 15/01/2026 liệt kê cả ICS-40730 và EV_ICS-40730-FX (tr. 1), LTB 15/06/2026 và LTS 15/01/2027 (tr. 2). | Theo PCN và InvenSense, xử lý EOL cho cả bare IC lẫn flex eval. LTS là mốc đơn LTB của hãng, không cho biết tồn kho hiện tại. |

Lần audit trước ghi nhận 404 đối với brief Rev. 0.1 và AN-1165 legacy. Giá trị tr. 1 của brief lấy từ bản được lập chỉ mục để ghi nhận sai khác lịch sử. Trích kỹ thuật theo DS-000139 Rev. 1.1 và AN-1165 Rev. 1.0 đã lưu và đối chiếu SHA256 trong bảng trên. [InvenSense ICS-40730](https://www.invensense.tdk.com/en-us/products/microphone/ics-40730) · [TDK Product Center](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=ICS-40730) · [PCN‑000772](https://www.mouser.com/PCN/TDK_PCN_000772.pdf)

## Nguồn flex EV_ICS-40730-FX

TDK InvenSense AN-000012 Rev. 1.4 ngày 17/07/2020. Lưu `references/datasheets/AN-000012_Rev1.4.pdf` ở repo chính. GET ngày 29/11/2026 giờ Bangkok (28/11/2026 UTC) trả HTTP 200, `application/pdf`, chữ ký `%PDF` và 376.934 byte. SHA256 `73e50b5509409381b11e808d680bf4707f77cf24d2a4dc8e71a281fee857978c`. Bốn trang đầu là tài liệu TDK InvenSense, trang PDF 5 là trang liên kết của Mouser. Metadata nằm cạnh PDF trong `references/datasheets/AN-000012_Rev1.4.provenance.json`. [PDF TDK InvenSense qua Mouser](https://www.mouser.cn/datasheet/2/400/AN_000012_v1_4-2307930.pdf)

Tr. 1 Hình 5 ghi kích thước flex 13,5 × 5,0 mm. Hình 1 ghi tụ bypass 0,1 µF. Bảng 1 ghi VDD đỏ, OUT+ trắng, OUT− xanh dương và GND đen. Bảng 2 xác nhận ICS-40730 dùng cổng âm đáy. Tr. 2 Hình 9 là ảnh flex đúng mã. Thông số IC bare đối chiếu DS-000139 Rev. 1.1.
