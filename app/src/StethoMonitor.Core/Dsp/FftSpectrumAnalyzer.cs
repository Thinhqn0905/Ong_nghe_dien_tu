using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Dsp;

/// <summary>
/// Radix-2 Cooley-Tukey FFT spectrum analyzer with Hann windowing, single-sided dBFS magnitude scaling,
/// integrated auscultation band energies, and parabolically refined peak frequency estimation.
/// </summary>
public sealed class FftSpectrumAnalyzer
{
    private const double MinLinearFloor = 1e-6; // -120 dBFS
    private const double MinPowerFloor = 1e-12; // -120 dBFS

    private readonly int _fftSize;
    private readonly int _log2N;
    private readonly double[] _hannWindow;
    private readonly double _coherentGain;
    private readonly double _windowPowerSum;
    private readonly int[] _bitReverse;

    /// <summary>
    /// Initializes an FFT analyzer with a power-of-two transform size.
    /// </summary>
    /// <param name="fftSize">Transform length (must be a power of two >= 16; default 2048).</param>
    public FftSpectrumAnalyzer(int fftSize = 2048)
    {
        if (fftSize < 16 || (fftSize & (fftSize - 1)) != 0)
        {
            throw new ArgumentOutOfRangeException(nameof(fftSize), fftSize, "FFT size must be a power of two >= 16.");
        }

        _fftSize = fftSize;
        _log2N = (int)Math.Log2(fftSize);
        _hannWindow = new double[fftSize];
        _bitReverse = new int[fftSize];

        double sum = 0.0;
        double sumSq = 0.0;
        for (int n = 0; n < fftSize; n++)
        {
            double w = 0.5 * (1.0 - Math.Cos(2.0 * Math.PI * n / fftSize));
            _hannWindow[n] = w;
            sum += w;
            sumSq += w * w;
            _bitReverse[n] = ReverseBits(n, _log2N);
        }

        _coherentGain = sum / fftSize;
        _windowPowerSum = sumSq;
    }

    /// <summary>
    /// Computes the single-sided magnitude spectrum (dBFS), sub-band energies, and peak frequency
    /// from the latest <c>fftSize</c> samples (zero-padded if fewer samples are provided).
    /// </summary>
    public SpectrumSnapshot Compute(ReadOnlySpan<float> samples, int sampleRateHz)
    {
        if (sampleRateHz <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(sampleRateHz), sampleRateHz, "Sample rate must be positive.");
        }

        double[] re = new double[_fftSize];
        double[] im = new double[_fftSize];

        int start = Math.Max(0, samples.Length - _fftSize);
        int count = Math.Min(samples.Length, _fftSize);
        for (int i = 0; i < count; i++)
        {
            re[i] = samples[start + i] * _hannWindow[i];
        }

        RunFft(re, im);

        int numBins = (_fftSize / 2) + 1;
        double[] freqs = new double[numBins];
        double[] magsDb = new double[numBins];

        double df = (double)sampleRateHz / _fftSize;
        double singleSidedScale = 2.0 / (_fftSize * _coherentGain);
        double endpointScale = 1.0 / (_fftSize * _coherentGain);
        double powerNorm = _fftSize * _windowPowerSum;

        double subLowPower = 0.0;
        double heartPower = 0.0;
        double lungPower = 0.0;

        int peakBin = 0;
        double peakMagDb = double.NegativeInfinity;

        for (int k = 0; k < numBins; k++)
        {
            double freq = k * df;
            freqs[k] = freq;

            double magSq = (re[k] * re[k]) + (im[k] * im[k]);
            double mag = Math.Sqrt(magSq);
            bool isEndpoint = k == 0 || k == _fftSize / 2;

            double amplitude = mag * (isEndpoint ? endpointScale : singleSidedScale);
            double db = 20.0 * Math.Log10(Math.Max(amplitude, MinLinearFloor));
            magsDb[k] = db;

            if (k >= 1 && db > peakMagDb)
            {
                peakMagDb = db;
                peakBin = k;
            }

            double binPower = (isEndpoint ? 1.0 : 2.0) * magSq / powerNorm;
            if (freq >= 20.0 && freq < 60.0)
            {
                subLowPower += binPower;
            }
            else if (freq >= 60.0 && freq < 500.0)
            {
                heartPower += binPower;
            }
            else if (freq >= 500.0 && freq <= 2000.0)
            {
                lungPower += binPower;
            }
        }

        double peakFrequencyHz = 0.0;
        if (peakBin > 0 && peakMagDb > -119.5)
        {
            double refinedBin = peakBin;
            if (peakBin > 1 && peakBin < numBins - 1)
            {
                double left = magsDb[peakBin - 1];
                double center = magsDb[peakBin];
                double right = magsDb[peakBin + 1];
                double denom = left - (2.0 * center) + right;
                if (Math.Abs(denom) > 1e-12)
                {
                    double delta = 0.5 * (left - right) / denom;
                    if (delta >= -0.5 && delta <= 0.5)
                    {
                        refinedBin = peakBin + delta;
                    }
                }
            }

            peakFrequencyHz = refinedBin * df;
        }

        var bands = new BandEnergies(
            SubLow20To60Db: 10.0 * Math.Log10(Math.Max(subLowPower, MinPowerFloor)),
            Heart60To500Db: 10.0 * Math.Log10(Math.Max(heartPower, MinPowerFloor)),
            Lung500To2000Db: 10.0 * Math.Log10(Math.Max(lungPower, MinPowerFloor)));

        return new SpectrumSnapshot(freqs, magsDb, bands, peakFrequencyHz);
    }

    private void RunFft(double[] re, double[] im)
    {
        int n = _fftSize;
        for (int i = 0; i < n; i++)
        {
            int j = _bitReverse[i];
            if (j > i)
            {
                (re[i], re[j]) = (re[j], re[i]);
                (im[i], im[j]) = (im[j], im[i]);
            }
        }

        for (int len = 2; len <= n; len <<= 1)
        {
            int halfLen = len >> 1;
            double angleStep = -2.0 * Math.PI / len;
            double wStepRe = Math.Cos(angleStep);
            double wStepIm = Math.Sin(angleStep);

            for (int start = 0; start < n; start += len)
            {
                double wRe = 1.0;
                double wIm = 0.0;

                for (int k = 0; k < halfLen; k++)
                {
                    int even = start + k;
                    int odd = even + halfLen;

                    double tRe = (wRe * re[odd]) - (wIm * im[odd]);
                    double tIm = (wRe * im[odd]) + (wIm * re[odd]);

                    re[odd] = re[even] - tRe;
                    im[odd] = im[even] - tIm;
                    re[even] += tRe;
                    im[even] += tIm;

                    double nextWRe = (wRe * wStepRe) - (wIm * wStepIm);
                    wIm = (wRe * wStepIm) + (wIm * wStepRe);
                    wRe = nextWRe;
                }
            }
        }
    }

    private static int ReverseBits(int value, int bitCount)
    {
        int reversed = 0;
        for (int i = 0; i < bitCount; i++)
        {
            reversed = (reversed << 1) | (value & 1);
            value >>= 1;
        }

        return reversed;
    }
}
