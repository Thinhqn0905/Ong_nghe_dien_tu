#include "capture_dual_wire.h"

#include <string.h>

#include "esp_rom_crc.h"

_Static_assert(__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__, "I2S5 requires little-endian");
_Static_assert(offsetof(capture_dual_header_t, sequence) == 24, "Sequence offset");
_Static_assert(offsetof(capture_dual_header_t, counters) == 100, "DMA counter offset");
_Static_assert(offsetof(capture_dual_header_t, crc) == 124, "CRC offset");
_Static_assert(sizeof(capture_dual_header_t) == DUAL_WIRE_HEADER_BYTES, "Header size");
_Static_assert(offsetof(capture_dual_frame_t, samples) == DUAL_WIRE_HEADER_BYTES, "Payload offset");

size_t capture_dual_encode(capture_dual_frame_t *frame, capture_dual_stream_t stream,
                          const capture_dual_metadata_t *meta, const uint32_t *samples,
                          uint32_t usb_drops, uint32_t vbat_mv, bool failed)
{
    const bool analog = stream == CAPTURE_DUAL_ANALOG;
    const uint32_t flags = samples != NULL ? (meta->settling ? DUAL_WIRE_SETTLING : 0) :
                           DUAL_WIRE_END | (failed ? DUAL_WIRE_FAILED : 0);
#ifdef CONFIG_CAPTURE_DUAL_DIGITAL_INMP441
    const uint8_t digital_sensor_id = CAPTURE_INMP441;
#else
    const uint8_t digital_sensor_id = CAPTURE_ICS43434;
#endif
    frame->header = (capture_dual_header_t){
        .magic = {'I', '2', 'S', '5'},
        .version = DUAL_WIRE_VERSION,
        .header_bytes = DUAL_WIRE_HEADER_BYTES,
        .epoch = meta->epoch,
        .fs_hz = meta->nominal_fs_hz,
        .bclk_hz = meta->nominal_bclk_hz,
        .mclk_hz = meta->nominal_mclk_hz,
        .sequence = meta->block_sequence,
        .first_stream_sample = meta->first_stream_sample,
        .master_enable_before_us = meta->master_enable_before_us,
        .master_enable_after_us = meta->master_enable_after_us,
        .read_done_us = meta->read_done_us,
        .sample_count = samples != NULL ? meta->sample_count : 0,
        .flags = flags,
        .sensor_id = analog ? CAPTURE_ICS40730 : digital_sensor_id,
        .format = CAPTURE_PHILIPS_S24_SLOT32_STEREO,
        .slot = analog ? CONFIG_CAPTURE_PCM1808_CHANNEL : CAPTURE_LEFT,
        .representation = CAPTURE_DMA_I32LE,
        .gain_mdb = meta->gain_mdb,
        .calibration_id = meta->calibration_id,
        .settling_samples = meta->settling_samples,
        .clipping_code_hits = meta->clipping_code_hits,
        .counters = meta->counters,
        .usb_dropped_packets = usb_drops,
        .vbat_mv = vbat_mv,
    };
    if (analog) {
        memcpy(frame->header.adc_mpn, "PCM1808", sizeof(frame->header.adc_mpn));
    } else {
#ifdef CONFIG_CAPTURE_DUAL_DIGITAL_INMP441
        memcpy(frame->header.adc_mpn, "INMP441", sizeof(frame->header.adc_mpn));
#else
        static const char ics43434_mpn[8] = {'I', 'C', 'S', '4', '3', '4', '3', '4'};
        memcpy(frame->header.adc_mpn, ics43434_mpn, 8);
#endif
    }
    uint32_t crc = esp_rom_crc32_le(0, (const uint8_t *)&frame->header, offsetof(capture_dual_header_t, crc));
    const size_t payload_bytes = frame->header.sample_count * sizeof(frame->samples[0]);
    if (payload_bytes != 0) {
        memcpy(frame->samples, samples, payload_bytes);
        crc = esp_rom_crc32_le(crc, (const uint8_t *)frame->samples, payload_bytes);
    }
    frame->header.crc = crc;
    return sizeof(frame->header) + payload_bytes;
}
