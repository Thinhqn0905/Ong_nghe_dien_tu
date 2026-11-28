#pragma once

#include <stddef.h>
#include <stdint.h>

enum {
    CAPTURE_FS_HZ = 16000,
    CAPTURE_PACKET_SAMPLES = 256,
    CAPTURE_WIRE_VERSION = 2,
    CAPTURE_INMP441 = 1,
    CAPTURE_ICS40730 = 2,
    CAPTURE_PHILIPS_S24_SLOT32_STEREO = 1,
    CAPTURE_DMA_I32LE = 1,
    CAPTURE_LEFT = 0,
    CAPTURE_RIGHT = 1,
    CAPTURE_GAIN_UNKNOWN_MDB = -100001,
};

typedef struct {
    uint32_t dma_overflows;
    uint32_t dma_timeouts;
    uint32_t dropped_packets;
    uint32_t short_reads;
} capture_counters_t;

typedef struct {
    uint8_t magic[4];
    uint16_t version;
    uint16_t header_bytes;
    uint32_t sequence;
    uint32_t sample_count;
    uint32_t fs_hz;
    uint8_t backend;
    uint8_t format;
    uint8_t channel;
    uint8_t representation;
    char adc_mpn[8];
    int32_t gain_mdb;
    uint32_t calibration_id;
    capture_counters_t counters;
    uint32_t crc;
} capture_header_t;

typedef struct {
    capture_header_t header;
    uint32_t samples[CAPTURE_PACKET_SAMPLES];
} capture_packet_t;

_Static_assert(offsetof(capture_header_t, crc) == 56, "CRC offset");
_Static_assert(sizeof(capture_header_t) == 60, "Header size");
_Static_assert(offsetof(capture_packet_t, samples) == 60, "Payload offset");
_Static_assert(sizeof(capture_packet_t) == 1084, "Wire size");

extern const capture_header_t capture_backend_header;
extern const unsigned capture_backend_warmup_packets;
extern const int capture_backend_mclk_gpio;

static inline void capture_select_slot(uint32_t *mono, uint32_t (*stereo)[2], unsigned slot)
{
    for (size_t i = 0; i < CAPTURE_PACKET_SAMPLES; ++i) {
        mono[i] = stereo[i][slot];
    }
}
