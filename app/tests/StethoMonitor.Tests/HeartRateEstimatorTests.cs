using StethoMonitor.Core.Collections;
using StethoMonitor.Core.Dsp;
using StethoMonitor.Core.Models;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class HeartRateEstimatorTests
{
    [Theory]
    [InlineData(72.0, 0.28, 16000)]
    [InlineData(72.0, 0.33, 16000)] // S1->S2 = 330 ms (> 300 ms refractory, < 360 ms systole pairing)
    [InlineData(60.0, 0.34, 16000)]
    [InlineData(110.0, 0.22, 8000)]
    public void SyntheticS1S2Pcg_EstimatesBpmWithinFourBpm(double targetBpm, double systoleSeconds, int fs)
    {
        float[] pcg = GenerateSyntheticPcg(targetBpm, systoleSeconds, durationSeconds: 6.0, fs: fs);

        // Filter through Heart SOS bandpass as in production pipeline
        var filter = new SosBandpassFilter(AuscultationMode.Heart, fs);
        var estimator = new HeartRateEstimator();

        // Feed in streaming 256-sample chunks
        const int block = 256;
        double lastBpm = 0.0;
        for (int offset = 0; offset < pcg.Length; offset += block)
        {
            int len = Math.Min(block, pcg.Length - offset);
            float[] filtered = filter.ProcessBlock(pcg.AsSpan(offset, len));
            lastBpm = estimator.Update(filtered, fs);
        }

        Assert.True(estimator.IsValid, $"Expected valid BPM estimate for {targetBpm} BPM.");
        Assert.InRange(lastBpm, targetBpm - 4.0, targetBpm + 4.0);
        Assert.Equal(lastBpm, estimator.LatestBpm);
    }

    [Fact]
    public void Silence_ReturnsInvalidAndZeroBpm()
    {
        var estimator = new HeartRateEstimator();
        double bpm = estimator.Update(new float[16000 * 4], 16000);

        Assert.False(estimator.IsValid);
        Assert.Equal(0.0, bpm);
    }

    [Fact]
    public void SignalQualityMonitor_ClassifiesGoodLowAndClipping()
    {
        // Good signal
        float[] good = GenerateSyntheticPcg(72.0, 0.30, 2.0, 8000);
        SignalQuality goodQ = SignalQualityMonitor.Evaluate(good);
        Assert.Equal("Good", goodQ.QualityLabel);
        Assert.Equal(0, goodQ.ClippingSamples);
        Assert.True(goodQ.EstimatedSnrDb > 10.0);

        // Low signal
        float[] low = new float[1024];
        for (int i = 0; i < low.Length; i++)
        {
            low[i] = 1e-4f * MathF.Sin(2f * MathF.PI * 100f * i / 8000f);
        }

        SignalQuality lowQ = SignalQualityMonitor.Evaluate(low);
        Assert.Equal("Low Signal", lowQ.QualityLabel);
        Assert.True(lowQ.RmsDbFs < -55.0);

        // Clipping signal
        float[] clipped = [0.1f, 0.5f, 0.9995f, -1.0f, 0.2f];
        SignalQuality clipQ = SignalQualityMonitor.Evaluate(clipped);
        Assert.Equal("Clipping", clipQ.QualityLabel);
        Assert.Equal(2, clipQ.ClippingSamples);
    }

    [Fact]
    public void RingBuffer_WrapsAroundAndCopiesLatestChronologically()
    {
        var rb = new RingBuffer(5);
        rb.Write([1f, 2f, 3f]);
        Assert.Equal(3, rb.Count);

        rb.Write([4f, 5f, 6f, 7f]);
        Assert.Equal(5, rb.Count);

        Span<float> latest = stackalloc float[5];
        int copied = rb.CopyLatest(latest);
        Assert.Equal(5, copied);
        Assert.Equal(new float[] { 3f, 4f, 5f, 6f, 7f }, latest.ToArray());

        Span<float> tail3 = stackalloc float[3];
        Assert.Equal(3, rb.CopyLatest(tail3));
        Assert.Equal(new float[] { 5f, 6f, 7f }, tail3.ToArray());

        rb.Clear();
        Assert.Equal(0, rb.Count);
    }

    private static float[] GenerateSyntheticPcg(double bpm, double systoleSeconds, double durationSeconds, int fs)
    {
        int totalSamples = (int)(durationSeconds * fs);
        float[] signal = new float[totalSamples];
        double period = 60.0 / bpm;

        for (int i = 0; i < totalSamples; i++)
        {
            double t = i / (double)fs;
            double phase = t % period;

            // S1 ("lub"): Gaussian-windowed ~55 Hz burst centered at 0.08 s
            double dt1 = phase - 0.08;
            double env1 = Math.Exp(-0.5 * (dt1 / 0.022) * (dt1 / 0.022));
            double s1 = 0.70 * env1 * Math.Sin(2.0 * Math.PI * 55.0 * dt1);

            // S2 ("dub"): Gaussian-windowed ~95 Hz burst centered at 0.08 + systoleSeconds
            double dt2 = phase - (0.08 + systoleSeconds);
            double env2 = Math.Exp(-0.5 * (dt2 / 0.016) * (dt2 / 0.016));
            double s2 = 0.48 * env2 * Math.Sin(2.0 * Math.PI * 95.0 * dt2);

            // Tiny deterministic background noise floor (~ -60 dBFS)
            double noise = 0.001 * Math.Sin(2.0 * Math.PI * 137.0 * t);

            signal[i] = (float)(s1 + s2 + noise);
        }

        return signal;
    }
}
