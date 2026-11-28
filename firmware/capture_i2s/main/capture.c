#include <stddef.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "driver/uart.h"
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_rom_crc.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdkconfig.h"

#include "battery_adc.h"
#include "battery_state.h"

enum {
    SAMPLE_RATE_HZ = 16000,
    SAMPLES_PER_PACKET = 256,
    WARMUP_PACKETS = 32,
    STREAM_UART = UART_NUM_1,
    STREAM_BAUD = 921600,
    POWER_BOOT = 1 << 8,
};

typedef struct {
    uint8_t magic[4];
    uint32_t sequence;
    uint32_t sample_count;
    uint32_t dma_overflows;
    uint32_t crc;
    int32_t samples[SAMPLES_PER_PACKET];
} packet_t;

_Static_assert(offsetof(packet_t, crc) == 16, "CRC offset");
_Static_assert(offsetof(packet_t, samples) == 20, "Payload offset");
_Static_assert(sizeof(packet_t) == 20 + 4 * SAMPLES_PER_PACKET, "Wire size");
_Static_assert(CONFIG_CAPTURE_VBAT_STOP_MV < CONFIG_CAPTURE_VBAT_WARN_MV, "VBAT threshold order");

typedef struct {
    uint8_t magic[4];
    uint32_t next_sequence;
    uint32_t vbat_mv;
    uint32_t status;
    uint32_t crc;
} power_packet_t;

_Static_assert(offsetof(power_packet_t, crc) == 16 && sizeof(power_packet_t) == 20, "Power wire size");

static packet_t packet = {
    .magic = {'I', '2', 'S', '1'},
    .sample_count = SAMPLES_PER_PACKET,
};
static int32_t stereo[SAMPLES_PER_PACKET][2];
static DRAM_ATTR volatile uint32_t dma_overflows;
static const battery_limits_t battery_limits = {
    .stop_mv = CONFIG_CAPTURE_VBAT_STOP_MV,
    .warn_mv = CONFIG_CAPTURE_VBAT_WARN_MV,
    .hysteresis_mv = CONFIG_CAPTURE_VBAT_HYSTERESIS_MV,
    .debounce_reads = CONFIG_CAPTURE_VBAT_DEBOUNCE_READS,
};

static void send_power_status(battery_status_t status, uint32_t mv, bool boot)
{
    power_packet_t frame = {
        .magic = {'P', 'W', 'R', '1'},
        .next_sequence = packet.sequence,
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
    const esp_err_t err = battery_adc_init();
    if (err != ESP_OK) {
        ESP_LOGE("vbat", "ADC khong san sang: %s", esp_err_to_name(err));
        return BATTERY_INVALID_MV;
    }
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
           (pin >= 35 && pin <= 37) || pin == 43 || pin == 44 || pin == 19 || pin == 20;
}

static bool IRAM_ATTR on_overflow(i2s_chan_handle_t channel, i2s_event_data_t *event, void *context)
{
    (void)channel;
    (void)event;
    (void)context;
    // ISR duy nhất ghi bộ đếm 32 bit.
    ++dma_overflows;
    return false;
}

void app_main(void)
{
    const int pins[] = {CONFIG_CAPTURE_BCLK_GPIO, CONFIG_CAPTURE_WS_GPIO,
                        CONFIG_CAPTURE_SD_GPIO, CONFIG_CAPTURE_UART_TX_GPIO, CONFIG_CAPTURE_VBAT_GPIO};
    for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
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

    const uint32_t boot_mv = read_boot_min_mv();
    battery_state_t battery = battery_start(&battery_limits, boot_mv);
    send_power_status(battery.status, boot_mv, true);
    if (battery.status == BATTERY_STOP) {
        return;
    }

    i2s_chan_handle_t rx;
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_AUTO, I2S_ROLE_MASTER);
    channel.dma_desc_num = 8;
    channel.dma_frame_num = SAMPLES_PER_PACKET;
    ESP_ERROR_CHECK(i2s_new_channel(&channel, NULL, &rx));
    const i2s_std_config_t config = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(SAMPLE_RATE_HZ),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = CONFIG_CAPTURE_BCLK_GPIO,
            .ws = CONFIG_CAPTURE_WS_GPIO,
            .dout = I2S_GPIO_UNUSED,
            .din = CONFIG_CAPTURE_SD_GPIO,
        },
    };
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(rx, &config));
    const i2s_event_callbacks_t callbacks = {.on_recv_q_ovf = on_overflow};
    ESP_ERROR_CHECK(i2s_channel_register_event_callback(rx, &callbacks, NULL));
    ESP_ERROR_CHECK(i2s_channel_enable(rx));

    unsigned remaining_warmup = WARMUP_PACKETS;
    const int64_t vbat_period_us = CONFIG_CAPTURE_VBAT_PERIOD_MS * 1000LL;
    int64_t next_vbat_us = esp_timer_get_time() + vbat_period_us;
    for (;;) {
        if (esp_timer_get_time() >= next_vbat_us) {
            const uint32_t mv = battery_adc_read_mv();
            next_vbat_us = esp_timer_get_time() + vbat_period_us;
            const battery_status_t previous = battery.status;
            battery_update(&battery, &battery_limits, mv);
            if (battery.status == BATTERY_STOP) {
                const esp_err_t err = i2s_channel_disable(rx);
                if (err != ESP_OK) {
                    ESP_LOGE("vbat", "Loi dung I2S: %s", esp_err_to_name(err));
                }
                send_power_status(battery.status, mv, false);
                return;
            }
            if (battery.status != previous) {
                send_power_status(battery.status, mv, false);
            }
        }
        size_t read_size = 0;
        ESP_ERROR_CHECK(i2s_channel_read(rx, stereo, sizeof(stereo), &read_size, 1000));
        ESP_ERROR_CHECK(read_size == sizeof(stereo) ? ESP_OK : ESP_ERR_INVALID_SIZE);
        if (remaining_warmup != 0) {
            --remaining_warmup;
            continue;
        }

        for (size_t i = 0; i < SAMPLES_PER_PACKET; ++i) {
            packet.samples[i] = stereo[i][0];
        }
        packet.dma_overflows = dma_overflows;
        const uint32_t head_crc = esp_rom_crc32_le(0, (const uint8_t *)&packet, offsetof(packet_t, crc));
        packet.crc = esp_rom_crc32_le(head_crc, (const uint8_t *)packet.samples, sizeof(packet.samples));
        const int sent = uart_write_bytes(STREAM_UART, &packet, sizeof(packet));
        ESP_ERROR_CHECK(sent == (int)sizeof(packet) ? ESP_OK : ESP_FAIL);
        ++packet.sequence;
    }
}
