#include "battery_state.h"

#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

static const battery_limits_t limits = {3900, 4000, 50, 3};

typedef struct {
    uint32_t mv;
    battery_status_t expected;
} reading_t;

static const char *status_name(battery_status_t status)
{
    static const char *names[] = {"NORMAL", "WARN", "STOP"};
    return names[status];
}

static void check(const char *name, size_t step, uint32_t mv,
                  battery_status_t actual, battery_status_t expected)
{
    printf("%s,%zu,", name, step);
    if (mv != BATTERY_INVALID_MV) {
        printf("%u", (unsigned)mv);
    }
    printf(",%s,%s,%s\n", status_name(expected), status_name(actual),
           actual == expected ? "PASS" : "FAIL");
    if (actual != expected) {
        exit(EXIT_FAILURE);
    }
}

static void run(const char *name, reading_t boot, const reading_t *readings, size_t count)
{
    battery_state_t state = battery_start(&limits, boot.mv);
    check(name, 0, boot.mv, state.status, boot.expected);
    for (size_t i = 0; i < count; ++i) {
        battery_update(&state, &limits, readings[i].mv);
        check(name, i + 1, readings[i].mv, state.status, readings[i].expected);
    }
}

int main(void)
{
    const reading_t recover[] = {
        {4001, BATTERY_WARN}, {4050, BATTERY_WARN}, {4051, BATTERY_WARN},
        {4049, BATTERY_WARN}, {4050, BATTERY_WARN}, {4050, BATTERY_WARN}, {4050, BATTERY_NORMAL},
        {4000, BATTERY_NORMAL}, {4001, BATTERY_NORMAL}, {4000, BATTERY_NORMAL},
        {3999, BATTERY_NORMAL}, {4000, BATTERY_WARN},
    };
    const reading_t low_then_rebound[] = {
        {3899, BATTERY_NORMAL}, {3900, BATTERY_NORMAL}, {3899, BATTERY_WARN},
        {3901, BATTERY_WARN}, {3899, BATTERY_WARN}, {3898, BATTERY_WARN}, {3897, BATTERY_STOP},
        {4300, BATTERY_STOP}, {4300, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    const reading_t fail_then_rebound[] = {
        {BATTERY_INVALID_MV, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    const reading_t rebound[] = {
        {4300, BATTERY_STOP}, {4300, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    puts("case,step,vbat_mv,expected,actual,status");
    run("boot_below_3900", (reading_t){3899, BATTERY_STOP}, rebound, sizeof rebound / sizeof rebound[0]);
    run("boot_at_3900", (reading_t){3900, BATTERY_WARN}, NULL, 0);
    run("boot_at_4000", (reading_t){4000, BATTERY_WARN}, NULL, 0);
    run("boot_above_4000", (reading_t){4001, BATTERY_NORMAL}, NULL, 0);
    run("boot_adc_error", (reading_t){BATTERY_INVALID_MV, BATTERY_STOP}, NULL, 0);
    run("hysteresis", (reading_t){4000, BATTERY_WARN}, recover, sizeof recover / sizeof recover[0]);
    run("low_and_rebound", (reading_t){4300, BATTERY_NORMAL}, low_then_rebound,
        sizeof low_then_rebound / sizeof low_then_rebound[0]);
    run("adc_error_running", (reading_t){4300, BATTERY_NORMAL}, fail_then_rebound,
        sizeof fail_then_rebound / sizeof fail_then_rebound[0]);
    return EXIT_SUCCESS;
}
