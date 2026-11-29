# M-W0 · Audit baseline Mechanical V3

**29/11/2026 · coordinator (Claude).** Spec: [MASTER_PROMPT_MECH_V3](../../../docs/design/MASTER_PROMPT_MECH_V3.md).

Hồ sơ M-W0 ghi hiện trạng lúc audit. D-V3M-12 sau đó chuyển CAD V1/V2 về tag và đặt thiết kế hiện hành tại [adapter](../../../mechanical/adapter/README.md).

## Baseline

| Mục | Giá trị |
|---|---|
| Branch tích hợp | `mech/v3-modular-dual`, tách từ `hardware` `263ed2e` (khớp baseline trong prompt, HEAD chưa tiến) |
| Worktree | `E:/PROJECTS/ong_nghe_wt/m3-integ`; worker `E:/PROJECTS/ong_nghe_wt/<gói>`, branch `m3w/<gói>` |
| main / hardware trên GitHub | `f6610b5` / `263ed2e` |
| Toolchain | FreeCAD 1.1.4 (Python đi kèm), Python 3.10, MATLAB R2025a, ESP-IDF v6.1.1, KiCad 10.0.8, LTspice 24.0.12 |
| Profile Codex | A, C, D, E. **Không dùng profile default** (owner, 29/11). B hết hạn mức đến 10:18 ICT → giao từ M-W2 |

## Regression CAD V2

Lệnh theo [README cơ khí tại baseline](https://github.com/Thinhqn0905/Ong_nghe_dien_tu/blob/v2-handoff/mechanical/README.md) vào run `runs/20261129T012925Z_M0_V2_recheck`: build exit 0, render exit 0, xuất 3 cặp STEP/STL + FCStd + 4 hình.

So `results.json` với run V2 gần nhất `20261128T184310Z_W5-REVIEW-BENCH_cad-repeat`: **184/184 khóa, 0 sai khác** (thể tích STEP/STL, overlap từng cặp = 0 mm³, đường dò âm 1 solid, khe dây, hở rút phích 3,2 mm, thành barb min 0,625 mm). Mức `TOOL_CHECK`, không phải fit/rò âm đã đo.

## Inventory

| Nhóm | Artifact | Xử lý V3 |
|---|---|---|
| CAD V2 | `adapter_v2_build.py`, `adapter_v2.FCStd`, 3 cặp STEP/STL, 4 hình | **REUSE** cho A-D/A-A nếu khớp interface; giữ nguyên làm legacy |
| CAD V1 / OpenSCAD | `adapter_v1*`, `ft801_inmp441.scad` | **HOLD** (lịch sử) |
| Đo/lắp/in/âm | `measurement_checklist.md`, `assembly_guide.md`, `print_specification.md`, `acoustic_test_protocol.md` | **EXTEND** (M0-01…10, B, coupon) |
| Nguồn FT-801, CAD công khai | `references/ft801_verified_specs.md`, `cad_reuse_analysis.md` | **REUSE**, kiểm license khi dùng |
| ICD điện | `08_pin_map_icd.md` (J7 8P, GPIO4/5/6/8), `11_connector_mechanical.md` | **EXTEND** bằng dual ICD provisional; V2 giữ nguyên |
| Quyết định | D-V2-02 (một nhánh mỗi lần, không nối hai SD), D-V2-14 (cấm J2 + J7 đồng thời) | **SUPERSEDE một phần** cho cấu hình B trên main revision mới (D-V3M-01); legacy V2 giữ |
| Firmware | `capture_backend.c`, `capture_profile.c`, `Kconfig.projbuild`, 3 preset | **EXTEND** (DUAL_CAPTURE), giữ build 3 preset |

## Mâu thuẫn và rủi ro đã biết

1. Main V2 chỉ có một DIN (GPIO6) dùng chung J2/J7 → B dual **không chạy trên wiring V2**. Cần main revision (`CONDITIONAL_ELECTRICAL`).
2. Khe dây +Y 7 mm chỉ cho một bó → B cần hai lối dây riêng.
3. Thành barb 0,625 mm: rủi ro in với nozzle 0,4 mm.
4. 5V_ANA còn rủi ro cắm ngược (D-V2-25/26), chưa có nguồn pin analog.
5. ICS-40730 chưa mua (lead Shopee robotbit chưa kiểm), carrier/A1 outline chưa có → analog mount chỉ là bao tham chiếu.
