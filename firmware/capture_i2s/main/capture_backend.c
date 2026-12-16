#include <stdbool.h>

#include "driver/i2s_std.h"
#include "esp_attr.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdkconfig.h"
#include "capture_backend.h"

static i2s_chan_handle_t rx;
static uint32_t stereo[CAPTURE_PACKET_SAMPLES][2];
static DRAM_ATTR volatile uint32_t dma_overflows;

static bool IRAM_ATTR on_overflow(i2s_chan_handle_t channel, i2s_event_data_t *event, void *context)
{
    (void)channel;
    (void)event;
    (void)context;
    ++dma_overflows;
    return false;
}

esp_err_t capture_backend_init(void)
{
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_AUTO, I2S_ROLE_MASTER);
    channel.dma_desc_num = 8;
    channel.dma_frame_num = CAPTURE_PACKET_SAMPLES;
    esp_err_t err = i2s_new_channel(&channel, NULL, &rx);
    if (err != ESP_OK) {
        return err;
    }
    dma_overflows = 0;
    const i2s_std_config_t config = {
        .clk_cfg = {
            .sample_rate_hz = CAPTURE_FS_HZ,
            .clk_src = I2S_CLK_SRC_DEFAULT,
            .mclk_multiple = I2S_MCLK_MULTIPLE_256,
        },
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = capture_backend_mclk_gpio,
            .bclk = CONFIG_CAPTURE_BCLK_GPIO,
            .ws = CONFIG_CAPTURE_WS_GPIO,
            .dout = I2S_GPIO_UNUSED,
#ifdef CONFIG_CAPTURE_BACKEND_ICS40730
            .din = CONFIG_CAPTURE_PCM1808_DIN_GPIO,
#else
            .din = CONFIG_CAPTURE_SD_GPIO,
#endif
        },
    };
    err = i2s_channel_init_std_mode(rx, &config);
    if (err == ESP_OK) {
        const i2s_event_callbacks_t callbacks = {.on_recv_q_ovf = on_overflow};
        err = i2s_channel_register_event_callback(rx, &callbacks, NULL);
    }
    if (err != ESP_OK) {
        capture_backend_deinit();
    }
    return err;
}

esp_err_t capture_backend_start(void)
{
#ifdef CONFIG_CAPTURE_BACKEND_ICS40730
    // MCLK đã chạy từ init; đủ 1024 chu kỳ trước khi bật RX.
    vTaskDelay(pdMS_TO_TICKS(1) + 2);
#endif
    return i2s_channel_enable(rx);
}

esp_err_t capture_backend_read(uint32_t samples[CAPTURE_PACKET_SAMPLES], capture_counters_t *counters)
{
    size_t bytes = 0;
    const esp_err_t err = i2s_channel_read(rx, stereo, sizeof(stereo), &bytes, 100);
    counters->dma_overflows = dma_overflows;
    counters->dma_timeouts += err == ESP_ERR_TIMEOUT;
    counters->short_reads += bytes != sizeof(stereo);
    if (err != ESP_OK) {
        return err;
    }
    if (bytes != sizeof(stereo)) {
        return ESP_ERR_INVALID_SIZE;
    }
    capture_select_slot(samples, stereo, capture_backend_header.channel);
    return ESP_OK;
}

esp_err_t capture_backend_stop(void)
{
    return i2s_channel_disable(rx);
}

esp_err_t capture_backend_deinit(void)
{
    const esp_err_t err = i2s_del_channel(rx);
    if (err == ESP_OK) {
        rx = NULL;
    }
    return err;
}
