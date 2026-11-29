#include <stdio.h>

#include "capture_dual_wire.h"
#include "esp_rom_crc.h"

// CRC tham chiếu cho host, cùng quy ước seed với ROM.
uint32_t esp_rom_crc32_le(uint32_t crc, const uint8_t *bytes, uint32_t count)
{
    crc = ~crc;
    for (uint32_t i = 0; i < count; ++i) {
        crc ^= bytes[i];
        for (unsigned bit = 0; bit < 8; ++bit) {
            crc = (crc >> 1) ^ ((crc & 1) ? UINT32_C(0xedb88320) : 0);
        }
    }
    return ~crc;
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        return 1;
    }
    FILE *out = fopen(argv[1], "wb");
    if (out == NULL) {
        return 1;
    }
    bool ok = true;
    for (unsigned seq = 0; seq <= 2; ++seq) {
        for (unsigned stream = 0; stream < CAPTURE_DUAL_STREAM_COUNT; ++stream) {
            const capture_dual_metadata_t meta = {
                .epoch = 45,
                .block_sequence = seq,
                .first_stream_sample = seq * CAPTURE_PACKET_SAMPLES,
                .master_enable_before_us = 100,
                .master_enable_after_us = 120,
                .read_done_us = 16100 + (seq != 0 ? 16000 : 0) + stream * 15,
                .nominal_fs_hz = CAPTURE_FS_HZ,
                .nominal_bclk_hz = 64 * CAPTURE_FS_HZ,
                .nominal_mclk_hz = 256 * CAPTURE_FS_HZ,
                .sample_count = CAPTURE_PACKET_SAMPLES,
                .settling_samples = CAPTURE_PACKET_SAMPLES,
                .clipping_code_hits = (seq < 2 ? seq + 1 : 2),
                .gain_mdb = stream == CAPTURE_DUAL_ANALOG ? 20000 : 0,
                .calibration_id = 101 + stream,
                .settling = seq == 0,
            };
            uint32_t samples[CAPTURE_PACKET_SAMPLES] = {0x800000a5, 0x7fffff5a};
            samples[2] = UINT32_C(0x12000000) | (seq << 8) | stream;
            capture_dual_frame_t frame;
            const size_t bytes = capture_dual_encode(&frame, stream, &meta, seq == 2 ? NULL : samples,
                                                     0, 4550, false);
            ok &= fwrite(&frame, 1, bytes, out) == bytes;
        }
    }
    const int close_status = fclose(out);
    return ok && close_status == 0 ? 0 : 1;
}
