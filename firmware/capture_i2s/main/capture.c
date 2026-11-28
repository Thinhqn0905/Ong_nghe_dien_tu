#include <stddef.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "driver/uart.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_rom_crc.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdkconfig.h"

#include "battery_adc.h"
#include "battery_state.h"
#include "capture_backend.h"

enum {
    STREAM_UART = UART_NUM_1,
    STREAM_BAUD = 921600,
    POWER_BOOT = 1 << 8,
};

_Static_assert(CONFIG_CAPTURE_VBAT_STOP_MV < CONFIG_CAPTURE_VBAT_WARN_MV, "VBAT threshold order");
#ifdef CONFIG_ESP_CONSOLE_UART_NUM
_Static_assert(CONFIG_ESP_CONSOLE_UART_NUM != STREAM_UART, "Keep console off the audio UART");
#endif
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
#ifndef CONFIG_ESP_CONSOLE_UART_NUM
#error "VBAT bypass requires a UART0 console"
#endif
_Static_assert(CONFIG_ESP_CONSOLE_UART_NUM == UART_NUM_0, "VBAT bypass warning requires UART0");
#endif

typedef struct {
    uint8_t magic[4];
    uint32_t next_sequence;
    uint32_t vbat_mv;
    uint32_t status;
    uint32_t crc;
} power_packet_t;

_Static_assert(offsetof(power_packet_t, crc) == 16 && sizeof(power_packet_t) == 20, "Power wire size");

static capture_packet_t packet;
static const battery_limits_t battery_limits = {
    .stop_mv = CONFIG_CAPTURE_VBAT_STOP_MV,
    .warn_mv = CONFIG_CAPTURE_VBAT_WARN_MV,
    .hysteresis_mv = CONFIG_CAPTURE_VBAT_HYSTERESIS_MV,
    .debounce_reads = CONFIG_CAPTURE_VBAT_DEBOUNCE_READS,
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    .vbat_bypass = true,
#endif
};

static void send_power_status(battery_status_t status, uint32_t mv, bool boot)
{
    power_packet_t frame = {
        .magic = {'P', 'W', 'R', '1'},
        .next_sequence = packet.header.sequence,
        .vbat_mv = mv,
        .status = (uint32_t)status | (boot ? POWER_BOOT : 0),
    };
    frame.crc = esp_rom_crc32_le(0, (const uint8_t *)&frame, offsetof(power_packet_t, crc));
    const int sent = uart_write_bytes(STREAM_UART, &frame, sizeof(frame));
    ESP_ERROR_CHECK(sent == (int)sizeof(frame) ? ESP_OK : ESP_FAIL);
    if (status == BATTERY_STOP) {
        const esp_err_t err = uart_wait_tx_done(STREAM_UART, pdMS_TO_TICKS(100));
        if (err != ESP_OK) {
            ESP_LOGE("vbat", "Loi gui STOP qua UART: %s", esp_err_to_name(err));
        }
    }
}

static uint32_t read_boot_min_mv(void)
{
    vTaskDelay(pdMS_TO_TICKS(CONFIG_CAPTURE_VBAT_SETTLE_MS) + 1);
    uint32_t min_mv = BATTERY_INVALID_MV;
    for (unsigned i = 0; i < battery_limits.debounce_reads; ++i) {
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

static bool reserved_gpio(int pin)
{
    return pin == 0 || pin == 3 || pin == 45 || pin == 46 ||
           (pin >= 26 && pin <= 37) || pin == 43 || pin == 44 || pin == 19 || pin == 20;
}

void app_main(void)
{
    const esp_reset_reason_t reset = esp_reset_reason();
    ESP_LOGI("capture", "Ma nguyen nhan reset: %d", (int)reset);
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    ESP_LOGW("vbat", "VBAT BYPASS: chi dung nguon lab gioi han dong cap 3V3 vao TP2.");
#endif
    if (reset != ESP_RST_POWERON && reset != ESP_RST_EXT) {
        return;
    }

    const int pins[] = {CONFIG_CAPTURE_BCLK_GPIO, CONFIG_CAPTURE_WS_GPIO,
                        CONFIG_CAPTURE_SD_GPIO, CONFIG_CAPTURE_UART_TX_GPIO, CONFIG_CAPTURE_VBAT_GPIO,
                        capture_backend_mclk_gpio};
    for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
        if (i == 5 && pins[i] == -1) {
            continue;
        }
        const bool valid = (i == 2 || i == 4) ? GPIO_IS_VALID_GPIO(pins[i]) : GPIO_IS_VALID_OUTPUT_GPIO(pins[i]);
        ESP_ERROR_CHECK(valid && !reserved_gpio(pins[i]) ? ESP_OK : ESP_ERR_INVALID_ARG);
        for (size_t j = 0; j < i; ++j) {
            ESP_ERROR_CHECK(pins[i] != pins[j] ? ESP_OK : ESP_ERR_INVALID_ARG);
        }
    }

    const uart_config_t uart_config = {
        .baud_rate = STREAM_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    ESP_ERROR_CHECK(uart_driver_install(STREAM_UART, 256, 4096, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_param_config(STREAM_UART, &uart_config));
    ESP_ERROR_CHECK(uart_set_pin(STREAM_UART, CONFIG_CAPTURE_UART_TX_GPIO,
                                 UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));

    const esp_err_t adc_err = battery_adc_init();
    if (adc_err != ESP_OK) {
        ESP_LOGE("vbat", "ADC khong san sang: %s", esp_err_to_name(adc_err));
    }
    const uint32_t boot_mv = adc_err == ESP_OK ? read_boot_min_mv() : BATTERY_INVALID_MV;
    battery_state_t battery = battery_start(&battery_limits, boot_mv);
    send_power_status(battery.status, boot_mv, true);
    if (battery.status == BATTERY_STOP) {
        return;
    }

    packet.header = capture_backend_header;
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    packet.header.vbat_mv = boot_mv;
#endif
    esp_err_t err = capture_backend_init();
    if (err != ESP_OK) {
        ESP_LOGE("capture", "Loi khoi tao I2S: %s", esp_err_to_name(err));
        return;
    }
    err = capture_backend_start();
    if (err != ESP_OK) {
        ESP_LOGE("capture", "Loi bat I2S: %s", esp_err_to_name(err));
        ESP_ERROR_CHECK_WITHOUT_ABORT(capture_backend_deinit());
        return;
    }

    unsigned remaining_warmup = capture_backend_warmup_packets;
    const int64_t vbat_period_us = CONFIG_CAPTURE_VBAT_PERIOD_MS * 1000LL;
    int64_t next_vbat_us = esp_timer_get_time() + vbat_period_us;
    for (;;) {
        if (esp_timer_get_time() >= next_vbat_us) {
            const uint32_t mv = adc_err == ESP_OK ? battery_adc_read_mv() : BATTERY_INVALID_MV;
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
            packet.header.vbat_mv = mv;
#endif
            next_vbat_us = esp_timer_get_time() + vbat_period_us;
            const battery_status_t previous = battery.status;
            battery_update(&battery, &battery_limits, mv);
            if (battery.status == BATTERY_STOP) {
                ESP_ERROR_CHECK_WITHOUT_ABORT(capture_backend_stop());
                send_power_status(battery.status, mv, false);
                ESP_ERROR_CHECK_WITHOUT_ABORT(capture_backend_deinit());
                return;
            }
            if (battery.status != previous) {
                send_power_status(battery.status, mv, false);
            }
        }
        err = capture_backend_read(packet.samples, &packet.header.counters);
        if (err != ESP_OK) {
            ++packet.header.counters.dropped_packets;
            if (remaining_warmup == 0) {
                ++packet.header.sequence;
            }
            if (err == ESP_ERR_TIMEOUT || err == ESP_ERR_INVALID_SIZE) {
                continue;
            }
            ESP_LOGE("capture", "Loi doc I2S: %s", esp_err_to_name(err));
            ESP_ERROR_CHECK_WITHOUT_ABORT(capture_backend_stop());
            ESP_ERROR_CHECK_WITHOUT_ABORT(capture_backend_deinit());
            return;
        }
        if (remaining_warmup != 0) {
            --remaining_warmup;
#ifdef CONFIG_CAPTURE_BACKEND_ICS40730
            packet.header.settling_discarded_samples += CAPTURE_PACKET_SAMPLES;
#endif
            continue;
        }

        const uint32_t head_crc = esp_rom_crc32_le(0, (const uint8_t *)&packet.header,
                                                  offsetof(capture_header_t, crc));
        packet.header.crc = esp_rom_crc32_le(head_crc, (const uint8_t *)packet.samples, sizeof(packet.samples));
        const int sent = uart_write_bytes(STREAM_UART, &packet, sizeof(packet));
        packet.header.counters.dropped_packets += sent != (int)sizeof(packet);
        ++packet.header.sequence;
    }
}
