#include "battery_adc.h"
#include "battery_state.h"
#include "capture_dual_wire.h"
#include "driver/usb_serial_jtag.h"
#include "esp_log.h"
#include "esp_random.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#if CONFIG_ESP_CONSOLE_UART_NUM != 0 || !defined(CONFIG_ESP_CONSOLE_SECONDARY_NONE)
#error "Keep all application logs off USB"
#endif

enum { USB_TX_BYTES = 8192, USB_RX_BYTES = 256, MAX_EPOCH_SECONDS = 1800 };

static const char *const tag = "dual";
static capture_dual_block_t block;
static capture_dual_frame_t frame;
static const battery_limits_t limits = {
    .stop_mv = CONFIG_CAPTURE_VBAT_STOP_MV,
    .warn_mv = CONFIG_CAPTURE_VBAT_WARN_MV,
    .hysteresis_mv = CONFIG_CAPTURE_VBAT_HYSTERESIS_MV,
    .debounce_reads = CONFIG_CAPTURE_VBAT_DEBOUNCE_READS,
};

static uint32_t read_boot_min_mv(void)
{
    uint32_t min_mv = BATTERY_INVALID_MV;
    for (unsigned i = 0; i < limits.debounce_reads; ++i) {
        const uint32_t mv = battery_adc_read_mv();
        if (mv == BATTERY_INVALID_MV) {
            return mv;
        }
        if (mv < min_mv) {
            min_mv = mv;
        }
        if (i + 1 < limits.debounce_reads) {
            vTaskDelay(pdMS_TO_TICKS(CONFIG_CAPTURE_VBAT_PERIOD_MS) + 1);
        }
    }
    return min_mv;
}

static bool run_epoch(capture_dual_mode_t mode, uint32_t epoch)
{
    uint32_t mv = read_boot_min_mv();
    battery_state_t battery = battery_start(&limits, mv);
    if (battery.status == BATTERY_STOP) {
        ESP_LOGE(tag, "VBAT STOP: %lu mV", (unsigned long)mv);
        return false;
    }
    esp_err_t err = capture_dual_start(mode, epoch);
    if (err != ESP_OK) {
        ESP_LOGE(tag, "Loi khoi tao I2S: %s", esp_err_to_name(err));
        return false;
    }

    const unsigned first = mode == ANALOG_ONLY ? CAPTURE_DUAL_ANALOG : CAPTURE_DUAL_DIGITAL;
    const unsigned last = mode == DIGITAL_ONLY ? CAPTURE_DUAL_DIGITAL : CAPTURE_DUAL_ANALOG;
    uint32_t usb_drops[CAPTURE_DUAL_STREAM_COUNT] = {0};
    const int64_t period_us = CONFIG_CAPTURE_VBAT_PERIOD_MS * 1000LL;
    int64_t next_vbat_us = esp_timer_get_time() + period_us;
    const int64_t deadline = esp_timer_get_time() + MAX_EPOCH_SECONDS * 1000000LL;
    while (err == ESP_OK) {
        uint8_t command;
        if (usb_serial_jtag_read_bytes(&command, 1, 0) == 1 && command == 'Q') {
            break;
        }
        const int64_t now = esp_timer_get_time();
        if (now >= deadline) {
            err = ESP_ERR_TIMEOUT;
            break;
        }
        if (now >= next_vbat_us) {
            mv = battery_adc_read_mv();
            next_vbat_us = esp_timer_get_time() + period_us;
            const battery_status_t previous = battery.status;
            battery_update(&battery, &limits, mv);
            if (battery.status != previous) {
                ESP_LOGW(tag, "VBAT trang thai %d: %lu mV", battery.status, (unsigned long)mv);
            }
            if (battery.status == BATTERY_STOP) {
                err = ESP_ERR_INVALID_STATE;
                break;
            }
        }
        for (unsigned i = first; i <= last; ++i) {
            err = capture_dual_read(i, &block);
            if (err != ESP_OK) {
                break;
            }
            const size_t bytes = capture_dual_encode(&frame, i, &block.metadata, block.samples,
                                                     usb_drops[i], mv, false);
            if (usb_serial_jtag_write_bytes(&frame, bytes, 0) != (int)bytes) {
                ++usb_drops[i];
            }
        }
    }
    const esp_err_t stop_err = capture_dual_stop();
    capture_dual_metadata_t final[CAPTURE_DUAL_STREAM_COUNT];
    for (unsigned i = first; i <= last; ++i) {
        final[i] = capture_dual_snapshot(i);
    }
    const esp_err_t close_err = capture_dual_close();
    const bool failed = err != ESP_OK || stop_err != ESP_OK || close_err != ESP_OK;
    for (unsigned i = first; i <= last; ++i) {
        const size_t bytes = capture_dual_encode(&frame, i, &final[i], NULL, usb_drops[i], mv, failed);
        const int sent = usb_serial_jtag_write_bytes(&frame, bytes, pdMS_TO_TICKS(250) + 1);
        ESP_LOGI(tag, "Epoch %lu stream %u: USB drop=%lu DMA overflow=%lu timeout=%lu short=%lu end=%d",
                 (unsigned long)epoch, i, (unsigned long)usb_drops[i],
                 (unsigned long)final[i].counters.dma_overflows,
                 (unsigned long)final[i].counters.dma_timeouts,
                 (unsigned long)final[i].counters.short_reads, sent == (int)bytes);
    }
    if (failed) {
        ESP_LOGE(tag, "Loi epoch: run=%s stop=%s close=%s", esp_err_to_name(err),
                 esp_err_to_name(stop_err), esp_err_to_name(close_err));
    }
    return close_err == ESP_OK;
}

void app_main(void)
{
    const esp_reset_reason_t reset = esp_reset_reason();
    if (reset != ESP_RST_POWERON && reset != ESP_RST_EXT) {
        ESP_LOGE(tag, "Tu choi khoi tao sau reset %d", reset);
        return;
    }
    ESP_ERROR_CHECK(battery_adc_init());
    vTaskDelay(pdMS_TO_TICKS(CONFIG_CAPTURE_VBAT_SETTLE_MS) + 1);
    const usb_serial_jtag_driver_config_t usb = {.tx_buffer_size = USB_TX_BYTES, .rx_buffer_size = USB_RX_BYTES};
    ESP_ERROR_CHECK(usb_serial_jtag_driver_install(&usb));
    ESP_LOGI(tag, "V3 DIN2 GPIO21. Cho S (dual), D (digital) hoac A (analog).");
    uint32_t epoch = esp_random();
    for (;;) {
        uint8_t command;
        if (usb_serial_jtag_read_bytes(&command, 1, pdMS_TO_TICKS(100) + 1) != 1) {
            continue;
        }
        capture_dual_mode_t mode;
        switch (command) {
        case 'S': mode = DUAL_CAPTURE; break;
        case 'D': mode = DIGITAL_ONLY; break;
        case 'A': mode = ANALOG_ONLY; break;
        default: continue;
        }
        if (!run_epoch(mode, ++epoch)) {
            return;
        }
    }
}
