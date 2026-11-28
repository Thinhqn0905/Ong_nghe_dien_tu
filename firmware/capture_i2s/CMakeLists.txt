cmake_minimum_required(VERSION 3.16)
set(IDF_TARGET "esp32s3" CACHE STRING "Target for bench capture")
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(capture_i2s)
