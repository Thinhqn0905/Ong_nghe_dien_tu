#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define DSP_GAIN_MIN_DB (-12)
#define DSP_GAIN_MAX_DB (24)

typedef enum {
    DSP_MODE_RAW = 0,
    DSP_MODE_HEART = 1,
    DSP_MODE_LUNG = 2,
} dsp_mode_t;

typedef struct {
    double b0;
    double b1;
    double b2;
    double a1;
    double a2;
} dsp_sos_coefs_t;

typedef struct {
    double z1;
    double z2;
} dsp_sos_state_t;

typedef struct {
    dsp_mode_t mode;
    bool decimate_8k;
    int8_t gain_db;
    double gain_linear;

    /* 2-section SOS states for anti-alias LPF (16 kHz -> 8 kHz) */
    dsp_sos_state_t aa_state[2];
    uint8_t decim_phase;

    /* 2-section SOS states for active bandpass mode */
    dsp_sos_state_t bp_state[2];

    /* 1st-order DC blocker state for RAW mode */
    double dc_x1;
    double dc_y1;
} dsp_pipeline_t;

void dsp_pipeline_init(dsp_pipeline_t *p, dsp_mode_t mode, bool decimate_8k, int8_t gain_db);
void dsp_pipeline_set_mode(dsp_pipeline_t *p, dsp_mode_t mode);
void dsp_pipeline_set_gain(dsp_pipeline_t *p, int8_t gain_db);
void dsp_pipeline_reset(dsp_pipeline_t *p);

/*
 * Processes `count` 32-bit I2S DMA words (24-bit signed MSB-aligned) at 16 kHz
 * into PCM16 mono samples in `out_pcm16`.
 * - Returns the number of PCM16 samples written (`count` at 16 kHz, or
 *   approximately `count / 2` when `decimate_8k` is true).
 * - If `clip_hits` is non-NULL, increments `*clip_hits` by the number of
 *   saturated output samples.
 */
size_t dsp_pipeline_process_i2s32_to_pcm16(dsp_pipeline_t *p,
                                           const uint32_t *dma_words,
                                           size_t count,
                                           int16_t *out_pcm16,
                                           uint32_t *clip_hits);

#ifdef __cplusplus
}
#endif
