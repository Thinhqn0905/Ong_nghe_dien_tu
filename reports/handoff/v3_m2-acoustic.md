# M-W2 · Bàn giao m2-acoustic

**Task ID** M2_ACOUSTIC · **Branch** `m3w/m2-acoustic` · **Người làm** coordinator (Claude), thay codex-B theo yêu cầu owner 29/11 · **Mức** MODEL_SIM.

## Goal
Mô hình lumped/1D có tổn hao cho A-D, A-A, B1, B2 từ L/A/V CAD; so sánh cấu hình, B1 vs B2, độ nhạy chiều dài PVC, rò, dung sai (spec §8).

## Inputs
Run CAD M-W1 `runs/20261129T014101Z_M1_CONCEPT_committed/results.json` (SHA256 trong manifest), `mechanical/adapter/parameters.csv`, D-V3M-04 (owner ưu tiên B2).

## Commands
Xem [README](../../mechanical/adapter/acoustic_model/README.md). Run: `runs/20261129T021046Z_M2_ACOUSTIC_w1geom/` (sweep.csv 6.000 dòng, summary.json, manifest.json, acoustic_overview.png, xcheck_*). Run lặp `20261129T021006Z_M2_ACOUSTIC_dev2` cho `sweep.csv` trùng SHA256. Hình học M-W2: `20261129T022800Z_M2_ACOUSTIC_m2geom` + lặp `20261129T023240Z_M2_ACOUSTIC_m2geom_repeat` (SHA256 trùng), MATLAB 80/80 sai lệch 9,4e-16.

## Results
Bảng kết quả ở [README](../../mechanical/adapter/acoustic_model/README.md). Chạy hai lần: hình học M-W1 (B2 phác) và hình học CAD M-W2 (B2 đầy đủ, run `20261129T022800Z_M2_ACOUSTIC_m2geom`). Kết luận cho thiết kế theo hình học M-W2:
1. **B2 tốt hơn B1**: ít hơn ~51 mm³ khí, suy hao chung 100 Hz −0,22…−1,65 dB (B1 −0,33…−2,30), đỉnh cộng hưởng cao hơn ~150 Hz. Khớp D-V3M-04, **giữ B2**. (Với B2 phác M-W1 hai phương án gần như trùng; khác biệt đến từ rãnh B2 2,15 × 1,45 mm của M-W2.)
2. **B thêm khí** → kéo cộng hưởng ống xuống 1,07–1,77 kHz (trong dải phổi). Đề xuất PROPOSED: **PVC tự do ≤ 30 mm, ưu tiên ~15 mm**.
3. **Rò là rủi ro lớn nhất ở tần thấp**: lỗ rò tương đương Ø0,2 mm mất 5–9 dB tại 20 Hz, Ø0,3 mm mất 18–23 dB. B có hai mối kín → test rò từng port là bắt buộc trong G0/coupon.
4. **A dùng top một cổng**, không dùng B + blank (blank gần như không giảm suy hao chung).

## Scope of evidence
MODEL_SIM sàng lọc. Tự kiểm 11/11 PASS (giới hạn tần thấp nguồn áp suất = 1; compliance tổng ở giới hạn không nhớt, phần dư tỷ lệ √η; ống rộng so cos(kL)). MATLAB R2025a viết lại độc lập vật lý, 100/100 điểm, sai lệch tối đa 1,7e-15.

## Limitations
Trở kháng nguồn chestpiece, khoang trước màng mic, rò thật đều chưa biết (sweep proxy). Nguồn áp suất lý tưởng phóng đại Q. Đoạn khuỷu (elbow) và junction dùng tiết diện tròn tương đương; rãnh lateral dùng chu vi chữ nhật thật. Không gồm mic/AFE. Xem [assumptions](../../mechanical/adapter/acoustic_model/assumptions.md).

## Ảnh hưởng V2
Không sửa file V2.

## Câu hỏi cho owner
Không có (không phát sinh chi phí, linh kiện chính hay phạm vi).

## Đề xuất quyết định
- D-V3M-xx: giữ B2 (âm học M-W2 tốt hơn B1). PVC tự do ≤ 30 mm, mục tiêu 15 mm, chốt sau G0. A dùng top một cổng.
- D-V3M-xx: test rò từng port là điều kiện MG5/MG7.

## Tự kiểm
1. Đồ thị đã render và tự xem (4 khung, nhãn/đơn vị đọc được; lượt M-W1 đường B1 bị B2 che vì trùng nhau; lượt M-W2 hai đường tách rõ, tiêu đề ghi tên run hình học).
2. Spec §8: L/A/V từ CAD ✓, M/C/Z ✓ (dạng TL tổng quát chứa lumped), song song ✓, TL + tổn hao nhớt-nhiệt ✓, rò ✓, sweep PVC 15/30/60 ✓, tone 10 mốc ✓, magnitude/phase/rel 100 Hz/lệch nhánh/trễ ✓, không chuẩn hóa bỏ suy hao chung (có so tuyệt đối B/A) ✓, tách mic/AFE ✓, MATLAB ✓. K(100) tuyệt đối: không làm vì chưa hiệu chuẩn.
3. Chạy lại: SHA256 `sweep.csv` trùng.
4. Cách có thể sai đã kiểm: (a) compliance sai do đẳng nhiệt — phát hiện qua tự kiểm, chứng minh phần dư ∝ √η; (b) lỗi ghép nhánh song song — MATLAB viết lại khớp 1e-15; (c) giới hạn tần thấp nguồn áp suất phải = 1 — PASS; (d) ống rộng phải về cos(kL) — 0,43 %.
