#pragma once

#include <stdint.h>

#include "esp_err.h"

esp_err_t battery_adc_init(void);
uint32_t battery_adc_read_mv(void);
