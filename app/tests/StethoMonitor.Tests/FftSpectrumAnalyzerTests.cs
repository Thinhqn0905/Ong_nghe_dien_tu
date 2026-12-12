using StethoMonitor.Core.Dsp;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class FftSpectrumAnalyzerTests
{
    [Fact]
    public void Pure120HzTone_DetectsPeakAndDominantHeartBand()
    {
        const int fs = 16000;
        const int fftSize = 2048;
        float[] samples = GenerateSine(120.0, 0.5f, fs, fftSize);

        var analyzer = new FftSpectrumAnalyzer(fftSize);
        var snapshot = analyzer.Compute(samples, fs);

        Assert.Equal((fftSize / 2) + 1, snapshot.FrequenciesHz.Length);
        Assert.Equal(snapshot.FrequenciesHz.Length, snapshot.MagnitudesDb.Length);
        Assert.InRange(snapshot.PeakFrequencyHz, 118.5, 121.5);

        Assert.True(
            snapshot.Bands.Heart60To500Db > snapshot.Bands.SubLow20To60Db + 30.0,
            $"Expected Heart band ({snapshot.Bands.Heart60To500Db:F1} dB) to dominate SubLow ({snapshot.Bands.SubLow20To60Db:F1} dB).");
        Assert.True(
            snapshot.Bands.Heart60To500Db > snapshot.Bands.Lung500To2000Db + 30.0,
            $"Expected Heart band ({snapshot.Bands.Heart60To500Db:F1} dB) to dominate Lung ({snapshot.Bands.Lung500To2000Db:F1} dB).");

        // 0.5 peak amplitude sine => RMS = 0.5 / sqrt(2) => -9.03 dBFS
        Assert.InRange(snapshot.Bands.Heart60To500Db, -10.5, -7.5);
    }

    [Fact]
    public void Pure1000HzTone_DetectsPeakAndDominantLungBand()
    {
        const int fs = 16000;
        const int fftSize = 2048;
        float[] samples = GenerateSine(1000.0, 0.8f, fs, fftSize);

        var analyzer = new FftSpectrumAnalyzer(fftSize);
        var snapshot = analyzer.Compute(samples, fs);

        Assert.InRange(snapshot.PeakFrequencyHz, 998.5, 1001.5);
        Assert.True(
            snapshot.Bands.Lung500To2000Db > snapshot.Bands.Heart60To500Db + 30.0,
            $"Expected Lung band ({snapshot.Bands.Lung500To2000Db:F1} dB) to dominate Heart ({snapshot.Bands.Heart60To500Db:F1} dB).");
        Assert.True(
            snapshot.Bands.Lung500To2000Db > snapshot.Bands.SubLow20To60Db + 30.0,
            $"Expected Lung band ({snapshot.Bands.Lung500To2000Db:F1} dB) to dominate SubLow ({snapshot.Bands.SubLow20To60Db:F1} dB).");
    }

    [Fact]
    public void Pure40HzTone_DominatesSubLowBand()
    {
        const int fs = 16000;
        const int fftSize = 4096;
        float[] samples = GenerateSine(40.0, 0.5f, fs, fftSize);

        var analyzer = new FftSpectrumAnalyzer(fftSize);
        var snapshot = analyzer.Compute(samples, fs);

        Assert.InRange(snapshot.PeakFrequencyHz, 39.0, 41.0);
        Assert.True(snapshot.Bands.SubLow20To60Db > snapshot.Bands.Heart60To500Db + 20.0);
        Assert.True(snapshot.Bands.SubLow20To60Db > snapshot.Bands.Lung500To2000Db + 30.0);
    }

    [Fact]
    public void Silence_ReturnsZeroPeakAndFloorEnergies()
    {
        var analyzer = new FftSpectrumAnalyzer(1024);
        var snapshot = analyzer.Compute(new float[1024], 16000);

        Assert.Equal(0.0, snapshot.PeakFrequencyHz);
        Assert.True(snapshot.Bands.SubLow20To60Db <= -119.0);
        Assert.True(snapshot.Bands.Heart60To500Db <= -119.0);
        Assert.True(snapshot.Bands.Lung500To2000Db <= -119.0);
    }

    private static float[] GenerateSine(double freqHz, float amplitude, int fs, int count)
    {
        float[] samples = new float[count];
        for (int i = 0; i < count; i++)
        {
            samples[i] = amplitude * MathF.Sin((float)(2.0 * Math.PI * freqHz * i / fs));
        }

        return samples;
    }
}
