#pragma once

#include "esp_err.h"
#include "capture_format.h"

esp_err_t capture_backend_init(void);
esp_err_t capture_backend_start(void);
esp_err_t capture_backend_read(uint32_t samples[CAPTURE_PACKET_SAMPLES], capture_counters_t *counters);
esp_err_t capture_backend_stop(void);
esp_err_t capture_backend_deinit(void);
