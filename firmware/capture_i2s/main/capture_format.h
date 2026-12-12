#pragma once

#include <stddef.h>
#include <stdint.h>

#include "sdkconfig.h"

enum {
    CAPTURE_FS_HZ = 16000,
    CAPTURE_PACKET_SAMPLES = 256,
    CAPTURE_INMP441 = 1,
    CAPTURE_ICS40730 = 2,
    CAPTURE_ICS43434 = 3,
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
#if defined(CONFIG_CAPTURE_BACKEND_ICS40730) || defined(CONFIG_CAPTURE_VBAT_BENCH_BYPASS)
    uint32_t settling_discarded_samples;
#endif
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    uint32_t vbat_bypass;
    uint32_t vbat_mv;
#endif
    uint32_t crc;
} capture_header_t;

typedef struct {
    capture_header_t header;
    uint32_t samples[CAPTURE_PACKET_SAMPLES];
} capture_packet_t;

#if defined(CONFIG_CAPTURE_VBAT_BENCH_BYPASS)
enum { CAPTURE_WIRE_VERSION = 4, CAPTURE_HEADER_BYTES = 72 };
_Static_assert(offsetof(capture_header_t, vbat_bypass) == 60, "VBAT bypass offset");
_Static_assert(offsetof(capture_header_t, vbat_mv) == 64, "VBAT offset");
#elif defined(CONFIG_CAPTURE_BACKEND_ICS40730)
enum { CAPTURE_WIRE_VERSION = 3, CAPTURE_HEADER_BYTES = 64 };
#else
enum { CAPTURE_WIRE_VERSION = 2, CAPTURE_HEADER_BYTES = 60 };
#endif
#if defined(CONFIG_CAPTURE_BACKEND_ICS40730) || defined(CONFIG_CAPTURE_VBAT_BENCH_BYPASS)
_Static_assert(offsetof(capture_header_t, settling_discarded_samples) == 56, "Settling offset");
#endif
_Static_assert(offsetof(capture_header_t, crc) == CAPTURE_HEADER_BYTES - 4, "CRC offset");
_Static_assert(sizeof(capture_header_t) == CAPTURE_HEADER_BYTES, "Header size");
_Static_assert(offsetof(capture_packet_t, samples) == CAPTURE_HEADER_BYTES, "Payload offset");
_Static_assert(sizeof(capture_packet_t) == CAPTURE_HEADER_BYTES + CAPTURE_PACKET_SAMPLES * 4, "Wire size");

extern const capture_header_t capture_backend_header;
extern const unsigned capture_backend_warmup_packets;
extern const int capture_backend_mclk_gpio;

static inline void capture_select_slot(uint32_t *mono, uint32_t (*stereo)[2], unsigned slot)
{
    for (size_t i = 0; i < CAPTURE_PACKET_SAMPLES; ++i) {
        mono[i] = stereo[i][slot];
    }
}
