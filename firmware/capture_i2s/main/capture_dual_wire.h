#pragma once

#include "capture_dual.h"

enum {
    DUAL_WIRE_VERSION = 5,
    DUAL_WIRE_HEADER_BYTES = 128,
    DUAL_WIRE_SETTLING = 1,
    DUAL_WIRE_END = 2,
    DUAL_WIRE_FAILED = 4,
};

typedef struct {
    uint8_t magic[4];
    uint16_t version;
    uint16_t header_bytes;
    uint32_t epoch;
    uint32_t fs_hz;
    uint32_t bclk_hz;
    uint32_t mclk_hz;
    uint64_t sequence;
    uint64_t first_stream_sample;
    int64_t master_enable_before_us;
    int64_t master_enable_after_us;
    int64_t read_done_us;
    uint32_t sample_count;
    uint32_t flags;
    uint8_t sensor_id;
    uint8_t format;
    uint8_t slot;
    uint8_t representation;
    int32_t gain_mdb;
    uint32_t calibration_id;
    char adc_mpn[8];
    uint32_t settling_samples;
    uint32_t clipping_code_hits;
    capture_counters_t counters;
    uint32_t usb_dropped_packets;
    uint32_t vbat_mv;
    uint32_t crc;
} capture_dual_header_t;

typedef struct {
    capture_dual_header_t header;
    uint32_t samples[CAPTURE_PACKET_SAMPLES];
} capture_dual_frame_t;

// Payload NULL tạo record kết thúc epoch.
size_t capture_dual_encode(capture_dual_frame_t *frame, capture_dual_stream_t stream,
                          const capture_dual_metadata_t *meta, const uint32_t *samples,
                          uint32_t usb_drops, uint32_t vbat_mv, bool failed);
