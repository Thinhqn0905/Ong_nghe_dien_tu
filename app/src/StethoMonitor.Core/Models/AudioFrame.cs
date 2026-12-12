namespace StethoMonitor.Core.Models;

/// <summary>
/// Normalized audio frame received from BLE, USB serial, or simulator transport.
/// Sample values are normalized to [-1.0, 1.0].
/// </summary>
/// <param name="TimestampMs">Host UTC timestamp in Unix milliseconds when the frame was received or decoded.</param>
/// <param name="Sequence">Monotonic packet sequence number.</param>
/// <param name="SampleIndex">Zero-based stream sample index of the first sample in this frame.</param>
/// <param name="SampleRateHz">Nominal sampling rate in Hz (16000 or 8000).</param>
/// <param name="Samples">Primary channel normalized PCM samples.</param>
/// <param name="Channel">Source sensor channel.</param>
/// <param name="SecondarySamples">Optional secondary channel samples when capturing in dual mode.</param>
public sealed record AudioFrame(
    long TimestampMs,
    uint Sequence,
    uint SampleIndex,
    int SampleRateHz,
    float[] Samples,
    SensorChannel Channel,
    float[]? SecondarySamples = null);
