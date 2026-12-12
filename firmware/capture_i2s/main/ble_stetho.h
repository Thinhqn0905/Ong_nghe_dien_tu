#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

#define BLE_STETHO_PREFERRED_MTU      (247U)
#define BLE_STETHO_DEFAULT_MTU        (23U)
#define BLE_STETHO_AUDIO_HEADER_BYTES (8U)

typedef enum {
    BLE_STETHO_CMD_START = 0x01,
    BLE_STETHO_CMD_STOP = 0x02,
    BLE_STETHO_CMD_SET_MODE = 0x03,
    BLE_STETHO_CMD_SET_GAIN = 0x04,
    BLE_STETHO_CMD_REQ_STATUS = 0x05,
} ble_stetho_cmd_t;

typedef enum {
    BLE_STETHO_RATE_16KHZ = 0,
    BLE_STETHO_RATE_8KHZ = 1,
} ble_stetho_rate_t;

typedef enum {
    BLE_STETHO_SENSOR_ICS43434 = 0,
    BLE_STETHO_SENSOR_ICS40730 = 1,
    BLE_STETHO_SENSOR_DUAL = 2,
} ble_stetho_sensor_t;

typedef struct {
    void (*on_start)(uint8_t mode, uint8_t rate, uint8_t sensor, void *ctx);
    void (*on_stop)(void *ctx);
    void (*on_set_mode)(uint8_t mode, void *ctx);
    void (*on_set_gain)(int8_t gain_db, void *ctx);
    void (*on_req_status)(void *ctx);
    void (*on_connection_change)(bool connected, void *ctx);
    void (*on_audio_subscribe)(bool enabled, void *ctx);
    void *ctx;
} ble_stetho_callbacks_t;

esp_err_t ble_stetho_init(const char *device_name, const ble_stetho_callbacks_t *callbacks);

/*
 * Chunks `pcm16[0..sample_count-1]` into BLE GATT notifications on the Audio
 * characteristic (57E70003) with 8-byte header:
 *   [seq_u32_le][sample_index_u32_le][PCM16_LE[]]
 * Each packet payload is <= (ATT_MTU - 3 - 8) even bytes.
 */
esp_err_t ble_stetho_send_audio(uint32_t *seq,
                                uint32_t *sample_index,
                                const int16_t *pcm16,
                                size_t sample_count,
                                uint32_t *drops);

/*
 * Stores `json` (UTF-8) for Status characteristic Read requests and sends a
 * notification if a connected peer has subscribed to Status notifications.
 */
esp_err_t ble_stetho_send_status(const char *json);

bool ble_stetho_is_connected(void);
bool ble_stetho_is_audio_subscribed(void);
uint16_t ble_stetho_get_mtu(void);

#ifdef __cplusplus
}
#endif
