using StethoMonitor.Core.Dsp;
using StethoMonitor.Core.Models;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class SosBandpassFilterTests
{
    [Theory]
    [InlineData(16000)]
    [InlineData(8000)]
    public void HeartMode_PassesPassbandAndAttenuatesStopband(int fs)
    {
        var filterPass = new SosBandpassFilter(AuscultationMode.Heart, fs);
        double gain100HzDb = MeasureSteadyStateGainDb(filterPass, 100.0, fs);

        var filterLowStop = new SosBandpassFilter(AuscultationMode.Heart, fs);
        double gain5HzDb = MeasureSteadyStateGainDb(filterLowStop, 5.0, fs);

        var filterHighStop = new SosBandpassFilter(AuscultationMode.Heart, fs);
        double gain2000HzDb = MeasureSteadyStateGainDb(filterHighStop, 2000.0, fs);

        Assert.InRange(gain100HzDb, -0.5, 0.5);
        Assert.True(gain5HzDb < -20.0, $"Expected 5 Hz stopband < -20 dB at {fs} Hz, got {gain5HzDb:F2} dB.");
        Assert.True(gain2000HzDb < -20.0, $"Expected 2000 Hz stopband < -20 dB at {fs} Hz, got {gain2000HzDb:F2} dB.");
    }

    [Theory]
    [InlineData(16000)]
    [InlineData(8000)]
    public void LungMode_PassesPassbandAndAttenuatesStopband(int fs)
    {
        var filterPass = new SosBandpassFilter(AuscultationMode.Lung, fs);
        double gain400HzDb = MeasureSteadyStateGainDb(filterPass, 400.0, fs);

        var filterLowStop = new SosBandpassFilter(AuscultationMode.Lung, fs);
        double gain10HzDb = MeasureSteadyStateGainDb(filterLowStop, 10.0, fs);

        var filterHighStop = new SosBandpassFilter(AuscultationMode.Lung, fs);
        double highStopFreq = fs == 16000 ? 5000.0 : 3500.0;
        double gainHighStopDb = MeasureSteadyStateGainDb(filterHighStop, highStopFreq, fs);

        Assert.InRange(gain400HzDb, -0.5, 0.5);
        Assert.True(gain10HzDb < -20.0, $"Expected 10 Hz stopband < -20 dB at {fs} Hz, got {gain10HzDb:F2} dB.");
        Assert.True(gainHighStopDb < -18.0, $"Expected {highStopFreq} Hz stopband < -18 dB at {fs} Hz, got {gainHighStopDb:F2} dB.");
    }

    [Fact]
    public void RawMode_RemovesDcOffsetWhilePreservingAudioTone()
    {
        const int fs = 16000;
        const int n = 32000;
        float[] input = new float[n];
        for (int i = 0; i < n; i++)
        {
            input[i] = 0.4f + (0.25f * MathF.Sin(2f * MathF.PI * 100f * i / fs));
        }

        var filter = new SosBandpassFilter(AuscultationMode.Raw, fs);
        float[] output = filter.ProcessBlock(input);

        // Evaluate second half after transient settles
        double mean = 0.0;
        double sumSq = 0.0;
        int half = n / 2;
        for (int i = half; i < n; i++)
        {
            mean += output[i];
            sumSq += output[i] * output[i];
        }

        mean /= half;
        double rms = Math.Sqrt(sumSq / half);
        double expectedSineRms = 0.25 / Math.Sqrt(2.0);

        Assert.True(Math.Abs(mean) < 1e-3, $"Expected DC mean near 0, got {mean}.");
        Assert.InRange(rms, expectedSineRms * 0.95, expectedSineRms * 1.05);
    }

    [Theory]
    [InlineData(AuscultationMode.Heart, 16000, 118)]
    [InlineData(AuscultationMode.Lung, 16000, 256)]
    [InlineData(AuscultationMode.Heart, 8000, 118)]
    [InlineData(AuscultationMode.Lung, 8000, 256)]
    [InlineData(AuscultationMode.Raw, 16000, 118)]
    public void StreamingBlockProcessing_MatchesSinglePassExactly(AuscultationMode mode, int fs, int chunkSize)
    {
        float[] signal = new float[4096];
        for (int i = 0; i < signal.Length; i++)
        {
            signal[i] = 0.1f
                + (0.4f * MathF.Sin(2f * MathF.PI * 80f * i / fs))
                + (0.3f * MathF.Sin(2f * MathF.PI * 650f * i / fs));
        }

        var singlePass = new SosBandpassFilter(mode, fs);
        float[] expected = singlePass.ProcessBlock(signal);

        var chunked = new SosBandpassFilter(mode, fs);
        float[] actual = new float[signal.Length];
        int offset = 0;
        while (offset < signal.Length)
        {
            int len = Math.Min(chunkSize, signal.Length - offset);
            float[] part = chunked.ProcessBlock(signal.AsSpan(offset, len));
            part.CopyTo(actual, offset);
            offset += len;
        }

        for (int i = 0; i < expected.Length; i++)
        {
            Assert.Equal(expected[i], actual[i], precision: 6);
        }
    }

    private static double MeasureSteadyStateGainDb(SosBandpassFilter filter, double freqHz, int fs)
    {
        int totalSamples = fs * 3; // 3 seconds for low-frequency settling
        float[] input = new float[totalSamples];
        for (int i = 0; i < totalSamples; i++)
        {
            input[i] = MathF.Sin((float)(2.0 * Math.PI * freqHz * i / fs));
        }

        float[] output = filter.ProcessBlock(input);

        // Measure RMS over the final 1 second (steady state)
        int start = totalSamples - fs;
        double inSq = 0.0;
        double outSq = 0.0;
        for (int i = start; i < totalSamples; i++)
        {
            inSq += input[i] * input[i];
            outSq += output[i] * output[i];
        }

        double ratio = Math.Sqrt(outSq / inSq);
        return 20.0 * Math.Log10(Math.Max(ratio, 1e-12));
    }
}
