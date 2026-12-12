using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Dsp;

/// <summary>
/// Causal 2nd-order (4-pole) Butterworth bandpass filter implemented as Direct Form II Transposed
/// second-order sections (SOS), preserving internal state across streaming blocks.
/// In <see cref="AuscultationMode.Raw"/> mode, applies a first-order DC blocker.
/// </summary>
public sealed class SosBandpassFilter
{
    private readonly record struct SosSection(double B0, double B1, double B2, double A1, double A2);

    private static readonly SosSection[] Heart16000 =
    [
        new(0.007820208033497191, 0.015640416066994383, 0.007820208033497191, -1.7428734165194086, 0.7745023986807323),
        new(1.0, -2.0, 1.0, -1.9889644585120367, 0.9890306372815112)
    ];

    private static readonly SosSection[] Lung16000 =
    [
        new(0.09366783470795143, 0.18733566941590285, 0.09366783470795143, -0.9712141483599797, 0.3518159306791161),
        new(1.0, -2.0, 1.0, -1.972280073372098, 0.9726782747532423)
    ];

    private static readonly SosSection[] Heart8000 =
    [
        new(0.027859766117136038, 0.055719532234272076, 0.027859766117136038, -1.4867224117354048, 0.6000125837297466),
        new(1.0, -2.0, 1.0, -1.9779155805740032, 0.9781786648753787)
    ];

    private static readonly SosSection[] Lung8000 =
    [
        new(0.28148417518832386, 0.5629683503766477, 0.28148417518832386, -0.022696465215157197, 0.18175005619503645),
        new(1.0, -2.0, 1.0, -1.9445046114319595, 0.9460636916528802)
    ];

    // 4th-order Butterworth anti-aliasing LPF @ 3400 Hz (fs = 16000 Hz) for 2:1 decimation parity with firmware.
    private static readonly SosSection[] AntiAlias16kTo8k =
    [
        new(0.05639757834907701, 0.11279515669815401, 0.05639757834907701, -0.2459452006514431, 0.05354502050960894),
        new(1.0, 2.0, 1.0, -0.34027211798158363, 0.45760923396027303)
    ];

    private readonly object _sync = new();
    private AuscultationMode _mode;
    private int _sampleRateHz;
    private SosSection[] _sections = Array.Empty<SosSection>();
    private double[] _z1 = new double[2];
    private double[] _z2 = new double[2];
    private double _dcR;
    private double _dcPrevX;
    private double _dcPrevY;

    /// <summary>
    /// Creates a new causal SOS bandpass filter configured for the given mode and sample rate.
    /// </summary>
    /// <param name="mode">Auscultation filtering mode.</param>
    /// <param name="sampleRateHz">Nominal sample rate in Hz (16000 or 8000).</param>
    public SosBandpassFilter(AuscultationMode mode, int sampleRateHz = 16000)
    {
        Configure(mode, sampleRateHz);
    }

    /// <summary>Gets the active auscultation mode.</summary>
    public AuscultationMode Mode
    {
        get
        {
            lock (_sync)
            {
                return _mode;
            }
        }
    }

    /// <summary>Gets the active sampling rate in Hz.</summary>
    public int SampleRateHz
    {
        get
        {
            lock (_sync)
            {
                return _sampleRateHz;
            }
        }
    }

    /// <summary>
    /// Reconfigures the filter coefficients for a new mode and sampling rate, resetting filter state.
    /// </summary>
    public void Configure(AuscultationMode mode, int sampleRateHz)
    {
        if (sampleRateHz != 16000 && sampleRateHz != 8000)
        {
            throw new ArgumentOutOfRangeException(nameof(sampleRateHz), sampleRateHz, "Supported sample rates are 16000 Hz and 8000 Hz.");
        }

        SosSection[] sections = (mode, sampleRateHz) switch
        {
            (AuscultationMode.Heart, 16000) => Heart16000,
            (AuscultationMode.Lung, 16000) => Lung16000,
            (AuscultationMode.Heart, 8000) => Heart8000,
            (AuscultationMode.Lung, 8000) => Lung8000,
            (AuscultationMode.Raw, _) => Array.Empty<SosSection>(),
            _ => throw new ArgumentOutOfRangeException(nameof(mode), mode, "Unsupported auscultation mode.")
        };

        lock (_sync)
        {
            _mode = mode;
            _sampleRateHz = sampleRateHz;
            _sections = sections;
            if (_z1.Length != Math.Max(sections.Length, 1))
            {
                _z1 = new double[Math.Max(sections.Length, 1)];
                _z2 = new double[Math.Max(sections.Length, 1)];
            }

            // 1st-order DC blocker pole at ~5 Hz: passes >= 20 Hz with < 0.3 dB loss while nulling DC.
            _dcR = Math.Exp(-2.0 * Math.PI * 5.0 / sampleRateHz);
            ResetUnsafe();
        }
    }

    /// <summary>
    /// Clears all internal delay states to zero.
    /// </summary>
    public void Reset()
    {
        lock (_sync)
        {
            ResetUnsafe();
        }
    }

    /// <summary>
    /// Filters an input block while preserving delay states for seamless streaming continuity.
    /// </summary>
    public float[] ProcessBlock(ReadOnlySpan<float> input)
    {
        if (input.IsEmpty)
        {
            return Array.Empty<float>();
        }

        float[] output = new float[input.Length];

        lock (_sync)
        {
            if (_mode == AuscultationMode.Raw)
            {
                double r = _dcR;
                double prevX = _dcPrevX;
                double prevY = _dcPrevY;

                for (int i = 0; i < input.Length; i++)
                {
                    double x = input[i];
                    double y = x - prevX + r * prevY;
                    prevX = x;
                    prevY = y;
                    output[i] = (float)y;
                }

                _dcPrevX = prevX;
                _dcPrevY = prevY;
                return output;
            }

            SosSection[] sections = _sections;
            double[] z1 = _z1;
            double[] z2 = _z2;

            for (int i = 0; i < input.Length; i++)
            {
                double x = input[i];
                for (int s = 0; s < sections.Length; s++)
                {
                    SosSection sec = sections[s];
                    double y = sec.B0 * x + z1[s];
                    z1[s] = sec.B1 * x - sec.A1 * y + z2[s];
                    z2[s] = sec.B2 * x - sec.A2 * y;
                    x = y;
                }

                output[i] = (float)x;
            }
        }

        return output;
    }

    /// <summary>
    /// Decimates a 16 kHz mono block by 2:1 to 8 kHz using the exact 4th-order Butterworth 3400 Hz anti-alias LPF.
    /// </summary>
    internal static float[] Decimate16kTo8k(ReadOnlySpan<float> input)
    {
        if (input.Length < 2)
        {
            return Array.Empty<float>();
        }

        double[] z1 = new double[AntiAlias16kTo8k.Length];
        double[] z2 = new double[AntiAlias16kTo8k.Length];
        float[] output = new float[input.Length / 2];

        for (int i = 0; i < input.Length; i++)
        {
            double x = input[i];
            for (int s = 0; s < AntiAlias16kTo8k.Length; s++)
            {
                SosSection sec = AntiAlias16kTo8k[s];
                double y = sec.B0 * x + z1[s];
                z1[s] = sec.B1 * x - sec.A1 * y + z2[s];
                z2[s] = sec.B2 * x - sec.A2 * y;
                x = y;
            }

            if ((i & 1) == 0 && (i / 2) < output.Length)
            {
                output[i / 2] = (float)x;
            }
        }

        return output;
    }

    private void ResetUnsafe()
    {
        Array.Clear(_z1);
        Array.Clear(_z2);
        _dcPrevX = 0.0;
        _dcPrevY = 0.0;
    }
}
