import math

import numpy as np


PRESSURE_REF_PA = 20e-6
SENSITIVITY_DBV = {"diff": -32, "SE": -38}
SENSITIVITY_TOLERANCE_DB = 2
ADC_FULL_SCALE_VPP = 3.0
ADC_FULL_SCALE_VRMS = ADC_FULL_SCALE_VPP / (2 * math.sqrt(2))
GAINS = (1, 10, 20, 40)
SAMPLE_RATES_HZ = (16000, 48000)
SLOTS = 2
SLOT_BITS = 32
MCLK_RATIO = 256
ADC_HPF_RATIO = 0.019 / 1000
MIC_OUT_PLUS_OHM = 180
ADC_INPUT_OHM = 60000
ADC_COUPLING_F = 1e-6
BIAS_OHM = 47000
INPUT_COUPLING_F = 1e-6
RG_OHM = 1000
RF_OHM = 19000
FEEDBACK_F = 47e-6
TEMPERATURE_K = 298.15
BOLTZMANN_J_PER_K = 1.380649e-23
THERMAL_OHM = (MIC_OUT_PLUS_OHM, RG_OHM, 10000, RF_OHM, BIAS_OHM, ADC_INPUT_OHM)
E_WHITE_V_SQRT_HZ = 8.7e-9
FLICKER_CORNERS_HZ = (0, 10, 100, 1000)
BANDS_HZ = ((20, 60), (20, 500), (50, 2000))
COUPLING_CASES = {
    "fig26_rc": (None, None),
    "adc_16k": (16000, None),
    "multi_16k": (16000, 1.0),
    "multi_16k_half_c": (16000, 0.5),
    "multi_48k": (48000, 1.0),
}


def pressure_pa(spl_db):
    return PRESSURE_REF_PA * 10 ** (spl_db / 20)


def sensitivity_v_pa(mode):
    return 10 ** (SENSITIVITY_DBV[mode] / 20)


def headroom_rows():
    for spl in (*range(30, 111), 120):
        pressure = pressure_pa(spl)
        for mode in SENSITIVITY_DBV:
            mic_vrms = pressure * sensitivity_v_pa(mode)
            for gain in GAINS:
                adc_vrms = mic_vrms * gain
                high_vrms = adc_vrms * 10 ** (SENSITIVITY_TOLERANCE_DB / 20)
                yield dict(
                    case="handling_sine_equivalent" if spl == 120 else "sweep",
                    spl_db=spl, pressure_pa=pressure, mode=mode, gain=gain,
                    mic_vrms=mic_vrms, adc_requested_vrms=adc_vrms,
                    adc_requested_vpp=adc_vrms * 2 * math.sqrt(2),
                    headroom_db=20 * math.log10(ADC_FULL_SCALE_VRMS / adc_vrms),
                    clip=adc_vrms > ADC_FULL_SCALE_VRMS,
                    adc_plus_2db_vrms=high_vrms,
                    headroom_plus_2db_db=20 * math.log10(ADC_FULL_SCALE_VRMS / high_vrms),
                    clip_plus_2db=high_vrms > ADC_FULL_SCALE_VRMS,
                )


def clipping_spl_db(mode, gain):
    return 20 * math.log10(ADC_FULL_SCALE_VRMS / (PRESSURE_REF_PA * sensitivity_v_pa(mode) * gain))


def rc_corner_hz(resistance_ohm, capacitance_f):
    return 1 / (2 * math.pi * resistance_ohm * capacitance_f)


def coupling_components(case):
    sample_rate, cap_scale = COUPLING_CASES[case]
    scale = cap_scale if cap_scale is not None else 1.0
    output_hz = rc_corner_hz(ADC_INPUT_OHM, ADC_COUPLING_F * scale)
    internal_hz = sample_rate * ADC_HPF_RATIO if sample_rate is not None else None
    input_hz = feedback_pole_hz = feedback_zero_hz = None
    if cap_scale is not None:
        input_hz = rc_corner_hz(BIAS_OHM + MIC_OUT_PLUS_OHM, INPUT_COUPLING_F * scale)
        feedback_pole_hz = rc_corner_hz(RG_OHM, FEEDBACK_F * scale)
        feedback_zero_hz = rc_corner_hz(RG_OHM + RF_OHM, FEEDBACK_F * scale)
    return dict(input_hz=input_hz, feedback_pole_hz=feedback_pole_hz,
                feedback_zero_hz=feedback_zero_hz, output_hz=output_hz, internal_hz=internal_hz)


def coupling_gain_db(f_hz, case):
    corners = coupling_components(case)
    f_hz = np.asarray(f_hz, dtype=float)
    response = np.zeros_like(f_hz)
    for corner in (corners["input_hz"], corners["feedback_pole_hz"],
                   corners["output_hz"], corners["internal_hz"]):
        if corner is not None:
            response -= 10 * np.log10(1 + (corner / f_hz) ** 2)
    if corners["feedback_zero_hz"] is not None:
        response += 10 * np.log10(1 + (corners["feedback_zero_hz"] / f_hz) ** 2)
    return response


def thermal_density_v_sqrt_hz(resistance_ohm):
    return math.sqrt(4 * BOLTZMANN_J_PER_K * TEMPERATURE_K * resistance_ohm)


def opamp_noise_vrms(low_hz, high_hz, flicker_hz):
    return E_WHITE_V_SQRT_HZ * math.sqrt(high_hz - low_hz + flicker_hz * math.log(high_hz / low_hz))


def clock_rows():
    for sample_rate in SAMPLE_RATES_HZ:
        yield dict(lrck_hz=sample_rate, bclk_hz=sample_rate * SLOTS * SLOT_BITS,
                   mclk_hz=sample_rate * MCLK_RATIO, slots=SLOTS, slot_bits=SLOT_BITS,
                   mclk_fs_ratio=MCLK_RATIO, on_chip_hpf_hz=sample_rate * ADC_HPF_RATIO,
                   digital_passband_edge_hz=0.454 * sample_rate,
                   digital_stopband_start_hz=0.583 * sample_rate)


def checkpoints():
    values = {}
    for mode in SENSITIVITY_DBV:
        values[f"sensitivity_{mode}"] = (sensitivity_v_pa(mode) * 1000, "mV/Pa")
    values["adc_full_scale"] = (ADC_FULL_SCALE_VRMS, "Vrms")
    for spl in (30, 94, 110, 120):
        values[f"pressure_{spl}"] = (pressure_pa(spl), "Pa")
    for row in headroom_rows():
        spl, mode, gain = row["spl_db"], row["mode"], row["gain"]
        if spl in (30, 94, 110, 120):
            values[f"adc_{spl}_{mode}_{gain}"] = (row["adc_requested_vrms"], "Vrms")
            values[f"headroom_{spl}_{mode}_{gain}"] = (row["headroom_db"], "dB")
    for case in COUPLING_CASES:
        for name, value in coupling_components(case).items():
            if value is not None:
                values[f"{case}_{name}"] = (value, "Hz")
        values[f"{case}_20_over_100"] = (float(coupling_gain_db(20, case) - coupling_gain_db(100, case)), "dB")
    for resistance in THERMAL_OHM:
        values[f"thermal_{resistance}"] = (thermal_density_v_sqrt_hz(resistance) * 1e9, "nV/sqrt(Hz)")
    for low, high in BANDS_HZ:
        for corner in FLICKER_CORNERS_HZ:
            values[f"opamp_{low}_{high}_{corner}"] = (opamp_noise_vrms(low, high, corner) * 1e6, "uVrms")
    for clocks in clock_rows():
        fs = clocks["lrck_hz"]
        for key in ("lrck_hz", "bclk_hz", "mclk_hz"):
            values[f"{key}_{fs}"] = (clocks[key], "Hz")
    return values
