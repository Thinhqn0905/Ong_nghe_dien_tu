#include "battery_state.h"
#include "sdkconfig.h"

#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

static const battery_limits_t defaults = {
    .stop_mv = CONFIG_CAPTURE_VBAT_STOP_MV,
    .warn_mv = CONFIG_CAPTURE_VBAT_WARN_MV,
    .hysteresis_mv = CONFIG_CAPTURE_VBAT_HYSTERESIS_MV,
    .debounce_reads = CONFIG_CAPTURE_VBAT_DEBOUNCE_READS,
};

typedef struct {
    uint32_t mv;
    battery_status_t expected;
} reading_t;

static const char *status_name(battery_status_t status)
{
    static const char *names[] = {"NORMAL", "WARN", "STOP", "BYPASS"};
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

static void run_case(const battery_limits_t *limits, const char *name, reading_t boot,
                     const reading_t *readings, size_t count)
{
    battery_state_t state = battery_start(limits, boot.mv);
    check(name, 0, boot.mv, state.status, boot.expected);
    for (size_t i = 0; i < count; ++i) {
        battery_update(&state, limits, readings[i].mv);
        check(name, i + 1, readings[i].mv, state.status, readings[i].expected);
    }
}

int main(void)
{
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    battery_limits_t bypass = defaults;
    bypass.vbat_bypass = true;
    const reading_t readings[] = {
        {0, BATTERY_BYPASS}, {0, BATTERY_BYPASS}, {0, BATTERY_BYPASS},
        {3999, BATTERY_BYPASS}, {BATTERY_INVALID_MV, BATTERY_BYPASS}, {4300, BATTERY_BYPASS},
    };
#endif
    const reading_t recover[] = {
        {4101, BATTERY_WARN}, {4101, BATTERY_WARN}, {4101, BATTERY_WARN},
        {4150, BATTERY_WARN}, {4151, BATTERY_WARN}, {4149, BATTERY_WARN},
        {4150, BATTERY_WARN}, {4150, BATTERY_WARN}, {4150, BATTERY_NORMAL},
        {4100, BATTERY_NORMAL}, {4099, BATTERY_NORMAL}, {4101, BATTERY_NORMAL},
        {4100, BATTERY_NORMAL}, {4099, BATTERY_NORMAL}, {4100, BATTERY_WARN},
    };
    const reading_t low_then_rebound[] = {
        {3999, BATTERY_NORMAL}, {4000, BATTERY_NORMAL}, {3999, BATTERY_WARN},
        {4001, BATTERY_WARN}, {3999, BATTERY_WARN}, {3999, BATTERY_WARN},
        {4000, BATTERY_WARN}, {3999, BATTERY_WARN}, {3999, BATTERY_WARN}, {3999, BATTERY_STOP},
        {4300, BATTERY_STOP}, {4300, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    const reading_t sudden_drop[] = {
        {3999, BATTERY_NORMAL}, {3999, BATTERY_NORMAL}, {3999, BATTERY_STOP},
        {4300, BATTERY_STOP}, {4300, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    const reading_t fail_then_rebound[] = {
        {BATTERY_INVALID_MV, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    const reading_t rebound[] = {
        {4300, BATTERY_STOP}, {4300, BATTERY_STOP}, {4300, BATTERY_STOP},
    };
    puts("case,step,vbat_mv,expected,actual,status");
    run_case(&defaults, "boot_below_4000", (reading_t){3999, BATTERY_STOP}, rebound,
             sizeof rebound / sizeof rebound[0]);
    run_case(&defaults, "boot_at_4000", (reading_t){4000, BATTERY_WARN}, NULL, 0);
    run_case(&defaults, "boot_at_4100", (reading_t){4100, BATTERY_WARN}, NULL, 0);
    run_case(&defaults, "boot_above_4100", (reading_t){4101, BATTERY_NORMAL}, NULL, 0);
    run_case(&defaults, "boot_adc_error", (reading_t){BATTERY_INVALID_MV, BATTERY_STOP}, rebound,
             sizeof rebound / sizeof rebound[0]);
    run_case(&defaults, "hysteresis", (reading_t){4100, BATTERY_WARN}, recover,
             sizeof recover / sizeof recover[0]);
    run_case(&defaults, "low_and_rebound", (reading_t){4300, BATTERY_NORMAL}, low_then_rebound,
             sizeof low_then_rebound / sizeof low_then_rebound[0]);
    run_case(&defaults, "sudden_drop", (reading_t){4300, BATTERY_NORMAL}, sudden_drop,
             sizeof sudden_drop / sizeof sudden_drop[0]);
    run_case(&defaults, "adc_error_normal", (reading_t){4300, BATTERY_NORMAL}, fail_then_rebound,
             sizeof fail_then_rebound / sizeof fail_then_rebound[0]);
    run_case(&defaults, "adc_error_warn", (reading_t){4100, BATTERY_WARN}, fail_then_rebound,
             sizeof fail_then_rebound / sizeof fail_then_rebound[0]);
#ifdef CONFIG_CAPTURE_VBAT_BENCH_BYPASS
    run_case(&bypass, "bypass_zero_boot", (reading_t){0, BATTERY_BYPASS},
             readings, sizeof readings / sizeof readings[0]);
    run_case(&bypass, "bypass_invalid_boot", (reading_t){BATTERY_INVALID_MV, BATTERY_BYPASS},
             readings, sizeof readings / sizeof readings[0]);
#endif
    return EXIT_SUCCESS;
}
