#include "battery_adc.h"
#include "battery_state.h"

#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"
#include "sdkconfig.h"

static const char *TAG = "vbat";
static const adc_atten_t attenuation = ADC_ATTEN_DB_6;
static adc_oneshot_unit_handle_t adc;
static adc_cali_handle_t calibration;

esp_err_t battery_adc_init(void)
{
    adc_unit_t unit;
    adc_channel_t channel;
    esp_err_t err = adc_oneshot_io_to_channel(CONFIG_CAPTURE_VBAT_GPIO, &unit, &channel);
    if (err != ESP_OK || unit != ADC_UNIT_1 || channel != ADC_CHANNEL_0) {
        return ESP_ERR_INVALID_ARG;
    }
    const adc_oneshot_unit_init_cfg_t adc_config = {.unit_id = unit};
    err = adc_oneshot_new_unit(&adc_config, &adc);
    if (err != ESP_OK) {
        return err;
    }
    const adc_oneshot_chan_cfg_t channel_config = {
        .atten = attenuation,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    err = adc_oneshot_config_channel(adc, channel, &channel_config);
    if (err != ESP_OK) {
        return err;
    }
    err = ESP_ERR_NOT_SUPPORTED;
#if ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
    const adc_cali_curve_fitting_config_t curve = {
        .unit_id = unit, .chan = channel, .atten = attenuation, .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    err = adc_cali_create_scheme_curve_fitting(&curve, &calibration);
    if (err == ESP_OK) {
        ESP_LOGI(TAG, "Hieu chuan ADC: curve fitting");
        return ESP_OK;
    }
    ESP_LOGW(TAG, "Curve fitting: %s", esp_err_to_name(err));
#endif
#if ADC_CALI_SCHEME_LINE_FITTING_SUPPORTED
    if (err == ESP_ERR_NOT_SUPPORTED) {
        const adc_cali_line_fitting_config_t line = {
            .unit_id = unit, .atten = attenuation, .bitwidth = ADC_BITWIDTH_DEFAULT,
        };
        err = adc_cali_create_scheme_line_fitting(&line, &calibration);
        if (err == ESP_OK) {
            ESP_LOGW(TAG, "Hieu chuan ADC du phong: line fitting");
        }
    }
#endif
    return err;
}

uint32_t battery_adc_read_mv(void)
{
    uint64_t sum_mv = 0;
    for (int i = 0; i < CONFIG_CAPTURE_VBAT_SAMPLES; ++i) {
        int raw;
        int mv;
        esp_err_t err = adc_oneshot_read(adc, ADC_CHANNEL_0, &raw);
        if (err == ESP_OK) {
            err = adc_cali_raw_to_voltage(calibration, raw, &mv);
        }
        if (err != ESP_OK || mv < 0) {
            ESP_LOGE(TAG, "Loi do ADC: %s", esp_err_to_name(err));
            return BATTERY_INVALID_MV;
        }
        sum_mv += mv;
    }
    const uint32_t divider = CONFIG_CAPTURE_VBAT_R_BOTTOM_KOHM * CONFIG_CAPTURE_VBAT_SAMPLES;
    const uint32_t total_kohm = CONFIG_CAPTURE_VBAT_R_TOP_KOHM + CONFIG_CAPTURE_VBAT_R_BOTTOM_KOHM;
    return (sum_mv * total_kohm + divider / 2) / divider;
}
