#include "battery_state.h"

battery_state_t battery_start(const battery_limits_t *limits, uint32_t min_mv)
{
    if (limits->vbat_bypass) {
        return (battery_state_t){.status = BATTERY_BYPASS};
    }
    if (min_mv == BATTERY_INVALID_MV || min_mv < limits->stop_mv) {
        return (battery_state_t){.status = BATTERY_STOP};
    }
    return (battery_state_t){.status = min_mv <= limits->warn_mv ? BATTERY_WARN : BATTERY_NORMAL};
}

void battery_update(battery_state_t *state, const battery_limits_t *limits, uint32_t mv)
{
    if (state->status == BATTERY_BYPASS) {
        return;
    }
    if (state->status == BATTERY_STOP || mv == BATTERY_INVALID_MV) {
        state->status = BATTERY_STOP;
        return;
    }
    state->stop_reads = mv < limits->stop_mv ? state->stop_reads + 1 : 0;
    if (state->stop_reads >= limits->debounce_reads) {
        state->status = BATTERY_STOP;
        return;
    }
    const bool recovering = state->status == BATTERY_WARN;
    const bool transition = recovering ? mv >= limits->warn_mv + limits->hysteresis_mv
                                       : mv <= limits->warn_mv;
    state->transition_reads = transition ? state->transition_reads + 1 : 0;
    if (state->transition_reads >= limits->debounce_reads) {
        state->status = recovering ? BATTERY_NORMAL : BATTERY_WARN;
        state->transition_reads = 0;
    }
}
