namespace StethoMonitor.Core.Models;

/// <summary>
/// Real-time signal level and integrity metrics for an audio buffer.
/// </summary>
/// <param name="RmsDbFs">Root-mean-square level in dBFS.</param>
/// <param name="PeakDbFs">Peak absolute amplitude in dBFS.</param>
/// <param name="EstimatedSnrDb">Estimated signal-to-noise ratio in dB.</param>
/// <param name="ClippingSamples">Number of samples reaching clipping threshold (|x| >= 0.999).</param>
/// <param name="QualityLabel">Human-readable label ("Good", "Low Signal", or "Clipping").</param>
public sealed record SignalQuality(
    double RmsDbFs,
    double PeakDbFs,
    double EstimatedSnrDb,
    int ClippingSamples,
    string QualityLabel);
