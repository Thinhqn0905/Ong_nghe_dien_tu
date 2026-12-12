#include "sdkconfig.h"

#ifdef CONFIG_CAPTURE_BACKEND_BLE

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"

#include "battery_adc.h"
#include "battery_state.h"
#include "ble_stetho.h"
#include "dsp_sos.h"

#ifndef CONFIG_CAPTURE_BLE_DEVICE_NAME
#define CONFIG_CAPTURE_BLE_DEVICE_NAME "StethoMonitor-S3"
#endif

#ifndef CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS
#define CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS 32
#endif

#ifndef CONFIG_CAPTURE_BCLK_GPIO
#define CONFIG_CAPTURE_BCLK_GPIO 4
#endif

#ifndef CONFIG_CAPTURE_WS_GPIO
#define CONFIG_CAPTURE_WS_GPIO 5
#endif

#ifndef CONFIG_CAPTURE_SD_GPIO
#define CONFIG_CAPTURE_SD_GPIO 6
#endif

#ifndef CONFIG_CAPTURE_VBAT_SETTLE_MS
#define CONFIG_CAPTURE_VBAT_SETTLE_MS 30
#endif

#ifndef CONFIG_CAPTURE_VBAT_PERIOD_MS
#define CONFIG_CAPTURE_VBAT_PERIOD_MS 100
#endif

#ifndef CONFIG_CAPTURE_VBAT_DEBOUNCE_READS
#define CONFIG_CAPTURE_VBAT_DEBOUNCE_READS 3
#endif

#ifndef CONFIG_CAPTURE_VBAT_STOP_MV
#define CONFIG_CAPTURE_VBAT_STOP_MV 4000
#endif

#ifndef CONFIG_CAPTURE_VBAT_WARN_MV
#define CONFIG_CAPTURE_VBAT_WARN_MV 4100
#endif

#ifndef CONFIG_CAPTURE_VBAT_HYSTERESIS_MV
#define CONFIG_CAPTURE_VBAT_HYSTERESIS_MV 50
#endif

_Static_assert(CONFIG_CAPTURE_VBAT_STOP_MV < CONFIG_CAPTURE_VBAT_WARN_MV, "VBAT threshold order");

enum {
    BLE_CAPTURE_FS_HZ = 16000,
    BLE_CAPTURE_BLOCK_SAMPLES = 256,
    BLE_CAPTURE_DMA_BLOCKS = 8,
    BLE_CAPTURE_STATUS_PERIOD_MS = 1000,
    BLE_CAPTURE_CMD_QUEUE_LEN = 16,
};

typedef enum {
    APP_EVT_START = 1,
    APP_EVT_STOP = 2,
    APP_EVT_SET_MODE = 3,
    APP_EVT_SET_GAIN = 4,
    APP_EVT_REQ_STATUS = 5,
    APP_EVT_DISCONNECTED = 6,
    APP_EVT_AUDIO_SUB = 7,
} app_evt_type_t;

typedef struct {
    app_evt_type_t type;
    uint8_t arg0;
    uint8_t arg1;
    uint8_t arg2;
    int8_t gain_db;
} app_evt_t;

static const char *const k_tag = "ble_app";

static const battery_limits_t k_battery_limits = {
    .stop_mv = CONFIG_CAPTURE_VBAT_STOP_MV,
    .warn_mv = CONFIG_CAPTURE_VBAT_WARN_MV,
    .hysteresis_mv = CONFIG_CAPTURE_VBAT_HYSTERESIS_MV,
    .debounce_reads = CONFIG_CAPTURE_VBAT_DEBOUNCE_READS,
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    .vbat_bypass = true,
#endif
};

static QueueHandle_t s_evt_queue = NULL;
static i2s_chan_handle_t s_rx_chan = NULL;
static bool s_rx_enabled = false;
static DRAM_ATTR volatile uint32_t s_dma_overflows = 0;

static uint32_t s_stereo_buf[BLE_CAPTURE_BLOCK_SAMPLES][2];
static uint32_t s_mono_buf[BLE_CAPTURE_BLOCK_SAMPLES];
static int16_t s_pcm16_buf[BLE_CAPTURE_BLOCK_SAMPLES];

static bool IRAM_ATTR on_i2s_overflow(i2s_chan_handle_t chan, i2s_event_data_t *event, void *ctx)
{
    (void)chan;
    (void)event;
    (void)ctx;
    ++s_dma_overflows;
    return false;
}

static const char *mode_name(dsp_mode_t mode)
{
    switch (mode) {
    case DSP_MODE_RAW:
        return "raw";
    case DSP_MODE_HEART:
        return "heart";
    case DSP_MODE_LUNG:
        return "lung";
    default:
        return "raw";
    }
}

static const char *battery_state_name(battery_status_t status)
{
    switch (status) {
    case BATTERY_NORMAL:
        return "NORMAL";
    case BATTERY_WARN:
        return "WARN";
    case BATTERY_STOP:
        return "STOP";
    case BATTERY_BYPASS:
        return "BYPASS";
    default:
        return "STOP";
    }
}

static const char *sensor_name(uint8_t sensor)
{
    switch (sensor) {
    case BLE_STETHO_SENSOR_ICS43434:
        return "ICS43434";
    case BLE_STETHO_SENSOR_ICS40730:
        return "ICS40730";
    case BLE_STETHO_SENSOR_DUAL:
        return "Dual";
    default:
        return "ICS43434";
    }
}

static void enqueue_evt(const app_evt_t *evt)
{
    if (s_evt_queue != NULL) {
        (void)xQueueSend(s_evt_queue, evt, 0);
    }
}

static void cb_on_start(uint8_t mode, uint8_t rate, uint8_t sensor, void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {
        .type = APP_EVT_START,
        .arg0 = mode,
        .arg1 = rate,
        .arg2 = sensor,
    };
    enqueue_evt(&evt);
}

static void cb_on_stop(void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {.type = APP_EVT_STOP};
    enqueue_evt(&evt);
}

static void cb_on_set_mode(uint8_t mode, void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {.type = APP_EVT_SET_MODE, .arg0 = mode};
    enqueue_evt(&evt);
}

static void cb_on_set_gain(int8_t gain_db, void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {.type = APP_EVT_SET_GAIN, .gain_db = gain_db};
    enqueue_evt(&evt);
}

static void cb_on_req_status(void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {.type = APP_EVT_REQ_STATUS};
    enqueue_evt(&evt);
}

static void cb_on_connection_change(bool connected, void *ctx)
{
    (void)ctx;
    if (!connected) {
        const app_evt_t evt = {.type = APP_EVT_DISCONNECTED};
        enqueue_evt(&evt);
    }
}

static void cb_on_audio_subscribe(bool enabled, void *ctx)
{
    (void)ctx;
    const app_evt_t evt = {.type = APP_EVT_AUDIO_SUB, .arg0 = enabled ? 1U : 0U};
    enqueue_evt(&evt);
}

static uint32_t read_boot_min_mv(void)
{
    vTaskDelay(pdMS_TO_TICKS(CONFIG_CAPTURE_VBAT_SETTLE_MS) + 1);
    uint32_t min_mv = BATTERY_INVALID_MV;
    for (unsigned i = 0; i < k_battery_limits.debounce_reads; ++i) {
        if (i != 0) {
            vTaskDelay(pdMS_TO_TICKS(CONFIG_CAPTURE_VBAT_PERIOD_MS) + 1);
        }
        const uint32_t mv = battery_adc_read_mv();
        if (mv == BATTERY_INVALID_MV) {
            return mv;
        }
        if (mv < min_mv) {
            min_mv = mv;
        }
    }
    return min_mv;
}

static void stop_i2s_rx(void)
{
    if (s_rx_chan != NULL) {
        if (s_rx_enabled) {
            ESP_ERROR_CHECK_WITHOUT_ABORT(i2s_channel_disable(s_rx_chan));
            s_rx_enabled = false;
        }
        ESP_ERROR_CHECK_WITHOUT_ABORT(i2s_del_channel(s_rx_chan));
        s_rx_chan = NULL;
    }
}

static esp_err_t start_i2s_rx(void)
{
    stop_i2s_rx();

    i2s_chan_config_t chan_cfg = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    chan_cfg.dma_desc_num = BLE_CAPTURE_DMA_BLOCKS;
    chan_cfg.dma_frame_num = BLE_CAPTURE_BLOCK_SAMPLES;

    esp_err_t err = i2s_new_channel(&chan_cfg, NULL, &s_rx_chan);
    if (err != ESP_OK) {
        ESP_LOGE(k_tag, "i2s_new_channel failed: %s", esp_err_to_name(err));
        return err;
    }

    s_dma_overflows = 0;
    const i2s_std_config_t std_cfg = {
        .clk_cfg = {
            .sample_rate_hz = BLE_CAPTURE_FS_HZ,
            .clk_src = I2S_CLK_SRC_DEFAULT,
            .mclk_multiple = I2S_MCLK_MULTIPLE_256,
        },
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = CONFIG_CAPTURE_BCLK_GPIO,
            .ws = CONFIG_CAPTURE_WS_GPIO,
            .dout = I2S_GPIO_UNUSED,
            .din = CONFIG_CAPTURE_SD_GPIO,
        },
    };

    err = i2s_channel_init_std_mode(s_rx_chan, &std_cfg);
    if (err == ESP_OK) {
        const i2s_event_callbacks_t cbs = {.on_recv_q_ovf = on_i2s_overflow};
        err = i2s_channel_register_event_callback(s_rx_chan, &cbs, NULL);
    }
    if (err == ESP_OK) {
        err = i2s_channel_enable(s_rx_chan);
        s_rx_enabled = (err == ESP_OK);
    }
    if (err != ESP_OK) {
        ESP_LOGE(k_tag, "ICS-43434 I2S RX init/enable failed: %s", esp_err_to_name(err));
        stop_i2s_rx();
    }
    return err;
}

static void publish_status_json(uint8_t sensor,
                                dsp_mode_t mode,
                                bool decimate_8k,
                                uint32_t vbat_mv,
                                battery_status_t vbat_state,
                                uint32_t seq,
                                uint32_t drops,
                                uint32_t clip)
{
    char json[256];
    const uint32_t mv_out = (vbat_mv == BATTERY_INVALID_MV) ? 0U : vbat_mv;
    const unsigned fs_hz = decimate_8k ? 8000U : 16000U;
    (void)snprintf(json, sizeof(json),
                   "{\"sensor\":\"%s\",\"mode\":\"%s\",\"fs\":%u,\"enc\":\"pcm16\","
                   "\"vbat_mv\":%lu,\"vbat_state\":\"%s\",\"seq\":%lu,"
                   "\"drops\":%lu,\"clip\":%lu,\"mtu\":%u}",
                   sensor_name(sensor),
                   mode_name(mode),
                   fs_hz,
                   (unsigned long)mv_out,
                   battery_state_name(vbat_state),
                   (unsigned long)seq,
                   (unsigned long)drops,
                   (unsigned long)clip,
                   (unsigned)ble_stetho_get_mtu());
    (void)ble_stetho_send_status(json);
}

void app_main(void)
{
    const esp_reset_reason_t reset = esp_reset_reason();
    ESP_LOGI(k_tag, "BLE StethoMonitor boot (reset_reason=%d)", (int)reset);
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    ESP_LOGW(k_tag, "VBAT BYPASS active: use current-limited 3.3 V lab supply only.");
#endif

    const esp_err_t adc_err = battery_adc_init();
    if (adc_err != ESP_OK) {
        ESP_LOGE(k_tag, "battery_adc_init failed: %s", esp_err_to_name(adc_err));
    }
    uint32_t vbat_mv = (adc_err == ESP_OK) ? read_boot_min_mv() : BATTERY_INVALID_MV;
    battery_state_t battery = battery_start(&k_battery_limits, vbat_mv);
    ESP_LOGI(k_tag, "Boot VBAT=%lu mV state=%s",
             (unsigned long)(vbat_mv == BATTERY_INVALID_MV ? 0U : vbat_mv),
             battery_state_name(battery.status));
    if (battery.status == BATTERY_STOP) {
        ESP_LOGE(k_tag, "VBAT STOP at boot; halting before BLE/I2S init.");
        return;
    }

    s_evt_queue = xQueueCreate(BLE_CAPTURE_CMD_QUEUE_LEN, sizeof(app_evt_t));
    if (s_evt_queue == NULL) {
        ESP_LOGE(k_tag, "Failed to allocate event queue");
        return;
    }

    const ble_stetho_callbacks_t ble_cbs = {
        .on_start = cb_on_start,
        .on_stop = cb_on_stop,
        .on_set_mode = cb_on_set_mode,
        .on_set_gain = cb_on_set_gain,
        .on_req_status = cb_on_req_status,
        .on_connection_change = cb_on_connection_change,
        .on_audio_subscribe = cb_on_audio_subscribe,
        .ctx = NULL,
    };
    const esp_err_t ble_err = ble_stetho_init(CONFIG_CAPTURE_BLE_DEVICE_NAME, &ble_cbs);
    if (ble_err != ESP_OK) {
        ESP_LOGE(k_tag, "ble_stetho_init failed: %s", esp_err_to_name(ble_err));
        return;
    }

    dsp_pipeline_t dsp;
    dsp_mode_t mode = DSP_MODE_HEART;
    bool decimate_8k = false;
    int8_t gain_db = 0;
    uint8_t sensor = BLE_STETHO_SENSOR_ICS43434;
    dsp_pipeline_init(&dsp, mode, decimate_8k, gain_db);

    bool streaming = false;
    unsigned warmup_remaining = 0;
    uint32_t seq = 0;
    uint32_t sample_index = 0;
    uint32_t drops = 0;
    uint32_t clip = 0;
    uint32_t prev_dma_ovf = 0;

    publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);

    const int64_t vbat_period_us = (int64_t)CONFIG_CAPTURE_VBAT_PERIOD_MS * 1000LL;
    const int64_t status_period_us = (int64_t)BLE_CAPTURE_STATUS_PERIOD_MS * 1000LL;
    int64_t next_vbat_us = esp_timer_get_time() + vbat_period_us;
    int64_t next_status_us = esp_timer_get_time() + status_period_us;

    for (;;) {
        app_evt_t evt;
        const TickType_t wait_ticks = streaming ? 0 : pdMS_TO_TICKS(50);
        while (xQueueReceive(s_evt_queue, &evt, wait_ticks) == pdTRUE) {
            switch (evt.type) {
            case APP_EVT_START:
                if (battery.status == BATTERY_STOP) {
                    ESP_LOGW(k_tag, "START rejected: VBAT STOP");
                    publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                    break;
                }
                mode = (evt.arg0 <= DSP_MODE_LUNG) ? (dsp_mode_t)evt.arg0 : DSP_MODE_HEART;
                decimate_8k = (evt.arg1 == BLE_STETHO_RATE_8KHZ);
                if (evt.arg2 != BLE_STETHO_SENSOR_ICS43434) {
                    ESP_LOGW(k_tag, "Requested sensor=%u; BLE backend uses ICS-43434 on GPIO4/5/6",
                             (unsigned)evt.arg2);
                }
                sensor = BLE_STETHO_SENSOR_ICS43434;
                seq = 0;
                sample_index = 0;
                drops = 0;
                clip = 0;
                prev_dma_ovf = 0;
                dsp_pipeline_init(&dsp, mode, decimate_8k, gain_db);

                if (start_i2s_rx() == ESP_OK) {
                    streaming = true;
                    warmup_remaining = CONFIG_CAPTURE_ICS43434_WARMUP_BLOCKS;
                    ESP_LOGI(k_tag, "Capture started: mode=%s fs=%u gain=%d dB warmup=%u",
                             mode_name(mode), decimate_8k ? 8000U : 16000U, (int)gain_db,
                             warmup_remaining);
                } else {
                    streaming = false;
                }
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = esp_timer_get_time() + status_period_us;
                break;

            case APP_EVT_STOP:
            case APP_EVT_DISCONNECTED:
                if (streaming) {
                    stop_i2s_rx();
                    streaming = false;
                    ESP_LOGI(k_tag, "Capture stopped (%s)",
                             evt.type == APP_EVT_DISCONNECTED ? "disconnected" : "STOP cmd");
                }
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = esp_timer_get_time() + status_period_us;
                break;

            case APP_EVT_SET_MODE:
                mode = (evt.arg0 <= DSP_MODE_LUNG) ? (dsp_mode_t)evt.arg0 : mode;
                dsp_pipeline_set_mode(&dsp, mode);
                ESP_LOGI(k_tag, "DSP mode -> %s", mode_name(mode));
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = esp_timer_get_time() + status_period_us;
                break;

            case APP_EVT_SET_GAIN:
                dsp_pipeline_set_gain(&dsp, evt.gain_db);
                gain_db = dsp.gain_db;
                ESP_LOGI(k_tag, "DSP gain -> %d dB", (int)gain_db);
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = esp_timer_get_time() + status_period_us;
                break;

            case APP_EVT_REQ_STATUS:
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = esp_timer_get_time() + status_period_us;
                break;

            case APP_EVT_AUDIO_SUB:
                ESP_LOGI(k_tag, "Audio subscribe=%u (streaming=%d)",
                         (unsigned)evt.arg0, streaming ? 1 : 0);
                break;
            }
            if (streaming) {
                /* Drain remaining queued events non-blocking before next DMA read */
                continue;
            }
            break;
        }

        const int64_t now_us = esp_timer_get_time();
        if (now_us >= next_vbat_us) {
            vbat_mv = (adc_err == ESP_OK) ? battery_adc_read_mv() : BATTERY_INVALID_MV;
            next_vbat_us = now_us + vbat_period_us;
            const battery_status_t prev_state = battery.status;
            battery_update(&battery, &k_battery_limits, vbat_mv);
            if (battery.status != prev_state) {
                ESP_LOGW(k_tag, "VBAT state %s -> %s (%lu mV)",
                         battery_state_name(prev_state),
                         battery_state_name(battery.status),
                         (unsigned long)(vbat_mv == BATTERY_INVALID_MV ? 0U : vbat_mv));
                if (battery.status == BATTERY_STOP && streaming) {
                    stop_i2s_rx();
                    streaming = false;
                    ESP_LOGE(k_tag, "VBAT STOP: capture halted safely.");
                }
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
                next_status_us = now_us + status_period_us;
            }
        }

        if (now_us >= next_status_us) {
            publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
            next_status_us = now_us + status_period_us;
        }

        if (!streaming) {
            continue;
        }

        size_t bytes_read = 0;
        const esp_err_t i2s_err = i2s_channel_read(s_rx_chan, s_stereo_buf,
                                                   sizeof(s_stereo_buf), &bytes_read, 100);
        const uint32_t cur_ovf = s_dma_overflows;
        if (cur_ovf > prev_dma_ovf) {
            drops += (cur_ovf - prev_dma_ovf);
            prev_dma_ovf = cur_ovf;
        }

        if (i2s_err != ESP_OK || bytes_read != sizeof(s_stereo_buf)) {
            ++drops;
            if (i2s_err != ESP_ERR_TIMEOUT && i2s_err != ESP_OK) {
                ESP_LOGE(k_tag, "I2S read error: %s; stopping capture", esp_err_to_name(i2s_err));
                stop_i2s_rx();
                streaming = false;
                publish_status_json(sensor, mode, decimate_8k, vbat_mv, battery.status, seq, drops, clip);
            }
            continue;
        }

        if (warmup_remaining > 0) {
            --warmup_remaining;
            continue;
        }

        for (size_t i = 0; i < BLE_CAPTURE_BLOCK_SAMPLES; ++i) {
            s_mono_buf[i] = s_stereo_buf[i][0];
        }

        const size_t out_samples = dsp_pipeline_process_i2s32_to_pcm16(
            &dsp, s_mono_buf, BLE_CAPTURE_BLOCK_SAMPLES, s_pcm16_buf, &clip);

        if (ble_stetho_is_audio_subscribed() && out_samples > 0) {
            (void)ble_stetho_send_audio(&seq, &sample_index, s_pcm16_buf, out_samples, &drops);
        }
    }
}

#endif /* CONFIG_CAPTURE_BACKEND_BLE */
