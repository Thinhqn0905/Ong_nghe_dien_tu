#include "ble_stetho.h"

#include <string.h>

#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/portmacro.h"
#include "host/ble_att.h"
#include "host/ble_hs.h"
#include "host/ble_uuid.h"
#include "host/util/util.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"

#if defined(__has_include)
#if __has_include("nvs_flash.h")
#include "nvs_flash.h"
#define BLE_STETHO_HAS_NVS 1
#endif
#endif

#define BLE_STETHO_DEFAULT_NAME     "StethoMonitor-S3"
#define BLE_STETHO_MAX_NAME_LEN     (31U)
#define BLE_STETHO_ADV_NAME_MAX_LEN (26U)
#define BLE_STETHO_STATUS_BUF_SIZE  (256U)
#define BLE_STETHO_MAX_PKT_BYTES    (512U)
#define BLE_STETHO_MAX_PCM_BYTES    (BLE_STETHO_MAX_PKT_BYTES - BLE_STETHO_AUDIO_HEADER_BYTES)

static const char *const k_tag = "ble_stetho";

/*
 * 128-bit UUIDs in NimBLE little-endian byte order:
 *   Service: 57E70001-0000-1000-8000-00805F9B34FB
 *   Control: 57E70002-0000-1000-8000-00805F9B34FB (Write / Write No Rsp)
 *   Audio:   57E70003-0000-1000-8000-00805F9B34FB (Notify)
 *   Status:  57E70004-0000-1000-8000-00805F9B34FB (Read / Notify)
 */
static const ble_uuid128_t k_svc_uuid = BLE_UUID128_INIT(
    0xfb, 0x34, 0x9b, 0x5f, 0x80, 0x00, 0x00, 0x80,
    0x00, 0x10, 0x00, 0x00, 0x01, 0x00, 0xe7, 0x57);

static const ble_uuid128_t k_chr_ctrl_uuid = BLE_UUID128_INIT(
    0xfb, 0x34, 0x9b, 0x5f, 0x80, 0x00, 0x00, 0x80,
    0x00, 0x10, 0x00, 0x00, 0x02, 0x00, 0xe7, 0x57);

static const ble_uuid128_t k_chr_audio_uuid = BLE_UUID128_INIT(
    0xfb, 0x34, 0x9b, 0x5f, 0x80, 0x00, 0x00, 0x80,
    0x00, 0x10, 0x00, 0x00, 0x03, 0x00, 0xe7, 0x57);

static const ble_uuid128_t k_chr_status_uuid = BLE_UUID128_INIT(
    0xfb, 0x34, 0x9b, 0x5f, 0x80, 0x00, 0x00, 0x80,
    0x00, 0x10, 0x00, 0x00, 0x04, 0x00, 0xe7, 0x57);

static portMUX_TYPE s_state_lock = portMUX_INITIALIZER_UNLOCKED;

static bool s_initialized = false;
static uint8_t s_own_addr_type = BLE_OWN_ADDR_PUBLIC;
static uint16_t s_conn_handle = BLE_HS_CONN_HANDLE_NONE;
static bool s_connected = false;
static bool s_audio_notify_enabled = false;
static bool s_status_notify_enabled = false;
static uint16_t s_current_mtu = BLE_STETHO_DEFAULT_MTU;

static uint16_t s_ctrl_val_handle = 0;
static uint16_t s_audio_val_handle = 0;
static uint16_t s_status_val_handle = 0;

static char s_device_name[BLE_STETHO_MAX_NAME_LEN + 1] = BLE_STETHO_DEFAULT_NAME;
static char s_status_json[BLE_STETHO_STATUS_BUF_SIZE] = "{}";
static size_t s_status_json_len = 2;
static ble_stetho_callbacks_t s_callbacks = {0};

static int gap_event_cb(struct ble_gap_event *event, void *arg);
static int gatt_access_cb(uint16_t conn_handle,
                          uint16_t attr_handle,
                          struct ble_gatt_access_ctxt *ctxt,
                          void *arg);

static const struct ble_gatt_svc_def s_gatt_svcs[] = {
    {
        .type = BLE_GATT_SVC_TYPE_PRIMARY,
        .uuid = &k_svc_uuid.u,
        .characteristics = (struct ble_gatt_chr_def[]) {
            {
                .uuid = &k_chr_ctrl_uuid.u,
                .access_cb = gatt_access_cb,
                .flags = BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_NO_RSP,
                .val_handle = &s_ctrl_val_handle,
            },
            {
                .uuid = &k_chr_audio_uuid.u,
                .access_cb = gatt_access_cb,
                .flags = BLE_GATT_CHR_F_NOTIFY,
                .val_handle = &s_audio_val_handle,
            },
            {
                .uuid = &k_chr_status_uuid.u,
                .access_cb = gatt_access_cb,
                .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_NOTIFY,
                .val_handle = &s_status_val_handle,
            },
            {
                0,
            },
        },
    },
    {
        0,
    },
};

static inline void put_u32_le(uint8_t *dst, uint32_t v)
{
    dst[0] = (uint8_t)(v & 0xFFU);
    dst[1] = (uint8_t)((v >> 8) & 0xFFU);
    dst[2] = (uint8_t)((v >> 16) & 0xFFU);
    dst[3] = (uint8_t)((v >> 24) & 0xFFU);
}

static inline void put_i16_le(uint8_t *dst, int16_t v)
{
    const uint16_t u = (uint16_t)v;
    dst[0] = (uint8_t)(u & 0xFFU);
    dst[1] = (uint8_t)((u >> 8) & 0xFFU);
}

static void start_advertising(void)
{
    struct ble_hs_adv_fields adv_fields;
    struct ble_hs_adv_fields rsp_fields;
    struct ble_gap_adv_params adv_params;

    memset(&adv_fields, 0, sizeof(adv_fields));
    adv_fields.flags = BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP;
    adv_fields.uuids128 = &k_svc_uuid;
    adv_fields.num_uuids128 = 1;
    adv_fields.uuids128_is_complete = 1;

    int rc = ble_gap_adv_set_fields(&adv_fields);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_gap_adv_set_fields failed: rc=%d", rc);
        return;
    }

    memset(&rsp_fields, 0, sizeof(rsp_fields));
    const size_t full_name_len = strlen(s_device_name);
    const size_t adv_name_len = full_name_len > BLE_STETHO_ADV_NAME_MAX_LEN
                                    ? BLE_STETHO_ADV_NAME_MAX_LEN
                                    : full_name_len;
    rsp_fields.name = (const uint8_t *)s_device_name;
    rsp_fields.name_len = (uint8_t)adv_name_len;
    rsp_fields.name_is_complete = (adv_name_len == full_name_len) ? 1 : 0;
    rsp_fields.tx_pwr_lvl_is_present = 1;
    rsp_fields.tx_pwr_lvl = BLE_HS_ADV_TX_PWR_LVL_AUTO;

    rc = ble_gap_adv_rsp_set_fields(&rsp_fields);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_gap_adv_rsp_set_fields failed: rc=%d", rc);
        return;
    }

    memset(&adv_params, 0, sizeof(adv_params));
    adv_params.conn_mode = BLE_GAP_CONN_MODE_UND;
    adv_params.disc_mode = BLE_GAP_DISC_MODE_GEN;

    rc = ble_gap_adv_start(s_own_addr_type, NULL, BLE_HS_FOREVER,
                           &adv_params, gap_event_cb, NULL);
    if (rc != 0 && rc != BLE_HS_EALREADY) {
        ESP_LOGE(k_tag, "ble_gap_adv_start failed: rc=%d", rc);
    } else {
        ESP_LOGI(k_tag, "Advertising as '%s'", s_device_name);
    }
}

static int handle_control_write(struct os_mbuf *om)
{
    const uint16_t om_len = OS_MBUF_PKTLEN(om);
    if (om_len == 0 || om_len > 4) {
        ESP_LOGW(k_tag, "Control write invalid length: %u", (unsigned)om_len);
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    }

    uint8_t cmd[4] = {0};
    uint16_t copied = 0;
    const int rc = ble_hs_mbuf_to_flat(om, cmd, sizeof(cmd), &copied);
    if (rc != 0 || copied != om_len) {
        return BLE_ATT_ERR_UNLIKELY;
    }

    switch (cmd[0]) {
    case BLE_STETHO_CMD_START:
        if (s_callbacks.on_start != NULL) {
            s_callbacks.on_start(cmd[1], cmd[2], cmd[3], s_callbacks.ctx);
        }
        return 0;

    case BLE_STETHO_CMD_STOP:
        if (s_callbacks.on_stop != NULL) {
            s_callbacks.on_stop(s_callbacks.ctx);
        }
        return 0;

    case BLE_STETHO_CMD_SET_MODE:
        if (s_callbacks.on_set_mode != NULL) {
            s_callbacks.on_set_mode(cmd[1], s_callbacks.ctx);
        }
        return 0;

    case BLE_STETHO_CMD_SET_GAIN:
        if (s_callbacks.on_set_gain != NULL) {
            s_callbacks.on_set_gain((int8_t)cmd[1], s_callbacks.ctx);
        }
        return 0;

    case BLE_STETHO_CMD_REQ_STATUS:
        if (s_callbacks.on_req_status != NULL) {
            s_callbacks.on_req_status(s_callbacks.ctx);
        }
        return 0;

    default:
        ESP_LOGW(k_tag, "Unknown control opcode: 0x%02X", (unsigned)cmd[0]);
        return BLE_ATT_ERR_REQ_NOT_SUPPORTED;
    }
}

static int gatt_access_cb(uint16_t conn_handle,
                          uint16_t attr_handle,
                          struct ble_gatt_access_ctxt *ctxt,
                          void *arg)
{
    (void)conn_handle;
    (void)arg;

    if (attr_handle == s_ctrl_val_handle) {
        if (ctxt->op == BLE_GATT_ACCESS_OP_WRITE_CHR) {
            return handle_control_write(ctxt->om);
        }
        return BLE_ATT_ERR_REQ_NOT_SUPPORTED;
    }

    if (attr_handle == s_status_val_handle) {
        if (ctxt->op == BLE_GATT_ACCESS_OP_READ_CHR) {
            char local_buf[BLE_STETHO_STATUS_BUF_SIZE];
            size_t len;
            portENTER_CRITICAL(&s_state_lock);
            len = s_status_json_len;
            memcpy(local_buf, s_status_json, len);
            portEXIT_CRITICAL(&s_state_lock);
            const int rc = os_mbuf_append(ctxt->om, local_buf, (uint16_t)len);
            return rc == 0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
        }
        return BLE_ATT_ERR_REQ_NOT_SUPPORTED;
    }

    return BLE_ATT_ERR_UNLIKELY;
}

static int gap_event_cb(struct ble_gap_event *event, void *arg)
{
    (void)arg;

    switch (event->type) {
    case BLE_GAP_EVENT_CONNECT:
        if (event->connect.status == 0) {
            portENTER_CRITICAL(&s_state_lock);
            s_conn_handle = event->connect.conn_handle;
            s_connected = true;
            s_audio_notify_enabled = false;
            s_status_notify_enabled = false;
            s_current_mtu = BLE_STETHO_DEFAULT_MTU;
            portEXIT_CRITICAL(&s_state_lock);

            ESP_LOGI(k_tag, "BLE connected: conn_handle=%u", (unsigned)event->connect.conn_handle);

            const struct ble_gap_upd_params upd = {
                .itvl_min = 6,   /* 7.5 ms */
                .itvl_max = 12,  /* 15 ms */
                .latency = 0,
                .supervision_timeout = 400, /* 4 s */
                .min_ce_len = 0,
                .max_ce_len = 0,
            };
            const int upd_rc = ble_gap_update_params(event->connect.conn_handle, &upd);
            if (upd_rc != 0) {
                ESP_LOGW(k_tag, "ble_gap_update_params returned rc=%d", upd_rc);
            }

            if (s_callbacks.on_connection_change != NULL) {
                s_callbacks.on_connection_change(true, s_callbacks.ctx);
            }
        } else {
            ESP_LOGW(k_tag, "BLE connect failed: status=%d", event->connect.status);
            start_advertising();
        }
        return 0;

    case BLE_GAP_EVENT_DISCONNECT:
        ESP_LOGI(k_tag, "BLE disconnected: reason=%d", event->disconnect.reason);
        portENTER_CRITICAL(&s_state_lock);
        s_conn_handle = BLE_HS_CONN_HANDLE_NONE;
        s_connected = false;
        s_audio_notify_enabled = false;
        s_status_notify_enabled = false;
        s_current_mtu = BLE_STETHO_DEFAULT_MTU;
        portEXIT_CRITICAL(&s_state_lock);

        if (s_callbacks.on_audio_subscribe != NULL) {
            s_callbacks.on_audio_subscribe(false, s_callbacks.ctx);
        }
        if (s_callbacks.on_connection_change != NULL) {
            s_callbacks.on_connection_change(false, s_callbacks.ctx);
        }
        start_advertising();
        return 0;

    case BLE_GAP_EVENT_ADV_COMPLETE:
        if (!ble_stetho_is_connected()) {
            start_advertising();
        }
        return 0;

    case BLE_GAP_EVENT_MTU:
        portENTER_CRITICAL(&s_state_lock);
        if (s_connected && event->mtu.conn_handle == s_conn_handle &&
            event->mtu.value >= BLE_STETHO_DEFAULT_MTU) {
            s_current_mtu = event->mtu.value;
        }
        portEXIT_CRITICAL(&s_state_lock);
        ESP_LOGI(k_tag, "BLE MTU updated: conn_handle=%u mtu=%u",
                 (unsigned)event->mtu.conn_handle, (unsigned)event->mtu.value);
        return 0;

    case BLE_GAP_EVENT_SUBSCRIBE:
        if (event->subscribe.attr_handle == s_audio_val_handle) {
            const bool enabled = event->subscribe.cur_notify != 0;
            portENTER_CRITICAL(&s_state_lock);
            s_audio_notify_enabled = enabled;
            portEXIT_CRITICAL(&s_state_lock);
            ESP_LOGI(k_tag, "Audio notify %s", enabled ? "enabled" : "disabled");
            if (s_callbacks.on_audio_subscribe != NULL) {
                s_callbacks.on_audio_subscribe(enabled, s_callbacks.ctx);
            }
        } else if (event->subscribe.attr_handle == s_status_val_handle) {
            const bool enabled = event->subscribe.cur_notify != 0;
            portENTER_CRITICAL(&s_state_lock);
            s_status_notify_enabled = enabled;
            portEXIT_CRITICAL(&s_state_lock);
            ESP_LOGI(k_tag, "Status notify %s", enabled ? "enabled" : "disabled");
        }
        return 0;

    default:
        return 0;
    }
}

static void on_nimble_reset(int reason)
{
    ESP_LOGE(k_tag, "NimBLE host reset: reason=%d", reason);
}

static void on_nimble_sync(void)
{
    int rc = ble_hs_util_ensure_addr(0);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_hs_util_ensure_addr failed: rc=%d", rc);
        return;
    }

    rc = ble_hs_id_infer_auto(0, &s_own_addr_type);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_hs_id_infer_auto failed: rc=%d", rc);
        return;
    }

    rc = ble_att_set_preferred_mtu(BLE_STETHO_PREFERRED_MTU);
    if (rc != 0) {
        ESP_LOGW(k_tag, "ble_att_set_preferred_mtu(%u) failed: rc=%d",
                 (unsigned)BLE_STETHO_PREFERRED_MTU, rc);
    }

    start_advertising();
}

static void nimble_host_task(void *param)
{
    (void)param;
    ESP_LOGI(k_tag, "NimBLE host task started");
    nimble_port_run();
    nimble_port_freertos_deinit();
}

esp_err_t ble_stetho_init(const char *device_name, const ble_stetho_callbacks_t *callbacks)
{
    if (s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    if (device_name != NULL && device_name[0] != '\0') {
        strncpy(s_device_name, device_name, BLE_STETHO_MAX_NAME_LEN);
        s_device_name[BLE_STETHO_MAX_NAME_LEN] = '\0';
    } else {
        strncpy(s_device_name, BLE_STETHO_DEFAULT_NAME, BLE_STETHO_MAX_NAME_LEN);
        s_device_name[BLE_STETHO_MAX_NAME_LEN] = '\0';
    }

    if (callbacks != NULL) {
        s_callbacks = *callbacks;
    } else {
        memset(&s_callbacks, 0, sizeof(s_callbacks));
    }

#ifdef BLE_STETHO_HAS_NVS
    esp_err_t nvs_err = nvs_flash_init();
    if (nvs_err == ESP_ERR_NVS_NO_FREE_PAGES || nvs_err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        nvs_err = nvs_flash_erase();
        if (nvs_err == ESP_OK) {
            nvs_err = nvs_flash_init();
        }
    }
    if (nvs_err != ESP_OK) {
        ESP_LOGE(k_tag, "nvs_flash_init failed: %s", esp_err_to_name(nvs_err));
        return nvs_err;
    }
#endif

    const esp_err_t port_err = nimble_port_init();
    if (port_err != ESP_OK) {
        ESP_LOGE(k_tag, "nimble_port_init failed: %s", esp_err_to_name(port_err));
        return port_err;
    }

    ble_hs_cfg.reset_cb = on_nimble_reset;
    ble_hs_cfg.sync_cb = on_nimble_sync;

    ble_svc_gap_init();
    ble_svc_gatt_init();

    int rc = ble_gatts_count_cfg(s_gatt_svcs);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_gatts_count_cfg failed: rc=%d", rc);
        return ESP_FAIL;
    }

    rc = ble_gatts_add_svcs(s_gatt_svcs);
    if (rc != 0) {
        ESP_LOGE(k_tag, "ble_gatts_add_svcs failed: rc=%d", rc);
        return ESP_FAIL;
    }

    rc = ble_svc_gap_device_name_set(s_device_name);
    if (rc != 0) {
        ESP_LOGW(k_tag, "ble_svc_gap_device_name_set failed: rc=%d", rc);
    }

    rc = ble_att_set_preferred_mtu(BLE_STETHO_PREFERRED_MTU);
    if (rc != 0) {
        ESP_LOGW(k_tag, "ble_att_set_preferred_mtu failed: rc=%d", rc);
    }

    s_initialized = true;
    nimble_port_freertos_init(nimble_host_task);
    return ESP_OK;
}

esp_err_t ble_stetho_send_audio(uint32_t *seq,
                                uint32_t *sample_index,
                                const int16_t *pcm16,
                                size_t sample_count,
                                uint32_t *drops)
{
    if (seq == NULL || sample_index == NULL || pcm16 == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    if (sample_count == 0) {
        return ESP_OK;
    }

    uint16_t conn_handle;
    bool connected;
    bool notify_on;
    uint16_t mtu;
    portENTER_CRITICAL(&s_state_lock);
    conn_handle = s_conn_handle;
    connected = s_connected;
    notify_on = s_audio_notify_enabled;
    mtu = s_current_mtu;
    portEXIT_CRITICAL(&s_state_lock);

    if (!connected || !notify_on || conn_handle == BLE_HS_CONN_HANDLE_NONE) {
        return ESP_ERR_INVALID_STATE;
    }
    if (mtu <= (3U + BLE_STETHO_AUDIO_HEADER_BYTES + 1U)) {
        return ESP_ERR_INVALID_SIZE;
    }

    size_t max_pcm_bytes = (size_t)(mtu - 3U - BLE_STETHO_AUDIO_HEADER_BYTES);
    if (max_pcm_bytes > BLE_STETHO_MAX_PCM_BYTES) {
        max_pcm_bytes = BLE_STETHO_MAX_PCM_BYTES;
    }
    max_pcm_bytes &= ~(size_t)1U;
    const size_t max_samples = max_pcm_bytes / sizeof(int16_t);
    if (max_samples == 0) {
        return ESP_ERR_INVALID_SIZE;
    }

    uint8_t pkt[BLE_STETHO_MAX_PKT_BYTES];
    size_t offset = 0;
    esp_err_t result = ESP_OK;

    while (offset < sample_count) {
        const size_t remaining = sample_count - offset;
        const size_t chunk_samples = remaining > max_samples ? max_samples : remaining;
        const size_t pkt_len = BLE_STETHO_AUDIO_HEADER_BYTES + chunk_samples * sizeof(int16_t);

        put_u32_le(&pkt[0], *seq);
        put_u32_le(&pkt[4], *sample_index);
        for (size_t i = 0; i < chunk_samples; ++i) {
            put_i16_le(&pkt[BLE_STETHO_AUDIO_HEADER_BYTES + i * 2U], pcm16[offset + i]);
        }

        *seq += 1U;
        *sample_index += (uint32_t)chunk_samples;
        offset += chunk_samples;

        struct os_mbuf *om = ble_hs_mbuf_from_flat(pkt, (uint16_t)pkt_len);
        if (om == NULL) {
            if (drops != NULL) {
                *drops += 1U;
            }
            result = ESP_ERR_NO_MEM;
            continue;
        }

        const int rc = ble_gatts_notify_custom(conn_handle, s_audio_val_handle, om);
        if (rc != 0) {
            if (drops != NULL) {
                *drops += 1U;
            }
            result = ESP_FAIL;
        }
    }

    return result;
}

esp_err_t ble_stetho_send_status(const char *json)
{
    if (json == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    size_t len = strlen(json);
    if (len >= BLE_STETHO_STATUS_BUF_SIZE) {
        len = BLE_STETHO_STATUS_BUF_SIZE - 1U;
    }

    uint16_t conn_handle;
    bool connected;
    bool notify_on;
    portENTER_CRITICAL(&s_state_lock);
    memcpy(s_status_json, json, len);
    s_status_json[len] = '\0';
    s_status_json_len = len;
    conn_handle = s_conn_handle;
    connected = s_connected;
    notify_on = s_status_notify_enabled;
    portEXIT_CRITICAL(&s_state_lock);

    if (!connected || !notify_on || conn_handle == BLE_HS_CONN_HANDLE_NONE) {
        return ESP_OK;
    }

    struct os_mbuf *om = ble_hs_mbuf_from_flat(json, (uint16_t)len);
    if (om == NULL) {
        return ESP_ERR_NO_MEM;
    }

    const int rc = ble_gatts_notify_custom(conn_handle, s_status_val_handle, om);
    return rc == 0 ? ESP_OK : ESP_FAIL;
}

bool ble_stetho_is_connected(void)
{
    portENTER_CRITICAL(&s_state_lock);
    const bool connected = s_connected;
    portEXIT_CRITICAL(&s_state_lock);
    return connected;
}

bool ble_stetho_is_audio_subscribed(void)
{
    portENTER_CRITICAL(&s_state_lock);
    const bool subscribed = s_connected && s_audio_notify_enabled;
    portEXIT_CRITICAL(&s_state_lock);
    return subscribed;
}

uint16_t ble_stetho_get_mtu(void)
{
    portENTER_CRITICAL(&s_state_lock);
    const uint16_t mtu = s_current_mtu;
    portEXIT_CRITICAL(&s_state_lock);
    return mtu;
}
