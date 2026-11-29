#pragma once

#include <stdbool.h>

#include "esp_err.h"
#include "capture_format.h"

typedef enum {
    DIGITAL_ONLY,
    ANALOG_ONLY,
    DUAL_CAPTURE,
} capture_dual_mode_t;

typedef enum {
    CAPTURE_DUAL_DIGITAL,
    CAPTURE_DUAL_ANALOG,
    CAPTURE_DUAL_STREAM_COUNT,
} capture_dual_stream_t;

// Metadata trong RAM. Chưa là wire format.
typedef struct {
    uint32_t epoch;
    uint64_t block_sequence;
    uint64_t first_stream_sample;
    int64_t master_enable_before_us;
    int64_t master_enable_after_us;
    int64_t read_done_us;
    uint32_t nominal_fs_hz;
    uint32_t nominal_bclk_hz;
    uint32_t nominal_mclk_hz;
    uint32_t sample_count;
    uint32_t settling_samples;
    uint32_t clipping_code_hits;
    int32_t gain_mdb;
    uint32_t calibration_id;
    capture_counters_t counters;
    bool settling;
} capture_dual_metadata_t;

typedef struct {
    capture_dual_metadata_t metadata;
    uint32_t samples[CAPTURE_PACKET_SAMPLES];
} capture_dual_block_t;

// Một task sở hữu phiên. Cấp nguồn ổn định cho các nhánh đã lắp.
esp_err_t capture_dual_start(capture_dual_mode_t mode, uint32_t epoch);
// Đọc luân phiên khi thu cả hai. Khi lỗi, giữ metadata và đóng epoch.
esp_err_t capture_dual_read(capture_dual_stream_t stream, capture_dual_block_t *block);
esp_err_t capture_dual_stop(void);
capture_dual_metadata_t capture_dual_snapshot(capture_dual_stream_t stream);
esp_err_t capture_dual_close(void);
