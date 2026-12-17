if(CONFIG_CAPTURE_BACKEND_DUAL)
    set(capture_sources "capture_dual.c" "capture_dual_app.c" "capture_dual_wire.c"
                        "battery_adc.c" "battery_state.c")
elseif(CONFIG_CAPTURE_BACKEND_BLE)
    set(capture_sources "capture_ble_app.c" "ble_stetho.c" "dsp_sos.c"
                        "battery_adc.c" "battery_state.c")
else()
    set(capture_sources "capture.c" "capture_backend.c" "capture_profile.c"
                        "battery_adc.c" "battery_state.c")
endif()

idf_build_get_property(capture_target IDF_TARGET)
set(capture_sink "")
if(capture_target STREQUAL "esp32s3")
    # IDF thu phu thuoc truoc khi nap Kconfig (MINIMAL_BUILD ON):
    # bao gom usb_serial_jtag (dual) va bt/nvs_flash (BLE) tu Pass 1.
    list(APPEND capture_sink esp_driver_usb_serial_jtag bt nvs_flash)
elseif(CONFIG_BT_ENABLED OR CONFIG_CAPTURE_BACKEND_BLE)
    list(APPEND capture_sink bt nvs_flash)
endif()

idf_component_register(SRCS ${capture_sources} INCLUDE_DIRS "."
                       PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2s esp_driver_uart
                                     esp_hw_support esp_rom esp_system esp_timer ${capture_sink})
