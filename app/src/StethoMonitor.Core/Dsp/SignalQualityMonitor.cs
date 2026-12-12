using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Dsp;

/// <summary>
/// Evaluates real-time signal levels, clipping counts, and estimated SNR for auscultation audio frames.
/// </summary>
public static class SignalQualityMonitor
{
    private const float ClipThreshold = 0.999f;
    private const double MinLinearFloor = 1e-6; // -120 dBFS
    private const double NominalNoiseFloorLinear = 1e-4; // -80 dBFS
    private const double LowSignalThresholdDbFs = -55.0;

    /// <summary>
    /// Computes RMS dBFS, peak dBFS, clipping sample count, estimated SNR dB, and a summary quality label.
    /// </summary>
    public static SignalQuality Evaluate(ReadOnlySpan<float> samples)
    {
        if (samples.IsEmpty)
        {
            return new SignalQuality(-120.0, -120.0, 0.0, 0, "Low Signal");
        }

        double sumSq = 0.0;
        double peak = 0.0;
        int clipCount = 0;

        for (int i = 0; i < samples.Length; i++)
        {
            float s = samples[i];
            float abs = MathF.Abs(s);
            if (abs >= ClipThreshold)
            {
                clipCount++;
            }

            if (abs > peak)
            {
                peak = abs;
            }

            sumSq += (double)s * s;
        }

        double rms = Math.Sqrt(sumSq / samples.Length);
        double rmsDbFs = 20.0 * Math.Log10(Math.Max(rms, MinLinearFloor));
        double peakDbFs = 20.0 * Math.Log10(Math.Max(peak, MinLinearFloor));
        double estimatedSnrDb = EstimateSnrDb(samples, rms);

        string label;
        if (clipCount > 0)
        {
            label = "Clipping";
        }
        else if (rmsDbFs < LowSignalThresholdDbFs)
        {
            label = "Low Signal";
        }
        else
        {
            label = "Good";
        }

        return new SignalQuality(rmsDbFs, peakDbFs, estimatedSnrDb, clipCount, label);
    }

    private static double EstimateSnrDb(ReadOnlySpan<float> samples, double overallRms)
    {
        if (overallRms <= MinLinearFloor)
        {
            return 0.0;
        }

        // Partition into sub-blocks to separate pulsatile acoustic bursts from inter-beat noise floor.
        const int targetBlocks = 16;
        int blockSize = samples.Length / targetBlocks;

        double signalRms = overallRms;
        double noiseFloor = NominalNoiseFloorLinear;

        if (blockSize >= 16)
        {
            double[] blockRms = new double[targetBlocks];
            for (int b = 0; b < targetBlocks; b++)
            {
                int offset = b * blockSize;
                double blockSumSq = 0.0;
                for (int i = 0; i < blockSize; i++)
                {
                    double x = samples[offset + i];
                    blockSumSq += x * x;
                }

                blockRms[b] = Math.Sqrt(blockSumSq / blockSize);
            }

            Array.Sort(blockRms);
            double quietRms = blockRms[Math.Max(0, (int)(targetBlocks * 0.15))];
            double loudRms = blockRms[Math.Min(targetBlocks - 1, (int)(targetBlocks * 0.90))];

            if (loudRms > quietRms * 1.5)
            {
                signalRms = loudRms;
                noiseFloor = Math.Max(quietRms, NominalNoiseFloorLinear);
            }
        }

        double snr = 20.0 * Math.Log10(Math.Max(signalRms, MinLinearFloor) / noiseFloor);
        return Math.Clamp(snr, 0.0, 96.0);
    }
}
