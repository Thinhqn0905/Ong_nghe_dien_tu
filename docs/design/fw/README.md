# Giao diện firmware V2

- [Hợp đồng capture](capture_contract.md) ghi pin, preset, frame `I2S2`, counter lỗi, proof từ logic analyzer, metadata và kế hoạch phân tích A-B01–03/G2/G3.
- [Chọn backend Kconfig và build](../../../firmware/README.md) dùng ESP-IDF v6.1.1, target ESP32-S3. Preset PCM1808 phát MCLK GPIO8 theo D-V2-09.
- [Công cụ bench](../../../experiments/README.md#bench-v2) giữ raw DMA, giải mã PCM24 và xuất WAV nghe. Parser hỗ trợ replay `I2S1` và `PWR1` cũ.
- [Handoff Gate D](../../../reports/handoff/v2_w1-fw.md) có `FIRMWARE_BUILD` và `SYNTHETIC_TEST` cho hai backend. [Sửa scaling Wave 3](../../../reports/handoff/v2_w3-fix-bench.md) ghi thay đổi proof, peak/RMS và lượng tử PCM16.

Packing, rail, timing và capture 30 s trên mẫu thật còn `PENDING_HARDWARE`. [Handoff firmware phần cứng](../../../hardware/handoff/12_firmware_handoff.md)
