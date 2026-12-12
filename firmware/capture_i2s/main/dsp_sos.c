#include "dsp_sos.h"

#include <limits.h>
#include <math.h>
#include <string.h>

#define DSP_I2S24_NORM_SCALE (8388608.0)
#define DSP_PCM16_MAX_SCALE  (32767.0)
#define DSP_DC_BLOCKER_R     (0.996)

/*
 * Exact Butterworth SOS coefficients from:
 *   scipy.signal.butter(2, band, btype='bandpass', fs=fs, output='sos')
 * and 4th-order Butterworth LPF @ 3400 Hz, fs=16000 Hz for 2:1 decimation.
 */
static const dsp_sos_coefs_t k_heart_16000[2] = {
    {
        .b0 = 0.007820208033497191,
        .b1 = 0.015640416066994383,
        .b2 = 0.007820208033497191,
        .a1 = -1.7428734165194086,
        .a2 = 0.7745023986807323,
    },
    {
        .b0 = 1.0,
        .b1 = -2.0,
        .b2 = 1.0,
        .a1 = -1.9889644585120367,
        .a2 = 0.9890306372815112,
    },
};

static const dsp_sos_coefs_t k_lung_16000[2] = {
    {
        .b0 = 0.09366783470795143,
        .b1 = 0.18733566941590285,
        .b2 = 0.09366783470795143,
        .a1 = -0.9712141483599797,
        .a2 = 0.3518159306791161,
    },
    {
        .b0 = 1.0,
        .b1 = -2.0,
        .b2 = 1.0,
        .a1 = -1.972280073372098,
        .a2 = 0.9726782747532423,
    },
};

static const dsp_sos_coefs_t k_heart_8000[2] = {
    {
        .b0 = 0.027859766117136038,
        .b1 = 0.055719532234272076,
        .b2 = 0.027859766117136038,
        .a1 = -1.4867224117354048,
        .a2 = 0.6000125837297466,
    },
    {
        .b0 = 1.0,
        .b1 = -2.0,
        .b2 = 1.0,
        .a1 = -1.9779155805740032,
        .a2 = 0.9781786648753787,
    },
};

static const dsp_sos_coefs_t k_lung_8000[2] = {
    {
        .b0 = 0.28148417518832386,
        .b1 = 0.5629683503766477,
        .b2 = 0.28148417518832386,
        .a1 = -0.022696465215157197,
        .a2 = 0.18175005619503645,
    },
    {
        .b0 = 1.0,
        .b1 = -2.0,
        .b2 = 1.0,
        .a1 = -1.9445046114319595,
        .a2 = 0.9460636916528802,
    },
};

static const dsp_sos_coefs_t k_aa_8k_from_16k[2] = {
    {
        .b0 = 0.05639757834907701,
        .b1 = 0.11279515669815401,
        .b2 = 0.05639757834907701,
        .a1 = -0.2459452006514431,
        .a2 = 0.05354502050960894,
    },
    {
        .b0 = 1.0,
        .b1 = 2.0,
        .b2 = 1.0,
        .a1 = -0.34027211798158363,
        .a2 = 0.45760923396027303,
    },
};

static dsp_mode_t sanitize_mode(dsp_mode_t mode)
{
    switch (mode) {
    case DSP_MODE_RAW:
    case DSP_MODE_HEART:
    case DSP_MODE_LUNG:
        return mode;
    default:
        return DSP_MODE_RAW;
    }
}

static int8_t clamp_gain_db(int8_t gain_db)
{
    if (gain_db < DSP_GAIN_MIN_DB) {
        return DSP_GAIN_MIN_DB;
    }
    if (gain_db > DSP_GAIN_MAX_DB) {
        return DSP_GAIN_MAX_DB;
    }
    return gain_db;
}

static double sos_step_2sec(const dsp_sos_coefs_t coefs[2],
                            dsp_sos_state_t state[2],
                            double x)
{
    for (size_t s = 0; s < 2; ++s) {
        const dsp_sos_coefs_t *c = &coefs[s];
        dsp_sos_state_t *st = &state[s];
        const double y = c->b0 * x + st->z1;
        st->z1 = c->b1 * x - c->a1 * y + st->z2;
        st->z2 = c->b2 * x - c->a2 * y;
        x = y;
    }
    return x;
}

static double dc_blocker_step(dsp_pipeline_t *p, double x)
{
    const double y = x - p->dc_x1 + DSP_DC_BLOCKER_R * p->dc_y1;
    p->dc_x1 = x;
    p->dc_y1 = y;
    return y;
}

static int16_t saturate_pcm16(double y, uint32_t *clips)
{
    const double scaled = y * DSP_PCM16_MAX_SCALE;
    if (scaled > 32767.0) {
        ++(*clips);
        return INT16_MAX;
    }
    if (scaled < -32768.0) {
        ++(*clips);
        return INT16_MIN;
    }
    if (scaled != scaled) {
        return 0;
    }
    const long rounded = (long)(scaled >= 0.0 ? (scaled + 0.5) : (scaled - 0.5));
    if (rounded > INT16_MAX) {
        ++(*clips);
        return INT16_MAX;
    }
    if (rounded < INT16_MIN) {
        ++(*clips);
        return INT16_MIN;
    }
    return (int16_t)rounded;
}

void dsp_pipeline_reset(dsp_pipeline_t *p)
{
    if (p == NULL) {
        return;
    }
    memset(p->aa_state, 0, sizeof(p->aa_state));
    memset(p->bp_state, 0, sizeof(p->bp_state));
    p->decim_phase = 0;
    p->dc_x1 = 0.0;
    p->dc_y1 = 0.0;
}

void dsp_pipeline_init(dsp_pipeline_t *p, dsp_mode_t mode, bool decimate_8k, int8_t gain_db)
{
    if (p == NULL) {
        return;
    }
    memset(p, 0, sizeof(*p));
    p->mode = sanitize_mode(mode);
    p->decimate_8k = decimate_8k;
    dsp_pipeline_set_gain(p, gain_db);
}

void dsp_pipeline_set_mode(dsp_pipeline_t *p, dsp_mode_t mode)
{
    if (p == NULL) {
        return;
    }
    const dsp_mode_t next = sanitize_mode(mode);
    if (next != p->mode) {
        p->mode = next;
        memset(p->bp_state, 0, sizeof(p->bp_state));
        p->dc_x1 = 0.0;
        p->dc_y1 = 0.0;
    }
}

void dsp_pipeline_set_gain(dsp_pipeline_t *p, int8_t gain_db)
{
    if (p == NULL) {
        return;
    }
    p->gain_db = clamp_gain_db(gain_db);
    p->gain_linear = pow(10.0, (double)p->gain_db / 20.0);
}

size_t dsp_pipeline_process_i2s32_to_pcm16(dsp_pipeline_t *p,
                                           const uint32_t *dma_words,
                                           size_t count,
                                           int16_t *out_pcm16,
                                           uint32_t *clip_hits)
{
    if (p == NULL || dma_words == NULL || out_pcm16 == NULL || count == 0) {
        return 0;
    }

    const dsp_sos_coefs_t *bp_coefs = NULL;
    if (p->mode == DSP_MODE_HEART) {
        bp_coefs = p->decimate_8k ? k_heart_8000 : k_heart_16000;
    } else if (p->mode == DSP_MODE_LUNG) {
        bp_coefs = p->decimate_8k ? k_lung_8000 : k_lung_16000;
    }

    size_t out_count = 0;
    uint32_t local_clips = 0;

    for (size_t i = 0; i < count; ++i) {
        const int32_t s24 = ((int32_t)dma_words[i]) >> 8;
        double x = (double)s24 / DSP_I2S24_NORM_SCALE;

        if (p->decimate_8k) {
            x = sos_step_2sec(k_aa_8k_from_16k, p->aa_state, x);
            const uint8_t phase = p->decim_phase;
            p->decim_phase ^= 1U;
            if (phase != 0U) {
                continue;
            }
        }

        double y;
        if (bp_coefs != NULL) {
            y = sos_step_2sec(bp_coefs, p->bp_state, x);
        } else {
            y = dc_blocker_step(p, x);
        }

        y *= p->gain_linear;
        out_pcm16[out_count++] = saturate_pcm16(y, &local_clips);
    }

    if (clip_hits != NULL) {
        *clip_hits += local_clips;
    }
    return out_count;
}
