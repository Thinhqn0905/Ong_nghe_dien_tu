# PCB v1 (board hiện hành)

Snapshot chỉ đọc của thiết kế KiCad 10 lấy từ `E:/PROJECTS/ongnghe/Hardware`, chụp ngày 2026-12-16. Muốn sửa thiết kế thì sửa ở thư mục gốc đó rồi chụp lại snapshot, không sửa trực tiếp ở đây. Kết quả kiểm chứng nằm ở [review/SUMMARY.md](review/SUMMARY.md).

| Thư mục | Nội dung |
|---|---|
| [`Main_board/`](Main_board) | Board chính ESP32-S3-WROOM-1-N8R8, gồm 8 sheet: nguồn, reset/EN, ESP32-S3, mic ICS-43434 (U3), USB, đo pin, test point/đầu nối, cartridge. Có `.kicad_pcb`, netlist `.net`, BOM `.csv`, PDF, `DRC.rpt` và `Gerber/`. Sheet `04_INMP441.kicad_sch` bị bỏ rơi, không thuộc cây sheet |
| [`Cartridge_board/`](Cartridge_board) | Cartridge analog gồm 3 sheet: mic ICS-40730 ghép tụ, bias/gain MCP6022, ADC PCM1808. Có PCB, netlist, BOM, PDF, `Gerber/`. **R1 phải là 10k** (file gốc vẫn ghi 100k) |
| [`mech/`](mech) | [`PCB_v1_co_khi_in3D.txt`](mech/PCB_v1_co_khi_in3D.txt): kích thước, lỗ, đầu nối và vùng cấm cho vỏ in 3D. Kèm STEP outline của hai board, thiếu phần lớn model 3D linh kiện |
| [`review/`](review) | Báo cáo kiểm chứng: HV-A…E (nguồn, ESP32/mic/USB, analog, DFM, liên board/BOM), SIM2/SIM3 (mô phỏng ngspice, LTspice, Simscape, Simulink, Stateflow). Script tương ứng ở `sim/`, `sim2/`, `sim3/`. Đầu ra chạy nằm ngoài git, ở `E:/PROJECTS/ongnghe/temp/runs/` |

Hai board nối với nhau qua CN3 (XH 8 chân, cáp thẳng 1-1). 5 V cho cartridge lấy từ nguồn lab qua CN2, không lấy từ USB. Firmware khớp board này nằm ở [firmware/](../../firmware/README.md), mục "Khớp phần cứng PCB v1".
