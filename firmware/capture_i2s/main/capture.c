#include <stddef.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "driver/uart.h"
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_rom_crc.h"
#include "sdkconfig.h"

enum {
    SAMPLE_RATE_HZ = 16000,
    SAMPLES_PER_PACKET = 256,
    WARMUP_PACKETS = 32,
    STREAM_UART = UART_NUM_1,
    STREAM_BAUD = 921600,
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

static packet_t packet = {
    .magic = {'I', '2', 'S', '1'},
    .sample_count = SAMPLES_PER_PACKET,
};
static int32_t stereo[SAMPLES_PER_PACKET][2];
static DRAM_ATTR volatile uint32_t dma_overflows;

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
                        CONFIG_CAPTURE_SD_GPIO, CONFIG_CAPTURE_UART_TX_GPIO};
    for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
        const bool valid = i == 2 ? GPIO_IS_VALID_GPIO(pins[i]) : GPIO_IS_VALID_OUTPUT_GPIO(pins[i]);
        ESP_ERROR_CHECK(valid ? ESP_OK : ESP_ERR_INVALID_ARG);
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
    for (;;) {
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
