#include "dsp_sos.h"

#include <limits.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define FS_IN_HZ    (16000.0)
#define TEST_SAMPLES (48000U)
#define SETTLE_IN   (16000U)
#define BLOCK_SIZE  (256U)

static const double k_pi = 3.14159265358979323846;

static uint32_t pack_i2s24_msb(double norm_sample)
{
    if (norm_sample > 0.9999998) {
        norm_sample = 0.9999998;
    } else if (norm_sample < -1.0) {
        norm_sample = -1.0;
    }
    const int32_t s24 = (int32_t)(norm_sample * 8388608.0);
    return (uint32_t)s24 << 8;
}

static double measure_sine_gain_db(dsp_mode_t mode,
                                   bool decimate_8k,
                                   double freq_hz,
                                   double amplitude,
                                   size_t *out_total_samples)
{
    static uint32_t in_words[TEST_SAMPLES];
    static int16_t out_pcm[TEST_SAMPLES];

    for (size_t i = 0; i < TEST_SAMPLES; ++i) {
        const double s = amplitude * sin(2.0 * k_pi * freq_hz * (double)i / FS_IN_HZ);
        in_words[i] = pack_i2s24_msb(s);
    }

    dsp_pipeline_t p;
    dsp_pipeline_init(&p, mode, decimate_8k, 0);

    size_t total_out = 0;
    uint32_t clips = 0;
    for (size_t off = 0; off < TEST_SAMPLES; off += BLOCK_SIZE) {
        const size_t n = (TEST_SAMPLES - off) > BLOCK_SIZE ? BLOCK_SIZE : (TEST_SAMPLES - off);
        const size_t produced = dsp_pipeline_process_i2s32_to_pcm16(
            &p, &in_words[off], n, &out_pcm[total_out], &clips);
        total_out += produced;
    }

    if (out_total_samples != NULL) {
        *out_total_samples = total_out;
    }

    const size_t settle_out = decimate_8k ? (SETTLE_IN / 2U) : SETTLE_IN;
    double sum_sq = 0.0;
    size_t meas_n = 0;
    for (size_t i = settle_out; i < total_out; ++i) {
        const double v = (double)out_pcm[i] / 32767.0;
        sum_sq += v * v;
        ++meas_n;
    }

    const double out_rms = sqrt(sum_sq / (double)meas_n);
    const double in_rms = amplitude / sqrt(2.0);
    const double ratio = out_rms / in_rms;
    return 20.0 * log10(ratio > 1e-12 ? ratio : 1e-12);
}

static bool check_case(const char *name, bool ok, double measured_db, const char *expect)
{
    printf("%-34s measured=%8.2f dB  expect=%-14s  %s\n",
           name, measured_db, expect, ok ? "PASS" : "FAIL");
    return ok;
}

int main(void)
{
    bool all_ok = true;

    /* 1. Heart 20-500 Hz @ 16 kHz */
    const double heart_100 = measure_sine_gain_db(DSP_MODE_HEART, false, 100.0, 0.25, NULL);
    all_ok &= check_case("heart_16k_pass_100Hz", fabs(heart_100) < 1.5, heart_100, "|g| < 1.5 dB");

    const double heart_1500 = measure_sine_gain_db(DSP_MODE_HEART, false, 1500.0, 0.25, NULL);
    all_ok &= check_case("heart_16k_stop_1500Hz", heart_1500 < -15.0, heart_1500, "g < -15 dB");

    /* 2. Lung 50-2000 Hz @ 16 kHz */
    const double lung_400 = measure_sine_gain_db(DSP_MODE_LUNG, false, 400.0, 0.25, NULL);
    all_ok &= check_case("lung_16k_pass_400Hz", fabs(lung_400) < 1.5, lung_400, "|g| < 1.5 dB");

    const double lung_10 = measure_sine_gain_db(DSP_MODE_LUNG, false, 10.0, 0.25, NULL);
    all_ok &= check_case("lung_16k_stop_10Hz", lung_10 < -20.0, lung_10, "g < -20 dB");

    /* 3. 8 kHz decimation: exact half sample count + >20 dB alias attenuation at 5 kHz */
    size_t out_n_8k = 0;
    const double aa_5000 = measure_sine_gain_db(DSP_MODE_RAW, true, 5000.0, 0.25, &out_n_8k);
    const bool half_ok = (out_n_8k == TEST_SAMPLES / 2U);
    printf("%-34s produced=%8zu     expect=%-14u  %s\n",
           "decim_8k_sample_count", out_n_8k, TEST_SAMPLES / 2U, half_ok ? "PASS" : "FAIL");
    all_ok &= half_ok;
    all_ok &= check_case("decim_8k_alias_5000Hz", aa_5000 < -20.0, aa_5000, "g < -20 dB");

    const double heart_8k_100 = measure_sine_gain_db(DSP_MODE_HEART, true, 100.0, 0.25, NULL);
    all_ok &= check_case("heart_8k_pass_100Hz", fabs(heart_8k_100) < 1.5, heart_8k_100, "|g| < 1.5 dB");

    const double lung_8k_400 = measure_sine_gain_db(DSP_MODE_LUNG, true, 400.0, 0.25, NULL);
    all_ok &= check_case("lung_8k_pass_400Hz", fabs(lung_8k_400) < 1.5, lung_8k_400, "|g| < 1.5 dB");

    /* 4. Saturation & clip counter on full-scale input with +12 dB gain */
    {
        static uint32_t fs_words[4096];
        static int16_t fs_out[4096];

        for (size_t i = 0; i < 4096U; ++i) {
            const double s = 0.99 * sin(2.0 * k_pi * 200.0 * (double)i / FS_IN_HZ);
            fs_words[i] = pack_i2s24_msb(s);
        }

        dsp_pipeline_t p;
        dsp_pipeline_init(&p, DSP_MODE_RAW, false, 12);

        uint32_t clips = 0;
        const size_t n = dsp_pipeline_process_i2s32_to_pcm16(&p, fs_words, 4096U, fs_out, &clips);
        bool hit_pos_max = false;
        bool hit_neg_min = false;
        for (size_t i = 0; i < n; ++i) {
            if (fs_out[i] == INT16_MAX) {
                hit_pos_max = true;
            }
            if (fs_out[i] == INT16_MIN) {
                hit_neg_min = true;
            }
        }
        const bool sat_ok = (n == 4096U) && (clips > 2000U) && hit_pos_max && hit_neg_min;
        printf("%-34s clips=%10lu     pos=%d neg=%d         %s\n",
               "saturation_fullscale_plus12dB", (unsigned long)clips,
               hit_pos_max ? 1 : 0, hit_neg_min ? 1 : 0, sat_ok ? "PASS" : "FAIL");
        all_ok &= sat_ok;

        /* Verify 0 clips on moderate amplitude at 0 dB gain */
        for (size_t i = 0; i < 4096U; ++i) {
            const double s = 0.25 * sin(2.0 * k_pi * 200.0 * (double)i / FS_IN_HZ);
            fs_words[i] = pack_i2s24_msb(s);
        }
        dsp_pipeline_set_gain(&p, 0);
        dsp_pipeline_reset(&p);
        uint32_t clean_clips = 0;
        (void)dsp_pipeline_process_i2s32_to_pcm16(&p, fs_words, 4096U, fs_out, &clean_clips);
        const bool clean_ok = (clean_clips == 0U);
        printf("%-34s clips=%10lu     expect=0              %s\n",
               "no_clip_moderate_0dB", (unsigned long)clean_clips, clean_ok ? "PASS" : "FAIL");
        all_ok &= clean_ok;
    }

    if (!all_ok) {
        fprintf(stderr, "DSP SOS tests FAILED\n");
        return EXIT_FAILURE;
    }
    printf("ALL DSP SOS TESTS PASSED\n");
    return EXIT_SUCCESS;
}
