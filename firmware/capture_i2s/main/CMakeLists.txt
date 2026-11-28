idf_component_register(SRCS "capture.c" INCLUDE_DIRS "."
                       PRIV_REQUIRES esp_driver_gpio esp_driver_i2s esp_driver_uart esp_rom)
