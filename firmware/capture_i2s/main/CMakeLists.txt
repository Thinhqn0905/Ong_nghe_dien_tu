idf_component_register(SRCS "capture.c" "battery_adc.c" "battery_state.c" INCLUDE_DIRS "."
                       PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2s esp_driver_uart esp_rom esp_timer)
