# Đặc tả và quy cách đầu ra

| Tệp | Vai trò |
|---|---|
| [`01_phase1_sensor_simulation.md`](01_phase1_sensor_simulation.md) | Thứ tự thực hiện và input, tiêu chí, phép đối chứng của DSP01–07, SIM01–06 và bench |
| [`02_output_contract.md`](02_output_contract.md) | Tên run, schema CSV, manifest, đồ thị, dữ liệu thô và metadata |

Bắt đầu bằng test ID trong đặc tả, rồi dùng entry point tại [mô phỏng](../simulation/README.md) hoặc [bench](../experiments/README.md). Đầu vào gồm cấu hình, nguồn hoặc mẫu theo test. Đầu ra đi kèm log, đơn vị, cách tính, raw và hash.

Kết quả hiện có gồm `MODEL_SIM`, `CIRCUIT_SIM` và các kiểm tra công cụ. Bench trên phantom và SIM06 vẫn phụ thuộc phần cứng/G2. Trạng thái (`STATUS.md`, local) · Bằng chứng (`Instruction/Evidence_Integrity.md`, local)

## V2 dual-path

Bắt đầu từ chỉ mục V2 để tra đặc tả, quyết định owner và thay đổi từ V1. [docs/design/](design/README.md) · [MASTER_PROMPT_V2](design/MASTER_PROMPT_V2.md) · [OWNER_DECISIONS](design/OWNER_DECISIONS.md) · [CHANGELOG_V2](../CHANGELOG.md)

Tài liệu theo khối gồm AFE, nguồn, DSP, nguồn cung và các phép đối chứng độc lập. [afe](design/afe/README.md) · [power](design/power/README.md) · [dsp](design/dsp/README.md) · [sourcing](design/sourcing/README.md) · [xcheck](design/xcheck/)
