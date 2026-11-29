if(CONFIG_CAPTURE_BACKEND_DUAL)
    set(capture_sources "capture_dual.c" "capture_dual_app.c" "capture_dual_wire.c"
                        "battery_adc.c" "battery_state.c")
    set(capture_sink esp_driver_usb_serial_jtag)
else()
    set(capture_sources "capture.c" "capture_backend.c" "capture_profile.c" "battery_adc.c" "battery_state.c")
endif()

idf_component_register(SRCS ${capture_sources} INCLUDE_DIRS "."
                       PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2s esp_driver_uart
                                     esp_hw_support esp_rom esp_system esp_timer ${capture_sink})
