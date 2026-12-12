#include "capture_format.h"

#if defined(CONFIG_CAPTURE_BACKEND_ICS40730)
#define BACKEND_ID CAPTURE_ICS40730
#define BACKEND_ADC_MPN "PCM1808"
#define BACKEND_SLOT CONFIG_CAPTURE_PCM1808_CHANNEL
#define BACKEND_GAIN CONFIG_CAPTURE_PCM1808_GAIN_MDB
const int capture_backend_mclk_gpio = CONFIG_CAPTURE_PCM1808_MCLK_GPIO;
// Làm tròn lên theo block DMA.
const unsigned capture_backend_warmup_packets =
    (CONFIG_CAPTURE_PCM1808_SETTLING_MS * (CAPTURE_FS_HZ / 1000) + CAPTURE_PACKET_SAMPLES - 1)
    / CAPTURE_PACKET_SAMPLES;
#elif defined(CONFIG_CAPTURE_BACKEND_ICS43434)
#define BACKEND_ID CAPTURE_ICS43434
#define BACKEND_ADC_MPN {'I', 'C', 'S', '4', '3', '4', '3', '4'}
#define BACKEND_SLOT CAPTURE_LEFT
#define BACKEND_GAIN 0
const int capture_backend_mclk_gpio = -1;
const unsigned capture_backend_warmup_packets = CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS;
#else
#define BACKEND_ID CAPTURE_INMP441
#define BACKEND_ADC_MPN "INMP441"
#define BACKEND_SLOT CAPTURE_LEFT
#define BACKEND_GAIN 0
const int capture_backend_mclk_gpio = -1;
const unsigned capture_backend_warmup_packets = 32;
#endif

const capture_header_t capture_backend_header = {
    .magic = {'I', '2', 'S', '0' + CAPTURE_WIRE_VERSION},
    .version = CAPTURE_WIRE_VERSION,
    .header_bytes = sizeof(capture_header_t),
    .sample_count = CAPTURE_PACKET_SAMPLES,
    .fs_hz = CAPTURE_FS_HZ,
    .backend = BACKEND_ID,
    .format = CAPTURE_PHILIPS_S24_SLOT32_STEREO,
    .channel = BACKEND_SLOT,
    .representation = CAPTURE_DMA_I32LE,
    .adc_mpn = BACKEND_ADC_MPN,
    .gain_mdb = BACKEND_GAIN,
    .calibration_id = CONFIG_CAPTURE_CALIBRATION_ID,
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    .vbat_bypass = 1,
#endif
};
