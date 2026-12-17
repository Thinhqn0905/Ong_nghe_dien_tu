#include "capture_dual.h"

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "esp_attr.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

enum {
    DIN2 = CONFIG_CAPTURE_DUAL_DIN2_GPIO,
    BCLK = CONFIG_CAPTURE_BCLK_GPIO,
    WS = CONFIG_CAPTURE_WS_GPIO,
    DIN1 = CONFIG_CAPTURE_SD_GPIO,
    MCLK = CONFIG_CAPTURE_PCM1808_MCLK_GPIO,
    DMA_BLOCKS = 8,
    ANALOG_WARMUP = (CONFIG_CAPTURE_PCM1808_SETTLING_MS * (CAPTURE_FS_HZ / 1000)
                    + CAPTURE_PACKET_SAMPLES - 1) / CAPTURE_PACKET_SAMPLES,
#ifdef CONFIG_CAPTURE_DUAL_DIGITAL_ICS43434
    DIGITAL_WARMUP = CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS,
#else
    DIGITAL_WARMUP = 32,
#endif
};

_Static_assert(GPIO_IS_VALID_GPIO(DIN2), "Invalid DIN2 GPIO");
_Static_assert(DIN2 != 0 && DIN2 != 3 && DIN2 != 45 && DIN2 != 46 &&
               !(DIN2 >= 26 && DIN2 <= 37) && DIN2 != 19 && DIN2 != 20 &&
               DIN2 != 43 && DIN2 != 44 && DIN2 != CONFIG_CAPTURE_UART_TX_GPIO &&
               DIN2 != CONFIG_CAPTURE_VBAT_GPIO && DIN2 != 7 &&
               DIN2 != BCLK && DIN2 != WS && DIN2 != DIN1 && DIN2 != MCLK, "DIN2 GPIO conflict");

typedef struct {
    i2s_chan_handle_t rx;
    bool enabled;
    uint32_t overflows;
    capture_dual_metadata_t metadata;
} dual_rx_t;

static dual_rx_t inputs[CAPTURE_DUAL_STREAM_COUNT];
static portMUX_TYPE overflow_lock = portMUX_INITIALIZER_UNLOCKED;
static uint32_t stereo[CAPTURE_PACKET_SAMPLES][2];
static bool failed;

static bool IRAM_ATTR on_overflow(i2s_chan_handle_t rx, i2s_event_data_t *event, void *context)
{
    (void)rx;
    (void)event;
    dual_rx_t *input = context;
    portENTER_CRITICAL_ISR(&overflow_lock);
    ++input->overflows;
    portEXIT_CRITICAL_ISR(&overflow_lock);
    return false;
}

static uint32_t overflow_count(const dual_rx_t *input)
{
    portENTER_CRITICAL(&overflow_lock);
    const uint32_t count = input->overflows;
    portEXIT_CRITICAL(&overflow_lock);
    return count;
}

static esp_err_t init_rx(dual_rx_t *input, bool master, int din)
{
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(
        master ? I2S_NUM_0 : I2S_NUM_1, master ? I2S_ROLE_MASTER : I2S_ROLE_SLAVE);
    channel.dma_desc_num = DMA_BLOCKS;
    channel.dma_frame_num = CAPTURE_PACKET_SAMPLES;
    esp_err_t err = i2s_new_channel(&channel, NULL, &input->rx);
    if (err != ESP_OK) {
        return err;
    }

    const i2s_std_config_t config = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(CAPTURE_FS_HZ),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = master ? MCLK : I2S_GPIO_UNUSED,
            .bclk = BCLK,
            .ws = WS,
            .dout = I2S_GPIO_UNUSED,
            .din = din,
        },
    };
    err = i2s_channel_init_std_mode(input->rx, &config);
    if (err != ESP_OK) {
        return err;
    }
    const i2s_event_callbacks_t callbacks = {.on_recv_q_ovf = on_overflow};
    return i2s_channel_register_event_callback(input->rx, &callbacks, input);
}

esp_err_t capture_dual_stop(void)
{
    failed = true;
    esp_err_t result = ESP_OK;
    for (unsigned i = 0; i < CAPTURE_DUAL_STREAM_COUNT; ++i) {
        dual_rx_t *input = &inputs[i];
        if (input->enabled) {
            const esp_err_t err = i2s_channel_disable(input->rx);
            if (err == ESP_OK) {
                input->enabled = false;
            } else if (result == ESP_OK) {
                result = err;
            }
        }
    }
    return result;
}

capture_dual_metadata_t capture_dual_snapshot(capture_dual_stream_t stream)
{
    const dual_rx_t *input = &inputs[stream];
    capture_dual_metadata_t meta = input->metadata;
    meta.counters.dma_overflows = overflow_count(input);
    return meta;
}

esp_err_t capture_dual_close(void)
{
    esp_err_t result = capture_dual_stop();
    // Bỏ RX slave trước khi giải phóng MCLK.
    for (unsigned i = CAPTURE_DUAL_STREAM_COUNT; i > 0; --i) {
        dual_rx_t *input = &inputs[i - 1];
        if (input->rx != NULL && !input->enabled) {
            const esp_err_t err = i2s_del_channel(input->rx);
            if (err == ESP_OK) {
                *input = (dual_rx_t){0};
            } else if (result == ESP_OK) {
                result = err;
            }
        }
    }
    return result;
}

esp_err_t capture_dual_start(capture_dual_mode_t mode, uint32_t epoch)
{
    if (mode != DIGITAL_ONLY && mode != ANALOG_ONLY && mode != DUAL_CAPTURE) {
        return ESP_ERR_INVALID_ARG;
    }
    dual_rx_t *digital = &inputs[CAPTURE_DUAL_DIGITAL];
    dual_rx_t *analog = &inputs[CAPTURE_DUAL_ANALOG];
    if (digital->rx != NULL || analog->rx != NULL) {
        return ESP_ERR_INVALID_STATE;
    }
    failed = false;

    const bool use_slave = mode == DUAL_CAPTURE;
    dual_rx_t *master = mode == ANALOG_ONLY ? analog : digital;
    const int master_din = mode == ANALOG_ONLY ? DIN2 : DIN1;
    esp_err_t err = use_slave ? init_rx(analog, false, DIN2) : ESP_OK;
    if (err == ESP_OK) {
        err = init_rx(master, true, master_din);
    }
    if (err == ESP_OK) {
        // SCKI chạy trước BCK/LRCK.
        vTaskDelay(pdMS_TO_TICKS(1) + 2);
    }
    if (err == ESP_OK && use_slave) {
        err = i2s_channel_enable(analog->rx);
        analog->enabled = err == ESP_OK;
    }
    if (err == ESP_OK) {
        const int64_t before_us = esp_timer_get_time();
        err = i2s_channel_enable(master->rx);
        const int64_t after_us = esp_timer_get_time();
        master->enabled = err == ESP_OK;
        const capture_dual_metadata_t common = {
            .epoch = epoch,
            .master_enable_before_us = before_us,
            .master_enable_after_us = after_us,
            .nominal_fs_hz = CAPTURE_FS_HZ,
            .nominal_bclk_hz = 64 * CAPTURE_FS_HZ,
            .nominal_mclk_hz = 256 * CAPTURE_FS_HZ,
        };
        digital->metadata = common;
        digital->metadata.calibration_id = CONFIG_CAPTURE_CALIBRATION_ID;
        analog->metadata = common;
        analog->metadata.calibration_id = CONFIG_CAPTURE_DUAL_ANALOG_CALIBRATION_ID;
        analog->metadata.gain_mdb = CONFIG_CAPTURE_PCM1808_GAIN_MDB;
    }
    if (err != ESP_OK) {
        ESP_ERROR_CHECK_WITHOUT_ABORT(capture_dual_close());
    }
    return err;
}

esp_err_t capture_dual_read(capture_dual_stream_t stream, capture_dual_block_t *block)
{
    if ((unsigned)stream >= CAPTURE_DUAL_STREAM_COUNT || block == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    dual_rx_t *input = &inputs[stream];
    if (!input->enabled || failed) {
        return ESP_ERR_INVALID_STATE;
    }

    size_t bytes = 0;
    esp_err_t err = i2s_channel_read(input->rx, stereo, sizeof(stereo), &bytes, 100);
    block->metadata = capture_dual_snapshot(stream);
    capture_dual_metadata_t *meta = &block->metadata;
    meta->read_done_us = esp_timer_get_time();
    meta->sample_count = 0;
    meta->counters.dma_timeouts += err == ESP_ERR_TIMEOUT;
    meta->counters.short_reads += bytes != sizeof(stereo);
    const unsigned warmup = stream == CAPTURE_DUAL_ANALOG ? ANALOG_WARMUP : DIGITAL_WARMUP;
    meta->settling = meta->block_sequence < warmup;
    if (err != ESP_OK || bytes != sizeof(stereo) || meta->counters.dma_overflows != 0) {
        failed = true;
        ++meta->counters.dropped_packets;
        input->metadata.counters = meta->counters;
        return err != ESP_OK ? err : (bytes != sizeof(stereo) ? ESP_ERR_INVALID_SIZE : ESP_FAIL);
    }

    const unsigned slot = stream == CAPTURE_DUAL_ANALOG ? CONFIG_CAPTURE_PCM1808_CHANNEL : CAPTURE_LEFT;
    capture_select_slot(block->samples, stereo, slot);
    meta->sample_count = CAPTURE_PACKET_SAMPLES;
    if (meta->settling) {
        meta->settling_samples += CAPTURE_PACKET_SAMPLES;
    }
    for (unsigned i = 0; i < CAPTURE_PACKET_SAMPLES; ++i) {
        const uint32_t code = block->samples[i] >> 8;
        meta->clipping_code_hits += code == 0x7fffff || code == 0x800000;
    }

    input->metadata = *meta;
    ++input->metadata.block_sequence;
    input->metadata.first_stream_sample += CAPTURE_PACKET_SAMPLES;
    return ESP_OK;
}
