#pragma once

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    BATTERY_NORMAL = 0,
    BATTERY_WARN = 1,
    BATTERY_STOP = 2,
    BATTERY_BYPASS = 3,
} battery_status_t;

typedef struct {
    uint32_t stop_mv;
    uint32_t warn_mv;
    uint32_t hysteresis_mv;
    unsigned debounce_reads;
    bool vbat_bypass;
} battery_limits_t;

typedef struct {
    battery_status_t status;
    unsigned stop_reads;
    unsigned transition_reads;
} battery_state_t;

#define BATTERY_INVALID_MV UINT32_MAX

battery_state_t battery_start(const battery_limits_t *limits, uint32_t min_mv);
void battery_update(battery_state_t *state, const battery_limits_t *limits, uint32_t mv);
